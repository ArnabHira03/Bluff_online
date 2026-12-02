from server_helpers import expect_close, recv, until_snapshot

IDLE = 1800


def barrier(harness):
    ws = harness.open_socket("ZZZZ", "barrier")
    recv(ws)
    expect_close(ws, 4001)


def test_sweep_deletes_room_never_connected(harness, manager, clock):
    host = harness.create("Alice")
    clock.advance(IDLE - 1)
    assert manager.sweep() == []
    assert host.code in manager.rooms
    clock.advance(2)
    assert manager.sweep() == [host.code]
    assert host.code not in manager.rooms
    info = harness.client.get(f"/api/rooms/{host.code}").json()
    assert info == {"code": host.code, "exists": False, "joinable": False, "player_count": 0}


def test_sweep_keeps_room_with_connected_member(harness, manager, clock):
    host = harness.create("Alice")
    harness.connect(host)
    until_snapshot(host.ws)
    clock.advance(IDLE * 10)
    assert manager.sweep() == []
    assert host.code in manager.rooms


def test_sweep_counts_from_last_disconnect(harness, manager, clock):
    host = harness.create("Alice")
    guest = harness.join(host.code, "Bob")
    harness.connect(host)
    until_snapshot(host.ws)
    harness.connect(guest)
    until_snapshot(host.ws)
    until_snapshot(guest.ws)
    clock.advance(5000)
    assert manager.sweep() == []
    harness.disconnect(guest)
    until_snapshot(host.ws)
    clock.advance(1000)
    harness.disconnect(host)
    barrier(harness)
    clock.advance(IDLE - 1)
    assert manager.sweep() == []
    assert host.code in manager.rooms
    clock.advance(2)
    assert manager.sweep() == [host.code]
    assert host.code not in manager.rooms
    ws = harness.open_socket(host.code, host.token)
    assert recv(ws) == {"type": "error", "seq": None, "message": "invalid room or token"}
    expect_close(ws, 4001)


def test_sweep_only_deletes_idle_rooms(harness, manager, clock):
    idle = harness.create("Idle")
    clock.advance(1000)
    fresh = harness.create("Fresh")
    live = harness.create("Live")
    harness.connect(live)
    until_snapshot(live.ws)
    clock.advance(IDLE - 500)
    assert sorted(manager.sweep()) == [idle.code]
    assert set(manager.rooms) == {fresh.code, live.code}
    clock.advance(600)
    assert manager.sweep() == [fresh.code]
    assert set(manager.rooms) == {live.code}


def test_reconnect_resets_idle_time(harness, manager, clock):
    host = harness.create("Alice")
    clock.advance(IDLE - 10)
    harness.connect(host)
    until_snapshot(host.ws)
    clock.advance(100)
    harness.disconnect(host)
    barrier(harness)
    assert manager.sweep() == []
    clock.advance(IDLE - 1)
    assert manager.sweep() == []
    clock.advance(2)
    assert manager.sweep() == [host.code]


def test_sweep_with_no_rooms(manager):
    assert manager.sweep() == []
