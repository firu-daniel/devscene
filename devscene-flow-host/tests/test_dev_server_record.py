"""The rule this file exists to enforce: the dev server a run started is recorded in
`<stateDir>/.flow_walker_state/dev_servers/<quote(b, safe="")>.json`, written under
`RefusalStore`'s lock, and a missing or undecodable file reads as `None`; `own_processes` names the
run's processes and nobody else's; and `stop_dev_server` signals those alone, by id, `TERM` and then
`KILL`, keeps the record with a one-line answer while something may be left, and never raises.

The stops run over real child processes. Their table is planted, with each child listed while it is
alive, so these cases run where a sandbox refuses `ps`; the cases marked `_needs_ps` read the real
table. Every expected value is a literal written from the task plan's rules, never taken from the
output of the code under test. No case asserts a duration.

Deliberately not covered:
- What the module's docstring lists as not covered.
"""

import asyncio
import json
import os
import signal
import socket
import subprocess
import sys
import threading
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

import pytest

from devscene_flow_host.host.dev_server_record import (
    DevServerRecord,
    DevServerStore,
    KnownProcess,
    RunningProcess,
    own_processes,
    read_processes,
    seen_again,
    stop_dev_server,
)
from devscene_flow_host.host.refusals import RefusalStore

_STATE = "harness-runs"
_BRANCH = "feat/x"
_LOG = "harness-runs/scratch/dev_server.log"
_BOUNDED_WAIT_SECONDS = 0.5
_FINISH_WAIT_SECONDS = 30.0

# Above every system's largest process id, so no planted process is the suite's own.
_LEADER = 9_000_001
_CHILD = 9_000_002
_GRANDCHILD = 9_000_003
_STRANGER = 9_000_009
_OTHER_GROUP = 9_000_100

_SLEEPER = "import time; print('ready', flush=True); time.sleep(300)"
_STUBBORN = "import signal; signal.signal(signal.SIGTERM, signal.SIG_IGN); " + _SLEEPER
_LISTENER = """\
import socket
server = socket.create_server(("127.0.0.1", 0))
print(server.getsockname()[1], flush=True)
while True:
    connection, _ = server.accept()
    connection.sendall(b"alive")
    connection.close()
"""
# Starts one process in its own group and one in a new group, and exits once its input closes.
_WRAPPER = """\
import subprocess, sys
quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL}
same = subprocess.Popen(["sleep", "300"], **quiet)
other = subprocess.Popen(["sleep", "300"], start_new_session=True, **quiet)
print(same.pid, other.pid, flush=True)
sys.stdin.read()
"""


def _ps_runs() -> bool:
    try:
        return subprocess.run(["ps", "-A"], capture_output=True).returncode == 0
    except OSError:
        return False


_needs_ps = pytest.mark.skipif(not _ps_runs(), reason="ps cannot be run here")


def _file(root: Path) -> Path:
    return root / "harness-runs/.flow_walker_state/dev_servers/feat%2Fx.json"


def _store(root: Path) -> DevServerStore:
    return DevServerStore(root, _STATE, _BRANCH)


def _record(*members: tuple[int, int], group: int = _LEADER, seen_at: int = 200) -> DevServerRecord:
    return DevServerRecord(
        port=3001,
        group=group,
        members=tuple(KnownProcess(pid, started) for pid, started in members),
        seen_at=seen_at,
        log=_LOG,
    )


# The record.


def test_a_record_reads_back_and_is_the_only_file_beside_the_lock(tmp_path: Path) -> None:
    store = _store(tmp_path)
    assert store.read() is None
    record = DevServerRecord(
        port=3001,
        group=41,
        members=(KnownProcess(41, 100), KnownProcess(42, 101)),
        seen_at=200,
        log="harness-runs/scratch/é.log",
        answered=True,
    )
    store.write(record)
    assert store.read() == record
    assert {path for path in tmp_path.rglob("*") if path.is_file()} == {
        _file(tmp_path),
        tmp_path / "harness-runs/.flow_walker_state/round_refusals/feat%2Fx.json.lock",
    }
    store.clear()
    store.clear()
    assert store.read() is None


