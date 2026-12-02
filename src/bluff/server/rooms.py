from __future__ import annotations

import itertools
import json
import logging
import random
import secrets
import sqlite3
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal

from bluff.engine import (
    ActionError,
    Card,
    Challenged,
    Event,
    Match,
    MatchEnded,
    Passed,
    PileTaken,
    Played,
    Rank,
    RoundStarted,
    TurnStarted,
)

from .db import Database, PlayerResult
from .snapshots import build_snapshot, card_json

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CODE_LENGTH = 4
MAX_MEMBERS = 12
MIN_PLAYERS = 3
MAX_NICKNAME = 20
IDLE_SECONDS = 1800.0
TURN_TIMERS = (None, 15, 30, 60)

Message = dict[str, Any]

logger = logging.getLogger("bluff")


class RoomError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


class Rejected(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class Connection:
    def __init__(self) -> None:
        self.code: str | None = None
        self.player_id: str | None = None
        self.last_seq: int | None = None


@dataclass(eq=False)
class Member:
    player_id: str
    nickname: str
    token: str
    connection: Connection | None = None
    connected_at: int = 0

    @property
    def connected(self) -> bool:
        return self.connection is not None


@dataclass
class Outbox:
    sends: list[tuple[Connection, Message]] = field(default_factory=list)
    closes: list[tuple[Connection, int]] = field(default_factory=list)

    def send(self, member: Member, message: Message) -> None:
        if member.connection is not None:
            self.sends.append((member.connection, message))

    def messages_for(self, player_id: str) -> list[Message]:
        return [message for connection, message in self.sends if connection.player_id == player_id]


def clean_nickname(raw: Any) -> str:
    if not isinstance(raw, str):
        raise RoomError(422, "invalid nickname")
    nickname = raw.strip()
    if not 1 <= len(nickname) <= MAX_NICKNAME:
        raise RoomError(422, "invalid nickname")
    return nickname


def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def card_ids_field(data: Message) -> list[int]:
    card_ids = data.get("card_ids")
    if not isinstance(card_ids, list) or not all(is_int(card_id) for card_id in card_ids):
        raise Rejected("invalid message")
    return list(card_ids)


@dataclass
class Pause:
    kind: Literal["reveal", "review"]
    deadline: float
    reveal: Message
    taker: str | None
    cards: list[Card]

    @property
    def reviewer(self) -> str | None:
        return self.taker if self.kind == "review" else None


class Room:
    def __init__(
        self,
        code: str,
        now: float,
        clock: Callable[[], float] = time.monotonic,
        reveal_seconds: float = 3.0,
        review_seconds: float = 10.0,
        db: Database | None = None,
        wall_clock: Callable[[], float] = time.time,
    ) -> None:
        self.code = code
        self.clock = clock
        self.db = db
        self.wall_clock = wall_clock
        self.started_at: float | None = None
        self.recorded: Match | None = None
        self.reveal_seconds = reveal_seconds
        self.review_seconds = review_seconds
        self.pause: Pause | None = None
        self.turn_deadline: float | None = None
        self.phase: Literal["lobby", "playing", "results"] = "lobby"
        self.host: str | None = None
        self.match: Match | None = None
        self.settings: dict[str, Any] = {"turn_timer": None}
        self.members: list[Member] = []
        self.seat_names: dict[str, str] = {}
        self.claim_log: list[Message] = []
        self.idle_since = now
        self.used_ids: set[str] = set()

    def member(self, player_id: str) -> Member | None:
        for member in self.members:
            if member.player_id == player_id:
                return member
        return None

    def member_by_token(self, token: str) -> Member | None:
        for member in self.members:
            if secrets.compare_digest(member.token, token):
                return member
        return None

    def connected_members(self) -> list[Member]:
        return [member for member in self.members if member.connected]

    def nickname_taken(self, nickname: str) -> bool:
        folded = nickname.casefold()
        return any(member.nickname.casefold() == folded for member in self.members)

    def joinable(self) -> bool:
        return self.phase == "lobby" and len(self.members) < MAX_MEMBERS

    def snapshot(self, player_id: str, now: float | None = None) -> Message:
        return build_snapshot(self, player_id, self.clock() if now is None else now)

    def push_snapshots(self, outbox: Outbox, now: float) -> None:
        for member in self.connected_members():
            outbox.send(member, {"type": "snapshot", "snapshot": self.snapshot(member.player_id, now)})

    def longest_connected(self, excluding: Member | None = None) -> Member | None:
        candidates = [member for member in self.connected_members() if member is not excluding]
        if not candidates:
            return None
        return min(candidates, key=lambda member: member.connected_at)

    def attach(self, member: Member, connection: Connection, tick: int, now: float) -> Outbox:
        outbox = Outbox()
        if member.connection is not None:
            outbox.closes.append((member.connection, 4000))
        connection.code = self.code
        connection.player_id = member.player_id
        connection.last_seq = None
        member.connection = connection
        member.connected_at = tick
        self.push_snapshots(outbox, now)
        return outbox

    def detach(self, member: Member, now: float) -> Outbox:
        outbox = Outbox()
        member.connection = None
        if self.host == member.player_id:
            successor = self.longest_connected()
            if successor is not None:
                self.host = successor.player_id
        if not self.connected_members():
            self.idle_since = now
        self.check_reviewer(outbox, now)
        self.push_snapshots(outbox, now)
        return outbox

    def remove(self, member: Member, now: float) -> None:
        was_connected = member.connected
        self.members.remove(member)
        member.connection = None
        if self.host == member.player_id:
            successor = self.longest_connected()
            if successor is None and self.members:
                successor = self.members[0]
            self.host = None if successor is None else successor.player_id
        if was_connected and not self.connected_members():
            self.idle_since = now

    def timer_running(self) -> bool:
        return (
            self.phase == "playing"
            and self.match is not None
            and not self.match.is_over
            and self.pause is None
            and self.match.turn is not None
            and self.settings.get("turn_timer") is not None
        )

    def start_turn_timer(self, base: float) -> None:
        self.turn_deadline = base + self.settings["turn_timer"] if self.timer_running() else None

    def settle_timer(self, base: float) -> None:
        if not self.timer_running():
            self.turn_deadline = None
        elif self.turn_deadline is None:
            self.start_turn_timer(base)

    def send_toast(self, player: str | None, outbox: Outbox) -> None:
        receiver = None if player is None else self.member(player)
        if receiver is not None:
            outbox.send(receiver, {"type": "turn_toast"})

    def apply_events(self, events: list[Event], outbox: Outbox, now: float, timed_out: bool = False) -> None:
        taker = next((event.player for event in events if isinstance(event, PileTaken)), None)
        taken = next((list(event.cards) for event in events if isinstance(event, PileTaken)), [])
        challenged = False
        for event in events:
            if isinstance(event, RoundStarted):
                if self.pause is None:
                    self.claim_log = []
            elif isinstance(event, Played):
                self.claim_log.append(
                    {
                        "player": event.player,
                        "kind": "play",
                        "count": len(event.card_ids),
                        "call": event.is_call,
                        "timed_out": timed_out,
                    }
                )
            elif isinstance(event, Passed):
                self.claim_log.append(
                    {"player": event.player, "kind": "pass", "count": None, "call": False, "timed_out": event.timed_out}
                )
            elif isinstance(event, Challenged):
                challenged = True
                reveal = {
                    "challenger": event.challenger,
                    "placer": event.placer,
                    "cards": [card_json(card) for card in event.cards],
                    "success": event.success,
                    "pile_taker": taker,
                }
                self.pause = Pause("reveal", now + self.reveal_seconds, reveal, taker, taken)
                self.turn_deadline = None
                for member in self.connected_members():
                    outbox.send(member, {"type": "reveal", **reveal, "cards": [dict(card) for card in reveal["cards"]]})
            elif isinstance(event, TurnStarted):
                if self.pause is None:
                    self.send_toast(event.player, outbox)
                    self.turn_deadline = None
                    self.start_turn_timer(now)
            elif isinstance(event, MatchEnded):
                self.record_match()
                if not challenged:
                    self.phase = "results"
                    self.pause = None
        self.settle_timer(now)

    def match_results(self, match: Match) -> list[PlayerResult]:
        results = []
        for rank_order, standing in enumerate(match.ranking()):
            if standing.result == "placed" and standing.place is not None:
                finish = standing.place
            elif standing.result == "unplaced":
                finish = match.podium_size + 1
            else:
                finish = match.podium_size + 2
            stats = match.stats[standing.player]
            results.append(
                PlayerResult(
                    nickname=self.seat_names.get(standing.player, standing.player),
                    seat=match.seats.index(standing.player),
                    result=standing.result,
                    placement=standing.place if standing.result == "placed" else None,
                    rank_order=rank_order,
                    avg_finish_value=finish,
                    successful_challenges=stats.successful_challenges,
                    caught_bluffing=stats.caught_bluffing,
                    bluffs_got_away=stats.bluffs_got_away,
                )
            )
        return results

    def record_match(self) -> None:
        match = self.match
        if self.db is None or match is None or self.recorded is match:
            return
        self.recorded = match
        started_at = self.started_at if self.started_at is not None else self.wall_clock()
        try:
            self.db.record_match(started_at, self.wall_clock(), self.match_results(match))
        except sqlite3.Error:
            logger.exception("could not record match in room %s", self.code)

    def review_possible(self) -> bool:
        pause = self.pause
        if pause is None or pause.taker is None or self.match is None or self.match.is_over:
            return False
        taker = self.member(pause.taker)
        return taker is not None and taker.connected

    def end_pause(self, outbox: Outbox, base: float) -> None:
        self.pause = None
        self.turn_deadline = None
        match = self.match
        if match is None or match.is_over:
            if self.phase == "playing":
                self.phase = "results"
            return
        self.claim_log = []
        self.send_toast(match.turn, outbox)
        self.start_turn_timer(base)

    def advance_pause(self, outbox: Outbox, base: float) -> None:
        pause = self.pause
        if pause is None:
            return
        if pause.kind == "reveal" and self.review_possible():
            pause.kind = "review"
            pause.deadline = base + self.review_seconds
            assert pause.taker is not None
            receiver = self.member(pause.taker)
            if receiver is not None:
                outbox.send(receiver, {"type": "pile_review", "cards": [card_json(card) for card in pause.cards]})
        else:
            self.end_pause(outbox, base)

    def check_reviewer(self, outbox: Outbox, now: float) -> None:
        pause = self.pause
        if pause is None or pause.kind != "review" or pause.taker is None:
            return
        reviewer = self.member(pause.taker)
        if reviewer is None or not reviewer.connected:
            self.end_pause(outbox, now)

    def expire_turn(self, outbox: Outbox, base: float) -> None:
        self.turn_deadline = None
        match = self.match
        if match is None or match.turn is None:
            return
        try:
            events = match.timeout(match.turn)
        except ActionError:
            return
        self.apply_events(events, outbox, base, timed_out=True)

    def run_due(self, outbox: Outbox, now: float) -> None:
        while True:
            pause = self.pause
            if pause is not None:
                if pause.deadline > now:
                    return
                self.advance_pause(outbox, pause.deadline)
            elif self.turn_deadline is not None and self.timer_running():
                if self.turn_deadline > now:
                    return
                self.expire_turn(outbox, self.turn_deadline)
            else:
                self.turn_deadline = None
                return
            self.push_snapshots(outbox, now)

    def require_host(self, member: Member) -> None:
        if self.host != member.player_id:
            raise Rejected("not host")

    def require_playing(self) -> Match:
        if self.phase != "playing" or self.match is None:
            raise Rejected("not playing")
        return self.match

    def require_unpaused(self) -> None:
        if self.pause is not None:
            raise Rejected("wait for the next round")

    def dispatch(self, member: Member, kind: str, data: Message, rng: random.Random, now: float) -> Outbox:
        if kind not in ACTIONS:
            raise Rejected("unknown action")
        return getattr(self, f"_do_{kind}")(member, data, rng, now)

    def _do_kick(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        target_id = data.get("player_id")
        if not isinstance(target_id, str):
            raise Rejected("invalid message")
        self.require_host(member)
        if self.phase == "results":
            raise Rejected("not in lobby")
        if target_id == member.player_id:
            raise Rejected("cannot kick yourself")
        target = self.member(target_id)
        if target is None:
            raise Rejected("no such player")
        events: list[Event] = []
        if self.phase == "playing":
            if target.connected:
                raise Rejected("player is connected")
            match = self.require_playing()
            if not match.is_over:
                events = match.leave(target_id)
        outbox = Outbox()
        if target.connection is not None:
            outbox.sends.append((target.connection, {"type": "kicked"}))
            outbox.closes.append((target.connection, 4003))
        self.remove(target, now)
        self.apply_events(events, outbox, now)
        self.check_reviewer(outbox, now)
        self.push_snapshots(outbox, now)
        return outbox

    def _do_settings(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        if "turn_timer" not in data:
            raise Rejected("invalid message")
        turn_timer = data["turn_timer"]
        if turn_timer is not None and (not is_int(turn_timer) or turn_timer not in TURN_TIMERS):
            raise Rejected("invalid message")
        self.require_host(member)
        if self.phase != "lobby":
            raise Rejected("not in lobby")
        self.settings["turn_timer"] = turn_timer
        outbox = Outbox()
        self.push_snapshots(outbox, now)
        return outbox

    def _do_start(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        self.require_host(member)
        if self.phase != "lobby":
            raise Rejected("not in lobby")
        if not MIN_PLAYERS <= len(self.members) <= MAX_MEMBERS:
            raise Rejected("need 3 to 12 players")
        player_ids = [seat.player_id for seat in self.members]
        match, events = Match.new(player_ids, rng)
        self.match = match
        self.started_at = self.wall_clock()
        self.seat_names = {seat.player_id: seat.nickname for seat in self.members}
        self.claim_log = []
        self.pause = None
        self.turn_deadline = None
        self.phase = "playing"
        outbox = Outbox()
        self.apply_events(events, outbox, now)
        self.push_snapshots(outbox, now)
        return outbox

    def _do_rematch(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        self.require_host(member)
        if self.phase != "results":
            raise Rejected("not in results")
        self.phase = "lobby"
        self.match = None
        self.seat_names = {}
        self.claim_log = []
        self.pause = None
        self.turn_deadline = None
        outbox = Outbox()
        self.push_snapshots(outbox, now)
        return outbox

    def _engine_action(self, events_factory: Callable[[Match], list[Event]], now: float) -> Outbox:
        match = self.require_playing()
        self.require_unpaused()
        events = events_factory(match)
        outbox = Outbox()
        self.apply_events(events, outbox, now)
        self.push_snapshots(outbox, now)
        return outbox

    def _do_call_play(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        card_ids = card_ids_field(data)
        rank_text = data.get("rank")
        if not isinstance(rank_text, str):
            raise Rejected("invalid message")
        self.require_playing()
        try:
            rank = Rank(rank_text)
        except ValueError:
            raise Rejected("invalid rank") from None
        return self._engine_action(lambda match: match.call_play(member.player_id, card_ids, rank), now)

    def _do_play(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        card_ids = card_ids_field(data)
        return self._engine_action(lambda match: match.play(member.player_id, card_ids), now)

    def _do_pass(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        return self._engine_action(lambda match: match.pass_(member.player_id), now)

    def _do_challenge(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        return self._engine_action(lambda match: match.challenge(member.player_id), now)

    def _do_skip_review(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        pause = self.pause
        if self.phase != "playing" or pause is None or pause.reviewer != member.player_id:
            raise Rejected("nothing to review")
        outbox = Outbox()
        self.end_pause(outbox, now)
        self.push_snapshots(outbox, now)
        return outbox

    def _do_leave(self, member: Member, data: Message, rng: random.Random, now: float) -> Outbox:
        events: list[Event] = []
        match = self.match
        if (
            self.phase == "playing"
            and match is not None
            and member.player_id in match.seats
            and not match.is_over
            and member.player_id not in match.finished
            and member.player_id not in match.leavers
        ):
            events = match.leave(member.player_id)
        connection = member.connection
        outbox = Outbox()
        self.remove(member, now)
        self.apply_events(events, outbox, now)
        self.check_reviewer(outbox, now)
        self.push_snapshots(outbox, now)
        if connection is not None:
            outbox.closes.append((connection, 1000))
        return outbox


ACTIONS = frozenset(
    {"kick", "settings", "start", "rematch", "call_play", "play", "pass", "challenge", "skip_review", "leave"}
)


def error_message(seq: int | None, message: str) -> Message:
    return {"type": "error", "seq": seq, "message": message}


class RoomManager:
    def __init__(
        self,
        clock: Callable[[], float] = time.monotonic,
        rng: random.Random | None = None,
        reveal_seconds: float = 3.0,
        review_seconds: float = 10.0,
        db: Database | None = None,
        wall_clock: Callable[[], float] = time.time,
    ) -> None:
        self.clock = clock
        self.rng = rng if rng is not None else random.Random()
        self.db = db
        self.wall_clock = wall_clock
        self.reveal_seconds = reveal_seconds
        self.review_seconds = review_seconds
        self.rooms: dict[str, Room] = {}
        self._ticks = itertools.count(1)
        self._lock = threading.Lock()

    def get_room(self, code: str) -> Room | None:
        return self.rooms.get(code.upper())

    def _new_code(self) -> str:
        while True:
            code = "".join(self.rng.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
            if code not in self.rooms:
                return code

    def _add_member(self, room: Room, nickname: str) -> Member:
        while True:
            player_id = f"{self.rng.getrandbits(32):08x}"
            if player_id not in room.used_ids:
                break
        room.used_ids.add(player_id)
        member = Member(player_id=player_id, nickname=nickname, token=secrets.token_urlsafe(16))
        room.members.append(member)
        return member

    def create_room(self, nickname: Any) -> tuple[Room, Member]:
        with self._lock:
            clean = clean_nickname(nickname)
            room = Room(
                self._new_code(),
                self.clock(),
                self.clock,
                self.reveal_seconds,
                self.review_seconds,
                self.db,
                self.wall_clock,
            )
            self.rooms[room.code] = room
            member = self._add_member(room, clean)
            room.host = member.player_id
            return room, member

    def join_room(self, code: str, nickname: Any) -> tuple[Room, Member]:
        with self._lock:
            room = self.get_room(code)
            if room is None:
                raise RoomError(404, "room not found")
            if room.phase != "lobby":
                raise RoomError(409, "match started")
            if len(room.members) >= MAX_MEMBERS:
                raise RoomError(409, "room full")
            clean = clean_nickname(nickname)
            if room.nickname_taken(clean):
                raise RoomError(409, "nickname taken")
            member = self._add_member(room, clean)
            return room, member

    def room_info(self, code: str) -> Message:
        with self._lock:
            room = self.get_room(code)
            if room is None:
                return {"code": code.upper(), "exists": False, "joinable": False, "player_count": 0}
            return {"code": room.code, "exists": True, "joinable": room.joinable(), "player_count": len(room.members)}

    def connect(self, code: str, token: str | None, connection: Connection) -> Outbox | None:
        with self._lock:
            room = self.get_room(code)
            if room is None or not isinstance(token, str) or not token:
                return None
            member = room.member_by_token(token)
            if member is None:
                return None
            return room.attach(member, connection, next(self._ticks), self.clock())

    def _locate(self, connection: Connection) -> tuple[Room, Member] | None:
        if connection.code is None or connection.player_id is None:
            return None
        room = self.rooms.get(connection.code)
        if room is None:
            return None
        member = room.member(connection.player_id)
        if member is None or member.connection is not connection:
            return None
        return room, member

    def disconnect(self, connection: Connection) -> Outbox:
        with self._lock:
            located = self._locate(connection)
            if located is None:
                return Outbox()
            room, member = located
            return room.detach(member, self.clock())

    def handle(self, connection: Connection, raw: str | bytes | None) -> Outbox:
        with self._lock:
            return self._handle(connection, raw)

    def _handle(self, connection: Connection, raw: str | bytes | None) -> Outbox:
        located = self._locate(connection)
        if located is None:
            return Outbox()
        room, member = located
        try:
            data = json.loads(raw) if raw is not None else None
        except (ValueError, TypeError):
            data = None
        if not isinstance(data, dict) or not is_int(data.get("seq")):
            outbox = Outbox()
            outbox.sends.append((connection, error_message(None, "invalid message")))
            return outbox
        seq = data["seq"]
        if connection.last_seq is not None and seq <= connection.last_seq:
            return Outbox()
        connection.last_seq = seq
        kind = data.get("type")
        try:
            if not isinstance(kind, str):
                raise Rejected("invalid message")
            outbox = room.dispatch(member, kind, data, self.rng, self.clock())
        except (Rejected, ActionError) as error:
            outbox = Outbox()
            outbox.sends.append((connection, error_message(seq, error.message)))
            return outbox
        if not room.members:
            self.rooms.pop(room.code, None)
        return outbox

    def sweep(self) -> list[str]:
        with self._lock:
            now = self.clock()
            deleted = [
                code
                for code, room in self.rooms.items()
                if not room.connected_members() and now - room.idle_since >= IDLE_SECONDS
            ]
            for code in deleted:
                del self.rooms[code]
            return deleted

    def tick(self) -> Outbox:
        with self._lock:
            now = self.clock()
            outbox = Outbox()
            for room in list(self.rooms.values()):
                room.run_due(outbox, now)
            return outbox
