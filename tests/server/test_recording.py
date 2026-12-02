import logging
import random
import sqlite3
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from bluff.server import RoomManager, create_app
from bluff.server.db import Database, PlayerResult

from server_helpers import (
    FakeClock,
    Harness,
    REVEAL_SECONDS,
    expect_close,
    pause_of,
    run_match,
)

BASE = 1_764_670_504.0
IDLE = 1800


class SpyDatabase(Database):
    def __init__(self, path):
        super().__init__(path)
        self.calls = []

    def record_match(self, started_at, ended_at, results):
        self.calls.append((started_at, ended_at, list(results)))
        return super().record_match(started_at, ended_at, results)


class BrokenDatabase(Database):
    def __init__(self, path):
        super().__init__(path)
        self.calls = 0

    def record_match(self, started_at, ended_at, results):
        self.calls += 1
        raise sqlite3.OperationalError("disk I/O error")


@pytest.fixture
def wall():
    return FakeClock(BASE)


@pytest.fixture
def db():
    database = SpyDatabase(":memory:")
    yield database
    database.close()


@pytest.fixture
def manager(clock, db, wall):
    return RoomManager(clock=clock, rng=random.Random(2024), db=db, wall_clock=wall)


def iso(timestamp):
    return datetime.fromtimestamp(int(timestamp), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def names_of(players):
    return {player.player_id: player.nickname for player in players}


def finish_value(standing, podium_size):
    if standing.result == "placed":
        return standing.place
    if standing.result == "unplaced":
        return podium_size + 1
    return podium_size + 2


def expected_results(match, names):
    results = []
    for rank_order, standing in enumerate(match.ranking()):
        stats = match.stats[standing.player]
        results.append(
            PlayerResult(
                nickname=names[standing.player],
                seat=match.seats.index(standing.player),
                result=standing.result,
                placement=standing.place,
                rank_order=rank_order,
                avg_finish_value=finish_value(standing, match.podium_size),
                successful_challenges=stats.successful_challenges,
                caught_bluffing=stats.caught_bluffing,
                bluffs_got_away=stats.bluffs_got_away,
            )
        )
    return results


def expected_players(match, names):
    return [
        {
            "nickname": item.nickname,
            "seat": item.seat,
            "result": item.result,
            "placement": item.placement,
            "successful_challenges": item.successful_challenges,
            "caught_bluffing": item.caught_bluffing,
            "bluffs_got_away": item.bluffs_got_away,
        }
        for item in expected_results(match, names)
    ]


def assert_recorded(db, match, names, started, ended, count=1):
    records = db.matches(100)
    assert len(records) == count
    assert len(db.calls) == count
    record = records[0]
    assert record["started_at"] == iso(started)
    assert record["ended_at"] == iso(ended)
    assert record["player_count"] == len(match.seats) == match.starting_player_count
    assert record["players"] == expected_players(match, names)
    call_started, call_ended, results = db.calls[-1]
    assert call_started == started
    assert call_ended == ended
    assert sorted(results, key=lambda item: item.rank_order) == expected_results(match, names)
    return record


def assert_leaderboard_for_one(db, match, names):
    board = {entry["nickname"]: entry for entry in db.leaderboard()}
    assert len(board) == len(match.seats)
    for standing in match.ranking():
        entry = board[names[standing.player]]
        stats = match.stats[standing.player]
        assert entry == {
            "nickname": names[standing.player],
            "matches_played": 1,
            "wins": 1 if standing.place == 1 else 0,
            "average_finish": float(finish_value(standing, match.podium_size)),
            "successful_challenges": stats.successful_challenges,
            "caught_bluffing": stats.caught_bluffing,
            "bluffs_got_away": stats.bluffs_got_away,
        }


def assert_matches_snapshot_ranking(record, view):
    ranking = view["match"]["ranking"]
    assert ranking is not None
    assert [(p["nickname"], p["result"], p["placement"]) for p in record["players"]] == [
        (entry["nickname"], entry["result"], entry["place"]) for entry in ranking
    ]


def gone(harness, player, rest):
    player.send({"type": "leave"})
    expect_close(player.ws, 1000)
    player.ws = None
    return harness.collect(rest)


def test_nothing_recorded_at_start_or_mid_match(harness, db, wall):
    players, match, _ = harness.started(3)
    assert db.matches() == []
    run_match(harness, players, stop=lambda m: len(m.pile) >= 2 or m.consecutive_passes >= 1)
    assert not match.is_over
    assert db.calls == []
    assert db.matches() == []
    assert db.leaderboard() == []


def test_match_ended_by_play(harness, db, wall):
    players, _, _ = harness.started(3)
    match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    lead, second, third = order
    lead.send({"type": "call_play", "card_ids": [0], "rank": "K"})
    harness.collect(players)
    assert db.calls == []
    wall.advance(125)
    second.send({"type": "play", "card_ids": [1]})
    result = harness.collect(players)
    assert match.is_over
    assert harness.room(players[0]).phase == "results"
    names = names_of(players)
    record = assert_recorded(db, match, names, BASE, BASE + 125)
    assert record["players"][0]["nickname"] == lead.nickname
    assert record["players"][0]["result"] == "placed"
    assert record["players"][0]["placement"] == 1
    assert [p["result"] for p in record["players"][1:]] == ["unplaced", "unplaced"]
    assert [p["seat"] for p in record["players"][1:]] == sorted(p["seat"] for p in record["players"][1:])
    assert sorted(item.avg_finish_value for item in db.calls[0][2]) == [1, 2, 2]
    assert_leaderboard_for_one(db, match, names)
    for player in players:
        assert_matches_snapshot_ranking(record, result[player.player_id][1])


def test_match_ended_by_challenge_recorded_before_reveal_ends(harness, db, wall):
    players, _, _ = harness.started(3)
    match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    lead, second, third = order
    lead.send({"type": "call_play", "card_ids": [0], "rank": "K"})
    harness.collect(players)
    wall.advance(40)
    second.send({"type": "challenge"})
    result = harness.collect(players)
    room = harness.room(players[0])
    assert match.is_over
    assert room.phase == "playing"
    view = result[players[0].player_id][1]
    assert pause_of(view)["kind"] == "reveal"
    names = names_of(players)
    record = assert_recorded(db, match, names, BASE, BASE + 40)
    assert record["players"][0]["nickname"] == lead.nickname
    assert record["players"][0]["placement"] == 1
    assert_matches_snapshot_ranking(record, view)
    wall.advance(500)
    harness.advance(REVEAL_SECONDS)
    after = harness.collect(players)
    assert room.phase == "results"
    assert pause_of(after[players[0].player_id][1]) is None
    assert_recorded(db, match, names, BASE, BASE + 40)
    harness.advance(100)
    assert len(db.calls) == 1


def test_match_ended_by_leaves(harness, db, wall):
    players, match, _ = harness.started(3)
    first, second, last = players[1], players[2], players[0]
    wall.advance(10)
    gone(harness, first, [last, second])
    assert db.calls == []
    wall.advance(10)
    result = gone(harness, second, [last])
    assert match.is_over
    names = names_of(players)
    record = assert_recorded(db, match, names, BASE, BASE + 20)
    assert [(p["nickname"], p["result"], p["seat"]) for p in record["players"]] == [
        (last.nickname, "unplaced", 0),
        (second.nickname, "leaver", 2),
        (first.nickname, "leaver", 1),
    ]
    assert sorted(item.avg_finish_value for item in db.calls[0][2]) == [2, 3, 3]
    assert_leaderboard_for_one(db, match, names)
    board = {entry["nickname"]: entry for entry in db.leaderboard()}
    assert board[last.nickname]["average_finish"] == 2.0
    assert board[first.nickname]["average_finish"] == 3.0
    assert_matches_snapshot_ranking(record, result[last.player_id][1])


def test_match_ended_by_kicks_four_players(harness, db, wall):
    players, match, _ = harness.started(4)
    host = players[0]
    remaining = list(players)
    for index, target in enumerate(players[1:], start=1):
        harness.disconnect(target)
        remaining.remove(target)
        harness.collect(remaining)
        wall.advance(7)
        host.send({"type": "kick", "player_id": target.player_id})
        result = harness.collect(remaining)
        if index < 3:
            assert not match.is_over
            assert db.calls == []
    assert match.is_over
    assert match.podium_size == 2
    names = names_of(players)
    record = assert_recorded(db, match, names, BASE, BASE + 21)
    assert [(p["nickname"], p["result"]) for p in record["players"]] == [
        (host.nickname, "unplaced"),
        (players[3].nickname, "leaver"),
        (players[2].nickname, "leaver"),
        (players[1].nickname, "leaver"),
    ]
    assert sorted(item.avg_finish_value for item in db.calls[0][2]) == [3, 4, 4, 4]
    assert_leaderboard_for_one(db, match, names)
    assert_matches_snapshot_ranking(record, result[host.player_id][1])


def test_match_ended_by_timeout(harness, db, wall):
    players = harness.lobby(3)
    harness.set_timer(players, 15)
    harness.start(players)
    match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
    lead = order[0]
    harness.advance(15.0)
    harness.collect(players)
    harness.advance(15.0)
    harness.collect(players)
    assert db.calls == []
    wall.advance(45)
    harness.advance(15.0)
    result = harness.collect(players)
    assert match.is_over
    names = names_of(players)
    record = assert_recorded(db, match, names, BASE, BASE + 45)
    assert record["players"][0]["nickname"] == lead.nickname
    assert record["players"][0]["placement"] == 1
    assert_leaderboard_for_one(db, match, names)
    assert_matches_snapshot_ranking(record, result[players[0].player_id][1])
    harness.advance(100.0)
    assert len(db.calls) == 1


@pytest.mark.parametrize("count,seed", [(3, 1), (4, 2), (5, 3), (6, 4)])
def test_full_random_match_recorded_once_with_stats(harness, db, wall, count, seed):
    players, _, _ = harness.started(count)
    match = harness.room(players[0]).match
    final = {}
    ended = []

    def observe(payload, actor, result, m):
        final.update(result)
        if m.is_over and not ended:
            ended.append(len(db.calls))

    def tick_wall(m):
        wall.advance(1)
        return False

    run_match(harness, players, seed=seed, chaos_steps=400, stop=tick_wall, observe=observe)
    assert match.is_over
    assert ended == [1]
    names = names_of(players)
    record = assert_recorded(db, match, names, BASE, db.calls[0][1])
    assert BASE < db.calls[0][1] <= wall()
    totals = sum(
        stats.successful_challenges + stats.caught_bluffing + stats.bluffs_got_away for stats in match.stats.values()
    )
    assert totals > 0
    assert_leaderboard_for_one(db, match, names)
    for player in players:
        assert_matches_snapshot_ranking(record, final[player.player_id][1])


def test_actions_after_results_do_not_record_again(harness, db, wall):
    players, match, _ = harness.started(4)
    run_match(harness, players, seed=5)
    assert len(db.calls) == 1
    gone(harness, players[3], players[:3])
    harness.advance(50)
    assert len(db.calls) == 1
    assert len(db.matches()) == 1


def test_rematch_then_second_match_records_again(harness, db, wall):
    players, first_match, _ = harness.started(3)
    run_match(harness, players, seed=8)
    names = names_of(players)
    first_ended = db.calls[0][1]
    first_id = db.matches()[0]["id"]
    wall.advance(300)
    players[0].send({"type": "rematch"})
    harness.collect(players)
    assert len(db.calls) == 1
    wall.advance(60)
    second_start = wall()
    second_match, _ = harness.start(players)
    assert second_match is not first_match
    assert len(db.calls) == 1
    wall.advance(30)
    run_match(harness, players, seed=9)
    record = assert_recorded(db, second_match, names, second_start, second_start + 30, count=2)
    assert record["id"] > first_id
    older = db.matches()[1]
    assert older["id"] == first_id
    assert older["started_at"] == iso(BASE)
    assert older["ended_at"] == iso(first_ended)
    assert older["players"] == expected_players(first_match, names)
    board = {entry["nickname"]: entry for entry in db.leaderboard()}
    assert all(entry["matches_played"] == 2 for entry in board.values())
    assert len(board) == 3


def test_unfinished_swept_match_never_recorded(harness, db, wall, clock, manager):
    players, match, _ = harness.started(3)
    run_match(harness, players, stop=lambda m: len(m.pile) >= 1)
    for player in players:
        harness.disconnect(player)
    clock.advance(IDLE + 5)
    assert players[0].code in manager.sweep()
    assert not match.is_over
    assert db.calls == []
    assert db.matches() == []
    assert db.leaderboard() == []


def lobby_named(harness, names):
    host = harness.create(names[0])
    players = [host] + [harness.join(host.code, name) for name in names[1:]]
    harness.connect_all(players)
    return players


def test_nickname_casing_merges_across_rooms(harness, db, wall):
    first = lobby_named(harness, ["Ravi", "Mia", "Tom"])
    harness.start(first)
    run_match(harness, first, seed=3)
    second = lobby_named(harness, ["ravi", "MIA", "Zoe"])
    harness.start(second)
    run_match(harness, second, seed=4)
    assert len(db.matches()) == 2
    board = {entry["nickname"]: entry for entry in db.leaderboard()}
    assert set(board) == {"ravi", "MIA", "Tom", "Zoe"}
    assert board["ravi"]["matches_played"] == 2
    assert board["MIA"]["matches_played"] == 2
    assert board["Tom"]["matches_played"] == 1


def test_no_database_records_nothing(clock, wall):
    manager = RoomManager(clock=clock, rng=random.Random(2024), wall_clock=wall)
    assert manager.db is None
    with TestClient(create_app(manager)) as client:
        harness = Harness(client, manager, clock)
        try:
            players, match, _ = harness.started(3)
            run_match(harness, players, seed=6, chaos_steps=50)
            assert match.is_over
            assert harness.room(players[0]).phase == "results"
            players[0].send({"type": "rematch"})
            harness.collect(players)
            assert client.get("/api/leaderboard").json() == []
            assert client.get("/api/matches").json() == []
        finally:
            harness.close_all()


def test_failing_write_does_not_break_game(clock, wall, caplog):
    broken = BrokenDatabase(":memory:")
    manager = RoomManager(clock=clock, rng=random.Random(2024), db=broken, wall_clock=wall)
    caplog.set_level(logging.ERROR)
    try:
        with TestClient(create_app(manager)) as client:
            harness = Harness(client, manager, clock)
            try:
                players, match, _ = harness.started(3)
                final = {}
                run_match(
                    harness, players, seed=6, chaos_steps=100, observe=lambda p, a, r, m: final.update(r)
                )
                assert match.is_over
                assert broken.calls == 1
                room = harness.room(players[0])
                assert room.phase == "results"
                for player in players:
                    view = final[player.player_id][1]
                    assert view["phase"] == "results"
                    assert view["match"]["ranking"] is not None
                assert any(record.name == "bluff" for record in caplog.records)
                players[0].send({"type": "rematch"})
                harness.collect(players)
                assert room.phase == "lobby"
                second, _ = harness.start(players)
                run_match(harness, players, seed=7)
                assert second.is_over
                assert broken.calls == 2
                assert room.phase == "results"
                assert client.get("/api/health").json() == {"status": "ok"}
                assert client.get("/api/matches").json() == []
            finally:
                harness.close_all()
    finally:
        broken.close()


def test_failing_write_during_challenge_end_keeps_reveal(clock, wall):
    broken = BrokenDatabase(":memory:")
    manager = RoomManager(clock=clock, rng=random.Random(2024), db=broken, wall_clock=wall)
    try:
        with TestClient(create_app(manager)) as client:
            harness = Harness(client, manager, clock)
            try:
                players, _, _ = harness.started(3)
                match, order = harness.rig(players, [["K"], ["2", "3"], ["4", "5"]])
                order[0].send({"type": "call_play", "card_ids": [0], "rank": "K"})
                harness.collect(players)
                order[1].send({"type": "challenge"})
                result = harness.collect(players)
                assert match.is_over
                assert broken.calls == 1
                assert pause_of(result[players[0].player_id][1])["kind"] == "reveal"
                harness.advance(REVEAL_SECONDS)
                after = harness.collect(players)
                assert after[players[0].player_id][1]["phase"] == "results"
                assert broken.calls == 1
            finally:
                harness.close_all()
    finally:
        broken.close()