def test_the_record_is_written_only_once_the_refusal_lock_is_free(tmp_path: Path) -> None:
    written = threading.Event()

    def write() -> None:
        _store(tmp_path).write(_record())
        written.set()

    thread = threading.Thread(target=write, daemon=True)
    with RefusalStore(tmp_path, _STATE, _BRANCH).lock():
        thread.start()
        assert not written.wait(_BOUNDED_WAIT_SECONDS)
        assert not _file(tmp_path).exists()
    assert written.wait(_FINISH_WAIT_SECONDS)
    thread.join(_FINISH_WAIT_SECONDS)
    assert _file(tmp_path).is_file()


_VALID: dict[str, object] = {
    "version": 1,
    "port": 3001,
    "group": 41,
    "members": [{"pid": 41, "started": 100}],
    "seen_at": 200,
    "log": "a.log",
    "answered": False,
}


def test_the_document_the_undecodable_cases_change_decodes(tmp_path: Path) -> None:
    _file(tmp_path).parent.mkdir(parents=True)
    _file(tmp_path).write_text(json.dumps(_VALID), encoding="utf-8")
    assert _store(tmp_path).read() == DevServerRecord(
        port=3001, group=41, members=(KnownProcess(41, 100),), seen_at=200, log="a.log"
    )


_CHANGES: tuple[dict[str, object], ...] = (
    {"version": 2},
    {"more": 1},
    {"port": "3001"},
    {"group": None},
    {"seen_at": True},
    {"members": {}},
    {"members": [41]},
    {"members": [{"pid": 41}]},
    {"members": [{"pid": 41, "started": "100"}]},
    {"log": None},
    {"answered": 1},
)


@pytest.mark.parametrize(
    "raw",
    [b"{", b"\xff", b"[]", *(json.dumps({**_VALID, **change}).encode() for change in _CHANGES)],
)
def test_an_undecodable_record_reads_as_none(tmp_path: Path, raw: bytes) -> None:
    _file(tmp_path).parent.mkdir(parents=True)
    _file(tmp_path).write_bytes(raw)
    assert _store(tmp_path).read() is None


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        DevServerStore(tmp_path, _STATE, "")
    assert str(raised.value) == "a walk's branch is empty"


# The process table.


def _plant_ps(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    directory = tmp_path / "bin"
    directory.mkdir()
    ps = directory / "ps"
    ps.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    ps.chmod(0o755)
    monkeypatch.setenv("PATH", f"{directory}{os.pathsep}{os.environ['PATH']}")


def test_the_table_is_read_from_one_fixed_call_of_ps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    called = tmp_path / "called"
    _plant_ps(
        tmp_path,
        monkeypatch,
        f"echo \"$* LC_ALL=$LC_ALL TZ=$TZ\" > '{called}'\n"
        "echo '    1     0     1 Ss   Thu Jan  1 00:00:05 1970    '\n"
        "echo '   41     1    41 S+   Fri Jan  2 00:00:00 1970'\n"
        "echo '   42    41    41 Z    Fri Jan  2 00:00:01 1970'\n"
        "echo '   43    41    41 Z    -'\n"
        "echo '   44    41    41 S    -'\n"
        "echo 'not a process'\n",
    )
    monkeypatch.setenv("LC_ALL", "ro_RO.UTF-8")
    monkeypatch.setenv("TZ", "Europe/Bucharest")
    assert asyncio.run(read_processes()) == (
        RunningProcess(pid=1, parent=0, group=1, started=5),
        RunningProcess(pid=41, parent=1, group=41, started=86400),
    )
    assert called.read_text(encoding="utf-8") == (
        "-A -o pid=,ppid=,pgid=,stat=,lstart= LC_ALL=C TZ=UTC0\n"
    )


@pytest.mark.parametrize(
    "body", ["echo '41 1 41 S Fri Jan  2 00:00:00 1970'\nexit 1\n", "exit 0\n"]
)
def test_a_ps_that_fails_or_lists_nothing_reads_as_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, body: str
) -> None:
    _plant_ps(tmp_path, monkeypatch, body)
    assert asyncio.run(read_processes()) is None


