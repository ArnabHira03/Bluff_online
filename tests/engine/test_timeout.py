import random

import pytest

from bluff.engine import (
    Challenged,
    LastCards,
    Passed,
    PileSetAside,
    Played,
    Rank,
    RoundEnded,
    TurnStarted,
)

from engine_helpers import FILL, assert_rejected, build, hand_ids, of_type, pick


def test_timeout_on_regular_turn_is_a_timed_out_pass():
    match, _ = build({p: "K Q " + FILL for p in "ABC"}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.timeout("B")
    assert Passed("B", True) in events
    assert not of_type(events, Played)
    assert match.turn == "C"
    assert match.challenge_right == "C"


def test_timeout_by_returned_placer_ends_round():
    match, _ = build({p: "K Q " + FILL for p in "ABC"}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.timeout("C")
    assert match.turn == "A"
    events = match.timeout("A")
    assert Passed("A", True) in events
    assert PileSetAside(1) in events
    assert RoundEnded("all_passed") in events
    assert match.lead == "B"


def test_timeout_rejected_when_not_your_turn():
    match, _ = build({p: "K Q " + FILL for p in "ABC"}, "A")
    assert_rejected(match, "timeout", "B")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "timeout", "C")


@pytest.mark.parametrize("seed", range(12))
def test_timeout_as_lead_plays_one_non_joker_card_and_calls_its_true_rank(seed):
    match, _ = build(
        {"A": "* * 3 9 Q A", "B": FILL, "C": FILL}, "A", rng=random.Random(seed)
    )
    before = hand_ids(match, "A")
    events = match.timeout("A")
    played = of_type(events, Played)
    assert len(played) == 1
    assert played[0].player == "A"
    assert played[0].is_call is True
    assert len(played[0].card_ids) == 1
    card = match.cards[played[0].card_ids[0]]
    assert not card.is_joker
    assert card.id in before
    assert played[0].rank == card.rank
    assert match.round_rank == card.rank
    assert hand_ids(match, "A") == before - {card.id}
    assert not of_type(events, Passed)
    assert match.turn == "B"
    assert match.challenge_right == "B"
    assert TurnStarted("B") in events


def test_timeout_as_lead_play_survives_challenge():
    match, _ = build({"A": "* 7 7 K", "B": FILL, "C": FILL}, "A", rng=random.Random(3))
    match.timeout("A")
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is False


@pytest.mark.parametrize("seed", range(6))
def test_timeout_as_lead_with_only_jokers_plays_one_joker_and_calls_a_rank(seed):
    match, _ = build({"A": "* * *", "B": FILL, "C": FILL}, "A", rng=random.Random(seed))
    events = match.timeout("A")
    played = of_type(events, Played)[0]
    assert len(played.card_ids) == 1
    assert match.cards[played.card_ids[0]].is_joker
    assert isinstance(played.rank, Rank)
    assert match.round_rank == played.rank
    assert len(match.hands["A"]) == 2


def test_timeout_as_lead_with_joker_only_hand_calls_random_rank_across_seeds():
    ranks = set()
    for seed in range(40):
        match, _ = build({"A": "* *", "B": FILL, "C": FILL}, "A", rng=random.Random(seed))
        match.timeout("A")
        ranks.add(match.round_rank)
    assert len(ranks) > 1


def test_timeout_as_lead_with_single_card_triggers_last_cards():
    match, _ = build({"A": "8", "B": FILL, "C": FILL}, "A", rng=random.Random(0))
    events = match.timeout("A")
    assert LastCards("A") in events
    assert match.pending == "A"
    assert match.round_rank == Rank.EIGHT


def test_timeout_as_lead_with_one_ranked_card_among_jokers_picks_that_card():
    match, _ = build({"A": "* * J *", "B": FILL, "C": FILL}, "A", rng=random.Random(5))
    events = match.timeout("A")
    played = of_type(events, Played)[0]
    assert match.cards[played.card_ids[0]].rank == Rank.JACK
    assert match.round_rank == Rank.JACK
