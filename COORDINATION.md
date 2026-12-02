# Bluff: Coordination Board

Sources of truth: `Discussions/House_rules.md`, `Discussions/Glossary.md`, `Discussions/grilling_session.md`, `Discussions/Plan.md`.
Owner of architecture: main agent. Sub-agents propose interface changes in the log; the main agent decides.

Global rule: no code comments, no docstrings, no inline explanatory notes in any file.

## Plan: Phase 2 (rooms and lobby over REST + WebSocket)

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| P2-SETUP | Add `fastapi`, `uvicorn[standard]`, dev `httpx` | main | done | none |
| P2-SERVER | Implement `src/bluff/server/**` and `bluff.main()` to the Server interface below | server-agent | done | P2-SETUP |
| P2-TESTS | Write `tests/server/**` from the Server interface, then run against P2-SERVER | server-test-agent | done | interface only; runs after P2-SERVER |
| P2-INTEGRATE | Resolve disagreements, full test run, check for comments | main | done | P2-SERVER, P2-TESTS |

Out of scope for Phase 2 (do not build): reveal/pile-review pauses and `skip_review` behaviour, turn timer countdown and timeouts (Phase 4), SQLite and real leaderboard/match data (Phase 5), the web app (Phase 3), serving built files and the tunnel (Phase 6).

File ownership (Phase 2):
- server-agent: `src/bluff/server/**`, `src/bluff/__init__.py`.
- server-test-agent: `tests/server/**`.
- Nobody touches `src/bluff/engine/**` or `tests/engine/**`. If the engine looks wrong, log it; main decides.
- main: `pyproject.toml`, `uv.lock`, `COORDINATION.md` Plan and Interfaces sections, `Discussions/**`.
- Everyone may append to the Messages/log section.

Verify: `uv run pytest` from the repo root (engine suite must stay green).

## Plan: Phase 1 (rules engine), closed

P1-SETUP, P1-ENGINE, P1-TESTS, P1-INTEGRATE all done. 321 tests passing. Engine interface below is still binding.

## Interfaces: Server (Phase 2)

Package `bluff.server`. Exports `create_app` and `RoomManager` from `bluff/server/__init__.py`.

```python
def create_app(manager: RoomManager | None = None) -> FastAPI
class RoomManager:
    def __init__(self, clock: Callable[[], float] = time.monotonic, rng: random.Random | None = None) -> None
    rooms: dict[str, Room]
    def sweep(self) -> list[str]
class Room:
    code: str
    phase: Literal["lobby", "playing", "results"]
    host: str | None
    match: Match | None
```

- `create_app()` with no argument makes its own `RoomManager`. Tests pass a manager built with a seeded `rng` and a fake `clock` so they can inspect `manager.rooms[code].match` and drive `sweep()`.
- The `rng` is used for room codes, player ids, tokens may use `secrets`, and is passed to `Match.new` so deals are reproducible.
- The app runs `manager.sweep()` every 60 s from a lifespan background task. `sweep()` deletes rooms where nobody has been connected for 1800 s (by `clock`) and returns the deleted codes. A room whose members list becomes empty is deleted immediately, not by the sweep.
- `bluff.main()` runs `uvicorn.run("bluff.server:create_app", factory=True, host=os.environ.get("BLUFF_HOST", "127.0.0.1"), port=int(os.environ.get("BLUFF_PORT", "8000")))`.
- All room logic is synchronous and runs on the event loop without awaiting between reading state, changing it and building the outgoing messages, so no locks are needed.

### Identity

