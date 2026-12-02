import random

import pytest
from fastapi.testclient import TestClient

from bluff.server import RoomManager, create_app

from server_helpers import (
    Harness,
    assert_silent,
    card_json,
    expect_close,
    expect_error,
    match_state,
    of_type,
    pause_of,
    bluff_call,
    true_call,
    until_snapshot,
    until_view,
)

REVEAL = 2.0
REVIEW = 8.0
WAIT = "wait for the next round"


@pytest.fixture
def manager(clock):
    return RoomManager(clock=clock, rng=random.Random(2024), reveal_seconds=REVEAL, review_seconds=REVIEW)


@pytest.fixture
def client(manager):
    with TestClient(create_app(manager)) as test_client:
        yield test_client


@pytest.fixture
def harness(client, manager, clock):
    helper = Harness(client, manager, clock, reveal_seconds=REVEAL, review_seconds=REVIEW)
    yield helper
    helper.close_all()


def seat_of(view, player_id):
    return next(seat for seat in view["match"]["seats"] if seat["player_id"] == player_id)


def connected(players):
    return [player for player in players if player.ws is not None]


def failed_challenge(harness, count=3):
    players, match, _ = harness.started(count)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, lead.player_id)
    played = [card_json(match.cards[i]) for i in card_ids]
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    challenger = harness.by_id(players, match.turn)
    challenger.send({"type": "challenge"})
    result = harness.collect(players)
    reveal = {
        "challenger": challenger.player_id,
        "placer": lead.player_id,
        "cards": played,
        "success": False,
        "pile_taker": challenger.player_id,
    }
    return players, match, lead, challenger, reveal, result


def to_review(harness, players):
    harness.advance(REVEAL)
    return harness.collect(connected(players))


def assert_pause_ended(harness, players, match, result):
    new_turn = match.turn
    for player in connected(players):
        events, view = result[player.player_id]
        assert pause_of(view) is None
        assert view["match"]["claim_log"] == []
        assert view["match"]["turn"] == new_turn
        assert of_type(events, "pile_review") == []
        assert of_type(events, "turn_toast") == ([{"type": "turn_toast"}] if player.player_id == new_turn else [])


def test_challenge_enters_reveal_stage(harness):
    players, match, lead, challenger, reveal, result = failed_challenge(harness)
    room = harness.room(players[0])
    for player in players:
        events, view = result[player.player_id]
        assert events == [dict(reveal, type="reveal")]
        assert view["phase"] == "playing"
        snap = view["match"]
        assert snap["pause"] == {
            "kind": "reveal",
            "ends_in": pytest.approx(REVEAL),
            "reveal": reveal,
            "reviewer": None,
            "review_cards": None,
        }
        assert snap["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": False}
        ]
        assert snap["pile_count"] == 0
        assert snap["turn_ends_in"] is None
        assert snap["is_over"] is False
    assert room.phase == "playing"


