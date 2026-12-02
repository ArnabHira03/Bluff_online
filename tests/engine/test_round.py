import pytest

from bluff.engine import Played, Rank, TurnStarted

from engine_helpers import FILL, assert_rejected, build, hand_ids, of_type, pick, pile_ids


def three():
    match, _ = build({"A": "K K 7 " + FILL, "B": "K Q " + FILL, "C": "K 5 " + FILL}, "A")
    return match


def four(lead="A"):
    match, _ = build({p: "K K Q " + FILL for p in "ABCD"}, lead)
    return match


def test_call_play_sets_round_rank_pile_and_moves_turn_left():
    match = three()
    cards = pick(match, "A", "K K")
    events = match.call_play("A", cards, Rank.KING)
    assert match.round_rank == Rank.KING
    assert pile_ids(match) == cards
    assert match.pile[0].player == "A"
    assert match.last_placer == "A"
    assert match.turn == "B"
    assert match.challenge_right == "B"
    assert not set(cards) & hand_ids(match, "A")
    assert Played("A", tuple(cards), Rank.KING, True) in events
    assert TurnStarted("B") in events
    assert events.index(Played("A", tuple(cards), Rank.KING, True)) < events.index(TurnStarted("B"))


def test_call_play_can_bluff_about_rank():
    match = three()
    cards = pick(match, "A", "7")
    match.call_play("A", cards, Rank.ACE)
    assert match.round_rank == Rank.ACE


def test_play_claims_round_rank_and_is_not_a_call():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    cards = pick(match, "B", "Q")
    events = match.play("B", cards)
    assert Played("B", tuple(cards), Rank.KING, False) in events
    assert match.round_rank == Rank.KING
    assert len(match.pile) == 2
    assert match.pile[1].player == "B"
    assert match.last_placer == "B"
    assert match.turn == "C"
    assert match.challenge_right == "C"


def test_rank_stays_same_for_whole_round():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "Q"))
    match.play("C", pick(match, "C", "5"))
    match.play("A", pick(match, "A", "7"))
    assert match.round_rank == Rank.KING
    assert [event.rank for event in of_type(match.play("B", pick(match, "B", "2")), Played)] == [Rank.KING]


def test_no_limit_on_cards_in_one_play():
    match, _ = build({"A": "2 3 4 5 6 7 8 9 10 J Q K A", "B": FILL, "C": FILL}, "A")
    cards = pick(match, "A", "2 3 4 5 6 7 8 9 10 J Q K")
    events = match.call_play("A", cards, Rank.TWO)
    assert len(of_type(events, Played)[0].card_ids) == 12
    assert len(match.hands["A"]) == 1


def test_call_play_rejected_for_player_who_is_not_lead():
    match = three()
    assert_rejected(match, "call_play", "B", pick(match, "B", "K"), Rank.KING)


def test_call_play_rejected_with_no_cards():
    match = three()
    assert_rejected(match, "call_play", "A", [], Rank.KING)


def test_call_play_rejected_with_card_from_another_hand():
    match = three()
    assert_rejected(match, "call_play", "A", pick(match, "B", "Q"), Rank.KING)


def test_call_play_rejected_with_unknown_card_id():
    match = three()
    assert_rejected(match, "call_play", "A", [99999], Rank.KING)


def test_call_play_rejected_with_duplicate_ids():
    match = three()
    card = pick(match, "A", "K")[0]
    assert_rejected(match, "call_play", "A", [card, card], Rank.KING)


def test_call_play_rejected_with_one_valid_and_one_foreign_card():
    match = three()
    cards = pick(match, "A", "K") + pick(match, "C", "5")
    assert_rejected(match, "call_play", "A", cards, Rank.KING)


def test_call_play_rejected_after_round_started():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "call_play", "B", pick(match, "B", "Q"), Rank.QUEEN)


def test_call_play_rejected_for_lead_when_turn_returns_with_pile():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    assert match.turn == "A"
    assert_rejected(match, "call_play", "A", pick(match, "A", "K"), Rank.QUEEN)


@pytest.mark.parametrize("bad_rank", [None, "Joker", "JOKER", 13])
def test_call_play_rejects_rank_that_is_not_a_rank(bad_rank):
    match = three()
    assert_rejected(match, "call_play", "A", pick(match, "A", "K"), bad_rank)


def test_play_rejected_while_pile_is_empty():
    match = three()
    assert_rejected(match, "play", "A", pick(match, "A", "K"))


def test_play_rejected_when_not_your_turn():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "play", "C", pick(match, "C", "K"))


def test_play_rejected_with_no_cards():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "play", "B", [])


def test_play_rejected_with_card_not_in_hand():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "play", "B", pick(match, "C", "5"))


def test_play_rejected_with_card_already_in_pile():
    match = three()
    played = pick(match, "A", "K")
    match.call_play("A", played, Rank.KING)
    assert_rejected(match, "play", "B", played)


def test_play_rejected_with_duplicate_ids():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    card = pick(match, "B", "K")[0]
    assert_rejected(match, "play", "B", [card, card])


def test_lead_cannot_pass_opening_play():
    match = three()
    assert_rejected(match, "pass_", "A")


def test_pass_rejected_when_not_your_turn():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "pass_", "C")
    assert_rejected(match, "pass_", "A")


@pytest.mark.parametrize("method", ["pass_", "challenge", "timeout"])
def test_turn_actions_rejected_for_unknown_player(method):
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, method, "Z")


def test_play_rejected_for_unknown_player():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert_rejected(match, "play", "Z", pick(match, "B", "K"))


def test_turn_order_moves_left_and_wraps_around():
    match = four(lead="C")
    match.call_play("C", pick(match, "C", "K"), Rank.KING)
    assert match.turn == "D"
    events = match.pass_("D")
    assert match.turn == "A"
    assert TurnStarted("A") in events
    match.pass_("A")
    assert match.turn == "B"
    match.play("B", pick(match, "B", "Q"))
    assert match.turn == "C"


def test_pass_moves_turn_and_challenge_right_to_next_player():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    assert match.turn == "C"
    assert match.challenge_right == "C"
    match.pass_("C")
    assert match.turn == "D"
    assert match.challenge_right == "D"


def test_passing_does_not_remove_player_from_round():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.play("C", pick(match, "C", "K"))
    match.pass_("A")
    assert match.turn == "B"
    match.play("B", pick(match, "B", "K"))
    assert match.last_placer == "B"
    assert len(match.pile) == 3


def test_lead_can_play_many_cards_and_hand_shrinks():
    match = three()
    before = len(match.hands["A"])
    match.call_play("A", pick(match, "A", "K K 7"), Rank.KING)
    assert len(match.hands["A"]) == before - 3
