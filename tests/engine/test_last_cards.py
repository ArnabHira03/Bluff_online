from bluff.engine import (
    Challenged,
    LastCards,
    PileSetAside,
    PileTaken,
    Played,
    PlayerFinished,
    Rank,
    RoundEnded,
    RoundStarted,
    TurnStarted,
)

from engine_helpers import FILL, assert_order, assert_rejected, build, hand_ids, of_type, pick


def four(a_hand):
    match, _ = build({"A": a_hand, "B": "K Q * " + FILL, "C": "K Q " + FILL, "D": "K Q " + FILL}, "A")
    return match


def test_playing_last_cards_emits_last_cards_and_sets_pending():
    match = four("K K")
    events = match.call_play("A", pick(match, "A", "K K"), Rank.KING)
    assert LastCards("A") in events
    assert_order(events, Played, LastCards)
    assert match.pending == "A"
    assert match.hands["A"] == []
    assert match.finished == []
    assert match.turn == "B"


def test_non_last_play_does_not_emit_last_cards():
    match = four("K K 2")
    events = match.call_play("A", pick(match, "A", "K K"), Rank.KING)
    assert not of_type(events, LastCards)
    assert match.pending is None


def test_last_cards_survive_when_another_player_plays_on_top():
    match = four("K")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.play("B", pick(match, "B", "Q"))
    assert PlayerFinished("A", 1) in events
    assert_order(events, Played, PlayerFinished)
    assert match.finished == ["A"]
    assert match.pending is None
    assert match.turn == "C"
    assert not match.is_over


def test_last_cards_survive_when_everyone_else_passes():
    match = four("K")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    events = match.pass_("D")
    assert PlayerFinished("A", 1) in events
    assert PileSetAside(1) in events
    assert RoundEnded("all_passed") in events
    assert_order(events, PlayerFinished, PileSetAside, RoundEnded, RoundStarted, TurnStarted)
    assert match.finished == ["A"]
    assert match.pending is None
    assert match.lead == "B"
    assert match.turn == "B"


def test_bluffed_last_cards_survive_when_everyone_else_passes():
    match = four("7")
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    events = match.pass_("D")
    assert PlayerFinished("A", 1) in events
    assert match.finished == ["A"]


def test_last_cards_survive_when_challenge_fails():
    match = four("K *")
    cards = pick(match, "A", "K *")
    match.call_play("A", cards, Rank.KING)
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is False
    assert PlayerFinished("A", 1) in events
    assert of_type(events, PileTaken)[0].player == "B"
    assert set(cards) <= hand_ids(match, "B")
    assert_order(events, Challenged, PlayerFinished, PileTaken, RoundEnded)
    assert match.finished == ["A"]
    assert match.pending is None
    assert match.hands["A"] == []


def test_last_cards_challenged_after_pass_and_challenge_fails():
    match = four("K")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    events = match.challenge("C")
    assert PlayerFinished("A", 1) in events
    assert of_type(events, PileTaken)[0].player == "C"


def test_successful_challenge_on_last_cards_keeps_player_in():
    match = four("7")
    cards = pick(match, "A", "7")
    match.call_play("A", cards, Rank.KING)
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is True
    assert of_type(events, PileTaken)[0].player == "A"
    assert not of_type(events, PlayerFinished)
    assert match.pending is None
    assert match.finished == []
    assert hand_ids(match, "A") == set(cards)
    assert match.lead == "B"


def test_last_cards_from_a_later_play_survive_when_covered():
    match = four("K Q 2 3")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "K Q * 2 3 4 5 6 7 8 9"))
    assert match.pending == "B"
    events = match.play("C", pick(match, "C", "K"))
    assert PlayerFinished("B", 1) in events
    assert match.finished == ["B"]


def test_pending_player_is_not_given_the_turn():
    match = four("K")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    events = match.pass_("D")
    assert TurnStarted("A") not in events
    assert match.turn != "A"


def five(lead="A", a_hand="K"):
    hands = {"A": a_hand, "B": "K Q " + FILL, "C": "K Q " + FILL, "D": "K Q " + FILL, "E": "K Q " + FILL}
    match, _ = build(hands, lead)
    return match


def test_finished_player_is_skipped_for_turns():
    match = five()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    assert match.finished == ["A"]
    match.pass_("C")
    match.pass_("D")
    events = match.pass_("E")
    assert match.turn == "B"
    assert match.challenge_right is None
    assert TurnStarted("A") not in events


def test_finished_player_is_skipped_when_play_wraps_to_them():
    match = five()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    match.pass_("C")
    match.pass_("D")
    match.play("E", pick(match, "E", "K"))
    assert match.turn == "B"
    assert match.challenge_right == "B"


def test_finished_player_is_skipped_for_next_lead():
    match = five(lead="E")
    match.call_play("E", pick(match, "E", "K"), Rank.KING)
    match.play("A", pick(match, "A", "K"))
    assert match.pending == "A"
    match.play("B", pick(match, "B", "Q"))
    assert match.finished == ["A"]
    match.pass_("C")
    match.pass_("D")
    match.pass_("E")
    assert match.turn == "B"
    events = match.pass_("B")
    assert RoundEnded("all_passed") in events
    assert match.lead == "B"
    assert RoundStarted("B") in events


def test_finished_player_cannot_act():
    match = five()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    assert_rejected(match, "pass_", "A")
    assert_rejected(match, "challenge", "A")
    assert_rejected(match, "timeout", "A")


def test_finished_lead_after_challenge_skipped_for_next_lead():
    match = five()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.challenge("B")
    assert PlayerFinished("A", 1) in events
    assert match.lead == "B"
    match.call_play("B", pick(match, "B", "Q"), Rank.QUEEN)
    match.challenge("C")
    assert match.lead == "C"