def test_a_ps_that_cannot_be_run_reads_as_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    assert asyncio.run(read_processes()) is None


# Whose a process is.


def _own(record: DevServerRecord, *table: RunningProcess) -> list[int]:
    return [process.pid for process in own_processes(record, table)]


def test_a_recorded_id_with_its_start_time_is_the_runs_in_any_group() -> None:
    record = _record((_LEADER, 100), (_CHILD, 101))
    assert _own(
        record,
        RunningProcess(_LEADER, 1, _LEADER, 100),
        RunningProcess(_CHILD, 1, _OTHER_GROUP, 101),
        RunningProcess(_STRANGER, 1, _OTHER_GROUP, 101),
    ) == [_LEADER, _CHILD]


def test_a_reused_id_is_somebody_elses_and_so_are_its_children() -> None:
    record = _record((_LEADER, 100))
    assert (
        _own(
            record,
            # Started before `seen_at` and leading the recorded group, so only its id tells.
            RunningProcess(_LEADER, 1, _LEADER, 150),
            RunningProcess(_CHILD, _LEADER, _OTHER_GROUP, 151),
        )
        == []
    )


def test_the_group_is_the_runs_while_a_recorded_member_is_alive_in_it() -> None:
    late = RunningProcess(_CHILD, 1, _LEADER, 999)
    record = _record((_LEADER, 100))
    assert _own(record, RunningProcess(_LEADER, 1, _LEADER, 100), late) == [_LEADER, _CHILD]
    assert _own(record, RunningProcess(_LEADER, 1, _OTHER_GROUP, 100), late) == [_LEADER]


@pytest.mark.parametrize(
    ("started", "own"),
    [(99, []), (100, [_CHILD]), (200, [_CHILD]), (201, [])],
)
def test_without_a_live_member_the_group_counts_only_between_the_first_start_and_seen_at(
    started: int, own: list[int]
) -> None:
    record = _record((_GRANDCHILD, 120), (_LEADER, 100))
    assert _own(record, RunningProcess(_CHILD, 1, _LEADER, started)) == own


def test_a_descendant_is_the_runs_whatever_its_group_and_its_place_in_the_table() -> None:
    record = _record((_LEADER, 100))
    assert _own(
        record,
        RunningProcess(_GRANDCHILD, _CHILD, _OTHER_GROUP, 999),
        RunningProcess(_CHILD, _LEADER, _CHILD, 998),
        RunningProcess(_LEADER, 1, _LEADER, 100),
        RunningProcess(_STRANGER, 1, _OTHER_GROUP, 999),
    ) == [_GRANDCHILD, _CHILD, _LEADER]


def test_the_callers_process_and_group_are_never_the_runs() -> None:
    caller, group = os.getpid(), os.getpgrp()
    record = _record((caller, 100), (_LEADER, 100), group=group)
    assert (
        _own(
            record,
            RunningProcess(caller, _LEADER, _OTHER_GROUP, 100),
            RunningProcess(_LEADER, 1, group, 100),
            RunningProcess(_CHILD, _LEADER, group, 101),
        )
        == []
    )


def test_the_machines_first_processes_are_never_the_runs() -> None:
    record = _record((0, 100), (1, 100), group=1)
    table = (RunningProcess(0, 0, 0, 100), RunningProcess(1, 0, 1, 100))
    assert _own(record, *table, RunningProcess(_CHILD, 1, _CHILD, 101)) == []


