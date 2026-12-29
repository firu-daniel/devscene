"""Starts the dev server of a typed run's interactive tests and waits until it answers.

The rule:
- `find-free-port.sh` and `poll-dev-server.sh` come from the plugin. `commands.devServer` alone is
  the run copy's, read from its configuration and run from its root, because it serves the code
  under test.
- The command runs under a `bash` that leads a new session, with its output in a file and no pipe
  left open, so the server outlives the call. That `bash` waits for one line on its standard input.
  Its id and start time are recorded before the line is sent, so a call killed in between starts no
  server.
- That `bash` then writes the command's exit status to a file, which a later call reads too, and
  stays as a `sleep`. While it lives, `own_processes` knows everything in its group, so a server
  that a wrapper left behind is found even when no call read the process table in between. It
  counts as the run's when the server is stopped, and not as a server.
- The number of the attempt is in the log's name, so a later call goes on counting.
- `Ready`, and `DevServerStarting`, leave the server running. `NotStarted` and `Halted` come after
  `stop_dev_server`. When that leaves something, no other attempt is made, because a new record
  would replace the only trace of it. After any other exception, a cancellation included, stopping
  the recorded server is the caller's.
- `lsof` exits alike for a failure and for no listener, so on a port that answers both read as "no
  answer from `lsof`", and an own process alive is enough.
- The waits are `ANSWER_WAIT_SECONDS` after the command ended with `0` and `COMMAND_WAIT_SECONDS`
  while it runs, both measured from times any call can read. `ANSWER_WAIT_ENV` and
  `COMMAND_WAIT_ENV` shorten them for tests, through `capped_seconds`.

Deliberately not covered:
- What `own_processes` cannot tell, which `host/dev_server_record.py` lists.
- A server whose own output goes to a file that no line of the shipped wrapper's form names: the
  question then shows the command's output alone.
- Clearing the flow host's own variables from `environ`, which is the caller's.
"""

import asyncio
import contextlib
import os
import re
import signal
import subprocess
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

from devscene_flow_host.host.dev_server_record import (
    DevServerRecord,
    DevServerStore,
    KnownProcess,
    ProcessReader,
    RunningProcess,
    own_processes,
    read_processes,
    seen_again,
    stop_dev_server,
)
from devscene_flow_host.host.run_control import capped_seconds
from devscene_flow_host.host.screen_calls import branch_fold
from devscene_flow_host.records.branch_artifacts import SCRATCH_DIRECTORY
from devscene_flow_host.records.config import read_config

FREE_PORT_SCRIPT: Final = "scripts/find-free-port.sh"
POLL_SCRIPT: Final = "scripts/poll-dev-server.sh"
BASE_URL: Final = "http://localhost:{port}"
LOG_NAME: Final = "dev_server-{branch_fold}-{attempt}.log"
STATUS_SUFFIX: Final = ".exit"
LOG_LINES: Final = 20
MAX_ATTEMPTS: Final = 3

ANSWER_WAIT_SECONDS: Final = 60.0
COMMAND_WAIT_SECONDS: Final = 600.0
ANSWER_WAIT_ENV: Final = "PD_DEV_SERVER_ANSWER_SECS"
COMMAND_WAIT_ENV: Final = "PD_DEV_SERVER_COMMAND_SECS"

NO_COMMAND_CAUSE: Final = "commands.devServer is not set in devscene.config.json"
NO_PORT_CAUSE: Final = "no free port was found: {cause}"
COMMAND_FAILED_CAUSE: Final = "the command exited with status {status}"
SERVER_DIED_CAUSE: Final = "the server on port {port} died"
FOREIGN_LISTENER_CAUSE: Final = "port {port} is answered by a process that is not the run's"
NO_ANSWER_CAUSE: Final = "the server on port {port} did not answer in time"
STARTING_LINE: Final = "the dev server on port {port} is still starting"

_LOG_BYTES: Final = 8192
_ATTEMPT: Final = re.compile(r"-(\d+)\.log")
_STATUS: Final = re.compile(r"(\d+)\n")
# The two lines by which `cli/templates/scripts/start-dev-server.sh` names the server's own log.
_NAMED_LOG: Final = re.compile(r"(?:LOG: |.* — see )(/.+)")
_LOOK_SECONDS: Final = 2.0
# `$1` is the command with its port and `$2` the file for its exit status. A `read` that meets the
# end of its input fails.
_START_SCRIPT: Final = """\
read -r go || exit 1
bash -c "$1" </dev/null
echo "$?" >"$2"
exec sleep 86400 </dev/null >/dev/null 2>&1
"""


