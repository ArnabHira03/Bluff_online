import asyncio
import logging

import pytest
from fastapi.testclient import TestClient

from bluff.server import create_app
from bluff.server.static import find_file
from server_helpers import recv

INDEX = "<!doctype html><title>Bluff</title>"
SCRIPT = "console.log('bluff')"
ICON = "<svg xmlns='http://www.w3.org/2000/svg'></svg>"
SECRET = "TOP SECRET"
ASSET_CACHE = "public, max-age=31536000, immutable"


@pytest.fixture
def dist(tmp_path):
    root = tmp_path / "dist"
    (root / "assets").mkdir(parents=True)
    (root / "index.html").write_text(INDEX)
    (root / "assets" / "app-abc.js").write_text(SCRIPT)
    (root / "favicon.svg").write_text(ICON)
    (tmp_path / "secret.txt").write_text(SECRET)
    return root


@pytest.fixture
def static_client(manager, dist):
    with TestClient(create_app(manager, web_dist=dist)) as test_client:
        yield test_client


def assert_index(response):
    assert response.status_code == 200
    assert response.text == INDEX
    assert response.headers["content-type"].startswith("text/html")
    assert response.headers["cache-control"] == "no-cache"


def assert_not_found(response):
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def raw_get(app, path):
    messages = []
    requests = [{"type": "http.request", "body": b"", "more_body": False}]

    async def receive():
        if requests:
            return requests.pop()
        while not any(message["type"] == "http.response.body" for message in messages):
            await asyncio.sleep(0.01)
        return {"type": "http.disconnect"}

    async def send(message):
        messages.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"testserver")],
        "client": ("127.0.0.1", 1234),
        "server": ("testserver", 80),
    }
    asyncio.run(app(scope, receive, send))
    status = next(message["status"] for message in messages if message["type"] == "http.response.start")
    body = b"".join(message.get("body", b"") for message in messages if message["type"] == "http.response.body")
    return status, body.decode()


def test_root_serves_index(static_client):
    assert_index(static_client.get("/"))


def test_room_link_serves_index(static_client):
    assert_index(static_client.get("/?room=ABCD"))


@pytest.mark.parametrize("path", ["/some/unknown", "/room/ABCD", "/assets/missing.js", "/assets", "/missing.png"])
def test_unknown_paths_fall_back_to_index(static_client, path):
    assert_index(static_client.get(path))


def test_index_served_directly(static_client):
    assert_index(static_client.get("/index.html"))


def test_asset_served_with_long_cache(static_client):
    response = static_client.get("/assets/app-abc.js")
    assert response.status_code == 200
    assert response.text == SCRIPT
    assert "javascript" in response.headers["content-type"]
    assert response.headers["cache-control"] == ASSET_CACHE


def test_top_level_file_has_no_cache_control(static_client):
    response = static_client.get("/favicon.svg")
    assert response.status_code == 200
    assert response.text == ICON
    assert response.headers["content-type"].startswith("image/svg+xml")
    assert "cache-control" not in response.headers


@pytest.mark.parametrize(
    ("path", "cache"),
    [("/", "no-cache"), ("/unknown", "no-cache"), ("/assets/app-abc.js", ASSET_CACHE), ("/favicon.svg", None)],
)
def test_head_matches_get_without_body(static_client, path, cache):
    get = static_client.get(path)
    head = static_client.head(path)
    assert head.status_code == 200
    assert head.content == b""
    assert head.headers["content-type"] == get.headers["content-type"]
    assert head.headers["content-length"] == get.headers["content-length"]
    assert head.headers.get("cache-control") == cache


@pytest.mark.parametrize("path", ["/api/x", "/api/nope/deeper", "/api/", "/api"])
def test_unknown_api_path_is_json_404(static_client, path):
    assert_not_found(static_client.get(path))
    assert static_client.head(path).status_code == 404


def test_api_routes_still_work(static_client):
    assert static_client.get("/api/health").json() == {"status": "ok"}
    assert static_client.get("/api/leaderboard").json() == []
    assert static_client.get("/api/matches").json() == []
    created = static_client.post("/api/rooms", json={"nickname": "Alice"})
    assert created.status_code == 200
    code = created.json()["code"]
    info = static_client.get(f"/api/rooms/{code}")
    assert info.status_code == 200
    assert info.json() != INDEX
    joined = static_client.post(f"/api/rooms/{code}/join", json={"nickname": "Bob"})
    assert joined.status_code == 200
    assert static_client.get("/api/matches?limit=0").status_code == 422


def test_websocket_still_works(static_client):
    body = static_client.post("/api/rooms", json={"nickname": "Alice"}).json()
    with static_client.websocket_connect(f"/ws/rooms/{body['code']}?token={body['token']}") as ws:
        message = recv(ws)
        assert message["type"] == "snapshot"


