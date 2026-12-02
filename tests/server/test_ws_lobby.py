import pytest

from server_helpers import (
    assert_silent,
    expect_close,
    expect_error,
    of_type,
    recv,
    sorted_hand_json,
    until_snapshot,
)


def member_ids(view):
    return [member["player_id"] for member in view["members"]]


def refresh(harness, player):
    old = player.ws
    harness.connect(player)
    expect_close(old, 4000)
    return until_snapshot(player.ws)[1]


@pytest.mark.parametrize("timer", [None, 15, 30, 60])
def test_settings_by_host(harness, timer):
    alice, bob, carol = harness.lobby(3)
    if timer is None:
        alice.send({"type": "settings", "turn_timer": 30})
        for player in (alice, bob, carol):
            until_snapshot(player.ws)
    alice.send({"type": "settings", "turn_timer": timer})
    for player in (alice, bob, carol):
        events, view = until_snapshot(player.ws)
        assert events == []
        assert view["settings"] == {"turn_timer": timer}


def test_settings_not_host(harness):
    alice, bob, carol = harness.lobby(3)
    seq = bob.send({"type": "settings", "turn_timer": 30})
    expect_error(bob.ws, seq, "not host")
    assert_silent(alice.ws)
    assert_silent(carol.ws)
    view = refresh(harness, carol)
    assert view["settings"]["turn_timer"] != 30


def test_settings_not_in_lobby(harness):
    players, match, _ = harness.started(3)
    seq = players[0].send({"type": "settings", "turn_timer": 30})
    expect_error(players[0].ws, seq, "not in lobby")
    for player in players[1:]:
        assert_silent(player.ws)


def test_start_not_host(harness):
    alice, bob, carol = harness.lobby(3)
    seq = bob.send({"type": "start"})
    expect_error(bob.ws, seq, "not host")
    assert_silent(alice.ws)
    assert harness.room(alice).phase == "lobby"
    assert harness.room(alice).match is None


@pytest.mark.parametrize("count", [1, 2])
def test_start_needs_three_players(harness, count):
    players = harness.lobby(count)
    seq = players[0].send({"type": "start"})
    expect_error(players[0].ws, seq, "need 3 to 12 players")
    for player in players[1:]:
        assert_silent(player.ws)
    assert harness.room(players[0]).phase == "lobby"
    assert harness.room(players[0]).match is None


def test_start_not_in_lobby(harness):
    players, match, _ = harness.started(3)
    seq = players[0].send({"type": "start"})
    expect_error(players[0].ws, seq, "not in lobby")
    assert harness.room(players[0]).match is match


def test_start_with_twelve_members(harness):
    host = harness.create("P0")
    others = [harness.join(host.code, f"P{index}") for index in range(1, 12)]
    harness.connect(host)
    until_snapshot(host.ws)
    host.send({"type": "start"})
    events, view = until_snapshot(host.ws)
    room = harness.room(host)
    assert room.phase == "playing"
    assert room.match.seats == [host.player_id] + [player.player_id for player in others]
    assert len(view["match"]["seats"]) == 12
    assert all(seat["connected"] is False for seat in view["match"]["seats"][1:])


def test_start_counts_disconnected_members(harness):
    alice, bob, carol = harness.lobby(3)
    harness.disconnect(carol)
    until_snapshot(alice.ws)
    until_snapshot(bob.ws)
    alice.send({"type": "start"})
    until_snapshot(alice.ws)
    assert harness.room(alice).phase == "playing"


