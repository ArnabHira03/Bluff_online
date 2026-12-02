import os
import re
import signal
import socket
import subprocess
import threading
import time
import urllib.request
import uuid
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "start.sh"
FAKE_URL = "https://fake-words-here.trycloudflare.com"
MARK_VAR = "BLUFF_START_TEST_MARK"

pytestmark = pytest.mark.skipif(not Path("/proc").is_dir(), reason="needs /proc")


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def port_is_free(port):
    with socket.socket() as sock:
        try:
            sock.connect(("127.0.0.1", port))
        except OSError:
            return True
        return False


def write_fake(tmp_path, body):
    path = tmp_path / "fake-cloudflared"
    pid_file = tmp_path / "fake.pid"
    args_file = tmp_path / "fake.args"
    path.write_text(
        "#!/bin/sh\n"
        f'echo $$ > "{pid_file}"\n'
        f'echo "$@" > "{args_file}"\n'
        f"{body}\n"
    )
    path.chmod(0o755)
    return path


def fake_with_url(tmp_path):
    return write_fake(
        tmp_path,
        'echo "2026-12-02T10:00:00Z INF Thank you for trying Cloudflare Tunnel."\n'
        'echo "2026-12-02T10:00:00Z INF Requesting new quick Tunnel on trycloudflare.com..."\n'
        'echo "2026-12-02T10:00:00Z ERR see https://api.trycloudflare.com/tunnel for details"\n'
        'echo "2026-12-02T10:00:01Z INF +-------------------------------------------+"\n'
        f'echo "2026-12-02T10:00:01Z INF |  {FAKE_URL}  |"\n'
        'echo "2026-12-02T10:00:01Z INF +-------------------------------------------+"\n'
        "exec sleep 300",
    )


def fake_without_url(tmp_path):
    return write_fake(
        tmp_path,
        'echo "2026-12-02T10:00:00Z INF Requesting new quick Tunnel on trycloudflare.com..."\n'
        "exec sleep 300",
    )


def marked_pids(mark):
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            environ = (entry / "environ").read_bytes()
        except OSError:
            continue
        if f"{MARK_VAR}={mark}".encode() in environ.split(b"\0"):
            found.append(int(entry.name))
    return found


def cmdline(pid):
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode()
    except OSError:
        return ""


def pid_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    stat = Path(f"/proc/{pid}/stat")
    try:
        return stat.read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return False


def wait_until(predicate, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.1)
    return predicate()


