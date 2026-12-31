"""The rule this file exists to enforce: `ensure_dev_server` answers `Ready` only for a server of
the run's own that answers, which outlives the call and serves the next one; it tries three times at
most, however many calls that takes; after `NotStarted` and `Halted` no process of the run's is
alive; and a call killed before the start was recorded starts nothing.

The servers are real, run by the planted `dev.py` through the plugin's real scripts. Where a sandbox
refuses `ps`, `lsof` lists the processes instead, with the time each was first seen as its start.
Every expected value is a literal written from the task plan's rules, never taken from the output of
the code under test. No case asserts a duration.

Deliberately not covered:
- What the module's docstring lists as not covered.
- The real lengths of the two waits, and an answered server that stops answering while it lives,
  which only a wait can tell.
"""

import asyncio
import contextlib
import http.client
import json
import os
import random
import shutil
import signal
import socket
import subprocess
import sys
import time
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

import pytest

from devscene_flow_host.host.dev_server import (
    DevServerRequest,
    DevServerStarting,
    Halted,
    NotStarted,
    Ready,
    ensure_dev_server,
)
from devscene_flow_host.host.dev_server_record import (
    DevServerStore,
    RunningProcess,
    read_processes,
)

_PLUGIN = Path(__file__).resolve().parents[2] / "plugin"
_STATE = "harness-runs"
_BRANCH = "feat/x"
_FINISH_WAIT_SECONDS = 30.0
_BOUNDED_WAIT_SECONDS = 0.5

# `<mode> <port>`. Each run of it as the command adds one `<process group> <port>` line to `starts`.
_DEV = """\
import pathlib, socketserver, subprocess, sys, time, os
root = pathlib.Path(__file__).parent
mode, port = sys.argv[1], int(sys.argv[2])
quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}

class Page(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.recv(4096)
        self.request.sendall(b"HTTP/1.0 200 OK\\r\\nContent-Length: 2\\r\\n\\r\\nok")

class Server(socketserver.TCPServer):
    allow_reuse_address = True

def serve():
    try:
        server = Server(("127.0.0.1", port), Page)
    except OSError:
        time.sleep(300)
    server.serve_forever()

if mode != "serve":
    with open(root / "starts", "a") as starts:
        starts.write(f"{os.getpgrp()} {port}\\n")
if mode == "wrapper":
    subprocess.Popen([sys.executable, __file__, "serve", str(port)], **quiet)
elif mode == "failing":
    subprocess.Popen(["sleep", "300"], **quiet)
    sys.exit("boom")
elif mode == "naming":
    (root / "server.log").write_text("no such module\\n")
    print((root / "line").read_text())
    sys.exit(1)
elif mode == "dying":
    print("bye")
elif mode == "silent":
    time.sleep(300)
elif mode == "wrapped_silent":
    subprocess.Popen(["sleep", "300"], **quiet)
else:
    while mode == "late" and not (root / "open").exists():
        time.sleep(0.05)
    serve()
"""


def _ps_runs() -> bool:
    try:
        return subprocess.run(["ps", "-A"], capture_output=True).returncode == 0
    except OSError:
        return False


_PS_RUNS = _ps_runs()


class _Listed:
    """The process table as `lsof` gives it. The start times are kept in a file, so that every
    process of a case reads the same ones."""

    def __init__(self, root: Path) -> None:
        self._seen = root / "first_seen.json"

    async def read(self) -> Sequence[RunningProcess] | None:
        listing = subprocess.run(
            ["lsof", "-w", "-d", "cwd", "-F", "pgR"], capture_output=True, text=True
        ).stdout
        seen: dict[str, int] = {}
        if self._seen.exists():
            seen = json.loads(self._seen.read_text(encoding="utf-8"))
        rows: list[RunningProcess] = []
        fields: dict[str, int] = {}
        for line in [*listing.splitlines(), "p0"]:
            if line[:1] == "p" and fields:
                started = seen.setdefault(str(fields["p"]), int(time.time()))
                rows.append(RunningProcess(fields["p"], fields["R"], fields["g"], started))
            if line[:1] in ("p", "g", "R"):
                fields[line[0]] = int(line[1:])
        self._seen.write_text(json.dumps(seen), encoding="utf-8")
        return rows


async def _unreadable() -> None:
    return None


def _never() -> bool:
    return False