def test_start_builds_match_from_members_in_join_order(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    carol = harness.join(alice.code, "Carol")
    dave = harness.join(alice.code, "Dave")
    players = [alice, bob, carol, dave]
    harness.connect_all([dave, carol, alice, bob])
    match, result = harness.start(players)
    room = harness.room(alice)
    assert room.phase == "playing"
    assert match.seats == [p.player_id for p in players]
    for player in players:
        events, view = result[player.player_id]
        assert view["phase"] == "playing"
        snap = view["match"]
        assert [seat["player_id"] for seat in snap["seats"]] == match.seats
        assert [seat["nickname"] for seat in snap["seats"]] == ["Alice", "Bob", "Carol", "Dave"]
        for seat in snap["seats"]:
            assert seat["card_count"] == len(match.hands[seat["player_id"]])
            assert seat["connected"] is True
            assert seat["status"] == "active"
            assert seat["place"] is None
        assert snap["lead"] == match.lead
        assert snap["turn"] == match.lead
        assert snap["challenge_right"] is None
        assert snap["last_placer"] is None
        assert snap["round_rank"] is None
        assert snap["pile_count"] == 0
        assert snap["claim_log"] == []
        assert snap["hand"] == sorted_hand_json(match.hands[player.player_id])
        assert snap["podium_size"] == 2
        assert snap["is_over"] is False
        assert snap["ranking"] is None
        toasts = of_type(events, "turn_toast")
        if player.player_id == match.lead:
            assert len(toasts) == 1
        else:
            assert toasts == []


def test_match_snapshot_has_exact_keys(harness):
    players, match, result = harness.started(3)
    view = result[players[0].player_id][1]
    assert set(view["match"]) == {
        "seats",
        "lead",
        "turn",
        "challenge_right",
        "last_placer",
        "round_rank",
        "pile_count",
        "claim_log",
        "hand",
        "podium_size",
        "is_over",
        "ranking",
        "turn_ends_in",
        "pause",
    }
    assert view["match"]["turn_ends_in"] is None
    assert view["match"]["pause"] is None
    for seat in view["match"]["seats"]:
        assert set(seat) == {"player_id", "nickname", "card_count", "connected", "status", "place"}
    for card in view["match"]["hand"]:
        assert set(card) == {"id", "rank", "suit"}


def test_kick_in_lobby(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "kick", "player_id": bob.player_id})
    assert recv(bob.ws) == {"type": "kicked"}
    expect_close(bob.ws, 4003)
    for player in (alice, carol):
        events, view = until_snapshot(player.ws)
        assert member_ids(view) == [alice.player_id, carol.player_id]
    ws = harness.open_socket(bob.code, bob.token)
    assert recv(ws) == {"type": "error", "seq": None, "message": "invalid room or token"}
    expect_close(ws, 4001)
    info = harness.client.get(f"/api/rooms/{alice.code}").json()
    assert info["player_count"] == 2


def test_kicked_nickname_can_rejoin(harness):
    alice, bob, carol = harness.lobby(3)
    alice.send({"type": "kick", "player_id": bob.player_id})
    recv(bob.ws)
    expect_close(bob.ws, 4003)
    response = harness.client.post(f"/api/rooms/{alice.code}/join", json={"nickname": "Player1"})
    assert response.status_code == 200
    assert response.json()["player_id"] != bob.player_id


def test_kick_disconnected_member_in_lobby(harness):
    alice, bob, carol = harness.lobby(3)
    harness.disconnect(bob)
    until_snapshot(alice.ws)
    until_snapshot(carol.ws)
    alice.send({"type": "kick", "player_id": bob.player_id})
    for player in (alice, carol):
        _, view = until_snapshot(player.ws)
        assert member_ids(view) == [alice.player_id, carol.player_id]


def test_kick_not_host(harness):
    alice, bob, carol = harness.lobby(3)
    seq = bob.send({"type": "kick", "player_id": carol.player_id})
    expect_error(bob.ws, seq, "not host")
    assert_silent(alice.ws)
    assert_silent(carol.ws)
    view = refresh(harness, carol)
    assert member_ids(view) == [alice.player_id, bob.player_id, carol.player_id]


def test_kick_yourself(harness):
    alice, bob, carol = harness.lobby(3)
    seq = alice.send({"type": "kick", "player_id": alice.player_id})
    expect_error(alice.ws, seq, "cannot kick yourself")
    assert_silent(bob.ws)
    view = refresh(harness, bob)
    assert member_ids(view) == [alice.player_id, bob.player_id, carol.player_id]
    assert view["host"] == alice.player_id


def test_kick_no_such_player(harness):
    alice, bob, carol = harness.lobby(3)
    seq = alice.send({"type": "kick", "player_id": "deadbeef"})
    expect_error(alice.ws, seq, "no such player")
    assert_silent(bob.ws)