def test_seen_again_records_the_live_processes_and_the_time() -> None:
    record = _record((_LEADER, 100))
    table = (
        RunningProcess(_CHILD, 1, _LEADER, 150),
        RunningProcess(_GRANDCHILD, _CHILD, _OTHER_GROUP, 160),
    )
    assert seen_again(record, table, 300) == _record((_CHILD, 150), (_GRANDCHILD, 160), seen_at=300)
    assert seen_again(record, (RunningProcess(_STRANGER, 1, _STRANGER, 150),), 300) == record


def test_a_group_the_run_has_left_is_not_claimed_for_the_program_that_takes_it() -> None:
    record = _record((_LEADER, 100), (_CHILD, 101))
    child = RunningProcess(_CHILD, 1, _OTHER_GROUP, 101)
    stranger = RunningProcess(_STRANGER, 1, _LEADER, 250)
    record = seen_again(record, (child, stranger), 300)
    assert record == _record((_CHILD, 101), seen_at=200)
    assert _own(record, child, stranger) == [_CHILD]


# The stop, over real processes.


class _Children:
    """Real children of the suite, and the table that lists each one while it is alive."""

    def __init__(self) -> None:
        self._rows: list[tuple[subprocess.Popen[str], RunningProcess]] = []

    def start(
        self, script: str, *, started: int, group: int = 0, parent: int = 1
    ) -> tuple[subprocess.Popen[str], str]:
        """The child, in process group `group` or leading a new one, and its first line."""
        child = subprocess.Popen(
            [sys.executable, "-c", script],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            text=True,
            process_group=group,
        )
        row = RunningProcess(child.pid, parent, group or child.pid, started)
        self._rows.append((child, row))
        assert child.stdout is not None
        return child, child.stdout.readline().strip()

    async def table(self) -> Sequence[RunningProcess]:
        return [row for child, row in self._rows if child.poll() is None]

    def end(self) -> None:
        for child, _ in self._rows:
            child.kill()
            child.wait()
            if child.stdout is not None:
                child.stdout.close()


@pytest.fixture
def children() -> Iterator[_Children]:
    started = _Children()
    yield started
    started.end()


def _stop(
    root: Path, children: _Children, wait_seconds: float = _FINISH_WAIT_SECONDS
) -> str | None:
    return asyncio.run(
        stop_dev_server(
            root, _STATE, _BRANCH, read_processes=children.table, wait_seconds=wait_seconds
        )
    )


def test_a_child_whose_leader_exited_is_stopped(tmp_path: Path, children: _Children) -> None:
    leader, _ = children.start(_SLEEPER, started=100)
    child, _ = children.start(_SLEEPER, started=101, group=leader.pid)
    leader.kill()
    leader.wait()
    _store(tmp_path).write(_record((leader.pid, 100), group=leader.pid))
    assert _stop(tmp_path, children) is None
    assert child.poll() == -signal.SIGTERM
    assert _store(tmp_path).read() is None


def test_a_child_in_another_group_is_stopped_with_its_parent(
    tmp_path: Path, children: _Children
) -> None:
    leader, _ = children.start(_SLEEPER, started=100)
    child, _ = children.start(_SLEEPER, started=300, parent=leader.pid)
    _store(tmp_path).write(_record((leader.pid, 100), group=leader.pid))
    assert _stop(tmp_path, children) is None
    assert (leader.poll(), child.poll()) == (-signal.SIGTERM, -signal.SIGTERM)
    assert _store(tmp_path).read() is None


def test_a_process_that_ignores_term_is_killed(tmp_path: Path, children: _Children) -> None:
    leader, _ = children.start(_SLEEPER, started=100)
    # Known only through its parent, which `TERM` ends first.
    child, _ = children.start(_STUBBORN, started=300, parent=leader.pid)
    _store(tmp_path).write(_record((leader.pid, 100), group=leader.pid))
    assert _stop(tmp_path, children, _BOUNDED_WAIT_SECONDS) is None
    assert (leader.poll(), child.poll()) == (-signal.SIGTERM, -signal.SIGKILL)
    assert _store(tmp_path).read() is None


