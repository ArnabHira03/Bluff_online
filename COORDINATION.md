# Bluff: Coordination Board

Sources of truth: `Discussions/House_rules.md`, `Discussions/Glossary.md`, `Discussions/grilling_session.md`, `Discussions/Plan.md`.
Owner of architecture: main agent. Sub-agents propose interface changes in the log; the main agent decides.

Global rule: no code comments, no docstrings, no inline explanatory notes in any file.

## Plan: Phase 1 (rules engine)

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| P1-SETUP | pytest dev dependency, `[tool.pytest.ini_options]` | main | done | none |
| P1-ENGINE | Implement `src/bluff/engine/` to the interface below | engine-agent | done | none |
| P1-TESTS | Write `tests/engine/` from the rules and the interface below, then run against P1-ENGINE | test-agent | done | interface only; runs after P1-ENGINE |
| P1-INTEGRATE | Resolve test vs engine disagreements, full test run | main | done | P1-ENGINE, P1-TESTS |

File ownership:
- engine-agent: `src/bluff/engine/**` only.
- test-agent: `tests/**` only.
- main: `pyproject.toml`, `uv.lock`, `COORDINATION.md` Plan and Interfaces sections, `Discussions/**`.
- Everyone may append to the Messages/log section.

Verify: `uv run pytest` from the repo root.

## Interfaces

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
