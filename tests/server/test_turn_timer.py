import pytest

from server_helpers import (
    assert_silent,
    expect_close,
    match_state,
    of_type,
    pause_of,
    true_call,
)


def seat_of(view, player_id):
    return next(seat for seat in view["match"]["seats"] if seat["player_id"] == player_id)


def connected(players):
    return [player for player in players if player.ws is not None]


def timed_start(harness, count, seconds):
    players = harness.lobby(count)
    harness.set_timer(players, seconds)
    match, result = harness.start(players)
    return players, match, result


def assert_timer(result, players, expected):
    for player in connected(players):
        value = result[player.player_id][1]["match"]["turn_ends_in"]
        if expected is None:
            assert value is None
        else:
            assert value == pytest.approx(expected)


def test_timer_off_never_times_out(harness):
    players, match, result = harness.started(3)
    assert_timer(result, players, None)
    before = match_state(match)
    for _ in range(3):
        harness.advance(10000.0)
    for player in players:
        assert_silent(player.ws, 0.1)
    assert match_state(match) == before


@pytest.mark.parametrize("seconds", [15, 30, 60])
def test_turn_ends_in_from_start(harness, seconds):
    players, match, result = timed_start(harness, 4, seconds)
    assert_timer(result, players, seconds)
    turn = harness.by_id(players, match.turn)
    away = next(p for p in players if p is not turn)
    harness.clock.advance(4.0)
    harness.disconnect(away)
    result = harness.collect(connected(players))
    assert_timer(result, players, seconds - 4.0)


@pytest.mark.parametrize("seconds", [15, 30])
def test_lead_timeout_plays_one_card_called_true(harness, seconds):
    players, match, _ = timed_start(harness, 3, seconds)
    lead = harness.by_id(players, match.turn)
    hand_before = list(match.hands[lead.player_id])
    harness.advance(seconds - 0.1)
    for player in players:
        assert_silent(player.ws, 0.1)
    harness.advance(0.1)
    result = harness.collect(players)
    assert len(match.pile) == 1
    played = match.cards[match.pile[0].card_ids[0]]
    assert played in hand_before
    assert match.round_rank == played.rank
    nxt = match.turn
    assert nxt != lead.player_id
    for player in players:
        events, view = result[player.player_id]
        snap = view["match"]
        assert snap["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": True}
        ]
        assert snap["pile_count"] == 1
        assert snap["round_rank"] == played.rank.value
        assert snap["turn"] == nxt
        assert snap["turn_ends_in"] == pytest.approx(seconds)
        assert seat_of(view, lead.player_id)["card_count"] == len(hand_before) - 1
        assert of_type(events, "turn_toast") == ([{"type": "turn_toast"}] if player.player_id == nxt else [])


def test_non_lead_timeout_is_timed_out_pass(harness):
    players, match, _ = timed_start(harness, 3, 15)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, lead.player_id)
    harness.clock.advance(10.0)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    result = harness.collect(players)
    assert_timer(result, players, 15)
    second = match.turn
    harness.advance(14.9)
    for player in players:
        assert_silent(player.ws, 0.1)
    harness.advance(0.1)
    result = harness.collect(players)
    for player in players:
        snap = result[player.player_id][1]["match"]
        assert snap["claim_log"][-1] == {
            "player": second,
            "kind": "pass",
            "count": None,
            "call": False,
            "timed_out": True,
        }
        assert snap["turn"] == match.turn
        assert snap["turn"] != second
        assert snap["turn_ends_in"] == pytest.approx(15)


def test_new_turn_restarts_deadline(harness):
    players, match, _ = timed_start(harness, 3, 30)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, lead.player_id)
    harness.clock.advance(25.0)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    second = harness.by_id(players, match.turn)
    harness.advance(20.0)
    for player in players:
        assert_silent(player.ws, 0.1)
    second.send({"type": "pass"})
    result = harness.collect(players)
    assert_timer(result, players, 30)
    harness.advance(29.0)
    for player in players:
        assert_silent(player.ws, 0.1)
    third = match.turn
    harness.advance(1.0)
    result = harness.collect(players)
    assert result[players[0].player_id][1]["match"]["claim_log"][-1]["player"] == third
    assert result[players[0].player_id][1]["match"]["claim_log"][-1]["timed_out"] is True


def test_same_player_again_restarts_deadline(harness):
    players, match, _ = timed_start(harness, 3, 15)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    for _ in range(2):
        harness.clock.advance(5.0)
        harness.by_id(players, match.turn).send({"type": "pass"})
        result = harness.collect(players)
    assert match.turn == lead.player_id
    assert_timer(result, players, 15)
    harness.clock.advance(10.0)
    lead.send({"type": "play", "card_ids": [match.hands[lead.player_id][0].id]})
    result = harness.collect(players)
    assert_timer(result, players, 15)


def test_timer_paused_during_pause_and_full_after(harness):
    players, match, _ = timed_start(harness, 3, 15)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    challenger = harness.by_id(players, match.turn)
    harness.clock.advance(14.0)
    challenger.send({"type": "challenge"})
    result = harness.collect(players)
    assert_timer(result, players, None)
    harness.advance(harness.reveal_seconds)
    result = harness.collect(players)
    assert pause_of(result[challenger.player_id][1])["kind"] == "review"
    assert_timer(result, players, None)
    harness.advance(harness.review_seconds - 0.5)
    for player in players:
        assert_silent(player.ws, 0.1)
    harness.advance(0.5)
    result = harness.collect(players)
    new_lead = match.turn
    for player in players:
        assert pause_of(result[player.player_id][1]) is None
    assert_timer(result, players, 15)
    assert match.pile == []
    harness.advance(14.9)
    for player in players:
        assert_silent(player.ws, 0.1)
    harness.advance(0.1)
    result = harness.collect(players)
    assert result[players[0].player_id][1]["match"]["claim_log"] == [
        {"player": new_lead, "kind": "play", "count": 1, "call": True, "timed_out": True}
    ]