def test_a_process_with_a_reused_id_is_left_alone(tmp_path: Path, children: _Children) -> None:
    stranger, _ = children.start(_SLEEPER, started=150)
    _store(tmp_path).write(_record((stranger.pid, 100), group=stranger.pid))
    assert _stop(tmp_path, children) is None
    assert stranger.poll() is None
    assert _store(tmp_path).read() is None


def test_an_unrelated_listener_on_the_recorded_port_still_answers(
    tmp_path: Path, children: _Children
) -> None:
    listener, port = children.start(_LISTENER, started=150)
    leader, _ = children.start(_SLEEPER, started=100)
    _store(tmp_path).write(
        DevServerRecord(
            port=int(port),
            group=leader.pid,
            members=(KnownProcess(leader.pid, 100),),
            seen_at=200,
            log=_LOG,
            answered=True,
        )
    )
    assert _stop(tmp_path, children) is None
    assert leader.poll() == -signal.SIGTERM
    assert listener.poll() is None
    with socket.create_connection(("127.0.0.1", int(port)), _FINISH_WAIT_SECONDS) as connection:
        assert connection.recv(5) == b"alive"


@_needs_ps
def test_the_real_table_finds_what_a_wrapper_left_behind(tmp_path: Path) -> None:
    wrapper = subprocess.Popen(
        [sys.executable, "-c", _WRAPPER],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    left: list[int] = []
    try:
        assert wrapper.stdin is not None and wrapper.stdout is not None
        left = [int(pid) for pid in wrapper.stdout.readline().split()]
        table = asyncio.run(read_processes())
        assert table is not None
        (leader,) = [process for process in table if process.pid == wrapper.pid]
        record = _record((leader.pid, leader.started), group=leader.pid, seen_at=leader.started)
        record = seen_again(record, table, leader.started)
        assert {member.pid for member in record.members} == {wrapper.pid, *left}
        _store(tmp_path).write(record)
        wrapper.communicate()
        assert asyncio.run(stop_dev_server(tmp_path, _STATE, _BRANCH)) is None
        table = asyncio.run(read_processes())
        assert table is not None
        assert not {process.pid for process in table} & {wrapper.pid, *left}
        assert _store(tmp_path).read() is None
        left = []
    finally:
        wrapper.kill()
        wrapper.wait()
        for pid in left:
            os.kill(pid, signal.SIGKILL)


@_needs_ps
def test_a_stopped_process_its_parent_has_not_collected_counts_as_gone(tmp_path: Path) -> None:
    server = subprocess.Popen(["sleep", "300"], start_new_session=True)
    try:
        table = asyncio.run(read_processes())
        assert table is not None
        (leader,) = [process for process in table if process.pid == server.pid]
        _store(tmp_path).write(_record((leader.pid, leader.started), group=leader.pid))
        assert asyncio.run(stop_dev_server(tmp_path, _STATE, _BRANCH)) is None
        assert _store(tmp_path).read() is None
        assert server.wait() == -signal.SIGTERM
    finally:
        server.kill()
        server.wait()


# The stop, over planted tables.


class _Planted:
    """Answers each planted table in turn, the last one again and again, and keeps the signals."""

    def __init__(self, *tables: Sequence[RunningProcess] | None) -> None:
        self._tables = list(tables)
        self.sent: list[tuple[int, int]] = []
        self.on_signal: Callable[[], None] = lambda: None

    async def read(self) -> Sequence[RunningProcess] | None:
        return self._tables.pop(0) if len(self._tables) > 1 else self._tables[0]

    def send(self, pid: int, signal_number: int) -> None:
        self.on_signal()
        self.sent.append((pid, signal_number))

    def stop(self, root: Path) -> str | None:
        return asyncio.run(
            stop_dev_server(
                root,
                _STATE,
                _BRANCH,
                read_processes=self.read,
                send_signal=self.send,
                wait_seconds=0.0,
            )
        )


_LEADER_ROW = RunningProcess(_LEADER, 1, _LEADER, 100)
_CHILD_ROW = RunningProcess(_CHILD, _LEADER, _OTHER_GROUP, 150)


def test_without_a_record_nothing_is_read_or_signalled(tmp_path: Path) -> None:
    async def read() -> None:
        raise AssertionError("the table was read")

    assert asyncio.run(stop_dev_server(tmp_path, _STATE, _BRANCH, read_processes=read)) is None
    assert list(tmp_path.iterdir()) == []


def test_an_unreadable_table_signals_nothing_and_keeps_the_record(tmp_path: Path) -> None:
    record = _record((_LEADER, 100), (_CHILD, 150))
    _store(tmp_path).write(record)
    planted = _Planted(None)
    assert planted.stop(tmp_path) == (
        "the run's dev server on port 3001 may still be running (process ids: 9000001, 9000002): "
        "the process table cannot be read"
    )
    assert planted.sent == []
    assert _store(tmp_path).read() == record


def test_a_process_alive_after_kill_is_named_and_stays_recorded(tmp_path: Path) -> None:
    _store(tmp_path).write(_record((_LEADER, 100)))
    # The child's parent is gone after the first signals, so only the record still knows it.
    orphan = RunningProcess(_CHILD, 1, _OTHER_GROUP, 150)
    planted = _Planted((_LEADER_ROW, _CHILD_ROW), (orphan,))
    recorded: list[set[int]] = []

    def note_members() -> None:
        held = _store(tmp_path).read()
        assert held is not None
        recorded.append({member.pid for member in held.members})

    planted.on_signal = note_members
    assert planted.stop(tmp_path) == (
        "the run's dev server on port 3001 may still be running (process ids: 9000002): "
        "still alive after KILL"
    )
    assert planted.sent == [
        (_LEADER, signal.SIGTERM),
        (_CHILD, signal.SIGTERM),
        (_CHILD, signal.SIGKILL),
    ]
    assert recorded[0] == {_LEADER, _CHILD}
    held = _store(tmp_path).read()
    assert held is not None
    assert KnownProcess(_CHILD, 150) in held.members


@pytest.mark.parametrize("error", [ProcessLookupError(), PermissionError(1, "not permitted")])
def test_a_refused_signal_does_not_end_the_stop(tmp_path: Path, error: OSError) -> None:
    _store(tmp_path).write(_record((_LEADER, 100)))
    planted = _Planted((_LEADER_ROW, _CHILD_ROW), ())

    def refuse() -> None:
        raise error

    planted.on_signal = refuse
    assert planted.stop(tmp_path) is None
    assert _store(tmp_path).read() is None


def test_a_reader_that_raises_is_answered_as_one_line(tmp_path: Path) -> None:
    async def read() -> None:
        raise RuntimeError("two\nlines")

    record = _record((_LEADER, 100))
    _store(tmp_path).write(record)
    assert asyncio.run(stop_dev_server(tmp_path, _STATE, _BRANCH, read_processes=read)) == (
        "the run's dev server on port 3001 may still be running (process ids: 9000001): "
        "RuntimeError: two lines"
    )
    assert _store(tmp_path).read() == record


def test_a_record_that_cannot_be_read_is_answered_as_one_line(tmp_path: Path) -> None:
    _file(tmp_path).mkdir(parents=True)
    answer = asyncio.run(stop_dev_server(tmp_path, _STATE, _BRANCH))
    assert answer is not None
    assert answer.startswith(
        "the record of the run's dev server cannot be read: IsADirectoryError: "
    )
    assert "\n" not in answer