class Run:
    def __init__(self, tmp_path, cwd=None, extra_env=None, cloudflared=None):
        self.tmp_path = tmp_path
        self.port = free_port()
        self.mark = uuid.uuid4().hex
        self.tmpdir = tmp_path / "tmpdir"
        self.tmpdir.mkdir(exist_ok=True)
        env = dict(os.environ)
        env.update(
            {
                "BLUFF_SKIP_BUILD": "1",
                "BLUFF_PORT": str(self.port),
                "BLUFF_DB": str(tmp_path / "bluff.db"),
                "CLOUDFLARED": str(cloudflared or fake_with_url(tmp_path)),
                "TMPDIR": str(self.tmpdir),
                MARK_VAR: self.mark,
            }
        )
        env.pop("BLUFF_NO_TUNNEL", None)
        env.pop("BLUFF_HOST", None)
        env.update(extra_env or {})
        if env["BLUFF_PORT"].isdigit():
            self.port = int(env["BLUFF_PORT"])
        self.lines = []
        self.cond = threading.Condition()
        self.stderr_path = tmp_path / "stderr.txt"
        self.stderr_file = self.stderr_path.open("wb")
        self.proc = subprocess.Popen(
            [str(SCRIPT)],
            cwd=str(cwd or tmp_path),
            env=env,
            stdout=subprocess.PIPE,
            stderr=self.stderr_file,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def _read(self):
        for raw in self.proc.stdout:
            with self.cond:
                self.lines.append(raw.decode(errors="replace").rstrip("\n"))
                self.cond.notify_all()
        with self.cond:
            self.cond.notify_all()

    def wait_line(self, predicate, timeout=40):
        deadline = time.monotonic() + timeout
        with self.cond:
            while True:
                for line in self.lines:
                    if predicate(line):
                        return line
                remaining = deadline - time.monotonic()
                if remaining <= 0 or (self.proc.poll() is not None and not self.reader.is_alive()):
                    raise AssertionError(f"line not found; stdout={self.lines!r}; stderr={self.stderr()!r}")
                self.cond.wait(min(remaining, 0.2))

    def banner(self, timeout=40):
        self.wait_line(lambda line: line == "Press Ctrl+C to stop.", timeout)
        start = self.lines.index("Bluff is running.")
        return self.lines[start : start + 5]

    def url(self, label):
        prefix = f"{label}: "
        return self.wait_line(lambda line: line.startswith(prefix))[len(prefix) :]

    def stderr(self):
        self.stderr_file.flush()
        return self.stderr_path.read_text(errors="replace")

    def wait_exit(self, timeout=20):
        return self.proc.wait(timeout=timeout)

    def fake_pid(self):
        pid_file = self.tmp_path / "fake.pid"
        if not wait_until(lambda: pid_file.exists() and pid_file.read_text().strip(), 5):
            return None
        return int(pid_file.read_text().strip())

    def others(self):
        return [pid for pid in marked_pids(self.mark) if pid != self.proc.pid]

    def assert_clean(self):
        assert wait_until(lambda: not marked_pids(self.mark), 5), [cmdline(p) for p in marked_pids(self.mark)]
        assert wait_until(lambda: port_is_free(self.port), 5)
        assert not list(self.tmpdir.glob("bluff-start.*"))

    def close(self):
        if self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.proc.wait(timeout=10)
        for pid in marked_pids(self.mark):
            try:
                os.killpg(os.getpgid(pid), signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
        self.stderr_file.close()


@pytest.fixture
def runs():
    started = []

    def start(*args, **kwargs):
        run = Run(*args, **kwargs)
        started.append(run)
        return run

    yield start
    for run in started:
        run.close()


def health(url):
    with urllib.request.urlopen(f"{url}/api/health", timeout=5) as response:
        return response.status, response.read()


def assert_banner(lines, port, app_url):
    assert lines[0] == "Bluff is running."
    assert lines[1] == f"App URL: {app_url}"
    assert re.fullmatch(rf"LAN URL: (http://\d+\.\d+\.\d+\.\d+:{port}|unavailable)", lines[2])
    assert not lines[2].startswith("LAN URL: http://127.")
    assert lines[3] == f"Local URL: http://127.0.0.1:{port}"
    assert lines[4] == "Press Ctrl+C to stop."


@pytest.mark.parametrize("sig", [signal.SIGTERM, signal.SIGINT])
def test_prints_urls_serves_health_and_stops_cleanly(tmp_path, runs, sig):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    run = runs(tmp_path, cwd=elsewhere)
    lines = run.banner()
    assert_banner(lines, run.port, FAKE_URL)
    status, body = health(run.url("Local URL"))
    assert status == 200
    assert b"ok" in body
    fake_pid = run.fake_pid()
    assert fake_pid is not None and pid_alive(fake_pid)
    assert (tmp_path / "fake.args").read_text().split() == [
        "tunnel",
        "--no-autoupdate",
        "--url",
        f"http://127.0.0.1:{run.port}",
    ]
    assert list(run.tmpdir.glob("bluff-start.*"))
    assert len(run.others()) >= 3
    run.proc.send_signal(sig)
    assert run.wait_exit() == 0
    assert not pid_alive(fake_pid)
    run.assert_clean()
    assert not (elsewhere / "data").exists()


def test_no_tunnel_knob(tmp_path, runs):
    run = runs(tmp_path, extra_env={"BLUFF_NO_TUNNEL": "1"})
    lines = run.banner()
    assert lines[1].startswith("App URL: unavailable (")
    assert lines[1].endswith(")")
    assert_banner(lines, run.port, lines[1][len("App URL: ") :])
    assert health(run.url("Local URL"))[0] == 200
    assert not (tmp_path / "fake.pid").exists()
    run.proc.send_signal(signal.SIGTERM)
    assert run.wait_exit() == 0
    run.assert_clean()


def test_missing_cloudflared_keeps_server_running(tmp_path, runs):
    run = runs(tmp_path, cloudflared=tmp_path / "no-such-cloudflared")
    lines = run.banner()
    assert re.fullmatch(r"App URL: unavailable \(.+\)", lines[1])
    time.sleep(1.5)
    assert run.proc.poll() is None
    assert health(run.url("Local URL"))[0] == 200
    run.proc.send_signal(signal.SIGINT)
    assert run.wait_exit() == 0
    run.assert_clean()


def test_tunnel_without_url_times_out(tmp_path, runs):
    run = runs(tmp_path, extra_env={"BLUFF_TUNNEL_TIMEOUT": "2"}, cloudflared=fake_without_url(tmp_path))
    fake_pid = run.fake_pid()
    assert fake_pid is not None
    lines = run.banner()
    assert re.fullmatch(r"App URL: unavailable \(.+\)", lines[1])
    assert wait_until(lambda: not pid_alive(fake_pid), 5)
    assert health(run.url("Local URL"))[0] == 200
    assert run.proc.poll() is None
    run.proc.send_signal(signal.SIGTERM)
    assert run.wait_exit() == 0
    run.assert_clean()


def test_tunnel_exiting_at_startup_is_unavailable(tmp_path, runs):
    fake = write_fake(tmp_path, 'echo "failed to request quick Tunnel"\nexit 1')
    run = runs(tmp_path, cloudflared=fake)
    lines = run.banner()
    assert re.fullmatch(r"App URL: unavailable \(.+\)", lines[1])
    assert health(run.url("Local URL"))[0] == 200
    run.proc.send_signal(signal.SIGTERM)
    assert run.wait_exit() == 0
    run.assert_clean()


def test_tunnel_dying_later_keeps_server(tmp_path, runs):
    run = runs(tmp_path)
    assert_banner(run.banner(), run.port, FAKE_URL)
    fake_pid = run.fake_pid()
    os.kill(fake_pid, signal.SIGKILL)
    run.wait_line(lambda line: line == "Tunnel stopped; LAN URL still works.", timeout=10)
    assert run.proc.poll() is None
    assert health(run.url("Local URL"))[0] == 200
    run.proc.send_signal(signal.SIGTERM)
    assert run.wait_exit() == 0
    assert run.lines.count("Tunnel stopped; LAN URL still works.") == 1
    run.assert_clean()


def test_server_dying_stops_tunnel_and_exits_1(tmp_path, runs):
    run = runs(tmp_path)
    assert_banner(run.banner(), run.port, FAKE_URL)
    fake_pid = run.fake_pid()
    servers = [pid for pid in run.others() if pid != fake_pid and "bluff" in cmdline(pid) and "start.sh" not in cmdline(pid)]
    assert servers
    for pid in servers:
        os.kill(pid, signal.SIGKILL)
    assert run.wait_exit() == 1
    assert not pid_alive(fake_pid)
    run.assert_clean()


def test_port_taken_exits_1_without_tunnel(tmp_path, runs):
    blocker = socket.socket()
    blocker.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    blocker.bind(("127.0.0.1", 0))
    blocker.listen()
    try:
        run = runs(tmp_path, extra_env={"BLUFF_PORT": str(blocker.getsockname()[1])})
        assert run.wait_exit(timeout=40) == 1
        assert "Bluff is running." not in run.lines
        assert not (tmp_path / "fake.pid").exists()
        assert wait_until(lambda: not marked_pids(run.mark), 5)
        assert not list(run.tmpdir.glob("bluff-start.*"))
        assert str(run.port) in run.stderr()
    finally:
        blocker.close()


def test_server_failing_to_start_exits_1_without_tunnel(tmp_path, runs):
    run = runs(tmp_path, extra_env={"BLUFF_PORT": "not-a-port"})
    assert run.wait_exit(timeout=40) == 1
    assert "Bluff is running." not in run.lines
    assert not (tmp_path / "fake.pid").exists()
    assert wait_until(lambda: not marked_pids(run.mark), 5)
    assert not list(run.tmpdir.glob("bluff-start.*"))


def test_missing_uv_exits_1(tmp_path, runs):
    run = runs(tmp_path, extra_env={"PATH": "/usr/bin:/bin"})
    assert run.wait_exit() == 1
    assert "uv" in run.stderr()
    assert "Bluff is running." not in run.lines
    assert not list(run.tmpdir.glob("bluff-start.*"))
