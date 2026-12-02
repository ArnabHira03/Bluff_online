import pytest

from bluff.engine import (
    Challenged,
    PileSetAside,
    PileTaken,
    Played,
    Rank,
    RoundEnded,
    RoundStarted,
    TurnStarted,
)

from engine_helpers import FILL, assert_order, assert_rejected, build, hand_ids, of_type, pick


def three(a_hand="K K 7 * " + FILL):
    match, _ = build({"A": a_hand, "B": "K Q * " + FILL, "C": "K 5 " + FILL}, "A")
    return match


def four(lead="A"):
    match, _ = build({p: "K K Q * " + FILL for p in "ABCD"}, lead)
    return match


def test_challenge_right_starts_with_player_after_placer():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert match.challenge_right == "B"


def test_challenge_rejected_for_player_without_the_right():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "challenge", "C")
    assert_rejected(match, "challenge", "A")


def test_challenge_right_moves_on_when_holder_passes():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.pass_("B")
    assert match.challenge_right == "C"
    assert_rejected(match, "challenge", "B")
    events = match.challenge("C")
    assert of_type(events, Challenged)[0].challenger == "C"


def test_placer_has_no_challenge_right_when_turn_returns():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    assert match.turn == "A"
    assert match.challenge_right is None
    assert_rejected(match, "challenge", "A")


def test_lead_cannot_challenge_empty_pile():
    match = three()
    assert match.challenge_right is None
    assert_rejected(match, "challenge", "A")


def test_earlier_play_cannot_be_challenged_once_covered():
    match = three()
    bluff = pick(match, "A", "7")
    match.call_play("A", bluff, Rank.KING)
    honest = pick(match, "B", "K")
    match.play("B", honest)
    assert match.challenge_right == "C"
    events = match.challenge("C")
    challenged = of_type(events, Challenged)[0]
    assert challenged.placer == "B"
    assert [card.id for card in challenged.cards] == honest
    assert challenged.success is False
    assert set(bluff) <= hand_ids(match, "C")


def test_only_latest_play_cards_are_revealed():
    match = three()
    match.call_play("A", pick(match, "A", "K K"), Rank.KING)
    latest = pick(match, "B", "Q *")
    match.play("B", latest)
    challenged = of_type(match.challenge("C"), Challenged)[0]
    assert sorted(card.id for card in challenged.cards) == sorted(latest)
    assert all(card.id in latest for card in challenged.cards)


def test_successful_challenge_gives_whole_pile_to_placer():
    match = three()
    first = pick(match, "A", "K")
    match.call_play("A", first, Rank.KING)
    bluff = pick(match, "B", "Q")
    match.play("B", bluff)
    b_before = hand_ids(match, "B")
    c_before = hand_ids(match, "C")
    events = match.challenge("C")
    challenged = of_type(events, Challenged)[0]
    assert challenged == Challenged("C", "B", tuple(match.cards[i] for i in bluff), True)
    taken = of_type(events, PileTaken)[0]
    assert taken.player == "B"
    assert [card.id for card in taken.cards] == first + bluff
    assert hand_ids(match, "B") == b_before | set(first) | set(bluff)
    assert hand_ids(match, "C") == c_before
    assert match.pile == []
    assert RoundEnded("challenge") in events


def test_failed_challenge_gives_whole_pile_to_challenger():
    match = three()
    first = pick(match, "A", "7")
    match.call_play("A", first, Rank.KING)
    honest = pick(match, "B", "K")
    match.play("B", honest)
    c_before = hand_ids(match, "C")
    events = match.challenge("C")
    assert of_type(events, Challenged)[0].success is False
    taken = of_type(events, PileTaken)[0]
    assert taken.player == "C"
    assert [card.id for card in taken.cards] == first + honest
    assert hand_ids(match, "C") == c_before | set(first) | set(honest)
    assert match.pile == []
    assert RoundEnded("challenge") in events


