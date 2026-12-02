import copy
import json
import random
from dataclasses import dataclass, field

import anyio

from bluff.engine import ActionError, Card, Match, Rank, Suit
from bluff.server.app import deliver

TIMEOUT = 5.0
QUIET = 0.25
REVEAL_SECONDS = 3.0
REVIEW_SECONDS = 10.0
CODE_ALPHABET = set("ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
RANK_ORDER = [rank.value for rank in Rank]

STATE_FIELDS = (
    "seats",
    "starting_player_count",
    "podium_size",
    "hands",
    "cards",
    "round_rank",
    "pile",
    "lead",
    "turn",
    "challenge_right",
    "last_placer",
    "consecutive_passes",
    "pending",
    "finished",
    "leavers",
    "stats",
    "is_over",
)


class FakeClock:
    def __init__(self, now=1000.0):
        self.now = now

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


async def _receive_within(stream, timeout):
    with anyio.fail_after(timeout):
        return await stream.receive()


def recv_raw(ws, timeout=TIMEOUT):
    try:
        return ws.portal.call(_receive_within, ws._send_rx, timeout)
    except TimeoutError:
        raise AssertionError(f"no message arrived within {timeout} s") from None


def poll_raw(ws, timeout=QUIET):
    try:
        return ws.portal.call(_receive_within, ws._send_rx, timeout)
    except TimeoutError:
        return None


def decode(message):
    if message["type"] == "websocket.close":
        return {"type": "__close__", "code": message.get("code", 1000)}
    if message["type"] != "websocket.send":
        return {"type": "__other__", "raw": message}
    text = message.get("text")
    if text is None:
        text = message["bytes"].decode("utf-8")
    return json.loads(text)


def recv(ws, timeout=TIMEOUT):
    return decode(recv_raw(ws, timeout))


def assert_silent(ws, timeout=QUIET):
    message = poll_raw(ws, timeout)
    assert message is None, f"expected no message, got {decode(message)!r}"


def expect_close(ws, code, timeout=TIMEOUT):
    seen = []
    while True:
        message = recv(ws, timeout)
        if message["type"] == "__close__":
            assert message["code"] == code, f"closed with {message['code']}, expected {code}; before: {seen!r}"
            return seen
        seen.append(message)


def until_snapshot(ws, timeout=TIMEOUT):
    events = []
    while True:
        message = recv(ws, timeout)
        if message["type"] == "snapshot":
            return events, message["snapshot"]
        if message["type"] in ("error", "__close__", "__other__"):
            raise AssertionError(f"expected events then a snapshot, got {message!r} after {events!r}")
        events.append(message)


def until_view(ws, predicate, limit=4, timeout=TIMEOUT):
    events = []
    views = []
    for _ in range(limit):
        more, view = until_snapshot(ws, timeout)
        events.extend(more)
        views.append(view)
        if predicate(view):
            return events, view
    raise AssertionError(f"no matching snapshot within {limit}: {views!r}")


def pause_of(view):
    if view["match"] is None:
        return None
    return view["match"]["pause"]


def expect_error(ws, seq, message_text=None, timeout=TIMEOUT):
    message = recv(ws, timeout)
    assert message["type"] == "error", message
    assert message["seq"] == seq, message
    if message_text is not None:
        assert message["message"] == message_text, message
    return message


def of_type(messages, kind):
    return [message for message in messages if message["type"] == kind]


def card_json(card):
    return {
        "id": card.id,
        "rank": card.rank.value if card.rank is not None else None,
        "suit": card.suit.value if card.suit is not None else None,
    }


def sort_key(card):
    rank_index = RANK_ORDER.index(card.rank.value) if card.rank is not None else len(RANK_ORDER)
    return (rank_index, card.id)


def sorted_hand_json(cards):
    return [card_json(card) for card in sorted(cards, key=sort_key)]


def collect_card_ids(value, found=None):
    if found is None:
        found = set()
    if isinstance(value, dict):
        if "id" in value and isinstance(value["id"], int) and ("rank" in value or "suit" in value):
            found.add(value["id"])
        for key, item in value.items():
            if "card" in key and isinstance(item, list):
                for element in item:
                    if isinstance(element, int) and not isinstance(element, bool):
                        found.add(element)
            collect_card_ids(item, found)
    elif isinstance(value, list):
        for item in value:
            collect_card_ids(item, found)
    return found


def match_state(match):
    state = {name: copy.deepcopy(getattr(match, name)) for name in STATE_FIELDS}
    state["ranking"] = list(match.ranking())
    return state


def engine_error(match, method, *args):
    clone = copy.deepcopy(match)
    try:
        getattr(clone, method)(*args)
    except ActionError as error:
        return error.message
    raise AssertionError(f"{method}{args!r} unexpectedly succeeded on a copy of the match")


@dataclass
class Player:
    nickname: str
    code: str
    token: str
    player_id: str
    ws: object = None
    seq: int = 0
    sockets: list = field(default_factory=list)

    def send(self, payload, seq=None):
        if seq is None:
            self.seq += 1
            seq = self.seq
        else:
            self.seq = max(self.seq, seq) if isinstance(seq, int) and not isinstance(seq, bool) else self.seq
        message = dict(payload)
        message["seq"] = seq
        self.ws.send_json(message)
        return seq

    def send_raw(self, payload):
        self.ws.send_json(payload)

    def send_text(self, text):
        self.ws.send_text(text)


class Harness:
    def __init__(self, client, manager, clock, reveal_seconds=REVEAL_SECONDS, review_seconds=REVIEW_SECONDS):
        self.client = client
        self.manager = manager
        self.clock = clock
        self.reveal_seconds = reveal_seconds
        self.review_seconds = review_seconds
        self.sessions = []

    def tick(self):
        deliver(self.manager.tick())

    def advance(self, seconds):
        self.clock.advance(seconds)
        self.tick()

    def settle(self, players, result, skip=False):
        batches = []
        views = [view for _, view in result.values()]
        pause = pause_of(views[0]) if views else None
        if pause is not None and pause["kind"] == "reveal":
            self.advance(self.reveal_seconds)
            result = self.collect(players)
            batches.append(result)
            views = [view for _, view in result.values()]
            pause = pause_of(views[0]) if views else None
        if pause is not None and pause["kind"] == "review":
            if skip:
                self.by_id(players, pause["reviewer"]).send({"type": "skip_review"})
            else:
                self.advance(self.review_seconds)
            result = self.collect(players)
            batches.append(result)
            views = [view for _, view in result.values()]
            pause = pause_of(views[0]) if views else None
        assert pause is None, pause
        return batches

    def create(self, nickname="Host"):
        response = self.client.post("/api/rooms", json={"nickname": nickname})
        assert response.status_code == 200, response.text
        body = response.json()
        return Player(nickname, body["code"], body["token"], body["player_id"])

    def join(self, code, nickname):
        response = self.client.post(f"/api/rooms/{code}/join", json={"nickname": nickname})
        assert response.status_code == 200, response.text
        body = response.json()
        return Player(nickname, body["code"], body["token"], body["player_id"])

    def open_socket(self, code, token):
        session = self.client.websocket_connect(f"/ws/rooms/{code}?token={token}")
        ws = session.__enter__()
        self.sessions.append(session)
        return ws

    def connect(self, player):
        player.ws = self.open_socket(player.code, player.token)
        player.seq = 0
        player.sockets.append(player.ws)
        return player.ws

    def disconnect(self, player):
        player.ws.close(1000)
        player.ws = None

    def close_all(self):
        for session in reversed(self.sessions):
            try:
                session.__exit__(None, None, None)
            except Exception:
                pass
        self.sessions.clear()

    def room(self, player_or_code):
        code = player_or_code if isinstance(player_or_code, str) else player_or_code.code
        return self.manager.rooms[code.upper()]

    def lobby(self, count, connect=True):
        host = self.create("Player0")
        players = [host]
        for index in range(1, count):
            players.append(self.join(host.code, f"Player{index}"))
        if connect:
            self.connect_all(players)
        return players

    def connect_all(self, players):
        connected = []
        for player in players:
            self.connect(player)
            connected.append(player)
            for other in connected:
                until_snapshot(other.ws)
        return players

    def collect(self, players):
        result = {}
        for player in players:
            if player.ws is not None:
                result[player.player_id] = until_snapshot(player.ws)
        return result

    def start(self, players):
        players[0].send({"type": "start"})
        result = self.collect(players)
        return self.room(players[0]).match, result

    def started(self, count):
        players = self.lobby(count)
        match, result = self.start(players)
        return players, match, result

    def by_id(self, players, player_id):
        return next(player for player in players if player.player_id == player_id)

    def set_timer(self, players, seconds):
        players[0].send({"type": "settings", "turn_timer": seconds})
        self.collect(players)

    def rig(self, players, hands_in_turn_order):
        room = self.room(players[0])
        old = room.match
        lead = old.turn
        start = old.seats.index(lead)
        order = old.seats[start:] + old.seats[:start]
        next_id = 0
        hands = {}
        for player_id, spec in zip(order, hands_in_turn_order):
            hand = []
            for rank in spec:
                if rank is None:
                    hand.append(Card(next_id, None, None))
                else:
                    hand.append(Card(next_id, Rank(rank), list(Suit)[next_id % 4]))
                next_id += 1
            hands[player_id] = hand
        match, _ = Match.from_hands(list(old.seats), hands, lead)
        room.match = match
        return match, [self.by_id(players, player_id) for player_id in order]


def honest_call(match, player_id, max_cards=4):
    hand = match.hands[player_id]
    groups = {}
    jokers = []
    for card in hand:
        if card.rank is None:
            jokers.append(card)
        else:
            groups.setdefault(card.rank.value, []).append(card)
    if not groups:
        return [jokers[0].id], "2"
    rank, cards = max(groups.items(), key=lambda item: (len(item[1]), -RANK_ORDER.index(item[0])))
    chosen = cards[:max_cards]
    return [card.id for card in chosen], rank


def bluff_call(match, player_id):
    card = next(card for card in match.hands[player_id] if card.rank is not None)
    other = next(rank for rank in RANK_ORDER if rank != card.rank.value)
    return [card.id], other


def true_call(match, player_id):
    card = next(card for card in match.hands[player_id] if card.rank is not None)
    return [card.id], card.rank.value


def choose_action(match, rng, chaos):
    turn = match.turn
    hand = match.hands[turn]
    if not match.pile:
        if chaos and rng.random() < 0.5:
            count = min(len(hand), rng.randint(1, 3))
            cards = rng.sample(hand, count)
            return {"type": "call_play", "card_ids": [card.id for card in cards], "rank": rng.choice(RANK_ORDER)}
        card_ids, rank = honest_call(match, turn)
        return {"type": "call_play", "card_ids": card_ids, "rank": rank}
    if not chaos:
        return {"type": "pass"}
    if match.challenge_right == turn and rng.random() < 0.3:
        return {"type": "challenge"}
    if match.last_placer == turn and match.challenge_right is None:
        if rng.random() < 0.8:
            return {"type": "pass"}
    if rng.random() < 0.4:
        count = min(len(hand), rng.randint(1, 2))
        cards = rng.sample(hand, count)
        return {"type": "play", "card_ids": [card.id for card in cards]}
    return {"type": "pass"}


def run_match(harness, players, seed=7, chaos_steps=0, stop=None, observe=None, max_steps=5000):
    match = harness.room(players[0]).match
    rng = random.Random(seed)
    steps = 0
    while not match.is_over:
        if stop is not None and stop(match):
            return match
        assert steps < max_steps, "match did not finish"
        chaos = steps < chaos_steps
        actor = harness.by_id(players, match.turn)
        payload = choose_action(match, rng, chaos)
        actor.send(payload)
        result = harness.collect(players)
        if observe is not None:
            observe(payload, actor, result, match)
        for batch in harness.settle(players, result, skip=rng.random() < 0.5):
            if observe is not None:
                observe(None, None, batch, match)
        steps += 1
    return match