@dataclass(frozen=True)
class DevServerRequest:
    """`environ` is the environment of the server and of the scripts."""

    worktree: Path
    state_dir: str
    branch: str
    plugin_dir: Path
    environ: Mapping[str, str]


@dataclass(frozen=True)
class Ready:
    """`checked` is `False` when the process table could not be read, so that nothing shows whose
    server answered."""

    base_url: str
    checked: bool


@dataclass(frozen=True)
class NotStarted:
    """`log` is the end of the last attempt's output, then the end of the file the wrapper named in
    it. It is empty when no command ran."""

    cause: str
    log: str = ""


@dataclass(frozen=True)
class Halted:
    pass


class DevServerStarting(Exception):
    """The call is over and the server is still starting, for a later call to wait on."""


@dataclass(frozen=True)
class _Failed:
    cause: str
    next_seed: int


ListenerReader = Callable[[int, Mapping[str, str]], Awaitable[frozenset[int] | None]]


async def read_listeners(port: int, environ: Mapping[str, str]) -> frozenset[int] | None:
    """The ids of the processes that listen on `port`, or `None` when `lsof` names none."""
    argv = ("lsof", "-nP", "-t", f"-iTCP:{port}", "-sTCP:LISTEN")
    try:
        _, stdout, _ = await _run(argv, environ)
    except OSError:
        return None
    return frozenset(int(line) for line in stdout.split() if line.isdecimal()) or None


async def ensure_dev_server(
    request: DevServerRequest,
    *,
    halted: Callable[[], bool],
    call_ends: Callable[[], bool],
    read_processes: ProcessReader = read_processes,
    read_listeners: ListenerReader = read_listeners,
) -> Ready | NotStarted | Halted:
    """The run's own server, answering: the recorded one, or one started now.

    `halted` is true on STOP, the kill switch and PAUSE. When `call_ends` is true during a wait,
    `DevServerStarting` is raised. The caller holds no lock of `RefusalStore`'s."""
    start = _Start(request, halted, call_ends, read_processes, read_listeners)
    try:
        return await start.ensure()
    finally:
        start.collect()


