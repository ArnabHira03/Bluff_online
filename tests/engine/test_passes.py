from bluff.engine import (
    Challenged,
    Passed,
    PileSetAside,
    PileTaken,
    Rank,
    RoundEnded,
    RoundStarted,
    TurnStarted,
)

from engine_helpers import FILL, assert_order, assert_rejected, build, hand_ids, of_type, pick, pile_ids


def three():
    match, _ = build({p: "K K Q * " + FILL for p in "ABC"}, "A")
    return match


def four():
    match, _ = build({p: "K K Q * " + FILL for p in "ABCD"}, "A")
    return match


def test_pass_emits_passed_not_timed_out():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    events = match.pass_("B")
    assert Passed("B", False) in events


def test_turn_returns_to_placer_without_challenge_right_after_everyone_passes():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    events = match.pass_("C")
    assert match.turn == "A"
    assert match.challenge_right is None
    assert match.last_placer == "A"
    assert TurnStarted("A") in events
    assert not of_type(events, RoundEnded)
    assert pile_ids(match)


def test_turn_returns_to_placer_who_is_not_the_lead():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.play("C", pick(match, "C", "Q"))
    match.pass_("D")
    match.pass_("A")
    assert match.turn == "B"
    match.pass_("B")
    assert match.turn == "C"
    assert match.challenge_right is None


def test_play_resets_the_pass_count():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    match.play("D", pick(match, "D", "K"))
    match.pass_("A")
    assert match.turn == "B"
    assert match.challenge_right == "B"
    match.pass_("B")
    match.pass_("C")
    assert match.turn == "D"
    assert match.challenge_right is None


def test_placer_plays_on_and_round_continues():
    match = three()
    first = pick(match, "A", "K")
    match.call_play("A", first, Rank.KING)
    match.pass_("B")
    match.pass_("C")
    second = pick(match, "A", "Q")
    events = match.play("A", second)
    assert not of_type(events, RoundEnded)
    assert pile_ids(match) == first + second
    assert match.round_rank == Rank.KING
    assert match.turn == "B"
    assert match.challenge_right == "B"
    assert match.last_placer == "A"


def test_challenge_after_placer_plays_on_targets_the_new_play():
    match = three()
    match.call_play("A", pick(match, "A", "Q"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    honest = pick(match, "A", "K")
    match.play("A", honest)
    challenged = of_type(match.challenge("B"), Challenged)[0]
    assert [card.id for card in challenged.cards] == honest
    assert challenged.success is False


def test_everyone_passes_loop_can_repeat():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    for spec in ("Q", "2"):
        match.pass_("B")
        match.pass_("C")
        assert match.turn == "A"
        assert match.challenge_right is None
        match.play("A", pick(match, "A", spec))
    assert len(match.pile) == 3


def test_placer_passes_and_pile_is_set_aside():
    match = three()
    first = pick(match, "A", "K Q")
    match.call_play("A", first, Rank.KING)
    match.pass_("B")
    match.pass_("C")
    sizes = {p: len(match.hands[p]) for p in "ABC"}
    events = match.pass_("A")
    assert PileSetAside(2) in events
    assert RoundEnded("all_passed") in events
    assert not of_type(events, PileTaken)
    assert not of_type(events, Challenged)
    assert {p: len(match.hands[p]) for p in "ABC"} == sizes
    assert all(not set(first) & hand_ids(match, p) for p in "ABC")
    assert match.pile == []
    assert match.round_rank is None
    assert_order(events, Passed, PileSetAside, RoundEnded, RoundStarted, TurnStarted)


def test_set_aside_count_is_whole_pile():
    match = four()
    match.call_play("A", pick(match, "A", "K Q"), Rank.KING)
    match.play("B", pick(match, "B", "K K *"))
    match.pass_("C")
    match.pass_("D")
    match.pass_("A")
    events = match.pass_("B")
    assert PileSetAside(5) in events


def test_next_lead_after_all_passed_is_left_of_previous_lead():
    match = four()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.play("C", pick(match, "C", "K"))
    match.pass_("D")
    match.pass_("A")
    match.pass_("B")
    events = match.pass_("C")
    assert match.lead == "B"
    assert match.turn == "B"
    assert RoundStarted("B") in events
    assert TurnStarted("B") in events


def test_new_round_requires_call_again():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    match.pass_("A")
    assert match.lead == "B"
    assert_rejected(match, "pass_", "B")
    assert_rejected(match, "play", "B", pick(match, "B", "K"))
    match.call_play("B", pick(match, "B", "Q"), Rank.QUEEN)
    assert match.round_rank == Rank.QUEEN