- Room code: 4 characters from `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, unique among live rooms. Every route and the WebSocket accept the code in any case and upper-case it.
- Player id: a short public id (8 hex chars), used everywhere in messages and as the engine player id.
- Player token: secret (`secrets.token_urlsafe(16)`). Never appears in any snapshot or event.
- Nickname: trimmed, 1 to 20 characters after trimming. Unique within a room, compared case-insensitively. The original casing is kept for display.
- Members: the players currently belonging to the room, in join order. Max 12.

### REST

All bodies and responses are JSON. Errors use FastAPI's `{"detail": "<message>"}`.

| Route | Success | Errors |
|---|---|---|
| `POST /api/rooms` body `{"nickname"}` | 200 `{"code", "token", "player_id"}`; creator is host | 422 bad nickname |
| `POST /api/rooms/{code}/join` body `{"nickname"}` | 200 `{"code", "token", "player_id"}` | 404 `"room not found"`; 409 `"match started"` (phase is not lobby), `"room full"`, `"nickname taken"`; 422 bad nickname |
| `GET /api/rooms/{code}` | 200 `{"code", "exists", "joinable", "player_count"}`. Unknown room: `exists=false, joinable=false, player_count=0` | none |
| `GET /api/health` | 200 `{"status": "ok"}` | none |
| `GET /api/leaderboard` | 200 `[]` until Phase 5 | none |
| `GET /api/matches` | 200 `[]` until Phase 5 | none |

`joinable` is true only in the lobby phase with fewer than 12 members. `player_count` is the member count.

### WebSocket `/ws/rooms/{code}?token=<token>`

Connecting:
- The server always accepts the socket. Unknown room or a token that is not a current member: send `{"type": "error", "seq": null, "message": "invalid room or token"}` and close with code 4001.
- A valid connection marks the member connected and sends snapshots to every connected member.
- If the same member already has an open socket, the old one is closed with code 4000 and the new one replaces it.
- Disconnecting marks the member disconnected (seat kept) and sends snapshots to the others. If the host disconnects, the host passes to the longest-connected connected member, if any.

Client → server: JSON object `{"type": str, "seq": int, ...}`.

- `seq` is per connection and must increase. A message whose `seq` is less than or equal to the last `seq` seen on that connection is ignored silently (no reply, no snapshot). A message without an integer `seq`, or that is not a JSON object, gets `error` with `seq: null` and does not move the last seq. Every other message moves the last seq, even if it then fails.
- The last seq resets on every new connection.

| type | Extra fields | Allowed when |
|---|---|---|
| `kick` | `player_id` | Host only. Lobby: any member except the host. Playing: only a disconnected member who is still in the match and not finished; applied as an engine `leave` and they are removed from the room. Not in results. |
| `settings` | `turn_timer`: `null`, `15`, `30` or `60` | Host only, lobby only. Stored for Phase 4. |
| `start` | none | Host only, lobby only, 3 to 12 members. Seats are members in join order. `Match.new(member_ids, rng)`. Phase becomes `playing`. |
| `rematch` | none | Host only, results only. Phase becomes `lobby`, match cleared, members kept, settings kept. |
| `call_play` | `card_ids: list[int]`, `rank: str` (`"2"`..`"10"`, `"J"`, `"Q"`, `"K"`, `"A"`) | Playing. Unknown rank string gets error `"invalid rank"`. |
| `play` | `card_ids: list[int]` | Playing. |
| `pass` | none | Playing. |
| `challenge` | none | Playing. |
| `skip_review` | none | Phase 4. For now always error `"nothing to review"`. |
| `leave` | none | Any phase. Lobby/results: removed from the room. Playing and still in the match and not finished: engine `leave`, then removed from the room. Playing and finished or already a leaver: removed from the room only. The leaving socket is closed with code 1000 after the update is sent to the others. |

- Unknown `type` gets error `"unknown action"`. Missing or wrongly typed fields get error `"invalid message"`.
- `ActionError.message` is sent as the error message for engine rejections. Server-level rejections use: `"not host"`, `"not in lobby"`, `"not playing"`, `"not in results"`, `"need 3 to 12 players"`, `"cannot kick yourself"`, `"no such player"`, `"player is connected"`.
- A rejected action changes nothing and produces only the `error` to the sender (no snapshots).
- Removing a member (leave, kick): if they were host, the host passes to the longest-connected connected member, else to the first remaining member in join order. If no members remain the room is deleted.
- Kick: the kicked socket gets `{"type": "kicked"}` and is closed with code 4003. Their token stops working.
- When the match ends, phase becomes `results`.

Server → client:

```
{"type": "snapshot", "snapshot": Snapshot}
{"type": "reveal", "challenger": pid, "placer": pid, "cards": [Card], "success": bool, "pile_taker": pid | null}
{"type": "pile_review", "cards": [Card]}
{"type": "turn_toast"}
{"type": "error", "seq": int | null, "message": str}
{"type": "kicked"}
```

- `Card` is `{"id": int, "rank": str | null, "suit": str | null}` (`null` rank and suit for a Joker).
- After a successful action: first the one-off events, then a snapshot to every connected member.
- `reveal` goes to every connected member on each `Challenged`. `pile_taker` is the `PileTaken` player in the same action, or `null` if the pile was set aside.
- `pile_review` goes only to the `PileTaken` player, with `PileTaken.cards` in play order.
- `turn_toast` goes to the player named by each `TurnStarted` in the action's events.

Snapshot (built per recipient; never contains another player's cards or any token):

```
{
  "code": str,
  "phase": "lobby" | "playing" | "results",
  "host": pid | null,
  "settings": {"turn_timer": null | 15 | 30 | 60},
  "you": pid,
  "members": [{"player_id", "nickname", "connected": bool}],
  "match": null | {
    "seats": [{"player_id", "nickname", "card_count": int, "connected": bool,
               "status": "active" | "pending" | "finished" | "leaver", "place": int | null}],
    "lead": pid | null,
    "turn": pid | null,
    "challenge_right": pid | null,
    "last_placer": pid | null,
    "round_rank": str | null,
    "pile_count": int,
    "claim_log": [{"player": pid, "kind": "play" | "pass", "count": int | null, "call": bool, "timed_out": bool}],
    "hand": [Card],
    "podium_size": int,
    "is_over": bool,
    "ranking": null | [{"player_id", "nickname", "result": "placed" | "unplaced" | "leaver", "place": int | null}]
  }
}
```

- `members` in join order. `match.seats` in seat order and keeps leavers (with their nickname) after they leave the room; `connected` is false for anyone not a current connected member.
- `hand` is the recipient's own hand, sorted by rank order 2→A then Jokers, then by id. Empty if the recipient has no seat.
- `claim_log` is the current round's plays and passes in order, built from `Played` and `Passed` events, and cleared on every `RoundStarted`. A play has `count = len(card_ids)`; a pass has `count = null`. Round rank is in `round_rank`, not repeated per entry.
- `ranking` is `match.ranking()` once `is_over`, else `null`.

## Interfaces: Engine (Phase 1)

Package: `bluff.engine`. Pure Python 3.11 stdlib. No I/O, no asyncio, no printing. Everything below is importable from `bluff.engine` directly.

### Cards (`bluff/engine/cards.py`)

```python
class Rank(StrEnum):
    TWO = "2"; THREE = "3"; FOUR = "4"; FIVE = "5"; SIX = "6"; SEVEN = "7"
    EIGHT = "8"; NINE = "9"; TEN = "10"; JACK = "J"; QUEEN = "Q"; KING = "K"; ACE = "A"

