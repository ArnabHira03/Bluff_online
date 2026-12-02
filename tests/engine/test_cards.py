import random
from collections import Counter

import pytest

from bluff.engine import Card, Rank, Suit, build_deck, deal, deck_count

BANDS = [(3, 1), (4, 1), (5, 2), (6, 2), (7, 2), (8, 2), (9, 3), (10, 3), (11, 3), (12, 3)]
INVALID_COUNTS = [-1, 0, 1, 2, 13, 20]


def test_rank_declaration_order_is_two_to_ace():
    assert [rank.value for rank in Rank] == ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]


def test_four_suits():
    assert {suit.value for suit in Suit} == {"S", "H", "D", "C"}


def test_joker_has_no_rank_or_suit_and_is_joker():
    joker = Card(0, None, None)
    assert joker.is_joker
    assert joker.rank is None and joker.suit is None


def test_ranked_card_is_not_joker():
    assert not Card(1, Rank.KING, Suit.HEARTS).is_joker


@pytest.mark.parametrize("players,decks", BANDS)
def test_deck_count_follows_player_count_band(players, decks):
    assert deck_count(players) == decks


@pytest.mark.parametrize("players", INVALID_COUNTS)
def test_deck_count_rejects_player_count_outside_three_to_twelve(players):
    with pytest.raises(ValueError):
        deck_count(players)


@pytest.mark.parametrize("players", INVALID_COUNTS)
def test_build_deck_rejects_player_count_outside_three_to_twelve(players):
    with pytest.raises(ValueError):
        build_deck(players)


@pytest.mark.parametrize("players,decks", BANDS)
def test_build_deck_total_and_joker_counts(players, decks):
    deck = build_deck(players)
    jokers = [card for card in deck if card.is_joker]
    assert len(deck) == decks * 54
    assert len(jokers) == decks * 2
    assert len(deck) - len(jokers) == decks * 52


@pytest.mark.parametrize("players,expected_total", [(3, 54), (4, 54), (5, 108), (8, 108), (9, 162), (12, 162)])
def test_build_deck_matches_house_rules_table(players, expected_total):
    assert len(build_deck(players)) == expected_total


@pytest.mark.parametrize("players,decks", BANDS)
def test_build_deck_ids_are_unique_and_contiguous_from_zero(players, decks):
    deck = build_deck(players)
    assert sorted(card.id for card in deck) == list(range(len(deck)))


@pytest.mark.parametrize("players,decks", BANDS)
def test_build_deck_has_every_rank_suit_pair_once_per_deck(players, decks):
    deck = build_deck(players)
    counts = Counter((card.rank, card.suit) for card in deck if not card.is_joker)
    assert set(counts) == {(rank, suit) for rank in Rank for suit in Suit}
    assert set(counts.values()) == {decks}


@pytest.mark.parametrize("players,decks", BANDS)
def test_build_deck_jokers_have_no_rank_or_suit_and_others_have_both(players, decks):
    for card in build_deck(players):
        if card.is_joker:
            assert card.rank is None and card.suit is None
        else:
            assert isinstance(card.rank, Rank) and isinstance(card.suit, Suit)


def player_names(count):
    return [f"p{index}" for index in range(count)]


@pytest.mark.parametrize("players,decks", BANDS)
def test_deal_returns_hand_for_every_player(players, decks):
    names = player_names(players)
    hands = deal(names, random.Random(7))
    assert set(hands) == set(names)


@pytest.mark.parametrize("players,decks", BANDS)
def test_deal_deals_every_card_exactly_once(players, decks):
    names = player_names(players)
    hands = deal(names, random.Random(7))
    dealt = [card.id for hand in hands.values() for card in hand]
    assert sorted(dealt) == list(range(decks * 54))
    jokers = sum(1 for hand in hands.values() for card in hand if card.is_joker)
    assert jokers == decks * 2


@pytest.mark.parametrize("players,decks", BANDS)
@pytest.mark.parametrize("seed", [0, 1, 2, 99])
def test_deal_hand_sizes_differ_by_at_most_one(players, decks, seed):
    hands = deal(player_names(players), random.Random(seed))
    sizes = [len(hand) for hand in hands.values()]
    assert max(sizes) - min(sizes) <= 1


def test_deal_is_deterministic_for_same_seed():
    names = player_names(5)
    first = deal(names, random.Random(42))
    second = deal(names, random.Random(42))
    assert {p: [c.id for c in h] for p, h in first.items()} == {p: [c.id for c in h] for p, h in second.items()}


def test_deal_shuffles_differently_for_different_seeds():
    names = player_names(4)
    outcomes = {
        tuple(sorted(card.id for card in deal(names, random.Random(seed))["p0"]))
        for seed in range(10)
    }
    assert len(outcomes) > 1


def test_deal_extra_cards_go_to_consecutive_seats_from_starting_seat():
    names = player_names(4)
    for seed in range(30):
        hands = deal(names, random.Random(seed))
        big = [index for index, name in enumerate(names) if len(hands[name]) == 14]
        assert len(big) == 2
        first, second = big
        assert (second - first) % 4 == 1 or (first - second) % 4 == 1


def test_deal_starting_seat_is_random():
    names = player_names(4)
    patterns = set()
    for seed in range(60):
        hands = deal(names, random.Random(seed))
        patterns.add(tuple(len(hands[name]) for name in names))
    assert len(patterns) > 1