def test_pile_taken_lists_cards_in_play_order():
    match = four()
    plays = []
    plays.append(pick(match, "A", "K Q"))
    match.call_play("A", plays[-1], Rank.KING)
    plays.append(pick(match, "B", "*"))
    match.play("B", plays[-1])
    match.pass_("C")
    plays.append(pick(match, "D", "Q"))
    match.play("D", plays[-1])
    taken = of_type(match.challenge("A"), PileTaken)[0]
    assert taken.player == "D"
    assert [card.id for card in taken.cards] == [i for play in plays for i in play]


@pytest.mark.parametrize("success", [True, False])
def test_challenge_always_ends_round_and_starts_next(success):
    match = three()
    cards = pick(match, "A", "7" if success else "K")
    match.call_play("A", cards, Rank.KING)
    events = match.challenge("B")
    assert_order(events, Challenged, PileTaken, RoundEnded, RoundStarted, TurnStarted)
    assert RoundEnded("challenge") in events
    assert not of_type(events, PileSetAside)
    assert match.round_rank is None
    assert match.pile == []
    assert match.last_placer is None
    assert match.challenge_right is None
    assert match.lead == "B"
    assert match.turn == "B"
    assert RoundStarted("B") in events
    assert TurnStarted("B") in events


def test_next_lead_is_left_of_previous_lead_not_of_pile_taker():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.play("C", pick(match, "C", "Q"))
    events = match.challenge("D")
    assert of_type(events, PileTaken)[0].player == "C"
    assert match.lead == "B"
    assert match.turn == "B"


def test_next_lead_after_round_led_by_last_seat_wraps_to_first():
    match = four(lead="D")
    match.call_play("D", pick(match, "D", "K"), Rank.KING)
    match.challenge("A")
    assert match.lead == "A"


def test_new_lead_can_call_a_different_rank():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.challenge("B")
    match.call_play("B", pick(match, "B", "Q"), Rank.QUEEN)
    assert match.round_rank == Rank.QUEEN


def test_all_jokers_is_true():
    match, _ = build({"A": "* * " + FILL, "B": FILL, "C": FILL}, "A")
    match.call_play("A", pick(match, "A", "* *"), Rank.ACE)
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is False
    assert of_type(events, PileTaken)[0].player == "B"


def test_two_kings_and_joker_claimed_as_three_kings_is_true():
    match, _ = build({"A": "K K * " + FILL, "B": FILL, "C": FILL}, "A")
    match.call_play("A", pick(match, "A", "K K *"), Rank.KING)
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is False
    assert of_type(events, PileTaken)[0].player == "B"


def test_joker_and_seven_claimed_as_two_kings_is_false():
    match, _ = build({"A": "* 7 " + FILL, "B": FILL, "C": FILL}, "A")
    match.call_play("A", pick(match, "A", "* 7"), Rank.KING)
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is True
    assert of_type(events, PileTaken)[0].player == "A"


def test_one_wrong_card_among_many_right_cards_is_false():
    match, _ = build({"A": "K K K * 2 " + FILL, "B": FILL, "C": FILL}, "A")
    match.call_play("A", pick(match, "A", "K K K * 2"), Rank.KING)
    assert of_type(match.challenge("B"), Challenged)[0].success is True


def test_joker_counts_as_round_rank_for_a_later_play():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "*"))
    events = match.challenge("C")
    assert of_type(events, Challenged)[0].success is False
    assert of_type(events, PileTaken)[0].player == "C"


def test_challenge_is_the_whole_turn():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.challenge("B")
    assert match.turn == "B"
    assert match.pile == []
    assert_rejected(match, "play", "B", pick(match, "B", "K"))


def test_played_event_reports_claim_count():
    match = three()
    cards = pick(match, "A", "K K 7")
    played = of_type(match.call_play("A", cards, Rank.KING), Played)[0]
    assert len(played.card_ids) == 3
    assert set(played.card_ids) == set(cards)