class Suit(StrEnum):
    SPADES = "S"; HEARTS = "H"; DIAMONDS = "D"; CLUBS = "C"

@dataclass(frozen=True)
class Card:
    id: int
    rank: Rank | None
    suit: Suit | None
    @property
    def is_joker(self) -> bool: ...

def deck_count(player_count: int) -> int
def build_deck(player_count: int) -> list[Card]
def deal(player_ids: list[str], rng: random.Random) -> dict[str, list[Card]]
```

- A Joker is `Card(id, None, None)`. Every other card has both rank and suit.
- `Rank` order 2 < … < A is the declaration order (`list(Rank)`).
- `deck_count`: 3–4 → 1, 5–8 → 2, 9–12 → 3. Anything outside 3–12 raises `ValueError`.
- `build_deck`: `deck_count * 52` ranked cards plus `deck_count * 2` jokers. Ids are `0..N-1`, all unique.
- `deal`: shuffles a fresh deck with `rng`, picks a random starting seat with `rng`, deals one card at a time around `player_ids` in order. Every card is dealt. Hand sizes differ by at most 1. Returns a dict keyed by every player id.

### Errors (`bluff/engine/errors.py`)

```python
class ActionError(Exception):
    message: str
```

Every invalid action raises `ActionError` and leaves the match state completely unchanged (validate before mutating).

### Events (`bluff/engine/events.py`)

Frozen dataclasses. Every action returns `list[Event]` in the order things happened.

```python
@dataclass(frozen=True) class RoundStarted:   lead: str
@dataclass(frozen=True) class TurnStarted:    player: str
@dataclass(frozen=True) class Played:         player: str; card_ids: tuple[int, ...]; rank: Rank; is_call: bool
@dataclass(frozen=True) class Passed:         player: str; timed_out: bool
@dataclass(frozen=True) class LastCards:      player: str
@dataclass(frozen=True) class Challenged:     challenger: str; placer: str; cards: tuple[Card, ...]; success: bool
@dataclass(frozen=True) class PileTaken:      player: str; cards: tuple[Card, ...]
@dataclass(frozen=True) class PileSetAside:   count: int
@dataclass(frozen=True) class RoundEnded:     reason: Literal["challenge", "all_passed"]
@dataclass(frozen=True) class PlayerFinished: player: str; place: int
@dataclass(frozen=True) class PlayerLeft:     player: str
@dataclass(frozen=True) class MatchEnded:     ranking: tuple[Standing, ...]

