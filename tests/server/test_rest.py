import re

import pytest

from server_helpers import CODE_ALPHABET, until_snapshot


def create(client, nickname="Host"):
    return client.post("/api/rooms", json={"nickname": nickname})


def join(client, code, nickname):
    return client.post(f"/api/rooms/{code}/join", json={"nickname": nickname})


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_leaderboard_is_empty(client):
    response = client.get("/api/leaderboard")
    assert response.status_code == 200
    assert response.json() == []


def test_matches_is_empty(client):
    response = client.get("/api/matches")
    assert response.status_code == 200
    assert response.json() == []


def test_create_room_returns_code_token_and_player_id(client, manager):
    response = create(client, "Alice")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"code", "token", "player_id"}
    assert len(body["code"]) == 4
    assert set(body["code"]) <= CODE_ALPHABET
    assert re.fullmatch(r"[0-9a-f]{8}", body["player_id"])
    assert isinstance(body["token"], str) and len(body["token"]) >= 16
    assert body["token"] != body["player_id"]
    room = manager.rooms[body["code"]]
    assert room.code == body["code"]
    assert room.phase == "lobby"
    assert room.host == body["player_id"]
    assert room.match is None


def test_created_room_codes_are_unique(client, manager):
    codes = [create(client, f"H{index}").json()["code"] for index in range(30)]
    assert len(set(codes)) == 30
    assert set(codes) <= set(manager.rooms)


def test_create_room_creator_is_host_in_snapshot(harness):
    host = harness.create("Alice")
    harness.connect(host)
    _, snapshot = until_snapshot(host.ws)
    assert snapshot["host"] == host.player_id
    assert snapshot["you"] == host.player_id
    assert snapshot["phase"] == "lobby"
    assert snapshot["members"] == [{"player_id": host.player_id, "nickname": "Alice", "connected": True}]


@pytest.mark.parametrize("nickname", ["", "   ", "x" * 21, "  " + "y" * 21 + "  "])
def test_create_room_rejects_bad_nickname(client, manager, nickname):
    response = create(client, nickname)
    assert response.status_code == 422
    assert manager.rooms == {}


@pytest.mark.parametrize("body", [{}, {"nickname": None}, {"nickname": 123}, {"name": "Bob"}])
def test_create_room_rejects_missing_or_wrong_type_nickname(client, manager, body):
    response = client.post("/api/rooms", json=body)
    assert response.status_code == 422
    assert manager.rooms == {}


def test_create_room_accepts_twenty_characters_after_trim(harness):
    nickname = "z" * 20
    host = harness.create("   " + nickname + "   ")
    harness.connect(host)
    _, snapshot = until_snapshot(host.ws)
    assert snapshot["members"][0]["nickname"] == nickname


def test_create_room_accepts_one_character(client):
    assert create(client, "Q").status_code == 200


def test_join_returns_code_token_and_player_id(client, manager):
    code = create(client, "Alice").json()["code"]
    response = join(client, code, "Bob")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"code", "token", "player_id"}
    assert body["code"] == code
    assert re.fullmatch(r"[0-9a-f]{8}", body["player_id"])
    host_id = manager.rooms[code].host
    assert body["player_id"] != host_id


def test_join_code_is_case_insensitive(client):
    code = create(client, "Alice").json()["code"]
    response = join(client, code.lower(), "Bob")
    assert response.status_code == 200
    assert response.json()["code"] == code


def test_join_unknown_room(client):
    response = join(client, "ZZZZ", "Bob")
    assert response.status_code == 404
    assert response.json() == {"detail": "room not found"}


def test_join_unknown_room_after_other_rooms_exist(client):
    code = create(client, "Alice").json()["code"]
    other = next(c for c in ("AAAA", "BBBB", "CCCC") if c != code)
    response = join(client, other, "Bob")
    assert response.status_code == 404
    assert response.json() == {"detail": "room not found"}


