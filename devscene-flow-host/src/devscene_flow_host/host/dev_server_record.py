"""The dev server a run started for its interactive tests: its record, whose a process is, and the
stop that signals the run's own processes alone.

Branch `b`'s record is
`<repo_root>/<stateDir>/.flow_walker_state/dev_servers/<quote(b, safe="")>.json`. It has no bash
reader. Starting the server and writing its first record is the caller's.

The rule:
- No file, and one that does not decode, both read as `None`.
- `write` and `clear` take `RefusalStore`'s lock themselves, and `stop_dev_server` calls both, so a
  caller never holds that lock around any of them: it is not re-entrant. `read` takes none, because
  `write` replaces the file whole.
- `own_processes` alone decides which processes are the run's. An id counts only with its start
  time, and one that now has another start time is somebody else's. The caller's own process and
  process group are never the run's.
- `seen_again` moves `seen_at` only while the server's group holds a process of the run's. A group
  id is free for another program once its group is empty, and a later `seen_at` would claim that
  program's processes.
- `stop_dev_server` signals process ids, each read from the process table just before, and never a
  port or a process group. `plugin/scripts/kill-dev-server.sh` is not called, because it stops
  whatever listens on the port. The record is written before the first signal, so a call killed in
  between leaves the next one every process it knew of.

Deliberately not covered:
- A process the server started after `seen_at` in its group, once every recorded process is gone:
  nothing tells it from a stranger's, so it is left running.
- A process that took a new group and lost its parent between two readings of the table.
- An id reused between a reading of the table and the signal that follows it.
- A clock set while the server runs, where `ps` derives start times from it: the recorded processes
  then read as somebody else's and are left running.
"""

import asyncio
import calendar
import contextlib
import json
import os
import re
import signal
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.text import one_line

DEV_SERVERS_DIRECTORY: Final = "dev_servers"
PROCESSES_ARGV: Final = ("ps", "-A", "-o", "pid=,ppid=,pgid=,stat=,lstart=")
STOP_WAIT_SECONDS: Final = 10.0
NOT_STOPPED_LINE: Final = (
    "the run's dev server on port {port} may still be running (process ids: {ids}): {cause}"
)
RECORD_UNREADABLE_LINE: Final = "the record of the run's dev server cannot be read: {cause}"
TABLE_UNREADABLE_CAUSE: Final = "the process table cannot be read"
STILL_ALIVE_CAUSE: Final = "still alive after KILL"

_VERSION: Final = 1
_DOCUMENT_KEYS: Final = frozenset(
    {"version", "port", "group", "members", "seen_at", "log", "answered"}
)
_MEMBER_KEYS: Final = frozenset({"pid", "started"})
_POLL_SECONDS: Final = 0.1
# Start times are kept from one call to the next, so no call's own time zone may change them.
_PROCESSES_ENVIRON: Final = {"LC_ALL": "C", "TZ": "UTC0"}
_START_FORMAT: Final = "%a %b %d %H:%M:%S %Y"
_PROCESS_LINE: Final = re.compile(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S.*?)\s*")
_ZOMBIE: Final = "Z"


@dataclass(frozen=True)
class KnownProcess:
    """`started` is in whole seconds since the epoch, as every time in this module."""

    pid: int
    started: int


@dataclass(frozen=True)
class RunningProcess:
    pid: int
    parent: int
    group: int
    started: int


@dataclass(frozen=True)
class DevServerRecord:
    """`group` is the process group the start command leads, `seen_at` when `members` were last
    read, `log` the path of the server's output, and `answered` whether the server has answered."""

    port: int
    group: int
    members: tuple[KnownProcess, ...]
    seen_at: int
    log: str
    answered: bool = False


ProcessReader = Callable[[], Awaitable[Sequence[RunningProcess] | None]]
ProcessSignaller = Callable[[int, int], None]


def dev_server_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / DEV_SERVERS_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


class DevServerStore:
    """The record of the dev server branch `branch`'s run started."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = dev_server_path(repo_root, state_dir, branch)
        self._lock = RefusalStore(repo_root, state_dir, branch).lock

    def read(self) -> DevServerRecord | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        return _decode(raw)

    def write(self, record: DevServerRecord) -> None:
        document = {
            "version": _VERSION,
            "port": record.port,
            "group": record.group,
            "members": [
                {"pid": member.pid, "started": member.started} for member in record.members
            ],
            "seen_at": record.seen_at,
            "log": record.log,
            "answered": record.answered,
        }
        with self._lock():
            replace_file(self._path, json.dumps(document).encode("ascii"))

    def clear(self) -> None:
        with self._lock():
            self._path.unlink(missing_ok=True)


async def read_processes() -> tuple[RunningProcess, ...] | None:
    """Every live process, or `None` when `ps` cannot be run, fails or lists none. A zombie is
    left out: it runs nothing, and one whose parent never collects it would look alive for ever."""
    try:
        process = await asyncio.create_subprocess_exec(
            *PROCESSES_ARGV,
            env={**os.environ, **_PROCESSES_ENVIRON},
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
    except OSError:
        return None
    try:
        stdout, _ = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    if process.returncode != 0:
        return None
    lines = stdout.decode("utf-8", errors="replace").splitlines()
    return tuple(found for found in map(_running_process, lines) if found is not None) or None


def own_processes(
    record: DevServerRecord, table: Sequence[RunningProcess]
) -> tuple[RunningProcess, ...]:
    """The processes of `table` that are the run's, in the table's order. One is when:
    - its id and start time are a recorded member's;
    - it is in `record.group`, and so is a recorded member that is alive;
    - it is in `record.group`, and started between the first recorded start time and `seen_at`;
    - its parent, or a parent further up, is the run's by one of the rules above."""
    started = {member.pid: member.started for member in record.members}
    first = min(started.values(), default=None)
    caller, caller_group = os.getpid(), os.getpgrp()
    # To `kill`, id 0 is the caller's own group; id 1 adopts every orphan of the machine.
    candidates = [
        process
        for process in table
        if process.pid > 1
        and process.pid != caller
        and process.group != caller_group
        and started.get(process.pid, process.started) == process.started
    ]
    group_is_held = any(
        process.pid in started and process.group == record.group for process in candidates
    )
    own: set[int] = set()
    children: dict[int, list[int]] = {}
    for process in candidates:
        children.setdefault(process.parent, []).append(process.pid)
        in_time = first is not None and first <= process.started <= record.seen_at
        if process.pid in started or (process.group == record.group and (group_is_held or in_time)):
            own.add(process.pid)
    unvisited = list(own)
    while unvisited:
        for child in children.get(unvisited.pop(), ()):
            if child not in own:
                own.add(child)
                unvisited.append(child)
    return tuple(process for process in candidates if process.pid in own)