Event = RoundStarted | TurnStarted | Played | Passed | LastCards | Challenged | PileTaken | PileSetAside | RoundEnded | PlayerFinished | PlayerLeft | MatchEnded
```

- `Played.rank` is the round rank (the claim). `len(card_ids)` is the claimed count.
- `Challenged.cards` are the revealed cards of the latest play only. `success=True` means the play was false.
- `PileTaken.cards` is the whole pile in play order (first card played first). This is what pile review shows.

### Match (`bluff/engine/match.py`)

```python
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

class Match:
    @classmethod
    def new(cls, player_ids: list[str], rng: random.Random | None = None) -> tuple["Match", list[Event]]
    @classmethod
    def from_hands(cls, player_ids: list[str], hands: dict[str, list[Card]], lead: str, rng: random.Random | None = None) -> tuple["Match", list[Event]]

    def call_play(self, player: str, card_ids: list[int], rank: Rank) -> list[Event]
    def play(self, player: str, card_ids: list[int]) -> list[Event]
    def pass_(self, player: str) -> list[Event]
    def challenge(self, player: str) -> list[Event]
    def leave(self, player: str) -> list[Event]
    def timeout(self, player: str) -> list[Event]

    seats: list[str]
    starting_player_count: int
    podium_size: int
    hands: dict[str, list[Card]]
    cards: dict[int, Card]
    round_rank: Rank | None
    pile: list[Play]
    lead: str | None
    turn: str | None
    challenge_right: str | None
    last_placer: str | None
    consecutive_passes: int
    pending: str | None
    finished: list[str]
    leavers: list[str]
    stats: dict[str, Stats]
    is_over: bool
    def ranking(self) -> list[Standing]