class _Run:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.plugin = _PLUGIN
        self.read = read_processes if _PS_RUNS else _Listed(root).read
        self.halted: Callable[[], bool] = _never
        self.call_ends: Callable[[], bool] = _never
        self.waits: dict[str, str] = {}

    def plant(self, mode: str) -> int:
        """Configures the server and answers its port seed, a port that was free just now. A port
        the system picks is next to the one it picked for a case that runs beside this one."""
        while True:
            seed = random.randrange(10_000, 32_000)
            with socket.socket() as probe, contextlib.suppress(OSError):
                probe.bind(("127.0.0.1", seed))
                break
        (self.root / "dev.py").write_text(_DEV, encoding="utf-8")
        document = {
            "defaultBranch": "main",
            "commands": {"devServer": f"'{sys.executable}' dev.py {mode}"},
            "qa": {"portSeed": seed},
        }
        (self.root / "devscene.config.json").write_text(json.dumps(document), encoding="utf-8")
        return seed

    def ensure(self) -> Ready | NotStarted | Halted:
        environ = {**os.environ, "no_proxy": "localhost", **self.waits}
        request = DevServerRequest(self.root, _STATE, _BRANCH, self.plugin, environ)
        return asyncio.run(
            ensure_dev_server(
                request,
                halted=self.halted,
                call_ends=self.call_ends,
                read_processes=self.read,
            )
        )

    def starts(self) -> list[tuple[int, int]]:
        path = self.root / "starts"
        if not path.exists():
            return []
        lines = path.read_text(encoding="utf-8").splitlines()
        return [(int(group), int(port)) for group, port in map(str.split, lines)]

    def store(self) -> DevServerStore:
        return DevServerStore(self.root, _STATE, _BRANCH)

    def nothing_is_left(self) -> bool:
        deadline = time.monotonic() + _FINISH_WAIT_SECONDS
        while any(_lives(group) for group, _ in self.starts()):
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.05)
        return self.store().read() is None


def _lives(group: int) -> bool:
    # A dead leader this process has not collected would keep its group.
    with contextlib.suppress(ChildProcessError):
        os.waitpid(group, os.WNOHANG)
    try:
        os.killpg(group, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # macOS answers so for a group that holds only processes nobody has collected yet.
        pass
    return True


def _answers(port: int) -> bool:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=_FINISH_WAIT_SECONDS)
    try:
        connection.request("GET", "/")
        return connection.getresponse().read() == b"ok"
    except OSError:
        return False
    finally:
        connection.close()


@pytest.fixture
def run(tmp_path: Path) -> Iterator[_Run]:
    planted = _Run(tmp_path)
    yield planted
    groups = {group for group, _ in planted.starts()}
    record = planted.store().read()
    if record is not None:
        groups.add(record.group)
    for group in groups - {os.getpgrp()}:
        with contextlib.suppress(OSError):
            os.killpg(group, signal.SIGKILL)


@pytest.mark.parametrize("mode", ["wrapper", "foreground"])
def test_the_server_outlives_its_caller_and_serves_the_next_one(run: _Run, mode: str) -> None:
    run.plant(mode)
    answers = [
        subprocess.run(
            [sys.executable, __file__, str(run.root)], capture_output=True, text=True, check=True
        ).stdout
        for _ in range(2)
    ]
    ((_, port),) = run.starts()
    assert answers == [f"Ready(base_url='http://localhost:{port}', checked=True)\n"] * 2
    assert _answers(port)


def test_a_server_that_died_is_started_again_on_its_port(run: _Run) -> None:
    run.plant("foreground")
    first = run.ensure()
    ((group, port),) = run.starts()
    os.killpg(group, signal.SIGKILL)
    assert run.ensure() == first == Ready(f"http://localhost:{port}", checked=True)
    assert [started for _, started in run.starts()] == [port, port]


def test_a_failing_command_is_tried_three_times(run: _Run) -> None:
    run.plant("failing")
    assert run.ensure() == NotStarted("the command exited with status 1", "boom")
    assert len(run.starts()) == 3
    assert run.nothing_is_left()


@pytest.mark.parametrize(
    "form", ["LOG: {path}", "dev-server: the development server exited immediately — see {path}"]
)
def test_the_end_of_the_log_the_command_names_is_given(run: _Run, form: str) -> None:
    run.plant("naming")
    line = form.format(path=run.root / "server.log")
    (run.root / "line").write_text(line, encoding="utf-8")
    result = run.ensure()
    assert result == NotStarted("the command exited with status 1", f"{line}\nno such module")


def test_a_server_that_dies_is_tried_three_times(run: _Run) -> None:
    port = run.plant("dying")
    assert run.ensure() == NotStarted(f"the server on port {port} died", "bye")
    assert len(run.starts()) == 3
    assert run.nothing_is_left()


@pytest.mark.parametrize(
    ("mode", "wait"),
    [("silent", "PD_DEV_SERVER_COMMAND_SECS"), ("wrapped_silent", "PD_DEV_SERVER_ANSWER_SECS")],
)
def test_a_server_that_never_answers_is_tried_three_times_over_all_calls(
    run: _Run, mode: str, wait: str
) -> None:
    port = run.plant(mode)
    run.call_ends = lambda: True
    with pytest.raises(DevServerStarting) as raised:
        run.ensure()
    assert str(raised.value) == f"the dev server on port {port} is still starting"
    run.waits = {wait: "0"}
    run.call_ends = _never
    assert run.ensure() == NotStarted(f"the server on port {port} did not answer in time")
    # The logs count the attempts: a command stopped at once may not have noted its start.
    assert sorted(path.name for path in (run.root / _STATE / "scratch").glob("*.log")) == [
        "dev_server-feat_x-1.log",
        "dev_server-feat_x-2.log",
        "dev_server-feat_x-3.log",
    ]
    assert run.nothing_is_left()