class _Start:
    def __init__(
        self,
        request: DevServerRequest,
        halted: Callable[[], bool],
        call_ends: Callable[[], bool],
        read_processes: ProcessReader,
        read_listeners: ListenerReader,
    ) -> None:
        self._request = request
        self._halted = halted
        self._call_ends = call_ends
        self._read_processes = read_processes
        self._read_listeners = read_listeners
        self._store = DevServerStore(request.worktree, request.state_dir, request.branch)
        self._answer_wait = capped_seconds(request.environ, ANSWER_WAIT_ENV, ANSWER_WAIT_SECONDS)
        self._command_wait = capped_seconds(request.environ, COMMAND_WAIT_ENV, COMMAND_WAIT_SECONDS)
        self._children: list[subprocess.Popen[bytes]] = []

    def collect(self) -> None:
        for child in self._children:
            child.poll()

    async def ensure(self) -> Ready | NotStarted | Halted:
        config = read_config(self._request.worktree)
        command = config.dev_server_command
        if command is None or not command.strip():
            return await self._not_started(NO_COMMAND_CAUSE)
        record = self._store.read()
        attempts = 0 if record is None or record.answered else _attempt(record)
        seed = config.qa_port_seed
        while True:
            if self._halted():
                await self._stop()
                return Halted()
            if record is not None:
                waited = await self._wait(record)
                if not isinstance(waited, _Failed):
                    return waited
                log = self._log_end(record)
                left = await self._stop()
                if left is not None or attempts >= MAX_ATTEMPTS:
                    return NotStarted(_joined(waited.cause, left), log)
                record, seed = None, waited.next_seed
                continue
            port = await self._free_port(seed)
            if isinstance(port, str):
                return NotStarted(NO_PORT_CAUSE.format(cause=port))
            attempts += 1
            record = await self._started(command, port, attempts)

    async def _not_started(self, cause: str) -> NotStarted:
        return NotStarted(_joined(cause, await self._stop()))

    async def _free_port(self, seed: int) -> int | str:
        """The port, or the cause there is none."""
        script = self._request.plugin_dir / FREE_PORT_SCRIPT
        status, stdout, stderr = await _run(("bash", str(script), str(seed)), self._request.environ)
        port = stdout.strip()
        if status == 0 and port.isdecimal():
            return int(port)
        lines = stderr.splitlines()
        return lines[-1] if lines else f"{script.name} exited {status}"

    async def _started(self, command: str, port: int, attempt: int) -> DevServerRecord:
        request = self._request
        name = LOG_NAME.format(branch_fold=branch_fold(request.branch), attempt=attempt)
        log = f"{request.state_dir}/{SCRATCH_DIRECTORY}/{name}"
        path = request.worktree / log
        status_path = path.with_suffix(STATUS_SUFFIX)
        path.parent.mkdir(parents=True, exist_ok=True)
        status_path.unlink(missing_ok=True)
        before = int(time.time())
        with path.open("wb") as output:
            child = subprocess.Popen(
                ["bash", "-c", _START_SCRIPT, "dev-server", f"{command} {port}", str(status_path)],
                cwd=request.worktree,
                env=dict(request.environ),
                stdin=subprocess.PIPE,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        self._children.append(child)
        assert child.stdin is not None
        try:
            table = await self._read_processes()
            # Without the table the clock's reading stands in, so that a later stop can still name
            # the process.
            started = next((row.started for row in table or () if row.pid == child.pid), before)
            record = DevServerRecord(
                port=port,
                group=child.pid,
                members=(KnownProcess(child.pid, started),),
                seen_at=max(before, started),
                log=log,
            )
            self._store.write(record)
        except BaseException:
            child.stdin.close()
            child.wait()
            raise
        # The child may be gone already, which the wait then finds.
        with contextlib.suppress(OSError):
            child.stdin.write(b"go\n")
            child.stdin.flush()
        with contextlib.suppress(OSError):
            child.stdin.close()
        return record

    async def _wait(self, record: DevServerRecord) -> Ready | Halted | _Failed:
        """Every look at the server also reads its processes into the record. A halt comes first,
        and the end of the call last, so each call looks at least once."""
        entered = time.time()
        probe: asyncio.Task[bool] | None = None
        try:
            while True:
                if self._halted():
                    await self._stop()
                    return Halted()
                if probe is None:
                    probe = asyncio.create_task(self._answers(record.port))
                # A server may take long over its first page, so a probe outlives a look.
                await asyncio.wait({probe}, timeout=_LOOK_SECONDS)
                answers = False
                if probe.done():
                    answers = probe.result()
                    probe = None
                # Before the table: a listener missing from the table is then one that has gone.
                listeners = (
                    await self._read_listeners(record.port, self._request.environ)
                    if answers
                    else None
                )
                # Before the table too: a server left by a command that has ended is then in it.
                ended = self._command_end(record)
                read_at = int(time.time())
                table = await self._read_processes()
                if table is not None:
                    seen = seen_again(record, table, read_at)
                    if seen != record:
                        record = seen
                        self._store.write(record)
                judged = self._judged(record, ended, table, answers, listeners, entered)
                if isinstance(judged, Ready) and not record.answered:
                    self._store.write(replace(record, answered=True))
                if judged is not None:
                    return judged
                if self._call_ends():
                    raise DevServerStarting(STARTING_LINE.format(port=record.port))
        finally:
            if probe is not None:
                probe.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await probe

    def _judged(
        self,
        record: DevServerRecord,
        ended: tuple[int | None, float],
        table: Sequence[RunningProcess] | None,
        answers: bool,
        listeners: frozenset[int] | None,
        entered: float,
    ) -> Ready | _Failed | None:
        """`None` while the server may still answer."""
        port = record.port
        # `find-free-port.sh` sees another user's listener no better than `lsof` does.
        next_seed = port + 1 if answers else port
        status, ended_at = ended
        if status:
            return _Failed(COMMAND_FAILED_CAUSE.format(status=status), next_seed)
        own = {process.pid for process in own_processes(record, table or ())}
        if table is None:
            self.collect()
            died = _all_gone(record)
        else:
            died = not own - ({record.group} if status is not None else set())
        if died:
            return _Failed(SERVER_DIED_CAUSE.format(port=port), next_seed)
        if answers:
            ready = Ready(BASE_URL.format(port=port), checked=table is not None)
            if table is None or listeners is None:
                return ready
            if (listeners & {process.pid for process in table}) - own:
                return _Failed(FOREIGN_LISTENER_CAUSE.format(port=port), next_seed)
            if listeners & own:
                return ready
        if record.answered:
            deadline = entered + self._answer_wait
        elif status is not None:
            deadline = ended_at + self._answer_wait
        else:
            first = min((member.started for member in record.members), default=record.seen_at)
            deadline = first + self._command_wait
        if time.time() >= deadline:
            return _Failed(NO_ANSWER_CAUSE.format(port=port), next_seed)
        return None

    def _command_end(self, record: DevServerRecord) -> tuple[int | None, float]:
        """The command's exit status and when it ended, or `None` while it runs."""
        path = (self._request.worktree / record.log).with_suffix(STATUS_SUFFIX)
        try:
            text = path.read_text(encoding="ascii", errors="replace")
            ended_at = path.stat().st_mtime
        except FileNotFoundError:
            return None, 0.0
        match = _STATUS.fullmatch(text)
        return (None, 0.0) if match is None else (int(match.group(1)), ended_at)

    async def _answers(self, port: int) -> bool:
        script = self._request.plugin_dir / POLL_SCRIPT
        status, _, _ = await _run(("bash", str(script), str(port), "1"), self._request.environ)
        return status == 0

    async def _stop(self) -> str | None:
        """`stop_dev_server`'s line. Without a process table it always leaves one, so the record is
        removed here once no recorded id and no group is left to signal."""
        left = await stop_dev_server(
            self._request.worktree,
            self._request.state_dir,
            self._request.branch,
            read_processes=self._read_processes,
        )
        self.collect()
        if left is None:
            return None
        record = self._store.read()
        if record is None or not _all_gone(record):
            return left
        self._store.clear()
        return None

    def _log_end(self, record: DevServerRecord) -> str:
        text = _file_end(self._request.worktree / record.log)
        named = [match[1] for line in text.splitlines() if (match := _NAMED_LOG.fullmatch(line))]
        # `os.path.isfile` is false, not an error, for a path the system refuses.
        if not named or not os.path.isfile(named[-1]):
            return text
        server_end = _file_end(Path(named[-1]))
        return f"{text}\n{server_end}" if server_end else text


def _file_end(path: Path) -> str:
    try:
        with path.open("rb") as file:
            size = file.seek(0, os.SEEK_END)
            file.seek(max(0, size - _LOG_BYTES))
            text = file.read().decode("utf-8", errors="replace")
    except OSError:
        return ""
    return "\n".join(text.splitlines()[-LOG_LINES:])


def _attempt(record: DevServerRecord) -> int:
    match = _ATTEMPT.search(record.log)
    return 1 if match is None else int(match.group(1))


def _joined(cause: str, left: str | None) -> str:
    return cause if left is None else f"{cause}; {left}"


def _all_gone(record: DevServerRecord) -> bool:
    if record.group <= 1 or any(member.pid <= 1 for member in record.members):
        return False
    try:
        os.killpg(record.group, 0)
        return False
    except ProcessLookupError:
        pass
    except OSError:
        return False
    for member in record.members:
        try:
            os.kill(member.pid, 0)
            return False
        except ProcessLookupError:
            continue
        except OSError:
            return False
    return True


async def _run(argv: Sequence[str], environ: Mapping[str, str]) -> tuple[int | None, str, str]:
    """The exit status, stdout and stderr. A cancelled call takes the script's own children with
    it, since `curl` waits without a limit."""
    process = await asyncio.create_subprocess_exec(
        *argv,
        env=dict(environ),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        start_new_session=True,
    )
    try:
        stdout, stderr = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(OSError):
            os.killpg(process.pid, signal.SIGKILL)
        await process.wait()
        raise
    return (
        process.returncode,
        stdout.decode("utf-8", errors="replace"),
        stderr.decode("utf-8", errors="replace"),
    )