```

Construction:
- `new` raises `ValueError` unless 3–12 unique player ids. It deals with `deal`, then picks the first lead at random with `rng`.
- `from_hands` is for tests and skips dealing. It accepts any hand sizes (including 1 card) and any player count ≥ 2 for test convenience, but `podium_size` still follows `len(player_ids)` (3 → 1, 4 → 2, 5–12 → 3; 2 → 1).
- Both return the initial events `[RoundStarted(lead), TurnStarted(lead)]`.
- `seats` is the turn order; "to the left" means the next index, wrapping around.
- `cards` maps every card id in the match to its `Card`.

State meanings:
- `round_rank` is `None` until the lead calls.
- `pile` is the current round's plays in order. Empty at round start.
- `last_placer` is the player of the latest play, or `None`.
- `challenge_right` is the player who may challenge the latest play now, or `None` (no play yet, or the turn is back with the last placer).
- `pending` is a player whose last cards have not survived yet, or `None`.
- `finished` is in finishing order; index 0 is 1st place.
- `leavers` is in leave order.
- `turn` is `None` only when `is_over`.

Action rules (all raise `ActionError` when violated; all raise `ActionError("match is over")` once `is_over`):
- Turn actions (`call_play`, `play`, `pass_`, `challenge`, `timeout`) require `player == turn`.
- `call_play`: only when `pile` is empty and `player == lead`. At least one card, all ids in the player's hand, no duplicate ids. `rank` must be a `Rank` (Jokers are impossible to call by type; reject anything not a `Rank`). Sets `round_rank`.
- `play`: only when `pile` is non-empty. At least one card, in hand, no duplicates. Claims `round_rank`.
- `pass_`: never allowed while `pile` is empty (the lead's opening play).
- `challenge`: only when `challenge_right == player`.
- `timeout`: if `pile` is empty, the lead plays one random non-joker card from their hand and calls its own rank (if the hand is only jokers, play one joker and call a random rank). Otherwise it is a pass with `Passed(timed_out=True)`.
- `leave`: any time, by any player who is neither finished nor already a leaver. Not turn-bound.

Round flow:
- After a play, `challenge_right` and `turn` go to the next active player to the left of the placer.
- A pass moves the turn and the challenge right to the next active player. A pass by the challenge-right holder moves the right on.
- When every other active player has passed since the latest play, the turn returns to `last_placer` with `challenge_right = None`. They may play (continuing the round) or pass. If they pass, the round ends with reason `all_passed` and the pile is set aside.
- If the turn would return to a `last_placer` who is pending (0 cards) or who has left, the round ends at once with `all_passed` and the pile is set aside.
- Challenge: reveal the latest play. Any card that is neither the round rank nor a joker means success: the placer takes the whole pile. Otherwise the challenger takes it. The round always ends with reason `challenge`.
- If a challenge succeeds against a placer who has left, the pile is set aside instead (no one takes it).
- Next lead: the next active player to the left of the previous lead (the previous lead themself is never re-chosen unless they are the only option, which cannot happen while the match continues).

Last cards:
- A play that empties the placer's hand emits `LastCards(player)` and sets `pending`.
- The pending player finishes when someone plays on top, when the round ends by `all_passed`, or when a challenge against them fails. On success they take the pile and `pending` clears.
- Finishing emits `PlayerFinished(player, place)` with place = `len(finished)` after appending.

Active player: in the match, not finished, not a leaver, not pending. A pending player is not given turns but still counts as holding cards for the match-end check.

Match end (checked after every finish and every leave):
- Ends when `len(finished) >= podium_size`, or when fewer than 2 players are still holding cards (not finished, not leavers; a pending player counts as holding).
- On end: `is_over = True`, `turn = None`, `challenge_right = None`, emit `MatchEnded(tuple(ranking()))`. No further `RoundStarted`/`TurnStarted`.
- `ranking()`: finished players as `placed` with place 1..k in finishing order, then everyone else still in the match as `unplaced` with `place=None` (in seat order), then leavers as `leaver` with `place=None`, most recent leaver first, earliest leaver last. Valid before the match ends too.
- A pending player at match end is ranked unplaced.

Leaving:
- Emits `PlayerLeft`, appends to `leavers`, sets the leaver's hand aside (hand becomes empty). Cards already in the pile stay there.
- If the leaver held the turn, the turn passes to the next active player as if they had passed, without emitting `Passed`. If the leaver was the lead before any play, the next active player to the left becomes lead.
- If the leaver was pending, `pending` clears and they are a leaver, not finished.

Stats (`stats` has an entry for every seat from the start):
- `successful_challenges`: +1 to the challenger when a challenge succeeds.
- `caught_bluffing`: +1 to the placer when a challenge against them succeeds.
- `bluffs_got_away`: +1 to the placer of a false play when it becomes unchallengeable: another play lands on top of it (including the same player playing again after everyone passed), or the pile is set aside with it as the latest play. Counted once per play.

Event ordering for a turn, as a guide: the action's own event (`Played`/`Passed`/`Challenged`), then `PlayerFinished`, `PileTaken`/`PileSetAside`, `RoundEnded`, then either `MatchEnded` or `RoundStarted` + `TurnStarted`. Within one round, a turn change emits `TurnStarted(next)`. Tests should assert on presence and relative order of key events, not on exact full lists, unless the order above is unambiguous.

## Messages/log

- [main] Phase 1 kicked off. Interfaces above are binding. Raise questions here tagged with your task ID; do not change the interface on your own.
- [main] Decisions made by main that the docs leave open: timeout by a lead holding only jokers plays one joker and calls a random rank; a successful challenge against a leaver's play sets the pile aside; a finished player cannot `leave` (server handles their exit).
- [P1-TESTS] Started writing `tests/engine/` from House_rules + Interfaces. Helpers in `tests/engine/engine_helpers.py` and `tests/engine/conftest.py`.
- [P1-ENGINE] Interpretations where the interface is silent: (1) when the lead leaves before any play, the engine emits `RoundStarted(new_lead)` then `TurnStarted(new_lead)` (lead changed, so a fresh round start), not just `TurnStarted`. (2) A leave by the turn holder counts toward `consecutive_passes` like a pass. (3) On a play that empties the hand while a previous player is pending, order is `Played`, `LastCards`, `PlayerFinished(previous)`, then `MatchEnded` or `TurnStarted`. (4) When the match ends mid-round (a finish on a play-on-top), the pile and round fields are left as they were; no `RoundEnded` is emitted. (5) `from_hands` raises `ValueError` for empty hands, duplicate card ids, hands not matching `player_ids`, or a lead not in `player_ids`. (6) Set-aside cards are tracked in a private `Match._set_aside` list (not part of the interface).
- [P1-ENGINE] Engine ready: `src/bluff/engine/` (cards, errors, events, match, `__init__` re-exports). Randomised smoke run of 1000 full matches across 3/4/5/9/12 players passed (conservation, termination, ranking, invalid actions leave state unchanged). `uv run pytest`: 221 passed.
- [P1-TESTS] Suite written: 10 test files in `tests/engine/` (321 tests incl. parametrized). `uv run pytest -q` against the ready engine: 321 passed. One test bug found and fixed in my own suite; no suspected engine bugs. Note: suite tolerates engine interpretations (1)-(6) above; `assert_match_ended` asserts `MatchEnded` is the last event and no `RoundStarted`/`TurnStarted` is emitted in the ending action.
- [main] P1-INTEGRATE: reviewed match.py against House_rules, `uv run pytest` 321 passed, no comments in src or tests. Engine interpretations 1-6 from [P1-ENGINE] accepted. Phase 1 closed.

### Phase 2

- [main] Phase 2 kicked off on branch `implementation-p2`. Server interface above is binding. Decisions made by main where the docs are open: kick during a match is allowed only for a disconnected player and acts as a leave (Q18); rematch returns the room to the lobby rather than dealing at once; seq is tracked per connection; leaderboard and matches return `[]` until Phase 5; `skip_review` errors until Phase 4.
- [P2-SERVER] Interpretations where the Server interface is silent: (1) check order per action is field validation (`"invalid message"`), then `"not host"`, then phase, then target/engine. (2) Join check order: 404, `"match started"`, `"room full"`, bad nickname (422 `"invalid nickname"`), `"nickname taken"`; create returns 422 `"invalid nickname"`. (3) Kick in results returns `"not in lobby"`. (4) Kick during playing of a disconnected finished member is passed to engine `leave`, so the error is the engine's `"finished players cannot leave"`. (5) Non-JSON / non-object / missing-int-seq messages get `{"type":"error","seq":null,"message":"invalid message"}`; a non-string `type` gets `"invalid message"`. (6) `skip_review` errors `"nothing to review"` in every phase. (7) Host disconnecting with nobody else connected keeps the host. A reconnect counts as a new connection for "longest-connected" (connection start resets). (8) The idle clock for `sweep()` starts at room creation and restarts whenever the last connected member disconnects or is removed. (9) The leaver of a `leave` gets no snapshot, only the 1000 close. (10) `GET /api/rooms/{code}` for an unknown room echoes the upper-cased code. (11) Messages from a replaced, kicked or left socket are ignored. Outgoing messages go through a per-socket queue and writer task so ordering per socket matches the order room logic produced them. Delivery uses `loop.call_soon_threadsafe` on the socket's own loop because Starlette's TestClient runs each WebSocket on its own event-loop thread (a plain `put_nowait` from another socket's loop caused intermittent hangs in tests).
- [P2-SERVER] Ready: `src/bluff/server/{__init__,app,rooms,snapshots}.py`, `bluff.main()` runs uvicorn per the interface. `uv run pytest`: 491 passed (321 engine + 170 tests/server), stable over 3 runs. Smoke script with TestClient (full random 4-player matches over 60 seeds in one process, hand privacy and token checks on every snapshot, kick lobby/playing, leave, rematch, duplicate/stale seq, invalid token 4001, replace 4000, host transfer, sweep) passes; real uvicorn run checked for REST, 1000 and 4001 closes. No comments or docstrings.
- [P2-TESTS] Suite written in `tests/server/`: `conftest.py`, `server_helpers.py`, `test_rest.py`, `test_ws_connect.py`, `test_ws_protocol.py`, `test_ws_lobby.py`, `test_ws_match.py`, `test_privacy.py`, `test_sweep.py` (170 tests incl. parametrized). Receives use a timed read on the TestClient socket so a missing message fails instead of hanging; "no message" is checked with a 0.25 s quiet window plus seq sentinels. `uv run pytest`: 491 passed (321 engine + 170 server), stable over 3 runs. No suspected server bugs. One test bug found and fixed in my own suite (seq-reset test disconnected the host, which correctly moved host away).
- [P2-TESTS] Assumptions where the interface is open (tests written to tolerate or to match these): (1) REST join does not necessarily broadcast; tests do all joins before connecting sockets. (2) `start` sends `turn_toast` to the first lead (from `Match.new`'s initial `TurnStarted`); asserted. (3) `settings` with an int outside {15,30,60} or a non-int gets `"invalid message"`; asserted. (4) Kick in results: any `error`, message not asserted (server sends `"not in lobby"`). (5) Turn actions in results: `"not playing"` or `"match is over"` accepted. (6) A `pass` entry in `claim_log` has `call: false`; asserted. (7) Missing or non-string `type`: `"invalid message"` or `"unknown action"` accepted. (8) Host disconnecting with nobody else connected: host not asserted. (9) Sweep boundary: kept at 1799 s idle, deleted at 1801 s; exactly 1800 not tested. (10) Leaver of `leave` may receive messages before the 1000 close, but no `error`.
- [main] P2-INTEGRATE: reviewed `rooms.py`, `snapshots.py`, `app.py` against the Server interface. `uv run pytest`: 491 passed (321 engine + 170 server). Live check with `uv run bluff` on a real uvicorn: health, create (nickname trimmed), lower-case code lookup and case-insensitive nickname clash all correct. No comments or docstrings. Interpretations [P2-SERVER] 1-11 and [P2-TESTS] assumptions 1-10 accepted. Known limit until Phase 4: with no turn timer, a disconnected turn holder stalls the match until they return or the host kicks them. Phase 2 closed.
- [P2-SERVER] Late fix after the ready note: `app.py` delivery now schedules every outgoing message with `call_soon_threadsafe` on the receiving socket's own loop (TestClient runs each socket on its own thread; the earlier direct `put_nowait` hung my smoke run intermittently, about 1 in 10 seeds). Re-verified: `uv run pytest` 491 passed x3, smoke 60 seeds in one process OK. Main may want to re-glance `app.py` since P2-INTEGRATE may predate this change.
