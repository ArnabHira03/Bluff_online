from __future__ import annotations

import os
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Literal

SCHEMA = """
CREATE TABLE IF NOT EXISTS players (
  id INTEGER PRIMARY KEY,
  nickname TEXT NOT NULL,
  nickname_key TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS matches (
  id INTEGER PRIMARY KEY,
  started_at TEXT NOT NULL,
  ended_at TEXT NOT NULL,
  player_count INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS match_players (
  match_id INTEGER NOT NULL REFERENCES matches(id),
  player_id INTEGER NOT NULL REFERENCES players(id),
  seat INTEGER NOT NULL,
  result TEXT NOT NULL CHECK (result IN ('placed', 'unplaced', 'leaver')),
  placement INTEGER,
  rank_order INTEGER NOT NULL,
  avg_finish_value INTEGER NOT NULL,
  successful_challenges INTEGER NOT NULL,
  caught_bluffing INTEGER NOT NULL,
  bluffs_got_away INTEGER NOT NULL,
  PRIMARY KEY (match_id, player_id)
);
"""


@dataclass(frozen=True)
class PlayerResult:
    nickname: str
    seat: int
    result: Literal["placed", "unplaced", "leaver"]
    placement: int | None
    rank_order: int
    avg_finish_value: int
    successful_challenges: int
    caught_bluffing: int
    bluffs_got_away: int


def iso_utc(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Database:
    def __init__(self, path: str) -> None:
        if path != ":memory:" and not path.startswith("file:"):
            folder = os.path.dirname(path)
            if folder:
                os.makedirs(folder, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    def record_match(self, started_at: float, ended_at: float, results: list[PlayerResult]) -> int:
        with self._lock, self._conn:
            cursor = self._conn.execute(
                "INSERT INTO matches (started_at, ended_at, player_count) VALUES (?, ?, ?)",
                (iso_utc(started_at), iso_utc(ended_at), len(results)),
            )
            match_id = cursor.lastrowid
            assert match_id is not None
            for entry in results:
                key = entry.nickname.casefold()
                self._conn.execute(
                    "INSERT INTO players (nickname, nickname_key) VALUES (?, ?) "
                    "ON CONFLICT(nickname_key) DO UPDATE SET nickname = excluded.nickname",
                    (entry.nickname, key),
                )
                player_id = self._conn.execute("SELECT id FROM players WHERE nickname_key = ?", (key,)).fetchone()[0]
                self._conn.execute(
                    "INSERT INTO match_players (match_id, player_id, seat, result, placement, rank_order, "
                    "avg_finish_value, successful_challenges, caught_bluffing, bluffs_got_away) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        match_id,
                        player_id,
                        entry.seat,
                        entry.result,
                        entry.placement,
                        entry.rank_order,
                        entry.avg_finish_value,
                        entry.successful_challenges,
                        entry.caught_bluffing,
                        entry.bluffs_got_away,
                    ),
                )
            return match_id

    def leaderboard(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT p.nickname, p.nickname_key, COUNT(*), "
                "SUM(CASE WHEN mp.placement = 1 THEN 1 ELSE 0 END), AVG(mp.avg_finish_value), "
                "SUM(mp.successful_challenges), SUM(mp.caught_bluffing), SUM(mp.bluffs_got_away) "
                "FROM players p JOIN match_players mp ON mp.player_id = p.id GROUP BY p.id"
            ).fetchall()
        entries = [
            (
                key,
                {
                    "nickname": nickname,
                    "matches_played": played,
                    "wins": wins,
                    "average_finish": round(average, 2),
                    "successful_challenges": challenges,
                    "caught_bluffing": caught,
                    "bluffs_got_away": got_away,
                },
            )
            for nickname, key, played, wins, average, challenges, caught, got_away in rows
        ]
        entries.sort(key=lambda item: (-item[1]["wins"], item[1]["average_finish"], -item[1]["matches_played"], item[0]))
        return [entry for _, entry in entries]

    def matches(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._lock:
            match_rows = self._conn.execute(
                "SELECT id, started_at, ended_at, player_count FROM matches ORDER BY ended_at DESC, id DESC LIMIT ?",
                (max(0, limit),),
            ).fetchall()
            ids = [row[0] for row in match_rows]
            player_rows = []
            if ids:
                marks = ",".join("?" for _ in ids)
                player_rows = self._conn.execute(
                    "SELECT mp.match_id, p.nickname, mp.seat, mp.result, mp.placement, "
                    "mp.successful_challenges, mp.caught_bluffing, mp.bluffs_got_away "
                    "FROM match_players mp JOIN players p ON p.id = mp.player_id "
                    f"WHERE mp.match_id IN ({marks}) ORDER BY mp.match_id, mp.rank_order",
                    ids,
                ).fetchall()
        players: dict[int, list[dict[str, Any]]] = {match_id: [] for match_id in ids}
        for match_id, nickname, seat, result, placement, challenges, caught, got_away in player_rows:
            players[match_id].append(
                {
                    "nickname": nickname,
                    "seat": seat,
                    "result": result,
                    "placement": placement,
                    "successful_challenges": challenges,
                    "caught_bluffing": caught,
                    "bluffs_got_away": got_away,
                }
            )
        return [
            {
                "id": match_id,
                "started_at": started_at,
                "ended_at": ended_at,
                "player_count": player_count,
                "players": players[match_id],
            }
            for match_id, started_at, ended_at, player_count in match_rows
        ]

    def close(self) -> None:
        with self._lock:
            self._conn.close()