def test_kick_player_from_other_room(harness):
    alice, bob, carol = harness.lobby(3)
    stranger = harness.create("Stranger")
    seq = alice.send({"type": "kick", "player_id": stranger.player_id})
    expect_error(alice.ws, seq, "no such player")
    assert stranger.code in harness.manager.rooms


def test_leave_in_lobby(harness):
    alice, bob, carol = harness.lobby(3)
    bob.send({"type": "leave"})
    seen = expect_close(bob.ws, 1000)
    assert of_type(seen, "error") == []
    for player in (alice, carol):
        _, view = until_snapshot(player.ws)
        assert member_ids(view) == [alice.player_id, carol.player_id]
        assert view["host"] == alice.player_id
    ws = harness.open_socket(bob.code, bob.token)
    assert recv(ws)["message"] == "invalid room or token"
    expect_close(ws, 4001)


def test_host_leave_passes_to_longest_connected(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    carol = harness.join(alice.code, "Carol")
    harness.connect_all([alice, carol, bob])
    alice.send({"type": "leave"})
    expect_close(alice.ws, 1000)
    for player in (bob, carol):
        _, view = until_snapshot(player.ws)
        assert view["host"] == carol.player_id
        assert member_ids(view) == [bob.player_id, carol.player_id]
    assert harness.room(bob).host == carol.player_id


def test_host_leave_with_nobody_connected_passes_to_first_member(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    carol = harness.join(alice.code, "Carol")
    harness.connect(alice)
    until_snapshot(alice.ws)
    alice.send({"type": "leave"})
    expect_close(alice.ws, 1000)
    assert harness.room(bob).host == bob.player_id
    harness.connect(carol)
    _, view = until_snapshot(carol.ws)
    assert view["host"] == bob.player_id


def test_host_leave_skips_disconnected_longest_member(harness):
    alice = harness.create("Alice")
    bob = harness.join(alice.code, "Bob")
    carol = harness.join(alice.code, "Carol")
    harness.connect_all([alice, bob, carol])
    harness.disconnect(bob)
    until_snapshot(alice.ws)
    until_snapshot(carol.ws)
    alice.send({"type": "leave"})
    expect_close(alice.ws, 1000)
    _, view = until_snapshot(carol.ws)
    assert view["host"] == carol.player_id


def test_last_member_leaving_deletes_room(harness):
    alice = harness.create("Alice")
    harness.connect(alice)
    until_snapshot(alice.ws)
    alice.send({"type": "leave"})
    expect_close(alice.ws, 1000)
    assert alice.code not in harness.manager.rooms
    info = harness.client.get(f"/api/rooms/{alice.code}").json()
    assert info == {"code": alice.code, "exists": False, "joinable": False, "player_count": 0}
    response = harness.client.post(f"/api/rooms/{alice.code}/join", json={"nickname": "Bob"})
    assert response.status_code == 404


def test_kicking_down_and_leaving_deletes_room(harness):
    alice, bob = harness.lobby(2)
    alice.send({"type": "kick", "player_id": bob.player_id})
    recv(bob.ws)
    expect_close(bob.ws, 4003)
    until_snapshot(alice.ws)
    assert alice.code in harness.manager.rooms
    alice.send({"type": "leave"})
    expect_close(alice.ws, 1000)
    assert alice.code not in harness.manager.rooms


def test_rematch_not_in_results(harness):
    alice, bob, carol = harness.lobby(3)
    seq = alice.send({"type": "rematch"})
    expect_error(alice.ws, seq, "not in results")
    assert_silent(bob.ws)
    harness.start([alice, bob, carol])
    seq = alice.send({"type": "rematch"})
    expect_error(alice.ws, seq, "not in results")
    assert harness.room(alice).phase == "playing"


@pytest.mark.parametrize(
    "payload",
    [
        {"type": "call_play", "card_ids": [0], "rank": "2"},
        {"type": "play", "card_ids": [0]},
        {"type": "pass"},
        {"type": "challenge"},
    ],
)
def test_turn_actions_in_lobby(harness, payload):
    alice, bob, carol = harness.lobby(3)
    seq = alice.send(payload)
    expect_error(alice.ws, seq, "not playing")
    assert_silent(bob.ws)