def test_reveal_ends_in_counts_down(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    away = next(p for p in players if p is not lead and p is not challenger)
    harness.clock.advance(0.5)
    harness.disconnect(away)
    rest = connected(players)
    result = harness.collect(rest)
    for player in rest:
        pause = pause_of(result[player.player_id][1])
        assert pause["kind"] == "reveal"
        assert pause["ends_in"] == pytest.approx(REVEAL - 0.5)
        assert pause["reveal"] == reveal


def test_reveal_holds_until_deadline(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    harness.advance(REVEAL - 0.1)
    for player in players:
        assert_silent(player.ws, 0.1)
    harness.advance(0.1)
    result = harness.collect(players)
    for player in players:
        assert pause_of(result[player.player_id][1])["kind"] == "review"


def test_review_stage_goes_only_to_taker(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    pile = reveal["cards"]
    result = to_review(harness, players)
    for player in players:
        events, view = result[player.player_id]
        pause = pause_of(view)
        assert pause["kind"] == "review"
        assert pause["ends_in"] == pytest.approx(REVIEW)
        assert pause["reveal"] == reveal
        assert pause["reviewer"] == challenger.player_id
        assert view["match"]["turn_ends_in"] is None
        assert of_type(events, "turn_toast") == []
        if player is challenger:
            assert events == [{"type": "pile_review", "cards": pile}]
            assert pause["review_cards"] == pile
        else:
            assert events == []
            assert pause["review_cards"] is None
        assert view["match"]["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": False}
        ]


def test_review_cards_in_play_order(harness):
    players, match, _ = harness.started(3)
    lead = harness.by_id(players, match.turn)
    first_ids, rank = bluff_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": first_ids, "rank": rank})
    harness.collect(players)
    second = harness.by_id(players, match.turn)
    second_cards = [c for c in match.hands[second.player_id] if c.rank is not None and c.rank.value != rank][:2]
    second.send({"type": "play", "card_ids": [c.id for c in second_cards]})
    harness.collect(players)
    third = harness.by_id(players, match.turn)
    third.send({"type": "challenge"})
    harness.collect(players)
    pile = [card_json(match.cards[first_ids[0]])] + [card_json(c) for c in second_cards]
    result = to_review(harness, players)
    events, view = result[second.player_id]
    assert events == [{"type": "pile_review", "cards": pile}]
    assert pause_of(view)["review_cards"] == pile
    assert pause_of(view)["reviewer"] == second.player_id


def test_skip_review_ends_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    to_review(harness, players)
    challenger.send({"type": "skip_review"})
    result = harness.collect(players)
    assert_pause_ended(harness, players, match, result)
    for player in players:
        assert_silent(player.ws, 0.1)


def test_review_times_out(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    to_review(harness, players)
    harness.advance(REVIEW - 0.1)
    for player in players:
        assert_silent(player.ws, 0.1)
    harness.advance(0.1)
    result = harness.collect(players)
    assert_pause_ended(harness, players, match, result)


def test_skip_review_by_others_errors(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    seq = challenger.send({"type": "skip_review"})
    expect_error(challenger.ws, seq, "nothing to review")
    for player in players:
        assert_silent(player.ws, 0.1)
    to_review(harness, players)
    for player in players:
        if player is challenger:
            continue
        seq = player.send({"type": "skip_review"})
        expect_error(player.ws, seq, "nothing to review")
        for other in players:
            assert_silent(other.ws, 0.1)
    challenger.send({"type": "skip_review"})
    harness.collect(players)
    seq = challenger.send({"type": "skip_review"})
    expect_error(challenger.ws, seq, "nothing to review")


@pytest.mark.parametrize("stage", ["reveal", "review"])
@pytest.mark.parametrize("kind", ["call_play", "play", "pass", "challenge"])
def test_game_actions_rejected_during_pause(harness, stage, kind):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    if stage == "review":
        to_review(harness, players)
    for sender in players:
        own = match.hands[sender.player_id][0].id
        payload = {
            "call_play": {"type": "call_play", "card_ids": [own], "rank": "2"},
            "play": {"type": "play", "card_ids": [own]},
            "pass": {"type": "pass"},
            "challenge": {"type": "challenge"},
        }[kind]
        before = match_state(match)
        seq = sender.send(payload)
        expect_error(sender.ws, seq, WAIT)
        for player in players:
            assert_silent(player.ws, 0.05)
        assert match_state(match) == before


def test_field_validation_precedes_pause_check(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    turn = harness.by_id(players, match.turn)
    seq = turn.send({"type": "call_play", "card_ids": "x", "rank": "2"})
    expect_error(turn.ws, seq, "invalid message")
    seq = turn.send({"type": "play"})
    expect_error(turn.ws, seq, "invalid message")


def test_actions_allowed_after_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    to_review(harness, players)
    challenger.send({"type": "skip_review"})
    harness.collect(players)
    turn = harness.by_id(players, match.turn)
    card_ids, rank = true_call(match, turn.player_id)
    turn.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    result = harness.collect(players)
    for player in players:
        assert result[player.player_id][1]["match"]["claim_log"] == [
            {"player": turn.player_id, "kind": "play", "count": len(card_ids), "call": True, "timed_out": False}
        ]


def test_pile_set_aside_has_no_review(harness):
    players, match, _ = harness.started(4)
    lead = harness.by_id(players, match.turn)
    card_ids, rank = bluff_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    challenger = harness.by_id(players, match.turn)
    lead.send({"type": "leave"})
    expect_close(lead.ws, 1000)
    lead.ws = None
    rest = connected(players)
    harness.collect(rest)
    challenger.send({"type": "challenge"})
    result = harness.collect(rest)
    for player in rest:
        events, view = result[player.player_id]
        assert of_type(events, "reveal")[0]["pile_taker"] is None
        assert of_type(events, "turn_toast") == []
        pause = pause_of(view)
        assert pause["kind"] == "reveal"
        assert pause["reveal"]["pile_taker"] is None
        assert pause["reveal"]["success"] is True
    harness.advance(REVEAL)
    result = harness.collect(rest)
    assert_pause_ended(harness, rest, match, result)


def rig_last_card_challenge(harness):
    players, match, _ = harness.started(3)
    match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    lead, second, third = order
    lead.send({"type": "call_play", "card_ids": [match.hands[lead.player_id][0].id], "rank": "K"})
    harness.collect(players)
    assert match.turn == second.player_id
    return players, match, lead, second, third


def test_challenge_that_ends_match_shows_reveal_then_results(harness):
    players, match, lead, second, third = rig_last_card_challenge(harness)
    room = harness.room(players[0])
    second.send({"type": "challenge"})
    result = harness.collect(players)
    assert match.is_over
    assert room.phase == "playing"
    for player in players:
        events, view = result[player.player_id]
        assert of_type(events, "reveal")[0]["pile_taker"] == second.player_id
        assert of_type(events, "turn_toast") == []
        assert view["phase"] == "playing"
        assert view["match"]["is_over"] is True
        assert view["match"]["turn_ends_in"] is None
        pause = pause_of(view)
        assert pause["kind"] == "reveal"
        assert pause["reveal"]["success"] is False
        assert pause["reviewer"] is None
        assert pause["review_cards"] is None
    harness.advance(REVEAL)
    result = harness.collect(players)
    assert room.phase == "results"
    for player in players:
        events, view = result[player.player_id]
        assert events == []
        assert view["phase"] == "results"
        assert pause_of(view) is None
        assert view["match"]["ranking"][0] == {
            "player_id": lead.player_id,
            "nickname": lead.nickname,
            "result": "placed",
            "place": 1,
        }
    harness.advance(REVIEW)
    for player in players:
        assert_silent(player.ws, 0.1)


def test_rematch_after_challenge_ending_match_has_no_pause(harness):
    players, match, lead, second, third = rig_last_card_challenge(harness)
    second.send({"type": "challenge"})
    harness.collect(players)
    harness.advance(REVEAL)
    harness.collect(players)
    players[0].send({"type": "rematch"})
    harness.collect(players)
    _, result = harness.start(players)
    for player in players:
        assert pause_of(result[player.player_id][1]) is None


def test_review_skipped_when_taker_disconnected(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    harness.disconnect(challenger)
    rest = connected(players)
    result = harness.collect(rest)
    for player in rest:
        assert pause_of(result[player.player_id][1])["kind"] == "reveal"
    harness.advance(REVEAL)
    result = harness.collect(rest)
    assert_pause_ended(harness, rest, match, result)


def test_review_skipped_when_taker_left_during_reveal(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    turn_before = match.turn
    challenger.send({"type": "leave"})
    expect_close(challenger.ws, 1000)
    challenger.ws = None
    rest = connected(players)
    result = harness.collect(rest)
    if turn_before == challenger.player_id:
        assert match.turn != challenger.player_id
    for player in rest:
        events, view = result[player.player_id]
        assert pause_of(view)["kind"] == "reveal"
        assert of_type(events, "turn_toast") == []
        assert view["match"]["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": False}
        ]
        assert view["match"]["turn"] == match.turn
    harness.advance(REVEAL)
    result = harness.collect(rest)
    assert_pause_ended(harness, rest, match, result)


def test_reviewer_disconnect_ends_review(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    to_review(harness, players)
    harness.disconnect(challenger)
    rest = connected(players)
    new_turn = match.turn
    for player in rest:
        events, view = until_view(player.ws, lambda v: pause_of(v) is None)
        assert view["match"]["claim_log"] == []
        assert seat_of(view, challenger.player_id)["connected"] is False
        assert of_type(events, "turn_toast") == ([{"type": "turn_toast"}] if player.player_id == new_turn else [])
    for player in rest:
        assert_silent(player.ws, 0.1)
    harness.advance(REVIEW)
    for player in rest:
        assert_silent(player.ws, 0.1)


def test_reviewer_leave_ends_review(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    to_review(harness, players)
    challenger.send({"type": "leave"})
    seen = expect_close(challenger.ws, 1000)
    assert of_type(seen, "error") == []
    challenger.ws = None
    rest = connected(players)
    assert not match.is_over
    new_turn = match.turn
    for player in rest:
        events, view = until_view(player.ws, lambda v: pause_of(v) is None)
        assert view["match"]["claim_log"] == []
        assert seat_of(view, challenger.player_id)["status"] == "leaver"
        assert of_type(events, "turn_toast") == ([{"type": "turn_toast"}] if player.player_id == new_turn else [])
    harness.advance(REVIEW)
    for player in rest:
        assert_silent(player.ws, 0.1)


def test_reviewer_disconnect_then_kick(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    to_review(harness, players)
    harness.disconnect(challenger)
    rest = connected(players)
    for player in rest:
        until_view(player.ws, lambda v: pause_of(v) is None)
    host = harness.by_id(players, harness.room(players[0]).host)
    assert host is not challenger
    host.send({"type": "kick", "player_id": challenger.player_id})
    result = harness.collect(rest)
    for player in rest:
        view = result[player.player_id][1]
        assert pause_of(view) is None
        assert seat_of(view, challenger.player_id)["status"] == "leaver"


def test_kick_other_player_during_review_keeps_review(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    host = players[0]
    target = next(p for p in players if p is not host and p is not challenger)
    to_review(harness, players)
    harness.disconnect(target)
    rest = connected(players)
    for player in rest:
        _, view = until_snapshot(player.ws)
        assert pause_of(view)["kind"] == "review"
    host.send({"type": "kick", "player_id": target.player_id})
    result = harness.collect(rest)
    for player in rest:
        events, view = result[player.player_id]
        assert of_type(events, "turn_toast") == []
        pause = pause_of(view)
        assert pause["kind"] == "review"
        assert pause["reviewer"] == challenger.player_id
        assert seat_of(view, target.player_id)["status"] == "leaver"
        assert (pause["review_cards"] is not None) == (player is challenger)


def test_leave_during_reveal_keeps_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    leaver = next(p for p in players if p is not lead and p is not challenger)
    leaver.send({"type": "leave"})
    expect_close(leaver.ws, 1000)
    leaver.ws = None
    rest = connected(players)
    result = harness.collect(rest)
    for player in rest:
        events, view = result[player.player_id]
        assert of_type(events, "turn_toast") == []
        assert pause_of(view)["kind"] == "reveal"
    result = to_review(harness, rest)
    for player in rest:
        assert pause_of(result[player.player_id][1])["reviewer"] == challenger.player_id


def test_leaves_ending_match_during_reveal_drop_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    room = harness.room(players[0])
    stayer = players[0]
    leavers = [p for p in players if p is not stayer]
    leavers[0].send({"type": "leave"})
    expect_close(leavers[0].ws, 1000)
    leavers[0].ws = None
    harness.collect(connected(players))
    leavers[1].send({"type": "leave"})
    expect_close(leavers[1].ws, 1000)
    leavers[1].ws = None
    events, view = until_snapshot(stayer.ws)
    assert match.is_over
    assert room.phase == "results"
    assert view["phase"] == "results"
    assert pause_of(view) is None
    assert of_type(events, "turn_toast") == []
    harness.advance(REVEAL + REVIEW)
    assert_silent(stayer.ws, 0.1)


def test_reconnect_during_reveal_gets_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    away = next(p for p in players if p is not lead and p is not challenger)
    harness.disconnect(away)
    harness.collect(connected(players))
    harness.clock.advance(1.0)
    harness.connect(away)
    result = harness.collect(players)
    pause = pause_of(result[away.player_id][1])
    assert pause == {
        "kind": "reveal",
        "ends_in": pytest.approx(REVEAL - 1.0),
        "reveal": reveal,
        "reviewer": None,
        "review_cards": None,
    }
    assert of_type(result[away.player_id][0], "turn_toast") == []


def test_reconnect_during_review_gets_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness, 4)
    away = next(p for p in players if p is not lead and p is not challenger)
    to_review(harness, players)
    harness.disconnect(away)
    harness.collect(connected(players))
    harness.clock.advance(3.0)
    harness.connect(away)
    result = harness.collect(players)
    pause = pause_of(result[away.player_id][1])
    assert pause["kind"] == "review"
    assert pause["reviewer"] == challenger.player_id
    assert pause["review_cards"] is None
    assert pause["ends_in"] == pytest.approx(REVIEW - 3.0)
    assert pause_of(result[challenger.player_id][1])["review_cards"] == reveal["cards"]


def test_reviewer_replaced_socket_sees_review_again(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    to_review(harness, players)
    harness.clock.advance(2.0)
    old = challenger.ws
    harness.connect(challenger)
    seen = expect_close(old, 4000)
    assert of_type(seen, "error") == []
    events, view = until_snapshot(challenger.ws)
    pause = pause_of(view)
    assert pause["kind"] == "review"
    assert pause["reviewer"] == challenger.player_id
    assert pause["review_cards"] == reveal["cards"]
    assert pause["ends_in"] == pytest.approx(REVIEW - 2.0)
    assert seat_of(view, challenger.player_id)["connected"] is True
    for player in players:
        if player is not challenger:
            assert pause_of(until_snapshot(player.ws)[1])["kind"] == "review"
    challenger.send({"type": "skip_review"})
    result = harness.collect(players)
    assert_pause_ended(harness, players, match, result)


def test_replaced_socket_during_reveal_keeps_pause(harness):
    players, match, lead, challenger, reveal, _ = failed_challenge(harness)
    other = next(p for p in players if p is not challenger)
    old = other.ws
    harness.connect(other)
    expect_close(old, 4000)
    _, view = until_snapshot(other.ws)
    assert pause_of(view)["kind"] == "reveal"
    assert pause_of(view)["reveal"] == reveal
    for player in players:
        if player is not other:
            until_snapshot(player.ws)
    result = to_review(harness, players)
    assert pause_of(result[challenger.player_id][1])["review_cards"] == reveal["cards"]


def test_tick_with_no_rooms_and_lobby_is_quiet(harness):
    harness.advance(1000.0)
    players = harness.lobby(3)
    harness.advance(1000.0)
    for player in players:
        assert_silent(player.ws, 0.1)