@pytest.mark.parametrize("taken", ["alice", "ALICE", "  Alice  ", "aLiCe"])
def test_join_nickname_taken_case_insensitive(client, taken):
    code = create(client, "Alice").json()["code"]
    response = join(client, code, taken)
    assert response.status_code == 409
    assert response.json() == {"detail": "nickname taken"}


def test_join_nickname_taken_by_non_host(client):
    code = create(client, "Alice").json()["code"]
    assert join(client, code, "Bob").status_code == 200
    response = join(client, code, "bob")
    assert response.status_code == 409
    assert response.json() == {"detail": "nickname taken"}


def test_same_nickname_allowed_in_different_rooms(client):
    create(client, "Alice")
    code = create(client, "Bob").json()["code"]
    assert join(client, code, "Alice").status_code == 200


@pytest.mark.parametrize("nickname", ["", "    ", "x" * 21])
def test_join_rejects_bad_nickname(client, manager, nickname):
    code = create(client, "Alice").json()["code"]
    response = join(client, code, nickname)
    assert response.status_code == 422
    response = client.get(f"/api/rooms/{code}")
    assert response.json()["player_count"] == 1


def test_join_trims_nickname_and_keeps_casing(harness):
    host = harness.create("Alice")
    guest = harness.join(host.code, "   BoB   ")
    harness.connect(host)
    until_snapshot(host.ws)
    harness.connect(guest)
    until_snapshot(host.ws)
    _, snapshot = until_snapshot(guest.ws)
    assert [member["nickname"] for member in snapshot["members"]] == ["Alice", "BoB"]
    assert [member["player_id"] for member in snapshot["members"]] == [host.player_id, guest.player_id]


def test_room_full_at_twelve(client, manager):
    code = create(client, "P0").json()["code"]
    for index in range(1, 12):
        assert join(client, code, f"P{index}").status_code == 200
    response = join(client, code, "P12")
    assert response.status_code == 409
    assert response.json() == {"detail": "room full"}
    info = client.get(f"/api/rooms/{code}").json()
    assert info == {"code": code, "exists": True, "joinable": False, "player_count": 12}


def test_join_rejected_after_start(harness, client):
    players = harness.lobby(3)
    harness.start(players)
    response = join(client, players[0].code, "Late")
    assert response.status_code == 409
    assert response.json() == {"detail": "match started"}
    info = client.get(f"/api/rooms/{players[0].code}").json()
    assert info == {"code": players[0].code, "exists": True, "joinable": False, "player_count": 3}


def test_get_room_in_lobby(client):
    code = create(client, "Alice").json()["code"]
    join(client, code, "Bob")
    response = client.get(f"/api/rooms/{code}")
    assert response.status_code == 200
    assert response.json() == {"code": code, "exists": True, "joinable": True, "player_count": 2}


def test_get_room_case_insensitive(client):
    code = create(client, "Alice").json()["code"]
    response = client.get(f"/api/rooms/{code.lower()}")
    assert response.status_code == 200
    assert response.json() == {"code": code, "exists": True, "joinable": True, "player_count": 1}


def test_get_unknown_room(client):
    response = client.get("/api/rooms/zzzz")
    assert response.status_code == 200
    assert response.json() == {"code": "ZZZZ", "exists": False, "joinable": False, "player_count": 0}


def test_get_room_with_eleven_members_is_joinable(client):
    code = create(client, "P0").json()["code"]
    for index in range(1, 11):
        join(client, code, f"P{index}")
    assert client.get(f"/api/rooms/{code}").json()["joinable"] is True
    join(client, code, "P11")
    assert client.get(f"/api/rooms/{code}").json()["joinable"] is False


def test_tokens_are_distinct(client):
    code = create(client, "P0").json()["code"]
    bodies = [join(client, code, f"P{index}").json() for index in range(1, 6)]
    tokens = {body["token"] for body in bodies}
    ids = {body["player_id"] for body in bodies}
    assert len(tokens) == 5
    assert len(ids) == 5
