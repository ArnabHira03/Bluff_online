import random

import pytest

from bluff.engine import Match, RoundStarted, Stats, TurnStarted, build_deck

from engine_helpers import build


def names(count):
    return [f"p{index}" for index in range(count)]


@pytest.mark.parametrize("count", [0, 1, 2, 13, 14])
def test_new_rejects_player_count_outside_three_to_twelve(count):
    with pytest.raises(ValueError):
        Match.new(names(count), random.Random(1))


def test_new_rejects_duplicate_player_ids():
    with pytest.raises(ValueError):
        Match.new(["a", "b", "a"], random.Random(1))


@pytest.mark.parametrize("count", [3, 4, 5, 8, 9, 12])
def test_new_deals_the_full_deck_with_hand_sizes_within_one(count):
    match, _ = Match.new(names(count), random.Random(3))
    sizes = [len(match.hands[p]) for p in names(count)]
    assert sum(sizes) == len(build_deck(count))
    assert max(sizes) - min(sizes) <= 1
    dealt = sorted(card.id for hand in match.hands.values() for card in hand)
    assert dealt == list(range(len(build_deck(count))))


@pytest.mark.parametrize("count", [3, 5, 12])
def test_new_cards_maps_every_card_id(count):
    match, _ = Match.new(names(count), random.Random(3))
    assert set(match.cards) == set(range(len(build_deck(count))))
    for hand in match.hands.values():
        for card in hand:
            assert match.cards[card.id] == card


def test_new_initial_state_and_events():
    match, events = Match.new(names(4), random.Random(5))
    assert match.seats == names(4)
    assert match.lead in match.seats
    assert events == [RoundStarted(match.lead), TurnStarted(match.lead)]
    assert match.turn == match.lead
    assert match.round_rank is None
    assert match.pile == []
    assert match.challenge_right is None
    assert match.last_placer is None
    assert match.pending is None
    assert match.finished == []
    assert match.leavers == []
    assert match.is_over is False


def test_new_without_rng_still_works():
    match, events = Match.new(names(3))
    assert events == [RoundStarted(match.lead), TurnStarted(match.lead)]


def test_new_first_lead_is_random():
    leads = {Match.new(names(5), random.Random(seed))[0].lead for seed in range(40)}
    assert len(leads) > 1


@pytest.mark.parametrize("count,podium", [(3, 1), (4, 2), (5, 3), (8, 3), (12, 3)])
def test_new_podium_size_follows_starting_player_count(count, podium):
    match, _ = Match.new(names(count), random.Random(1))
    assert match.starting_player_count == count
    assert match.podium_size == podium


def test_new_stats_entry_for_every_seat_starts_at_zero():
    match, _ = Match.new(names(6), random.Random(1))
    assert set(match.stats) == set(names(6))
    for stats in match.stats.values():
        assert stats == Stats(0, 0, 0)


@pytest.mark.parametrize("count,podium", [(2, 1), (3, 1), (4, 2), (5, 3), (12, 3)])
def test_from_hands_podium_size_follows_player_count(count, podium):
    players = names(count)
    match, _ = build({p: "2 3" for p in players}, players[0])
    assert match.podium_size == podium
    assert match.starting_player_count == count


def test_from_hands_initial_events_and_state():
    match, events = build({"A": "K", "B": "2 3", "C": "4 5 6"}, "B")
    assert events == [RoundStarted("B"), TurnStarted("B")]
    assert match.lead == "B"
    assert match.turn == "B"
    assert match.seats == ["A", "B", "C"]
    assert [len(match.hands[p]) for p in "ABC"] == [1, 2, 3]
    assert set(match.cards) == set(range(6))
    assert set(match.stats) == {"A", "B", "C"}
