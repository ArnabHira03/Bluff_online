from bluff.engine import (
    Challenged,
    Passed,
    PileSetAside,
    PileTaken,
    PlayerFinished,
    PlayerLeft,
    Rank,
    RoundEnded,
    RoundStarted,
    TurnStarted,
)

from engine_helpers import FILL, assert_rejected, build, of_type, pick, pile_ids


def four(a_hand="K K Q * " + FILL, lead="A"):
    hands = {p: "K K Q * " + FILL for p in "BCD"}
    hands["A"] = a_hand
    match, _ = build(hands, lead, seats=list("ABCD"))
    return match


def test_leave_emits_player_left_and_sets_hand_aside():
    match = four()
    events = match.leave("C")
    assert PlayerLeft("C") in events
    assert match.leavers == ["C"]
    assert match.hands["C"] == []
    assert not match.is_over


def test_leave_keeps_leavers_cards_already_in_pile():
    match = four()
    cards = pick(match, "A", "K K")
    match.call_play("A", cards, Rank.KING)
    match.leave("A")
    assert pile_ids(match) == cards
    assert match.hands["A"] == []


def test_leavers_are_recorded_in_leave_order():
    match, _ = build({p: "K Q " + FILL for p in "ABCDE"}, "A")
    match.leave("D")
    match.leave("B")
    assert match.leavers == ["D", "B"]


def test_leave_while_holding_turn_passes_turn_without_passed_event():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert match.turn == "B"
    events = match.leave("B")
    assert PlayerLeft("B") in events
    assert not of_type(events, Passed)
    assert match.turn == "C"
    assert match.challenge_right == "C"
    assert TurnStarted("C") in events


def test_leave_by_player_not_holding_turn_keeps_turn_and_skips_them_later():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.leave("C")
    assert match.turn == "B"
    assert match.challenge_right == "B"
    assert not of_type(events, TurnStarted)
    match.pass_("B")
    assert match.turn == "D"
    assert match.challenge_right == "D"


def test_leaver_is_skipped_when_turn_returns_to_placer():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.leave("C")
    match.pass_("B")
    match.pass_("D")
    assert match.turn == "A"
    assert match.challenge_right is None


def test_lead_leaving_before_playing_hands_lead_to_next_player():
    match = four()
    events = match.leave("A")
    assert PlayerLeft("A") in events
    assert match.lead == "B"
    assert match.turn == "B"
    assert match.pile == []
    assert match.round_rank is None
    assert_rejected(match, "pass_", "B")
    match.call_play("B", pick(match, "B", "Q"), Rank.QUEEN)
    assert match.turn == "C"


def test_lead_leaving_after_playing_round_continues():
    match = four()
    cards = pick(match, "A", "K")
    match.call_play("A", cards, Rank.KING)
    match.leave("A")
    assert match.turn == "B"
    assert match.round_rank == Rank.KING
    assert pile_ids(match) == cards


def test_round_ends_at_once_when_turn_would_return_to_departed_placer():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.leave("A")
    match.pass_("B")
    match.pass_("C")
    events = match.pass_("D")
    assert PileSetAside(1) in events
    assert RoundEnded("all_passed") in events
    assert TurnStarted("A") not in events
    assert match.pile == []
    assert match.lead == "B"
    assert RoundStarted("B") in events


def test_next_lead_skips_leaver():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.leave("B")
    match.challenge("C")
    assert match.lead == "C"


def test_leave_while_pending_clears_pending_and_does_not_finish():
    match = four(a_hand="K")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    assert match.pending == "A"
    events = match.leave("A")
    assert PlayerLeft("A") in events
    assert not of_type(events, PlayerFinished)
    assert match.pending is None
    assert match.finished == []
    assert match.leavers == ["A"]
    match.pass_("B")
    match.pass_("C")
    events = match.pass_("D")
    assert not of_type(events, PlayerFinished)
    assert RoundEnded("all_passed") in events
    assert match.finished == []


def test_successful_challenge_against_leavers_play_sets_pile_aside():
    match = four()
    match.call_play("A", pick(match, "A", "Q"), Rank.KING)
    match.leave("A")
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is True
    assert not of_type(events, PileTaken)
    assert PileSetAside(1) in events
    assert RoundEnded("challenge") in events
    assert match.hands["A"] == []


def test_failed_challenge_against_leavers_play_gives_pile_to_challenger():
    match = four()
    cards = pick(match, "A", "K")
    match.call_play("A", cards, Rank.KING)
    match.leave("A")
    events = match.challenge("B")
    assert of_type(events, Challenged)[0].success is False
    assert of_type(events, PileTaken)[0].player == "B"
    assert not of_type(events, PlayerFinished)


def test_finished_player_cannot_leave():
    match, _ = build({"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL, "D": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "Q"))
    assert match.finished == ["A"]
    assert_rejected(match, "leave", "A")


def test_leaver_cannot_leave_again():
    match = four()
    match.leave("C")
    assert_rejected(match, "leave", "C")


def test_leaver_cannot_take_turn_actions():
    match = four()
    match.leave("A")
    assert_rejected(match, "call_play", "A", [0], Rank.KING)
    match.call_play("B", pick(match, "B", "K"), Rank.KING)
    assert_rejected(match, "pass_", "A")
    assert_rejected(match, "challenge", "A")


def test_leaver_keeps_stats_entry():
    match = four()
    match.leave("C")
    assert "C" in match.stats
