from __future__ import annotations

import asyncio
import contextlib
import os
from collections.abc import AsyncIterator
from typing import Any

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from .db import Database
from .rooms import Connection, Outbox, RoomError, RoomManager, error_message
from .static import default_web_dist, register_static

SWEEP_INTERVAL = 60.0
TICK_INTERVAL = 0.2


class NicknameBody(BaseModel):
    nickname: str


class SocketConnection(Connection):
    def __init__(self, socket: WebSocket) -> None:
        super().__init__()
        self.socket = socket
        self.queue: asyncio.Queue[tuple[str, Any]] = asyncio.Queue()
        self.loop = asyncio.get_running_loop()

    def push(self, item: tuple[str, Any]) -> None:
        with contextlib.suppress(RuntimeError):
            self.loop.call_soon_threadsafe(self.queue.put_nowait, item)


def deliver(outbox: Outbox) -> None:
    for connection, message in outbox.sends:
        if isinstance(connection, SocketConnection):
            connection.push(("send", message))
    for connection, code in outbox.closes:
        if isinstance(connection, SocketConnection):
            connection.push(("close", code))


async def write_loop(connection: SocketConnection) -> None:
    while True:
        kind, payload = await connection.queue.get()
        try:
            if kind == "send":
                await connection.socket.send_json(payload)
            else:
                await connection.socket.close(code=payload)
                return
        except Exception:
            return


async def sweep_loop(manager: RoomManager) -> None:
    while True:
        await asyncio.sleep(SWEEP_INTERVAL)
        manager.sweep()


async def tick_loop(manager: RoomManager) -> None:
    while True:
        await asyncio.sleep(TICK_INTERVAL)
        deliver(manager.tick())


def create_app(
    manager: RoomManager | None = None, web_dist: str | os.PathLike[str] | None = None
) -> FastAPI:
    owned_db: Database | None = None
    if manager is None:
        owned_db = Database(os.environ.get("BLUFF_DB", "data/bluff.db"))
        rooms = RoomManager(db=owned_db)
    else:
        rooms = manager

    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        tasks = [asyncio.create_task(sweep_loop(rooms)), asyncio.create_task(tick_loop(rooms))]
        try:
            yield
        finally:
            for task in tasks:
                task.cancel()
            for task in tasks:
                with contextlib.suppress(asyncio.CancelledError):
                    await task
            if owned_db is not None:
                owned_db.close()

    app = FastAPI(title="Bluff", lifespan=lifespan)
    app.state.manager = rooms

    def joined(room_code: str, token: str, player_id: str) -> dict[str, str]:
        return {"code": room_code, "token": token, "player_id": player_id}

    @app.post("/api/rooms")
    def create_room(body: NicknameBody) -> dict[str, str]:
        try:
            room, member = rooms.create_room(body.nickname)
        except RoomError as error:
            raise HTTPException(status_code=error.status, detail=error.message) from None
        return joined(room.code, member.token, member.player_id)

    @app.post("/api/rooms/{code}/join")
    def join_room(code: str, body: NicknameBody) -> dict[str, str]:
        try:
            room, member = rooms.join_room(code, body.nickname)
        except RoomError as error:
            raise HTTPException(status_code=error.status, detail=error.message) from None
        return joined(room.code, member.token, member.player_id)

    @app.get("/api/rooms/{code}")
    def room_info(code: str) -> dict[str, Any]:
        return rooms.room_info(code)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/leaderboard")
    def leaderboard() -> list[Any]:
        db = rooms.db
        return [] if db is None else db.leaderboard()

    @app.get("/api/matches")
    def matches(limit: int = Query(20, ge=1, le=100)) -> list[Any]:
        db = rooms.db
        return [] if db is None else db.matches(limit)

    @app.websocket("/ws/rooms/{code}")
    async def room_socket(websocket: WebSocket, code: str) -> None:
        await websocket.accept()
        connection = SocketConnection(websocket)
        outbox = rooms.connect(code, websocket.query_params.get("token"), connection)
        if outbox is None:
            await websocket.send_json(error_message(None, "invalid room or token"))
            await websocket.close(code=4001)
            return
        writer = asyncio.create_task(write_loop(connection))
        deliver(outbox)
        try:
            while True:
                message = await websocket.receive()
                if message["type"] == "websocket.disconnect":
                    break
                raw = message.get("text")
                if raw is None:
                    raw = message.get("bytes")
                deliver(rooms.handle(connection, raw))
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            deliver(rooms.disconnect(connection))
            writer.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await writer

    register_static(app, default_web_dist() if web_dist is None else web_dist)
    return app
