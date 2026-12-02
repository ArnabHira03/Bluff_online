import copy

import pytest

from bluff.engine import ActionError, Card, Match, Rank, Suit

SUITS = list(Suit)
FILL = "2 3 4 5 6 7 8 9"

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


class CardFactory:
    def __init__(self, start=0):
        self.next_id = start

    def make(self, spec):
        card_id = self.next_id
        self.next_id += 1
        if spec == "*":
            return Card(card_id, None, None)
        return Card(card_id, Rank(spec), SUITS[card_id % len(SUITS)])

    def many(self, specs):
        if isinstance(specs, str):
            specs = specs.split()
        return [self.make(spec) for spec in specs]


def build(hand_specs, lead, seats=None, rng=None):
    seats = list(seats) if seats is not None else list(hand_specs)
    factory = CardFactory()
    hands = {player: factory.many(hand_specs[player]) for player in seats}
    return Match.from_hands(seats, hands, lead, rng)


def matches_spec(card, spec):
    if spec == "*":
        return card.is_joker
    return not card.is_joker and card.rank == Rank(spec)


def pick(match, player, specs):
    if isinstance(specs, str):
        specs = specs.split()
    available = list(match.hands[player])
    chosen = []
    for spec in specs:
        found = next((card for card in available if matches_spec(card, spec)), None)
        if found is None:
            raise AssertionError(f"{player} has no free card matching {spec!r}")
        available.remove(found)
        chosen.append(found.id)
    return chosen


def all_ids(match, player):
    return [card.id for card in match.hands[player]]


def hand_ids(match, player):
    return {card.id for card in match.hands[player]}


def pile_ids(match):
    return [card_id for play in match.pile for card_id in play.card_ids]


def snapshot(match):
    state = {name: copy.deepcopy(getattr(match, name)) for name in STATE_FIELDS}
    state["ranking"] = list(match.ranking())
    return state


def assert_rejected(match, method, *args):
    before = snapshot(match)
    with pytest.raises(ActionError):
        getattr(match, method)(*args)
    assert snapshot(match) == before


def of_type(events, cls):
    return [event for event in events if isinstance(event, cls)]


def first_index(events, cls):
    for index, event in enumerate(events):
        if isinstance(event, cls):
            return index
    raise AssertionError(f"no {cls.__name__} in {events!r}")


def assert_order(events, *classes):
    indices = [first_index(events, cls) for cls in classes]
    assert indices == sorted(indices), events