@pytest.mark.parametrize(
    "path",
    [
        "/%2e%2e/secret.txt",
        "/%2E%2E/secret.txt",
        "/assets/%2e%2e/%2e%2e/secret.txt",
        "/assets/..%2F..%2Fsecret.txt",
        "/%2e%2e%2fsecret.txt",
        "/../secret.txt",
    ],
)
def test_traversal_never_leaks(static_client, path):
    response = static_client.get(path)
    assert SECRET not in response.text
    assert response.status_code in (200, 404)
    if response.status_code == 200:
        assert response.text == INDEX


@pytest.mark.parametrize("path", ["/../secret.txt", "/assets/../../secret.txt", "/a/../../secret.txt"])
def test_raw_dot_dot_path_falls_back_to_index(manager, dist, path):
    status, body = raw_get(create_app(manager, web_dist=dist), path)
    assert status == 200
    assert body == INDEX


def test_symlink_out_of_dist_is_not_served(manager, dist):
    (dist / "leak.txt").symlink_to(dist.parent / "secret.txt")
    (dist / "assets" / "leak.js").symlink_to(dist.parent / "secret.txt")
    (dist / "outside").symlink_to(dist.parent, target_is_directory=True)
    with TestClient(create_app(manager, web_dist=dist)) as client:
        for path in ["/leak.txt", "/assets/leak.js", "/outside/secret.txt"]:
            assert_index(client.get(path))


def test_symlink_inside_dist_is_served(manager, dist):
    (dist / "icon.svg").symlink_to(dist / "favicon.svg")
    with TestClient(create_app(manager, web_dist=dist)) as client:
        response = client.get("/icon.svg")
        assert response.status_code == 200
        assert response.text == ICON


def test_find_file_rejects_outside_paths(dist):
    root = dist.resolve()
    assert find_file(root, "../secret.txt") is None
    assert find_file(root, "assets/../../secret.txt") is None
    assert find_file(root, "bad\x00name") is None
    assert find_file(root, "assets") is None
    assert find_file(root, "assets/app-abc.js") == root / "assets" / "app-abc.js"


def bluff_warnings(caplog):
    return [record for record in caplog.records if record.name == "bluff" and record.levelno == logging.WARNING]


def test_missing_dist_answers_404_and_warns_once(manager, tmp_path, caplog):
    caplog.set_level(logging.WARNING, logger="bluff")
    missing = tmp_path / "nowhere"
    app = create_app(manager, web_dist=missing)
    assert len(bluff_warnings(caplog)) == 1
    with TestClient(app) as client:
        for path in ["/", "/?room=ABCD", "/some/unknown", "/favicon.svg", "/api/x"]:
            assert_not_found(client.get(path))
        assert client.head("/").status_code == 404
        assert client.get("/api/health").json() == {"status": "ok"}
    assert len(bluff_warnings(caplog)) == 1


def test_dist_without_index_answers_404(manager, dist, caplog):
    caplog.set_level(logging.WARNING, logger="bluff")
    (dist / "index.html").unlink()
    with TestClient(create_app(manager, web_dist=dist)) as client:
        assert_not_found(client.get("/"))
        assert_not_found(client.get("/assets/app-abc.js"))
    assert len(bluff_warnings(caplog)) == 1


def test_index_checked_per_request(manager, tmp_path):
    root = tmp_path / "later"
    with TestClient(create_app(manager, web_dist=root)) as client:
        assert_not_found(client.get("/"))
        root.mkdir()
        (root / "index.html").write_text(INDEX)
        assert_index(client.get("/"))
        (root / "index.html").unlink()
        assert_not_found(client.get("/"))


def test_present_dist_does_not_warn(manager, dist, caplog):
    caplog.set_level(logging.WARNING, logger="bluff")
    create_app(manager, web_dist=dist)
    assert bluff_warnings(caplog) == []


def test_web_dist_env_default(manager, dist, monkeypatch):
    monkeypatch.setenv("BLUFF_WEB_DIST", str(dist))
    with TestClient(create_app(manager)) as client:
        assert_index(client.get("/"))
        assert client.get("/favicon.svg").text == ICON


def test_relative_web_dist_resolved_at_create_time(manager, dist, monkeypatch):
    monkeypatch.chdir(dist.parent)
    app = create_app(manager, web_dist="dist")
    monkeypatch.chdir(dist / "assets")
    with TestClient(app) as client:
        assert_index(client.get("/"))
        assert client.get("/assets/app-abc.js").text == SCRIPT


def test_post_to_static_path_is_rejected(static_client):
    response = static_client.post("/some/unknown")
    assert response.status_code == 405
    assert INDEX not in response.text
