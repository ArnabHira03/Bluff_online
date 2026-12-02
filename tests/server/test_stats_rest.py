import random

import pytest
from fastapi.testclient import TestClient

from bluff.server import RoomManager, create_app
from bluff.server.db import Database, PlayerResult

from server_helpers import run_match

BASE = 1_764_670_504


@pytest.fixture
def db():
    database = Database(":memory:")
    yield database
    database.close()


@pytest.fixture
def manager(clock, db):
    return RoomManager(clock=clock, rng=random.Random(2024), db=db)


def record(db, entries, ended):
    results = []
    for index, (nickname, kind, placement, value, stats) in enumerate(entries):
        results.append(
            PlayerResult(
                nickname=nickname,
                seat=len(entries) - 1 - index,
                result=kind,
                placement=placement,
                rank_order=index,
                avg_finish_value=value,
                successful_challenges=stats[0],
                caught_bluffing=stats[1],
                bluffs_got_away=stats[2],
            )
        )
    return db.record_match(ended - 300, ended, results)


def seed(db, count):
    ids = []
    for index in range(count):
        ids.append(
            record(
                db,
                [
                    ("Ravi" if index % 2 else "ravi", "placed", 1, 1, (index % 3, 0, 1)),
                    ("Mia", "unplaced", None, 2, (0, 1, 0)),
                    ("Tom", "leaver", None, 3, (0, 0, 0)),
                ],
                BASE + index,
            )
        )
    return ids


def test_leaderboard_empty_with_database(client):
    response = client.get("/api/leaderboard")
    assert response.status_code == 200
    assert response.json() == []


def test_matches_empty_with_database(client):
    response = client.get("/api/matches")
    assert response.status_code == 200
    assert response.json() == []


def test_leaderboard_returns_database_data(client, db):
    seed(db, 3)
    response = client.get("/api/leaderboard")
    assert response.status_code == 200
    body = response.json()
    assert body == db.leaderboard()
    assert [entry["nickname"] for entry in body] == ["ravi", "Mia", "Tom"]
    assert body[0] == {
        "nickname": "ravi",
        "matches_played": 3,
        "wins": 3,
        "average_finish": 1.0,
        "successful_challenges": 3,
        "caught_bluffing": 0,
        "bluffs_got_away": 3,
    }
    assert body[2]["average_finish"] == 3.0


def test_matches_returns_database_data(client, db):
    ids = seed(db, 2)
    response = client.get("/api/matches")
    assert response.status_code == 200
    body = response.json()
    assert body == db.matches()
    assert [entry["id"] for entry in body] == list(reversed(ids))
    newest = body[0]
    assert newest["player_count"] == 3
    assert newest["ended_at"].endswith("Z")
    assert [player["nickname"] for player in newest["players"]] == ["Ravi", "Mia", "Tom"]
    assert [player["seat"] for player in newest["players"]] == [2, 1, 0]
    assert newest["players"][2]["result"] == "leaver"
    assert newest["players"][2]["placement"] is None


def test_matches_limit_default_is_20(client, db):
    ids = seed(db, 25)
    body = client.get("/api/matches").json()
    assert [entry["id"] for entry in body] == list(reversed(ids))[:20]


@pytest.mark.parametrize("limit,expected", [(1, 1), (5, 5), (25, 25), (100, 25)])
def test_matches_limit_values(client, db, limit, expected):
    ids = seed(db, 25)
    response = client.get(f"/api/matches?limit={limit}")
    assert response.status_code == 200
    assert [entry["id"] for entry in response.json()] == list(reversed(ids))[:expected]


@pytest.mark.parametrize("limit", ["0", "101", "-1", "abc", "1.5"])
def test_matches_limit_out_of_range(client, db, limit):
    seed(db, 2)
    response = client.get(f"/api/matches?limit={limit}")
    assert response.status_code == 422


def test_routes_reflect_live_matches(harness, db):
    players, match, _ = harness.started(3)
    run_match(harness, players, seed=4)
    board = harness.client.get("/api/leaderboard").json()
    history = harness.client.get("/api/matches").json()
    assert len(history) == 1
    assert {entry["nickname"] for entry in board} == {player.nickname for player in players}
    assert len(history[0]["players"]) == 3


@pytest.fixture
def plain_client(clock):
    manager = RoomManager(clock=clock, rng=random.Random(2024))
    with TestClient(create_app(manager)) as test_client:
        yield test_client


def test_leaderboard_without_database(plain_client):
    response = plain_client.get("/api/leaderboard")
    assert response.status_code == 200
    assert response.json() == []


def test_matches_without_database(plain_client):
    response = plain_client.get("/api/matches")
    assert response.status_code == 200
    assert response.json() == []
    assert plain_client.get("/api/matches?limit=100").json() == []


@pytest.mark.parametrize("limit", ["0", "101"])
def test_matches_limit_validated_without_database(plain_client, limit):
    assert plain_client.get(f"/api/matches?limit={limit}").status_code == 422


def test_default_app_uses_bluff_db_env(tmp_path, monkeypatch):
    path = tmp_path / "data" / "stats.db"
    monkeypatch.setenv("BLUFF_DB", str(path))
    with TestClient(create_app()) as client:
        assert path.is_file()
        assert client.get("/api/leaderboard").json() == []
        assert client.get("/api/matches").json() == []
        writer = Database(str(path))
        try:
            record(writer, [("Ravi", "placed", 1, 1, (0, 0, 0)), ("Mia", "unplaced", None, 2, (0, 0, 0))], BASE)
        finally:
            writer.close()
        assert len(client.get("/api/matches").json()) == 1
        assert [entry["nickname"] for entry in client.get("/api/leaderboard").json()] == ["Ravi", "Mia"]
