import random
from dataclasses import dataclass
from enum import StrEnum


class Rank(StrEnum):
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    JACK = "J"
    QUEEN = "Q"
    KING = "K"
    ACE = "A"


class Suit(StrEnum):
    SPADES = "S"
    HEARTS = "H"
    DIAMONDS = "D"
    CLUBS = "C"


@dataclass(frozen=True)
class Card:
    id: int
    rank: Rank | None
    suit: Suit | None

    @property
    def is_joker(self) -> bool:
        return self.rank is None


def deck_count(player_count: int) -> int:
    if isinstance(player_count, bool) or not isinstance(player_count, int):
        raise ValueError("player count must be an integer")
    if not 3 <= player_count <= 12:
        raise ValueError("player count must be between 3 and 12")
    if player_count <= 4:
        return 1
    if player_count <= 8:
        return 2
    return 3


def build_deck(player_count: int) -> list[Card]:
    decks = deck_count(player_count)
    cards: list[Card] = []
    for _ in range(decks):
        for suit in Suit:
            for rank in Rank:
                cards.append(Card(len(cards), rank, suit))
        for _ in range(2):
            cards.append(Card(len(cards), None, None))
    return cards


def deal(player_ids: list[str], rng: random.Random) -> dict[str, list[Card]]:
    seats = list(player_ids)
    if len(set(seats)) != len(seats):
        raise ValueError("player ids must be unique")
    deck = build_deck(len(seats))
    rng.shuffle(deck)
    start = rng.randrange(len(seats))
    hands: dict[str, list[Card]] = {player: [] for player in seats}
    for index, card in enumerate(deck):
        hands[seats[(start + index) % len(seats)]].append(card)
    return hands