def test_the_next_call_goes_on_with_the_wait_of_an_ended_one(run: _Run) -> None:
    run.plant("late")
    run.call_ends = lambda: True
    with pytest.raises(DevServerStarting):
        run.ensure()
    (run.root / "open").touch()
    run.call_ends = _never
    result = run.ensure()
    ((_, port),) = run.starts()
    assert result == Ready(f"http://localhost:{port}", checked=True)


@pytest.mark.skipif(shutil.which("lsof") is None, reason="lsof is not here")
def test_a_port_taken_between_the_probe_and_the_start_is_left_to_its_owner(run: _Run) -> None:
    seed = run.plant("foreground")
    stranger = subprocess.Popen(
        [sys.executable, str(run.root / "dev.py"), "serve", str(seed)], start_new_session=True
    )
    try:
        deadline = time.monotonic() + _FINISH_WAIT_SECONDS
        while not _answers(seed):
            assert time.monotonic() < deadline
            time.sleep(0.05)
        # The first answer names the port as free although it is taken by now.
        run.plugin = run.root / "plugin"
        scripts = run.plugin / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy(_PLUGIN / "scripts/poll-dev-server.sh", scripts)
        (scripts / "find-free-port.sh").write_text(
            f"[ -e '{run.root}/probed' ] || {{ touch '{run.root}/probed'; echo {seed}; exit; }}\n"
            f"exec bash '{_PLUGIN}/scripts/find-free-port.sh' \"$1\"\n",
            encoding="utf-8",
        )
        result = run.ensure()
        (first, taken), (_, port) = run.starts()
        assert taken == seed != port
        assert result == Ready(f"http://localhost:{port}", checked=True)
        assert not _lives(first)
        assert _answers(seed)
    finally:
        stranger.kill()
        stranger.wait()


def test_without_a_process_table_an_answer_counts_unchecked(run: _Run) -> None:
    run.plant("wrapper")
    run.read = _unreadable
    first = run.ensure()
    ((_, port),) = run.starts()
    assert first == run.ensure() == Ready(f"http://localhost:{port}", checked=False)
    assert len(run.starts()) == 1


def test_without_a_process_table_what_may_be_left_is_named_and_not_replaced(run: _Run) -> None:
    port = run.plant("silent")
    run.read = _unreadable
    run.waits = {"PD_DEV_SERVER_COMMAND_SECS": "0"}
    result = run.ensure()
    record = run.store().read()
    assert record is not None
    assert result == NotStarted(
        f"the server on port {port} did not answer in time; the run's dev server on port {port} "
        f"may still be running (process ids: {record.group}): the process table cannot be read"
    )
    assert record.log == "harness-runs/scratch/dev_server-feat_x-1.log"
    # Once the user has ended it by hand, the next call starts a new one.
    os.killpg(record.group, signal.SIGKILL)
    deadline = time.monotonic() + _FINISH_WAIT_SECONDS
    while _lives(record.group):
        assert time.monotonic() < deadline
        time.sleep(0.05)
    run.plant("foreground")
    run.waits = {}
    assert isinstance(run.ensure(), Ready)


def test_a_halt_during_the_wait_leaves_nothing(run: _Run) -> None:
    run.plant("silent")
    run.halted = lambda: bool(run.starts())
    assert run.ensure() == Halted()
    assert len(run.starts()) == 1
    assert run.nothing_is_left()


def test_a_halt_before_the_start_starts_nothing(run: _Run) -> None:
    run.plant("foreground")
    run.halted = lambda: True
    assert run.ensure() == Halted()
    assert run.starts() == []


def test_without_a_command_the_recorded_server_is_stopped(run: _Run) -> None:
    run.plant("foreground")
    assert isinstance(run.ensure(), Ready)
    (run.root / "devscene.config.json").write_text('{"defaultBranch": "main"}', encoding="utf-8")
    assert run.ensure() == NotStarted("commands.devServer is not set in devscene.config.json")
    assert run.nothing_is_left()


def test_without_a_free_port_the_cause_is_the_scripts_line(run: _Run) -> None:
    run.plant("foreground")
    run.plugin = run.root / "plugin"
    (run.plugin / "scripts").mkdir(parents=True)
    (run.plugin / "scripts/find-free-port.sh").write_text(
        "echo 'none left' >&2\nexit 1\n", encoding="utf-8"
    )
    assert run.ensure() == NotStarted("no free port was found: none left")


def test_a_call_killed_before_the_record_starts_no_server(run: _Run) -> None:
    run.plant("foreground")
    killed = subprocess.run([sys.executable, __file__, str(run.root), "killed"])
    assert killed.returncode == -signal.SIGKILL
    time.sleep(_BOUNDED_WAIT_SECONDS)
    assert run.starts() == []


def _main(root: str, *killed: str) -> None:
    async def kill_the_caller() -> None:
        os.kill(os.getpid(), signal.SIGKILL)

    planted = _Run(Path(root))
    if killed:
        planted.read = kill_the_caller
    print(planted.ensure())


if __name__ == "__main__":
    _main(*sys.argv[1:])