def test_timer_after_skip_review_is_full(harness):
    players, match, _ = timed_start(harness, 3, 30)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    challenger = harness.by_id(players, match.turn)
    challenger.send({"type": "challenge"})
    harness.collect(players)
    harness.advance(harness.reveal_seconds)
    harness.collect(players)
    harness.clock.advance(4.0)
    challenger.send({"type": "skip_review"})
    result = harness.collect(players)
    assert_timer(result, players, 30)


def test_timer_keeps_running_while_turn_holder_disconnected(harness):
    players, match, _ = timed_start(harness, 3, 15)
    lead = harness.by_id(players, match.turn)
    harness.clock.advance(5.0)
    harness.disconnect(lead)
    rest = connected(players)
    result = harness.collect(rest)
    assert_timer(result, players, 10)
    harness.advance(10.0)
    result = harness.collect(rest)
    for player in rest:
        snap = result[player.player_id][1]["match"]
        assert snap["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": True}
        ]
        assert snap["turn_ends_in"] == pytest.approx(15)
    assert match.turn != lead.player_id


def test_reconnect_mid_turn_keeps_hand_and_timer(harness):
    players, match, result = timed_start(harness, 3, 30)
    turn = harness.by_id(players, match.turn)
    hand = result[turn.player_id][1]["match"]["hand"]
    harness.clock.advance(5.0)
    harness.disconnect(turn)
    harness.collect(connected(players))
    harness.clock.advance(5.0)
    harness.tick()
    harness.connect(turn)
    result = harness.collect(players)
    view = result[turn.player_id][1]
    assert view["match"]["hand"] == hand
    assert view["match"]["turn"] == turn.player_id
    assert view["match"]["turn_ends_in"] == pytest.approx(20)
    assert of_type(result[turn.player_id][0], "turn_toast") == []
    assert_timer(result, players, 20)


def test_timeouts_can_end_the_match(harness):
    players, match, _ = timed_start(harness, 3, 15)
    match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    lead, second, third = order
    room = harness.room(players[0])
    harness.advance(15.0)
    result = harness.collect(players)
    assert match.pending == lead.player_id
    assert_timer(result, players, 15)
    harness.advance(15.0)
    harness.collect(players)
    assert match.turn == third.player_id
    harness.advance(15.0)
    result = harness.collect(players)
    assert match.is_over
    assert room.phase == "results"
    for player in players:
        events, view = result[player.player_id]
        assert view["phase"] == "results"
        assert view["match"]["is_over"] is True
        assert view["match"]["turn_ends_in"] is None
        assert pause_of(view) is None
        assert of_type(events, "turn_toast") == []
        assert view["match"]["ranking"][0]["player_id"] == lead.player_id
    harness.advance(100.0)
    for player in players:
        assert_silent(player.ws, 0.1)


def test_rematch_and_start_reset_timer(harness):
    players, match, _ = timed_start(harness, 3, 15)
    match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    for _ in range(3):
        harness.advance(15.0)
        harness.collect(players)
    assert harness.room(players[0]).phase == "results"
    players[0].send({"type": "rematch"})
    result = harness.collect(players)
    for player in players:
        assert result[player.player_id][1]["match"] is None
    harness.advance(1000.0)
    for player in players:
        assert_silent(player.ws, 0.1)
    _, result = harness.start(players)
    assert_timer(result, players, 15)
    for player in players:
        assert pause_of(result[player.player_id][1]) is None


def test_kick_disconnected_turn_holder_during_timer(harness):
    players, match, _ = timed_start(harness, 4, 30)
    host = players[0]
    target = harness.by_id(players, match.turn)
    if target is host:
        card_ids, rank = true_call(match, host.player_id)
        host.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
        harness.collect(players)
        target = harness.by_id(players, match.turn)
    harness.clock.advance(10.0)
    harness.disconnect(target)
    rest = connected(players)
    result = harness.collect(rest)
    assert_timer(result, players, 20)
    harness.clock.advance(5.0)
    host.send({"type": "kick", "player_id": target.player_id})
    result = harness.collect(rest)
    new_turn = match.turn
    assert new_turn != target.player_id
    assert target.player_id in match.leavers
    for player in rest:
        events, view = result[player.player_id]
        assert seat_of(view, target.player_id)["status"] == "leaver"
        assert view["match"]["turn"] == new_turn
        assert view["match"]["turn_ends_in"] == pytest.approx(30)
        assert of_type(events, "turn_toast") == ([{"type": "turn_toast"}] if player.player_id == new_turn else [])
    harness.advance(29.9)
    for player in rest:
        assert_silent(player.ws, 0.1)


def test_leave_by_turn_holder_restarts_timer_for_next(harness):
    players, match, _ = timed_start(harness, 4, 15)
    leaver = harness.by_id(players, match.turn)
    harness.clock.advance(12.0)
    leaver.send({"type": "leave"})
    expect_close(leaver.ws, 1000)
    leaver.ws = None
    result = harness.collect(connected(players))
    assert_timer(result, players, 15)


def test_timer_null_when_disconnected_member_views_results(harness):
    players, match, _ = timed_start(harness, 3, 15)
    harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    for _ in range(3):
        harness.advance(15.0)
        harness.collect(players)
    harness.disconnect(players[1])
    harness.collect(connected(players))
    harness.connect(players[1])
    result = harness.collect(players)
    assert_timer(result, players, None)
