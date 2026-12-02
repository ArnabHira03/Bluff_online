import pytest

from server_helpers import assert_silent, expect_error, recv, until_snapshot


def test_duplicate_seq_is_ignored(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "settings", "turn_timer": 30}, seq=1)
    for player in (alice, bob, carol):
        _, view = until_snapshot(player.ws)
        assert view["settings"] == {"turn_timer": 30}
    alice.send({"type": "settings", "turn_timer": 60}, seq=1)
    alice.send({"type": "bogus"}, seq=2)
    expect_error(alice.ws, 2, "unknown action")
    assert_silent(bob.ws)
    assert_silent(carol.ws)
    assert_silent(alice.ws)


def test_lower_seq_is_ignored(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "settings", "turn_timer": 30}, seq=10)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    alice.send({"type": "settings", "turn_timer": 60}, seq=3)
    alice.send({"type": "bogus"}, seq=0)
    alice.send({"type": "bogus"}, seq=-5)
    alice.send({"type": "bogus"}, seq=11)
    expect_error(alice.ws, 11, "unknown action")
    assert_silent(alice.ws)
    assert_silent(bob.ws)


def test_ignored_message_produces_no_reply_even_when_invalid(harness):
    alice, bob, carol = harness.lobby(3)
    bob.send({"type": "start"}, seq=5)
    expect_error(bob.ws, 5, "not host")
    bob.send({"type": "start"}, seq=5)
    bob.send({"type": "kick", "player_id": alice.player_id}, seq=4)
    bob.send({"type": "bogus"}, seq=6)
    expect_error(bob.ws, 6, "unknown action")
    assert_silent(bob.ws)


def test_failed_message_moves_last_seq(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "bogus"}, seq=4)
    expect_error(alice.ws, 4, "unknown action")
    alice.send({"type": "settings", "turn_timer": 15}, seq=4)
    alice.send({"type": "bogus"}, seq=5)
    expect_error(alice.ws, 5, "unknown action")
    assert_silent(bob.ws)


def test_seq_is_per_connection(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "settings", "turn_timer": 15}, seq=50)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    bob.send({"type": "bogus"}, seq=1)
    expect_error(bob.ws, 1, "unknown action")


def test_seq_resets_on_new_connection(harness):
    alice, bob, carol = harness.lobby(3)
    bob.send({"type": "bogus"}, seq=50)
    expect_error(bob.ws, 50, "unknown action")
    harness.disconnect(bob)
    until_snapshot(alice.ws)
    until_snapshot(carol.ws)
    harness.connect(bob)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    bob.send({"type": "bogus"}, seq=1)
    expect_error(bob.ws, 1, "unknown action")


def test_seq_resets_for_host_on_replacing_socket(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "settings", "turn_timer": 15}, seq=50)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    harness.connect(alice)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    alice.send({"type": "settings", "turn_timer": 60}, seq=1)
    for player in (alice, bob, carol):
        _, view = until_snapshot(player.ws)
        assert view["settings"] == {"turn_timer": 60}


@pytest.mark.parametrize(
    "raw",
    [
        "not json",
        "{",
        "[1, 2, 3]",
        "42",
        '"start"',
        "null",
        '{"type": "start"}',
        '{"type": "start", "seq": "1"}',
        '{"type": "start", "seq": 1.5}',
        '{"type": "start", "seq": null}',
        '{"type": "start", "seq": [1]}',
    ],
)
def test_malformed_message_gets_error_with_null_seq(harness, raw):
    alice, bob, carol = harness.lobby(3)
    alice.send_text(raw)
    message = recv(alice.ws)
    assert message["type"] == "error"
    assert message["seq"] is None
    assert isinstance(message["message"], str)
    assert_silent(bob.ws)
    assert harness.room(alice).phase == "lobby"


def test_malformed_message_does_not_move_last_seq(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "bogus"}, seq=3)
    expect_error(alice.ws, 3, "unknown action")
    alice.send_text('{"type": "bogus", "seq": "9"}')
    expect_error(alice.ws, None)
    alice.send({"type": "bogus"}, seq=4)
    expect_error(alice.ws, 4, "unknown action")


def test_unknown_action(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "dance"}, seq=1)
    expect_error(alice.ws, 1, "unknown action")
    assert_silent(bob.ws)


@pytest.mark.parametrize(
    "payload",
    [
        {"type": "kick"},
        {"type": "kick", "player_id": 5},
        {"type": "kick", "player_id": None},
        {"type": "settings"},
        {"type": "settings", "turn_timer": "30"},
        {"type": "settings", "turn_timer": 45},
        {"type": "settings", "turn_timer": 0},
    ],
)
def test_invalid_lobby_message(harness, payload):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "settings", "turn_timer": 30}, seq=1)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    alice.send(payload, seq=2)
    expect_error(alice.ws, 2, "invalid message")
    assert_silent(bob.ws)
    assert_silent(carol.ws)
    alice.send({"type": "bogus"}, seq=3)
    expect_error(alice.ws, 3, "unknown action")
    harness.connect(carol)
    _, view = until_snapshot(carol.ws)
    assert view["settings"] == {"turn_timer": 30}
    assert [m["player_id"] for m in view["members"]] == [alice.player_id, bob.player_id, carol.player_id]


def test_type_missing_is_an_error(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send_raw({"seq": 1})
    message = recv(alice.ws)
    assert message["type"] == "error"
    assert message["message"] in ("invalid message", "unknown action")
    assert_silent(bob.ws)


def test_type_not_a_string_is_an_error(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send_raw({"type": 7, "seq": 1})
    message = recv(alice.ws)
    assert message["type"] == "error"
    assert message["message"] in ("invalid message", "unknown action")
    assert_silent(bob.ws)


def test_skip_review_always_errors(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "skip_review"}, seq=1)
    expect_error(alice.ws, 1, "nothing to review")
    harness.start([alice, bob, carol])
    match = harness.room(alice).match
    turn = harness.by_id([alice, bob, carol], match.turn)
    turn.send({"type": "skip_review"}, seq=turn.seq + 1)
    expect_error(turn.ws, turn.seq, "nothing to review")
    assert_silent(alice.ws if turn is not alice else bob.ws)