def seen_again(
    record: DevServerRecord, table: Sequence[RunningProcess], read_at: int
) -> DevServerRecord:
    """`record` with the run's processes in `table` as its members; unchanged when none is alive.
    `read_at` is a time before the table was read."""
    own = own_processes(record, table)
    if not own:
        return record
    group_lives = any(process.group == record.group for process in own)
    return replace(
        record,
        members=tuple(KnownProcess(process.pid, process.started) for process in own),
        seen_at=read_at if group_lives else record.seen_at,
    )


async def stop_dev_server(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    read_processes: ProcessReader = read_processes,
    send_signal: ProcessSignaller = os.kill,
    wait_seconds: float = STOP_WAIT_SECONDS,
) -> str | None:
    """Stops the recorded server and removes its record, or does nothing without a record. The
    answer is `None`, or one line when something may be left, whose record then stays.

    `TERM` goes to each of the run's processes, then `KILL` to those left after `wait_seconds`,
    which get as long again. No `Exception` escapes."""
    record: DevServerRecord | None = None
    try:
        store = DevServerStore(repo_root, state_dir, branch)
        record = store.read()
        if record is None:
            return None
        for signal_number in (signal.SIGTERM, signal.SIGKILL):
            signalled: set[KnownProcess] = set()
            deadline = time.monotonic() + wait_seconds
            while True:
                read_at = int(time.time())
                table = await read_processes()
                if table is None:
                    return _not_stopped(record, TABLE_UNREADABLE_CAUSE)
                if not own_processes(record, table):
                    store.clear()
                    return None
                seen = seen_again(record, table, read_at)
                gained = not set(seen.members) <= set(record.members)
                record = seen
                if gained:
                    # An unwritten record costs a later call some processes, never this stop.
                    with contextlib.suppress(OSError):
                        store.write(record)
                if signalled and time.monotonic() >= deadline:
                    break
                for member in record.members:
                    if member not in signalled:
                        signalled.add(member)
                        # Gone already, or refused: the next reading of the table tells which.
                        with contextlib.suppress(OSError):
                            send_signal(member.pid, signal_number)
                await asyncio.sleep(_POLL_SECONDS)
        return _not_stopped(record, STILL_ALIVE_CAUSE)
    except Exception as error:
        cause = one_line(f"{type(error).__name__}: {error}")
        if record is None:
            return RECORD_UNREADABLE_LINE.format(cause=cause)
        return _not_stopped(record, cause)


def _not_stopped(record: DevServerRecord, cause: str) -> str:
    ids = ", ".join(str(member.pid) for member in record.members)
    return NOT_STOPPED_LINE.format(port=record.port, ids=ids, cause=cause)


def _running_process(line: str) -> RunningProcess | None:
    match = _PROCESS_LINE.fullmatch(line)
    if match is None or match.group(4).startswith(_ZOMBIE):
        return None
    try:
        started = calendar.timegm(time.strptime(match.group(5), _START_FORMAT))
    except ValueError:
        return None
    return RunningProcess(
        pid=int(match.group(1)),
        parent=int(match.group(2)),
        group=int(match.group(3)),
        started=started,
    )


def _decode(raw: bytes) -> DevServerRecord | None:
    try:
        document = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None
    if not isinstance(document, dict) or document.keys() != _DOCUMENT_KEYS:
        return None
    port, group, seen_at = document["port"], document["group"], document["seen_at"]
    entries, log, answered = document["members"], document["log"], document["answered"]
    if document["version"] != _VERSION or not all(map(_is_integer, (port, group, seen_at))):
        return None
    if not isinstance(log, str) or not isinstance(answered, bool) or not isinstance(entries, list):
        return None
    members: list[KnownProcess] = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.keys() != _MEMBER_KEYS:
            return None
        if not all(map(_is_integer, entry.values())):
            return None
        members.append(KnownProcess(entry["pid"], entry["started"]))
    return DevServerRecord(port, group, tuple(members), seen_at, log, answered)


def _is_integer(value: object) -> bool:
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    return isinstance(value, int) and not isinstance(value, bool)
