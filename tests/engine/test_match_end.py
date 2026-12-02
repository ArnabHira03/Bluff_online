import pytest

from bluff.engine import (
    MatchEnded,
    PlayerFinished,
    Rank,
    RoundStarted,
    Standing,
    TurnStarted,
)

from engine_helpers import FILL, assert_rejected, build, of_type, pick


def assert_match_ended(match, events):
    assert match.is_over
    assert match.turn is None
    assert match.challenge_right is None
    assert isinstance(events[-1], MatchEnded)
    assert events[-1].ranking == tuple(match.ranking())
    assert len(of_type(events, MatchEnded)) == 1
    assert not of_type(events, RoundStarted)
    assert not of_type(events, TurnStarted)


def ended_three_player_match():
    match, _ = build({"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    events = match.pass_("C")
    return match, events


def test_three_players_end_when_first_player_finishes_by_passes():
    match, events = ended_three_player_match()
    assert PlayerFinished("A", 1) in events
    assert events.index(PlayerFinished("A", 1)) < events.index(events[-1])
    assert_match_ended(match, events)
    assert match.ranking() == [
        Standing("A", "placed", 1),
        Standing("B", "unplaced", None),
        Standing("C", "unplaced", None),
    ]


def test_three_players_end_when_first_player_finishes_by_play_on_top():
    match, _ = build({"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.play("B", pick(match, "B", "Q"))
    assert PlayerFinished("A", 1) in events
    assert_match_ended(match, events)
    assert match.finished == ["A"]


def test_three_players_end_when_first_player_finishes_by_failed_challenge():
    match, _ = build({"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.challenge("B")
    assert PlayerFinished("A", 1) in events
    assert_match_ended(match, events)


def test_four_players_continue_after_first_finish_and_end_after_second():
    match, _ = build({"A": "K", "B": "K", "C": "K Q " + FILL, "D": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.play("B", pick(match, "B", "K"))
    assert PlayerFinished("A", 1) in events
    assert not match.is_over
    assert match.pending == "B"
    match.pass_("C")
    events = match.pass_("D")
    assert PlayerFinished("B", 2) in events
    assert_match_ended(match, events)
    assert match.ranking() == [
        Standing("A", "placed", 1),
        Standing("B", "placed", 2),
        Standing("C", "unplaced", None),
        Standing("D", "unplaced", None),
    ]


def test_five_players_end_after_third_finish_with_unplaced_in_seat_order():
    seats = ["A", "B", "C", "Z", "D"]
    hands = {"A": "K", "B": "K", "C": "K", "Z": "K Q " + FILL, "D": "K Q " + FILL}
    match, _ = build(hands, "A", seats=seats)
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    assert match.finished == ["A"]
    events = match.play("C", pick(match, "C", "K"))
    assert PlayerFinished("B", 2) in events
    assert not match.is_over
    match.pass_("Z")
    events = match.pass_("D")
    assert PlayerFinished("C", 3) in events
    assert_match_ended(match, events)
    assert match.ranking() == [
        Standing("A", "placed", 1),
        Standing("B", "placed", 2),
        Standing("C", "placed", 3),
        Standing("Z", "unplaced", None),
        Standing("D", "unplaced", None),
    ]


def test_five_players_do_not_end_after_two_finishes():
    hands = {"A": "K", "B": "K", "C": "K Q " + FILL, "D": "K Q " + FILL, "E": "K Q " + FILL}
    match, _ = build(hands, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    match.play("C", pick(match, "C", "K"))
    assert match.finished == ["A", "B"]
    assert not match.is_over
    assert match.turn == "D"


def test_match_ends_when_fewer_than_two_players_hold_cards():
    match, _ = build({p: "K Q " + FILL for p in "ABC"}, "A")
    events = match.leave("A")
    assert not match.is_over
    events = match.leave("B")
    assert_match_ended(match, events)
    assert match.ranking() == [
        Standing("C", "unplaced", None),
        Standing("B", "leaver", None),
        Standing("A", "leaver", None),
    ]


def test_ranking_orders_placed_then_unplaced_then_leavers_earliest_last():
    hands = {"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL, "D": "K Q " + FILL}
    match, _ = build(hands, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "Q"))
    assert match.finished == ["A"]
    match.leave("B")
    assert not match.is_over
    events = match.leave("C")
    assert_match_ended(match, events)
    assert match.ranking() == [
        Standing("A", "placed", 1),
        Standing("D", "unplaced", None),
        Standing("C", "leaver", None),
        Standing("B", "leaver", None),
    ]


def test_ranking_is_valid_before_match_ends():
    hands = {p: "K Q " + FILL for p in "BCDE"}
    hands["A"] = "K"
    match, _ = build(hands, "A", seats=list("ABCDE"))
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "Q"))
    match.leave("D")
    match.leave("E")
    assert not match.is_over
    assert match.ranking() == [
        Standing("A", "placed", 1),
        Standing("B", "unplaced", None),
        Standing("C", "unplaced", None),
        Standing("E", "leaver", None),
        Standing("D", "leaver", None),
    ]


def test_leavers_do_not_shrink_podium():
    hands = {p: "K Q " + FILL for p in "BCDE"}
    hands["A"] = "K"
    match, _ = build(hands, "A", seats=list("ABCDE"))
    match.leave("D")
    match.leave("E")
    assert match.podium_size == 3
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.play("B", pick(match, "B", "Q"))
    assert PlayerFinished("A", 1) in events
    assert not match.is_over


def test_pending_player_counts_as_holding_cards():
    match, _ = build({"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.leave("B")
    assert not match.is_over
    assert match.turn == "C"
    events = match.pass_("C")
    assert PlayerFinished("A", 1) in events
    assert_match_ended(match, events)
    assert match.ranking() == [
        Standing("A", "placed", 1),
        Standing("C", "unplaced", None),
        Standing("B", "leaver", None),
    ]


def test_pending_player_at_match_end_is_unplaced():
    match, _ = build({"A": "K", "B": "K Q " + FILL, "C": "K Q " + FILL}, "A")
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.leave("B")
    events = match.leave("C")
    assert_match_ended(match, events)
    assert match.finished == []
    assert match.ranking() == [
        Standing("A", "unplaced", None),
        Standing("C", "leaver", None),
        Standing("B", "leaver", None),
    ]


@pytest.mark.parametrize(
    "method,args",
    [
        ("call_play", ("B", None, Rank.QUEEN)),
        ("play", ("B", None)),
        ("pass_", ("B",)),
        ("challenge", ("B",)),
        ("timeout", ("B",)),
        ("leave", ("B",)),
        ("leave", ("C",)),
    ],
)
def test_actions_after_match_end_raise(method, args):
    match, _ = ended_three_player_match()
    resolved = tuple(pick(match, "B", "Q") if arg is None else arg for arg in args)
    assert_rejected(match, method, *resolved)
