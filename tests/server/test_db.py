import re
import sqlite3
import threading
from datetime import datetime, timezone

import pytest

from bluff.server.db import Database, PlayerResult

ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
BASE = 1_764_670_504
LEADERBOARD_KEYS = {
    "nickname",
    "matches_played",
    "wins",
    "average_finish",
    "successful_challenges",
    "caught_bluffing",
    "bluffs_got_away",
}
MATCH_KEYS = {"id", "started_at", "ended_at", "player_count", "players"}
PLAYER_KEYS = {
    "nickname",
    "seat",
    "result",
    "placement",
    "successful_challenges",
    "caught_bluffing",
    "bluffs_got_away",
}


def iso(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def result(nickname, seat, rank_order, kind="placed", placement=None, value=None, stats=(0, 0, 0)):
    if kind == "placed" and placement is None:
        placement = rank_order + 1
    if value is None:
        value = placement if kind == "placed" else 9
    return PlayerResult(
        nickname=nickname,
        seat=seat,
        result=kind,
        placement=placement,
        rank_order=rank_order,
        avg_finish_value=value,
        successful_challenges=stats[0],
        caught_bluffing=stats[1],
        bluffs_got_away=stats[2],
    )


def finishes(db, entries, ended=BASE):
    results = []
    for index, (nickname, value) in enumerate(entries):
        if value == 1:
            results.append(result(nickname, index, index, "placed", 1, 1))
        else:
            results.append(result(nickname, index, index, "unplaced", None, value))
    return db.record_match(ended - 60, ended, results)


@pytest.fixture
def db():
    database = Database(":memory:")
    yield database
    database.close()


def by_name(db):
    return {entry["nickname"]: entry for entry in db.leaderboard()}


def test_empty_database(db):
    assert db.leaderboard() == []
    assert db.matches() == []


def test_record_match_returns_increasing_ids(db):
    first = finishes(db, [("A", 1), ("B", 2)])
    second = finishes(db, [("A", 1), ("B", 2)], ended=BASE + 10)
    assert isinstance(first, int)
    assert isinstance(second, int)
    assert second > first
    assert [entry["id"] for entry in db.matches()] == [second, first]


def test_schema_tables_and_columns(tmp_path):
    path = tmp_path / "bluff.db"
    Database(str(path)).close()
    connection = sqlite3.connect(path)
    try:
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        assert {"players", "matches", "match_players"} <= tables
        columns = {
            table: [row[1] for row in connection.execute(f"PRAGMA table_info({table})")]
            for table in ("players", "matches", "match_players")
        }
    finally:
        connection.close()
    assert columns["players"] == ["id", "nickname", "nickname_key"]
    assert columns["matches"] == ["id", "started_at", "ended_at", "player_count"]
    assert columns["match_players"] == [
        "match_id",
        "player_id",
        "seat",
        "result",
        "placement",
        "rank_order",
        "avg_finish_value",
        "successful_challenges",
        "caught_bluffing",
        "bluffs_got_away",
    ]


def test_file_survives_close_and_reopen(tmp_path):
    path = str(tmp_path / "bluff.db")
    first = Database(path)
    match_id = finishes(first, [("Ravi", 1), ("Mia", 2), ("Tom", 2)])
    board = first.leaderboard()
    history = first.matches()
    first.close()
    second = Database(path)
    try:
        assert second.leaderboard() == board
        assert second.matches() == history
        assert history[0]["id"] == match_id
        next_id = finishes(second, [("Ravi", 2), ("Mia", 1)], ended=BASE + 100)
        assert next_id > match_id
        assert by_name(second)["Ravi"]["matches_played"] == 2
    finally:
        second.close()
    third = Database(path)
    try:
        assert len(third.matches()) == 2
    finally:
        third.close()


def test_parent_folder_created(tmp_path):
    path = tmp_path / "nested" / "deeper" / "bluff.db"
    database = Database(str(path))
    try:
        finishes(database, [("A", 1), ("B", 2)])
    finally:
        database.close()
    assert path.is_file()


def test_nickname_case_folding_merges_and_shows_latest_casing(db):
    finishes(db, [("Ravi", 1), ("Mia", 2)], ended=BASE)
    finishes(db, [("ravi", 2), ("Mia", 1)], ended=BASE + 10)
    board = db.leaderboard()
    names = sorted(entry["nickname"] for entry in board)
    assert names == ["Mia", "ravi"]
    entry = by_name(db)["ravi"]
    assert entry["matches_played"] == 2
    assert entry["wins"] == 1
    assert entry["average_finish"] == 1.5
    finishes(db, [("RAVI", 2), ("Mia", 1)], ended=BASE + 20)
    assert "RAVI" in by_name(db)
    assert by_name(db)["RAVI"]["matches_played"] == 3
    for record in db.matches():
        assert {player["nickname"] for player in record["players"]} == {"RAVI", "Mia"}


def test_casefold_not_just_lower(db):
    finishes(db, [("Strasse", 1), ("Bo", 2)], ended=BASE)
    finishes(db, [("STRASSE", 1), ("Bo", 2)], ended=BASE + 1)
    finishes(db, [("straße", 2), ("Bo", 1)], ended=BASE + 2)
    entry = by_name(db)["straße"]
    assert entry["matches_played"] == 3
    assert len(db.leaderboard()) == 2


def test_average_finish_uses_stored_values(db):
    db.record_match(
        BASE,
        BASE + 1,
        [
            result("Win", 0, 0, "placed", 1, 1),
            result("Sec", 1, 1, "placed", 2, 2),
            result("Un", 2, 2, "unplaced", None, 3),
            result("Gone", 3, 3, "leaver", None, 4),
        ],
    )
    board = by_name(db)
    assert board["Win"]["average_finish"] == 1.0
    assert board["Sec"]["average_finish"] == 2.0
    assert board["Un"]["average_finish"] == 3.0
    assert board["Gone"]["average_finish"] == 4.0
    assert board["Win"]["wins"] == 1
    assert board["Sec"]["wins"] == 0
    assert board["Un"]["wins"] == 0
    assert board["Gone"]["wins"] == 0


def test_leaver_value_averages_with_other_matches(db):
    db.record_match(BASE, BASE + 1, [result("A", 0, 0, "placed", 1, 1), result("B", 1, 1, "leaver", None, 3)])
    db.record_match(BASE, BASE + 2, [result("A", 0, 1, "leaver", None, 5), result("B", 1, 0, "placed", 1, 1)])
    board = by_name(db)
    assert board["A"]["average_finish"] == 3.0
    assert board["B"]["average_finish"] == 2.0
    assert board["A"]["wins"] == 1
    assert board["B"]["wins"] == 1


def test_average_rounded_to_two_decimals(db):
    finishes(db, [("A", 1), ("B", 2)], ended=BASE)
    finishes(db, [("A", 2), ("B", 1)], ended=BASE + 1)
    finishes(db, [("A", 2), ("B", 4)], ended=BASE + 2)
    finishes(db, [("B", 4)], ended=BASE + 3)
    board = by_name(db)
    assert board["A"]["average_finish"] == 1.67
    assert board["B"]["average_finish"] == 2.75
    assert isinstance(board["A"]["average_finish"], float)


def test_wins_count_only_first_place(db):
    db.record_match(
        BASE,
        BASE + 1,
        [
            result("A", 0, 0, "placed", 1, 1),
            result("B", 1, 1, "placed", 2, 2),
            result("C", 2, 2, "placed", 3, 3),
            result("D", 3, 3, "unplaced", None, 4),
        ],
    )
    db.record_match(BASE, BASE + 2, [result("A", 0, 0, "placed", 1, 1), result("B", 1, 1, "unplaced", None, 2)])
    board = by_name(db)
    assert [board[name]["wins"] for name in "ABCD"] == [2, 0, 0, 0]
    assert board["A"]["matches_played"] == 2
    assert board["D"]["matches_played"] == 1


def test_stats_are_totals(db):
    db.record_match(
        BASE,
        BASE + 1,
        [result("A", 0, 0, "placed", 1, 1, (2, 1, 3)), result("B", 1, 1, "unplaced", None, 2, (0, 4, 0))],
    )
    db.record_match(
        BASE,
        BASE + 2,
        [result("B", 0, 0, "placed", 1, 1, (5, 0, 1)), result("A", 1, 1, "unplaced", None, 2, (1, 1, 1))],
    )
    board = by_name(db)
    assert board["A"] == {
        "nickname": "A",
        "matches_played": 2,
        "wins": 1,
        "average_finish": 1.5,
        "successful_challenges": 3,
        "caught_bluffing": 2,
        "bluffs_got_away": 4,
    }
    assert board["B"] == {
        "nickname": "B",
        "matches_played": 2,
        "wins": 1,
        "average_finish": 1.5,
        "successful_challenges": 5,
        "caught_bluffing": 4,
        "bluffs_got_away": 1,
    }


def test_leaderboard_entry_shape(db):
    finishes(db, [("A", 1), ("B", 2)])
    for entry in db.leaderboard():
        assert set(entry) == LEADERBOARD_KEYS
        assert isinstance(entry["nickname"], str)
        for key in LEADERBOARD_KEYS - {"nickname", "average_finish"}:
            assert isinstance(entry[key], int) and not isinstance(entry[key], bool)


def test_leaderboard_ordering(db):
    finishes(db, [("Champ", 1), ("Bee", 2)], ended=BASE + 1)
    finishes(db, [("Champ", 1), ("Cee", 3)], ended=BASE + 2)
    finishes(db, [("Bee", 1), ("Cee", 2)], ended=BASE + 3)
    finishes(db, [("Cee", 1), ("Bee", 3)], ended=BASE + 4)
    finishes(db, [("Cee", 2)], ended=BASE + 5)
    finishes(db, [("Zed", 2), ("amy", 2), ("Yan", 2)], ended=BASE + 6)
    finishes(db, [("Low", 3)], ended=BASE + 7)
    board = db.leaderboard()
    assert [entry["nickname"] for entry in board] == ["Champ", "Cee", "Bee", "amy", "Yan", "Zed", "Low"]
    assert [entry["wins"] for entry in board] == [2, 1, 1, 0, 0, 0, 0]
    assert [entry["average_finish"] for entry in board] == [1.0, 2.0, 2.0, 2.0, 2.0, 2.0, 3.0]
    assert [entry["matches_played"] for entry in board] == [2, 4, 3, 1, 1, 1, 1]


def test_leaderboard_wins_beat_average(db):
    finishes(db, [("Lucky", 1)], ended=BASE + 1)
    for offset in range(4):
        finishes(db, [("Lucky", 4)], ended=BASE + 10 + offset)
    finishes(db, [("Steady", 2)], ended=BASE + 20)
    board = db.leaderboard()
    assert [entry["nickname"] for entry in board] == ["Lucky", "Steady"]
    assert board[0]["average_finish"] == 3.4


def test_leaderboard_average_beats_matches_played(db):
    finishes(db, [("Few", 2)], ended=BASE + 1)
    for offset in range(3):
        finishes(db, [("Many", 3)], ended=BASE + 2 + offset)
    assert [entry["nickname"] for entry in db.leaderboard()] == ["Few", "Many"]


def test_leaderboard_ties_use_casefolded_key(db):
    finishes(db, [("bob", 2), ("Alice", 2), ("Carl", 2), ("adam", 2)])
    assert [entry["nickname"] for entry in db.leaderboard()] == ["adam", "Alice", "bob", "Carl"]


def test_matches_newest_first_by_ended_then_id(db):
    late = finishes(db, [("A", 1), ("B", 2)], ended=BASE + 100)
    early = finishes(db, [("A", 1), ("B", 2)], ended=BASE)
    same_a = finishes(db, [("A", 1), ("B", 2)], ended=BASE + 50)
    same_b = finishes(db, [("A", 1), ("B", 2)], ended=BASE + 50)
    assert [entry["id"] for entry in db.matches()] == [late, same_b, same_a, early]


def test_matches_limit(db):
    ids = [finishes(db, [("A", 1), ("B", 2)], ended=BASE + index) for index in range(25)]
    assert [entry["id"] for entry in db.matches()] == list(reversed(ids))[:20]
    assert [entry["id"] for entry in db.matches(3)] == list(reversed(ids))[:3]
    assert [entry["id"] for entry in db.matches(limit=1)] == [ids[-1]]
    assert len(db.matches(100)) == 25


def test_match_record_shape_and_values(db):
    results = [
        result("Seat0", 0, 2, "unplaced", None, 3, (0, 1, 0)),
        result("Seat1", 1, 0, "placed", 1, 1, (2, 0, 1)),
        result("Seat2", 2, 3, "leaver", None, 4, (0, 0, 0)),
        result("Seat3", 3, 1, "placed", 2, 2, (1, 2, 3)),
    ]
    match_id = db.record_match(BASE, BASE + 754, results)
    [record] = db.matches()
    assert set(record) == MATCH_KEYS
    assert record["id"] == match_id
    assert record["started_at"] == iso(BASE)
    assert record["ended_at"] == iso(BASE + 754)
    assert record["player_count"] == 4
    for player in record["players"]:
        assert set(player) == PLAYER_KEYS
    assert record["players"] == [
        {"nickname": "Seat1", "seat": 1, "result": "placed", "placement": 1,
         "successful_challenges": 2, "caught_bluffing": 0, "bluffs_got_away": 1},
        {"nickname": "Seat3", "seat": 3, "result": "placed", "placement": 2,
         "successful_challenges": 1, "caught_bluffing": 2, "bluffs_got_away": 3},
        {"nickname": "Seat0", "seat": 0, "result": "unplaced", "placement": None,
         "successful_challenges": 0, "caught_bluffing": 1, "bluffs_got_away": 0},
        {"nickname": "Seat2", "seat": 2, "result": "leaver", "placement": None,
         "successful_challenges": 0, "caught_bluffing": 0, "bluffs_got_away": 0},
    ]


def test_timestamps_iso_utc_second_precision(db):
    db.record_match(1_000_000_000.4, 1_000_000_061.9, [result("A", 0, 0, "placed", 1, 1)])
    [record] = db.matches()
    assert ISO.match(record["started_at"])
    assert ISO.match(record["ended_at"])
    assert record["started_at"] == "2001-09-09T01:46:40Z"
    assert record["ended_at"].startswith("2001-09-09T01:47:")


def test_timestamps_known_value(db):
    db.record_match(1_796_206_504, 1_796_206_564, [result("A", 0, 0, "placed", 1, 1)])
    [record] = db.matches()
    assert record["started_at"] == "2026-12-02T10:15:04Z"
    assert record["ended_at"] == "2026-12-02T10:16:04Z"


def test_rows_in_raw_tables(tmp_path):
    path = tmp_path / "bluff.db"
    database = Database(str(path))
    match_id = database.record_match(
        BASE,
        BASE + 5,
        [result("Ravi", 1, 0, "placed", 1, 1, (1, 2, 3)), result("Mia", 0, 1, "leaver", None, 4)],
    )
    database.record_match(BASE, BASE + 6, [result("RAVI", 0, 0, "placed", 1, 1), result("Mia", 1, 1, "unplaced", None, 2)])
    database.close()
    connection = sqlite3.connect(path)
    try:
        players = connection.execute("SELECT nickname, nickname_key FROM players ORDER BY nickname_key").fetchall()
        matches = connection.execute("SELECT id, started_at, ended_at, player_count FROM matches ORDER BY id").fetchall()
        rows = connection.execute(
            "SELECT p.nickname_key, mp.seat, mp.result, mp.placement, mp.rank_order, mp.avg_finish_value, "
            "mp.successful_challenges, mp.caught_bluffing, mp.bluffs_got_away "
            "FROM match_players mp JOIN players p ON p.id = mp.player_id WHERE mp.match_id = ? ORDER BY mp.rank_order",
            (match_id,),
        ).fetchall()
    finally:
        connection.close()
    assert players == [("Mia", "mia"), ("RAVI", "ravi")]
    assert matches[0] == (match_id, iso(BASE), iso(BASE + 5), 2)
    assert rows == [("ravi", 1, "placed", 1, 0, 1, 1, 2, 3), ("mia", 0, "leaver", None, 1, 4, 0, 0, 0)]


def test_concurrent_records_from_threads(db):
    errors = []

    def worker(index):
        try:
            for round_index in range(10):
                finishes(db, [(f"T{index}", 1), ("Shared", 2)], ended=BASE + round_index)
        except Exception as error:
            errors.append(error)

    threads = [threading.Thread(target=worker, args=(index,)) for index in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    assert len(db.matches(100)) == 40
    assert by_name(db)["Shared"]["matches_played"] == 40
