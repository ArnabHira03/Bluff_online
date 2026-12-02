import threading

from server_helpers import (
    assert_silent,
    expect_close,
    of_type,
    run_match,
    sorted_hand_json,
    true_call,
    until_snapshot,
)


def seat_of(view, player_id):
    return next(seat for seat in view["match"]["seats"] if seat["player_id"] == player_id)


def connected(players):
    return [player for player in players if player.ws is not None]


def bounce(harness, players, player):
    harness.disconnect(player)
    harness.collect(connected(players))
    harness.connect(player)
    harness.collect(connected(players))


def test_host_disconnect_mid_match_moves_to_longest_connected(harness):
    players, match, _ = harness.started(4)
    host = players[0]
    bounce(harness, players, players[1])
    harness.disconnect(host)
    rest = connected(players)
    result = harness.collect(rest)
    assert harness.room(players[0]).host == players[2].player_id
    for player in rest:
        view = result[player.player_id][1]
        assert view["host"] == players[2].player_id
        assert view["phase"] == "playing"
        assert seat_of(view, host.player_id)["connected"] is False
        assert seat_of(view, host.player_id)["status"] == "active"


def test_host_reconnect_does_not_take_host_back(harness):
    players, match, _ = harness.started(3)
    host = players[0]
    harness.disconnect(host)
    harness.collect(connected(players))
    assert harness.room(host).host == players[1].player_id
    harness.connect(host)
    result = harness.collect(players)
    for player in players:
        assert result[player.player_id][1]["host"] == players[1].player_id
    assert result[host.player_id][1]["match"]["hand"] == sorted_hand_json(match.hands[host.player_id])


def test_host_leave_mid_match_moves_to_longest_connected(harness):
    players, match, _ = harness.started(4)
    host = players[0]
    bounce(harness, players, players[1])
    host.send({"type": "leave"})
    expect_close(host.ws, 1000)
    host.ws = None
    rest = connected(players)
    result = harness.collect(rest)
    assert host.player_id in match.leavers
    for player in rest:
        view = result[player.player_id][1]
        assert view["host"] == players[2].player_id
        assert seat_of(view, host.player_id)["status"] == "leaver"


def test_new_host_can_kick_after_host_moves(harness):
    players, match, _ = harness.started(4)
    host = players[0]
    harness.disconnect(host)
    harness.collect(connected(players))
    harness.disconnect(players[3])
    harness.collect(connected(players))
    players[1].send({"type": "kick", "player_id": players[3].player_id})
    result = harness.collect(connected(players))
    for player in connected(players):
        view = result[player.player_id][1]
        assert seat_of(view, players[3].player_id)["status"] == "leaver"
        assert players[3].player_id not in [m["player_id"] for m in view["members"]]


def test_all_disconnect_then_one_reconnects(harness):
    players, match, _ = harness.started(3)
    for player in players:
        harness.disconnect(player)
        harness.collect(connected(players))
    room = harness.room(players[0])
    assert room.phase == "playing"
    assert room.match is match
    turn = harness.by_id(players, match.turn)
    harness.connect(turn)
    events, view = until_snapshot(turn.ws)
    assert view["phase"] == "playing"
    assert view["match"]["turn"] == turn.player_id
    assert view["match"]["hand"] == sorted_hand_json(match.hands[turn.player_id])
    assert view["host"] in [p.player_id for p in players]
    for player in players:
        assert seat_of(view, player.player_id)["connected"] is (player is turn)
    card_ids, rank = true_call(match, turn.player_id)
    turn.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    events, view = until_snapshot(turn.ws)
    assert view["match"]["pile_count"] == 1
    assert of_type(events, "error") == []


def test_all_disconnect_with_timer_keeps_timing_out(harness):
    players = harness.lobby(3)
    harness.set_timer(players, 15)
    match, _ = harness.start(players)
    lead = match.turn
    for player in players:
        harness.disconnect(player)
        harness.collect(connected(players))
    harness.advance(15.0)
    assert len(match.pile) == 1
    assert match.turn != lead
    harness.connect(players[0])
    _, view = until_snapshot(players[0].ws)
    assert view["match"]["claim_log"] == [
        {"player": lead, "kind": "play", "count": 1, "call": True, "timed_out": True}
    ]
    assert view["match"]["turn_ends_in"] == 15


def test_replaced_socket_mid_turn_keeps_timer(harness):
    players = harness.lobby(3)
    harness.set_timer(players, 30)
    match, _ = harness.start(players)
    turn = harness.by_id(players, match.turn)
    harness.clock.advance(12.0)
    old = turn.ws
    harness.connect(turn)
    expect_close(old, 4000)
    result = harness.collect(players)
    for player in players:
        view = result[player.player_id][1]
        assert view["match"]["turn_ends_in"] == 18
        assert seat_of(view, turn.player_id)["connected"] is True
    assert of_type(result[turn.player_id][0], "turn_toast") == []
    card_ids, rank = true_call(match, turn.player_id)
    turn.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    assert len(match.pile) == 1


def test_concurrent_ticks_during_match_are_safe(harness):
    players = harness.lobby(4)
    harness.set_timer(players, 60)
    harness.start(players)
    stop = threading.Event()
    errors = []

    def hammer():
        try:
            while not stop.is_set():
                harness.tick()
        except Exception as error:
            errors.append(error)

    threads = [threading.Thread(target=hammer) for _ in range(3)]
    for thread in threads:
        thread.start()
    try:
        match = run_match(harness, players, seed=5, chaos_steps=200)
    finally:
        stop.set()
        for thread in threads:
            thread.join(5)
    assert errors == []
    assert match.is_over
    assert harness.room(players[0]).phase == "results"
    for player in players:
        assert_silent(player.ws, 0.1)


def test_concurrent_room_creation_is_safe(harness):
    results = []
    lock = threading.Lock()

    def create(index):
        for step in range(15):
            response = harness.client.post("/api/rooms", json={"nickname": f"P{index}-{step}"})
            with lock:
                results.append(response)

    threads = [threading.Thread(target=create, args=(index,)) for index in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(30)
    assert len(results) == 60
    assert all(response.status_code == 200 for response in results)
    codes = {response.json()["code"] for response in results}
    assert len(codes) == 60
    assert set(harness.manager.rooms) >= codes
