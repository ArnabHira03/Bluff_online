from server_helpers import assert_silent, expect_close, recv, until_snapshot


def expect_rejected_connect(harness, code, token):
    ws = harness.open_socket(code, token)
    message = recv(ws)
    assert message == {"type": "error", "seq": None, "message": "invalid room or token"}
    expect_close(ws, 4001)


def test_unknown_room_is_rejected(harness):
    expect_rejected_connect(harness, "ZZZZ", "whatever")


def test_bad_token_is_rejected(harness):
    host = harness.create("Alice")
    expect_rejected_connect(harness, host.code, "not-a-token")


def test_empty_token_is_rejected(harness):
    host = harness.create("Alice")
    expect_rejected_connect(harness, host.code, "")


def test_token_from_another_room_is_rejected(harness):
    first = harness.create("Alice")
    second = harness.create("Bob")
    expect_rejected_connect(harness, second.code, first.token)


def test_player_id_is_not_a_token(harness):
    host = harness.create("Alice")
    expect_rejected_connect(harness, host.code, host.player_id)


def test_rejected_connect_sends_nothing_to_members(harness):
    host = harness.create("Alice")
    harness.connect(host)
    until_snapshot(host.ws)
    expect_rejected_connect(harness, host.code, "nope")
    assert_silent(host.ws)


def test_code_is_case_insensitive_on_socket(harness):
    host = harness.create("Alice")
    ws = harness.open_socket(host.code.lower(), host.token)
    host.ws = ws
    _, snapshot = until_snapshot(ws)
    assert snapshot["code"] == host.code
    assert snapshot["you"] == host.player_id


def test_connect_sends_snapshot_to_everyone(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    carol = harness.join(alice.code, "Carol")
    harness.connect(alice)
    _, first = until_snapshot(alice.ws)
    assert [m["connected"] for m in first["members"]] == [True, False, False]
    harness.connect(bob)
    _, alice_view = until_snapshot(alice.ws)
    _, bob_view = until_snapshot(bob.ws)
    assert [m["connected"] for m in alice_view["members"]] == [True, True, False]
    assert alice_view["you"] == alice.player_id
    assert bob_view["you"] == bob.player_id
    assert alice_view["members"] == bob_view["members"]
    harness.connect(carol)
    views = [until_snapshot(p.ws)[1] for p in (alice, bob, carol)]
    for view, player in zip(views, (alice, bob, carol)):
        assert view["you"] == player.player_id
        assert view["code"] == alice.code
        assert view["phase"] == "lobby"
        assert view["host"] == alice.player_id
        assert view["match"] is None
        assert view["settings"]["turn_timer"] in (None, 15, 30, 60)
        assert view["members"] == [
            {"player_id": alice.player_id, "nickname": "Alice", "connected": True},
            {"player_id": bob.player_id, "nickname": "Bob", "connected": True},
            {"player_id": carol.player_id, "nickname": "Carol", "connected": True},
        ]


def test_snapshot_has_exact_top_level_keys(harness):
    host = harness.create("Alice")
    harness.connect(host)
    _, snapshot = until_snapshot(host.ws)
    assert set(snapshot) == {"code", "phase", "host", "settings", "you", "members", "match"}
    assert set(snapshot["settings"]) == {"turn_timer"}


def test_disconnect_keeps_seat_and_notifies_others(harness):
    alice, bob, carol = harness.lobby(3)
    harness.disconnect(bob)
    for player in (alice, carol):
        _, view = until_snapshot(player.ws)
        assert [m["player_id"] for m in view["members"]] == [alice.player_id, bob.player_id, carol.player_id]
        assert [m["connected"] for m in view["members"]] == [True, False, True]
    assert harness.room(alice).host == alice.player_id


def test_reconnect_with_same_token_gets_latest_snapshot(harness):
    alice, bob, carol = harness.lobby(3)
    harness.disconnect(bob)
    until_snapshot(alice.ws)
    until_snapshot(carol.ws)
    alice.send({"type": "settings", "turn_timer": 30})
    until_snapshot(alice.ws)
    until_snapshot(carol.ws)
    harness.connect(bob)
    _, view = until_snapshot(bob.ws)
    assert view["settings"] == {"turn_timer": 30}
    assert [m["connected"] for m in view["members"]] == [True, True, True]
    for player in (alice, carol):
        _, other = until_snapshot(player.ws)
        assert [m["connected"] for m in other["members"]] == [True, True, True]


def test_second_socket_closes_old_one_with_4000(harness):
    alice, bob, carol = harness.lobby(3)
    old = bob.ws
    harness.connect(bob)
    expect_close(old, 4000)
    _, view = until_snapshot(bob.ws)
    assert view["you"] == bob.player_id
    assert [m["connected"] for m in view["members"]] == [True, True, True]
    for player in (alice, carol):
        until_snapshot(player.ws)
    old.close(1000)
    assert_silent(alice.ws)
    alice.send({"type": "settings", "turn_timer": 15})
    for player in (alice, bob, carol):
        _, view = until_snapshot(player.ws)
        assert [m["connected"] for m in view["members"]] == [True, True, True]


def test_new_socket_replacing_old_accepts_actions(harness):
    alice, bob, carol = harness.lobby(3)
    old = alice.ws
    for _ in range(4):
        alice.send({"type": "settings", "turn_timer": 60})
        for player in (alice, bob, carol):
            until_snapshot(player.ws)
    harness.connect(alice)
    expect_close(old, 4000)
    for player in (alice, bob, carol):
        until_snapshot(player.ws)
    alice.send({"type": "settings", "turn_timer": 15}, seq=1)
    for player in (alice, bob, carol):
        _, view = until_snapshot(player.ws)
        assert view["settings"] == {"turn_timer": 15}


def test_host_disconnect_passes_host_to_longest_connected(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    carol = harness.join(alice.code, "Carol")
    harness.connect_all([alice, carol, bob])
    harness.disconnect(alice)
    for player in (bob, carol):
        _, view = until_snapshot(player.ws)
        assert view["host"] == carol.player_id
    assert harness.room(alice).host == carol.player_id


def test_host_disconnect_with_nobody_connected_keeps_member(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    harness.connect(alice)
    until_snapshot(alice.ws)
    harness.disconnect(alice)
    room = harness.room(alice)
    assert room.host in (alice.player_id, bob.player_id)
    harness.connect(bob)
    _, view = until_snapshot(bob.ws)
    assert [m["player_id"] for m in view["members"]] == [alice.player_id, bob.player_id]
    assert [m["connected"] for m in view["members"]] == [False, True]


def test_non_host_disconnect_does_not_move_host(harness):
    alice, bob, carol = harness.lobby(3)
    harness.disconnect(carol)
    for player in (alice, bob):
        _, view = until_snapshot(player.ws)
        assert view["host"] == alice.player_id
