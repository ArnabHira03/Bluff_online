from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Literal

from .cards import Card, Rank, deal
from .errors import ActionError
from .events import (
    Challenged,
    Event,
    LastCards,
    MatchEnded,
    Passed,
    PileSetAside,
    PileTaken,
    Played,
    PlayerFinished,
    PlayerLeft,
    RoundEnded,
    RoundStarted,
    TurnStarted,
)


@dataclass(frozen=True)
class Play:
    player: str
    card_ids: tuple[int, ...]


@dataclass
class Stats:
    successful_challenges: int = 0
    caught_bluffing: int = 0
    bluffs_got_away: int = 0


@dataclass(frozen=True)
class Standing:
    player: str
    result: Literal["placed", "unplaced", "leaver"]
    place: int | None


def _podium_size(player_count: int) -> int:
    if player_count <= 3:
        return 1
    if player_count == 4:
        return 2
    return 3


def _check_player_ids(player_ids: list[str]) -> list[str]:
    seats = list(player_ids)
    if len(set(seats)) != len(seats):
        raise ValueError("player ids must be unique")
    return seats


class Match:
    def __init__(
        self,
        seats: list[str],
        hands: dict[str, list[Card]],
        lead: str,
        rng: random.Random,
    ) -> None:
        self._rng = rng
        self.seats: list[str] = list(seats)
        self.starting_player_count: int = len(self.seats)
        self.podium_size: int = _podium_size(self.starting_player_count)
        self.hands: dict[str, list[Card]] = {player: list(hands[player]) for player in self.seats}
        self.cards: dict[int, Card] = {card.id: card for player in self.seats for card in self.hands[player]}
        self.round_rank: Rank | None = None
        self.pile: list[Play] = []
        self.lead: str | None = lead
        self.turn: str | None = lead
        self.challenge_right: str | None = None
        self.last_placer: str | None = None
        self.consecutive_passes: int = 0
        self.pending: str | None = None
        self.finished: list[str] = []
        self.leavers: list[str] = []
        self.stats: dict[str, Stats] = {player: Stats() for player in self.seats}
        self.is_over: bool = False
        self._set_aside: list[Card] = []

    @classmethod
    def new(cls, player_ids: list[str], rng: random.Random | None = None) -> tuple[Match, list[Event]]:
        seats = _check_player_ids(player_ids)
        if not 3 <= len(seats) <= 12:
            raise ValueError("a match needs 3 to 12 players")
        rng = rng if rng is not None else random.Random()
        hands = deal(seats, rng)
        lead = rng.choice(seats)
        match = cls(seats, hands, lead, rng)
        return match, [RoundStarted(lead), TurnStarted(lead)]

    @classmethod
    def from_hands(
        cls,
        player_ids: list[str],
        hands: dict[str, list[Card]],
        lead: str,
        rng: random.Random | None = None,
    ) -> tuple[Match, list[Event]]:
        seats = _check_player_ids(player_ids)
        if len(seats) < 2:
            raise ValueError("a match needs at least 2 players")
        if set(hands) != set(seats):
            raise ValueError("hands must cover exactly the players")
        if lead not in seats:
            raise ValueError("lead must be one of the players")
        ids: set[int] = set()
        for player in seats:
            if not hands[player]:
                raise ValueError("every player needs at least one card")
            for card in hands[player]:
                if card.id in ids:
                    raise ValueError("card ids must be unique")
                ids.add(card.id)
        rng = rng if rng is not None else random.Random()
        match = cls(seats, hands, lead, rng)
        return match, [RoundStarted(lead), TurnStarted(lead)]

    def ranking(self) -> list[Standing]:
        standings = [Standing(player, "placed", index + 1) for index, player in enumerate(self.finished)]
        standings.extend(
            Standing(player, "unplaced", None)
            for player in self.seats
            if player not in self.finished and player not in self.leavers
        )
        standings.extend(Standing(player, "leaver", None) for player in reversed(self.leavers))
        return standings

    def call_play(self, player: str, card_ids: list[int], rank: Rank) -> list[Event]:
        self._require_turn(player)
        if self.pile:
            raise ActionError("the round rank has already been called")
        if player != self.lead:
            raise ActionError("only the lead can call")
        if not isinstance(rank, Rank):
            raise ActionError("invalid rank")
        ids = self._check_cards(player, card_ids)
        self.round_rank = rank
        return self._place(player, ids, True)

    def play(self, player: str, card_ids: list[int]) -> list[Event]:
        self._require_turn(player)
        if not self.pile:
            raise ActionError("the lead must call a rank first")
        ids = self._check_cards(player, card_ids)
        return self._place(player, ids, False)

    def pass_(self, player: str) -> list[Event]:
        self._require_turn(player)
        if not self.pile:
            raise ActionError("the lead cannot pass")
        return self._pass(player, False)

    def challenge(self, player: str) -> list[Event]:
        self._require_turn(player)
        if self.challenge_right != player or not self.pile:
            raise ActionError("you do not hold the challenge right")
        latest = self.pile[-1]
        placer = latest.player
        success = self._is_false(latest)
        revealed = tuple(self.cards[card_id] for card_id in latest.card_ids)
        whole_pile = tuple(self.cards[card_id] for play in self.pile for card_id in play.card_ids)
        events: list[Event] = [Challenged(player, placer, revealed, success)]
        if success:
            self.stats[player].successful_challenges += 1
            self.stats[placer].caught_bluffing += 1
            if self.pending == placer:
                self.pending = None
            if placer in self.leavers:
                self._set_aside.extend(whole_pile)
                events.append(PileSetAside(len(whole_pile)))
            else:
                self.hands[placer].extend(whole_pile)
                events.append(PileTaken(placer, whole_pile))
        else:
            if self.pending == placer:
                self._finish(placer, events)
            self.hands[player].extend(whole_pile)
            events.append(PileTaken(player, whole_pile))
        events.append(RoundEnded("challenge"))
        self._end_round(events)
        return events

    def timeout(self, player: str) -> list[Event]:
        self._require_turn(player)
        if self.pile:
            return self._pass(player, True)
        hand = self.hands[player]
        if not hand:
            raise ActionError("no cards to play")
        naturals = [card for card in hand if not card.is_joker]
        if naturals:
            card = self._rng.choice(naturals)
            rank = card.rank
        else:
            card = self._rng.choice(hand)
            rank = self._rng.choice(list(Rank))
        self.round_rank = rank
        return self._place(player, (card.id,), True)

    def leave(self, player: str) -> list[Event]:
        self._require_live()
        if player not in self.seats:
            raise ActionError("unknown player")
        if player in self.finished:
            raise ActionError("finished players cannot leave")
        if player in self.leavers:
            raise ActionError("already left")
        events: list[Event] = [PlayerLeft(player)]
        self._set_aside.extend(self.hands[player])
        self.hands[player] = []
        self.leavers.append(player)
        if self.pending == player:
            self.pending = None
        if self._check_end(events):
            return events
        if self.turn != player:
            return events
        if not self.pile:
            lead = self._next_active(player)
            self.lead = lead
            self.turn = lead
            events.append(RoundStarted(lead))
            events.append(TurnStarted(lead))
            return events
        self._advance_after_pass(player, events)
        return events

    def _require_live(self) -> None:
        if self.is_over:
            raise ActionError("match is over")

    def _require_turn(self, player: str) -> None:
        self._require_live()
        if player != self.turn:
            raise ActionError("not your turn")

    def _check_cards(self, player: str, card_ids: list[int]) -> tuple[int, ...]:
        if not isinstance(card_ids, (list, tuple)):
            raise ActionError("cards must be a list of ids")
        ids = tuple(card_ids)
        if not ids:
            raise ActionError("play at least one card")
        held = {card.id for card in self.hands[player]}
        for card_id in ids:
            if isinstance(card_id, bool) or not isinstance(card_id, int):
                raise ActionError("invalid card id")
            if card_id not in held:
                raise ActionError("card not in hand")
        if len(set(ids)) != len(ids):
            raise ActionError("duplicate cards")
        return ids

    def _is_active(self, player: str) -> bool:
        return player not in self.finished and player not in self.leavers and player != self.pending

    def _next_active(self, after: str) -> str | None:
        start = self.seats.index(after)
        count = len(self.seats)
        for step in range(1, count + 1):
            candidate = self.seats[(start + step) % count]
            if self._is_active(candidate):
                return candidate
        return None

    def _is_false(self, play: Play) -> bool:
        return any(
            not self.cards[card_id].is_joker and self.cards[card_id].rank != self.round_rank
            for card_id in play.card_ids
        )

    def _place(self, player: str, ids: tuple[int, ...], is_call: bool) -> list[Event]:
        assert self.round_rank is not None
        events: list[Event] = [Played(player, ids, self.round_rank, is_call)]
        previous = self.pile[-1] if self.pile else None
        if previous is not None and self._is_false(previous):
            self.stats[previous.player].bluffs_got_away += 1
        chosen = set(ids)
        self.hands[player] = [card for card in self.hands[player] if card.id not in chosen]
        self.pile.append(Play(player, ids))
        self.last_placer = player
        self.consecutive_passes = 0
        surviving = self.pending
        self.pending = None
        if not self.hands[player]:
            self.pending = player
            events.append(LastCards(player))
        if surviving is not None:
            self._finish(surviving, events)
            if self._check_end(events):
                return events
        following = self._next_active(player)
        self.turn = following
        self.challenge_right = following
        events.append(TurnStarted(following))
        return events

    def _pass(self, player: str, timed_out: bool) -> list[Event]:
        events: list[Event] = [Passed(player, timed_out)]
        self._advance_after_pass(player, events)
        return events

    def _advance_after_pass(self, player: str, events: list[Event]) -> None:
        if player == self.last_placer:
            self._end_all_passed(events)
            return
        self.consecutive_passes += 1
        start = self.seats.index(player)
        count = len(self.seats)
        for step in range(1, count + 1):
            candidate = self.seats[(start + step) % count]
            if candidate == self.last_placer:
                if self._is_active(candidate):
                    self.turn = candidate
                    self.challenge_right = None
                    events.append(TurnStarted(candidate))
                else:
                    self._end_all_passed(events)
                return
            if self._is_active(candidate):
                self.turn = candidate
                self.challenge_right = candidate
                events.append(TurnStarted(candidate))
                return

    def _end_all_passed(self, events: list[Event]) -> None:
        latest = self.pile[-1]
        if self._is_false(latest):
            self.stats[latest.player].bluffs_got_away += 1
        if self.pending is not None:
            self._finish(self.pending, events)
        whole_pile = [self.cards[card_id] for play in self.pile for card_id in play.card_ids]
        self._set_aside.extend(whole_pile)
        events.append(PileSetAside(len(whole_pile)))
        events.append(RoundEnded("all_passed"))
        self._end_round(events)

    def _finish(self, player: str, events: list[Event]) -> None:
        self.finished.append(player)
        if self.pending == player:
            self.pending = None
        events.append(PlayerFinished(player, len(self.finished)))

    def _end_round(self, events: list[Event]) -> None:
        self.pile = []
        self.round_rank = None
        self.last_placer = None
        self.challenge_right = None
        self.consecutive_passes = 0
        self.pending = None
        if self._check_end(events):
            return
        previous_lead = self.lead if self.lead is not None else self.seats[0]
        lead = self._next_active(previous_lead)
        self.lead = lead
        self.turn = lead
        events.append(RoundStarted(lead))
        events.append(TurnStarted(lead))

    def _check_end(self, events: list[Event]) -> bool:
        holders = [player for player in self.seats if player not in self.finished and player not in self.leavers]
        if len(self.finished) >= self.podium_size or len(holders) < 2:
            self.is_over = True
            self.turn = None
            self.challenge_right = None
            events.append(MatchEnded(tuple(self.ranking())))
            return True
        return False
