from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from .cards import Card, Rank

if TYPE_CHECKING:
    from .match import Standing


@dataclass(frozen=True)
class RoundStarted:
    lead: str


@dataclass(frozen=True)
class TurnStarted:
    player: str


@dataclass(frozen=True)
class Played:
    player: str
    card_ids: tuple[int, ...]
    rank: Rank
    is_call: bool


@dataclass(frozen=True)
class Passed:
    player: str
    timed_out: bool


@dataclass(frozen=True)
class LastCards:
    player: str


@dataclass(frozen=True)
class Challenged:
    challenger: str
    placer: str
    cards: tuple[Card, ...]
    success: bool


@dataclass(frozen=True)
class PileTaken:
    player: str
    cards: tuple[Card, ...]


@dataclass(frozen=True)
class PileSetAside:
    count: int


@dataclass(frozen=True)
class RoundEnded:
    reason: Literal["challenge", "all_passed"]


@dataclass(frozen=True)
class PlayerFinished:
    player: str
    place: int


@dataclass(frozen=True)
class PlayerLeft:
    player: str


@dataclass(frozen=True)
class MatchEnded:
    ranking: tuple[Standing, ...]


Event = (
    RoundStarted
    | TurnStarted
    | Played
    | Passed
    | LastCards
    | Challenged
    | PileTaken
    | PileSetAside
    | RoundEnded
    | PlayerFinished
    | PlayerLeft
    | MatchEnded
)
