from bluff.engine import Rank, Stats

from engine_helpers import FILL, build, pick


def three(a_hand="K Q 7 * " + FILL):
    match, _ = build({"A": a_hand, "B": "K Q 7 * " + FILL, "C": "K Q 7 * " + FILL}, "A")
    return match


def counters(match):
    return {player: Stats(**vars(stats)) for player, stats in match.stats.items()}


def test_stats_start_at_zero_for_every_seat():
    match = three()
    assert counters(match) == {p: Stats(0, 0, 0) for p in "ABC"}


def test_successful_challenge_counts_for_challenger_and_placer():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.challenge("B")
    assert match.stats["B"].successful_challenges == 1
    assert match.stats["A"].caught_bluffing == 1
    assert match.stats["A"].bluffs_got_away == 0
    assert match.stats["C"] == Stats(0, 0, 0)
    assert match.stats["B"].caught_bluffing == 0
    assert match.stats["A"].successful_challenges == 0


def test_failed_challenge_changes_no_counters():
    match = three()
    match.call_play("A", pick(match, "A", "K *"), Rank.KING)
    match.challenge("B")
    assert counters(match) == {p: Stats(0, 0, 0) for p in "ABC"}


def test_bluff_got_away_when_covered_by_another_player():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    assert match.stats["A"].bluffs_got_away == 1
    assert match.stats["B"].bluffs_got_away == 0


def test_true_play_covered_is_not_a_bluff_got_away():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.play("B", pick(match, "B", "*"))
    match.play("C", pick(match, "C", "K"))
    assert all(match.stats[p].bluffs_got_away == 0 for p in "ABC")


def test_bluff_got_away_when_same_player_covers_after_everyone_passed():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    assert match.stats["A"].bluffs_got_away == 0
    match.play("A", pick(match, "A", "K"))
    assert match.stats["A"].bluffs_got_away == 1
    match.pass_("B")
    match.pass_("C")
    match.pass_("A")
    assert match.stats["A"].bluffs_got_away == 1


def test_bluff_got_away_when_set_aside_as_latest_play():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    match.pass_("A")
    assert match.stats["A"].bluffs_got_away == 1
    assert match.stats["B"].bluffs_got_away == 0


def test_true_play_set_aside_is_not_a_bluff_got_away():
    match = three()
    match.call_play("A", pick(match, "A", "K"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    match.pass_("A")
    assert match.stats["A"].bluffs_got_away == 0


def test_bluff_got_away_counted_once_when_covered_repeatedly_and_set_aside():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    match.play("C", pick(match, "C", "K"))
    match.play("A", pick(match, "A", "K"))
    match.pass_("B")
    match.pass_("C")
    match.pass_("A")
    assert match.stats["A"].bluffs_got_away == 1
    assert match.stats["B"].bluffs_got_away == 0
    assert match.stats["C"].bluffs_got_away == 0


def test_covered_bluff_stays_counted_when_later_play_is_caught():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.play("B", pick(match, "B", "Q"))
    match.challenge("C")
    assert match.stats["A"].bluffs_got_away == 1
    assert match.stats["A"].caught_bluffing == 0
    assert match.stats["B"].caught_bluffing == 1
    assert match.stats["B"].bluffs_got_away == 0
    assert match.stats["C"].successful_challenges == 1


def test_bluffed_last_cards_set_aside_count_as_got_away():
    hands = {"A": "7", "B": "K Q " + FILL, "C": "K Q " + FILL, "D": "K Q " + FILL}
    match, _ = build(hands, "A")
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.pass_("B")
    match.pass_("C")
    match.pass_("D")
    assert match.finished == ["A"]
    assert match.stats["A"].bluffs_got_away == 1


def test_bluff_with_jokers_and_wrong_card_counts_as_false():
    match = three()
    match.call_play("A", pick(match, "A", "* 7"), Rank.KING)
    match.play("B", pick(match, "B", "K"))
    assert match.stats["A"].bluffs_got_away == 1


def test_counters_accumulate_across_rounds():
    match = three()
    match.call_play("A", pick(match, "A", "7"), Rank.KING)
    match.challenge("B")
    match.call_play("B", pick(match, "B", "7"), Rank.QUEEN)
    match.challenge("C")
    match.call_play("C", pick(match, "C", "7"), Rank.ACE)
    match.pass_("A")
    match.challenge("B")
    assert match.stats["B"].successful_challenges == 2
    assert match.stats["C"].successful_challenges == 1
    assert match.stats["A"].caught_bluffing == 1
    assert match.stats["B"].caught_bluffing == 1
    assert match.stats["C"].caught_bluffing == 1
