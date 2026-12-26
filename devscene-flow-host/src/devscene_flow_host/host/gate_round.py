"""Runs one Run gates round as G.1 does: launch it, wait on its lane, and try to end it on STOP,
the kill switch or PAUSE, best effort.

The rule: `run_gate_round` narrates `GATES_HEARTBEAT`, then runs the **main** checkout's launcher,
`bash <launcher_path(main_repo)> <worktree> <label>`, as one fixed argument vector with no shell,
the request's `environ` as given, stdout and stderr captured; clearing the flow host's own Python
variables from it is the row runner's (`host/run_gates_run.py`). Exit `3` with `pending` waits; exit
`4` with `in-session` starts the round unsandboxed, as below, then waits the same way; exit `2`
raises `GateRoundError` carrying the launcher's stderr line; any other exit or stdout raises naming
both. The wait polls every `gate_poll_seconds` and, on each poll, checks in this order STOP
(`FileRunSignals.stop_requested`), the kill switch (`kill_switch_present`) and PAUSE
(`<worktree>/<stateDir>/PAUSE`); each one runs `_end_round` naming that signal, then returns
`interrupted`. Then the lane is read with `read_gate_lane`. A `pass` or `fail` narrates
`GATES_VERDICT` with its line and is returned; a `pending` narrates `GATES_VERDICT` with `pending`
once each `GATE_PENDING_SECONDS` since the last line, so the watcher's stall watchdog
(`autonomous-watcher.sh` → `check_stalled_runs`) never reads the wait as silence; the first `no_run`
of a call narrates `RELAUNCH_LINE` and launches once more with the same handling, asking the
launcher again, and a second raises `GateRoundError`. A `RecordError` from the lane propagates.

With `terminal`, a `TerminalRound`, the round is a run's typed in a terminal, which may outlast the
call that started it:
- No start calls the launcher: each goes straight to `_start_suite`, narrating `TERMINAL_LINE` in
  place of `UNSANDBOXED_LINE`.
- A call that is not `resumed` first asks `host/started_round.py` → `verdict_stands`. When it
  holds, nothing is started and the wait reads the verdict from the lane. Every start that runs the
  script does so inside `recorded_start`, which writes that module's record; a round that is joined
  writes none.
- With `resumed`, the call narrates no heartbeat, starts nothing and goes to the wait. There a
  `pass` or `fail` in the lane is the result, whatever the tree looks like. A `no_run` starts the
  round once more unless `relaunched` says an earlier call did, which raises `GateRoundError`.
- A poll that found no halt and read `pending` raises `GateRoundRunning` when `call_ends()` is
  true, and the round runs on. `call_ends` is asked nowhere else, so every call polls at least once
  and collects a round already finished.

A run-copy script is session-written, so none is run here, with one exception, the unsandboxed
start:
- The bound: the run copy's `run-test-suite.sh` alone, and only when the caller passes `terminal`
  or the main checkout's launcher answered `in-session` for that same start, which it does only
  when the main checkout's own profile has the sandbox off. No profile read here, environment
  variable, run-copy configuration or earlier answer decides it. The launcher, the scripts
  directory's name and every other script come from the main checkout.
- Why the main checkout's copy cannot serve: the script takes its root from its own location, so
  that copy would gate the main checkout's tree, not the run's.
- `_start_suite` narrates its start line, then reads the lane. A `pending` round is joined and
  nothing is started, since the script would block on it for up to a minute and hold STOP back. On
  any other answer, a `RecordError` included, it runs `bash <suite_path(…)> <label>` with no shell,
  in the worktree, as the leader of a new session, so the worker it detaches is in a process group
  of its own, with `environ` less `SUITE_WORKER_ENV`, which would make the script the worker. The
  script decides whether a finished verdict still counts. `pending`, `pass` and `fail <log path>`,
  each with its own exit, go on to the wait; exit `2` raises `GateRoundError` carrying the script's
  stderr line; any other exit or stdout raises naming both.

What tries to end the round, case by case:
- STOP, the kill switch and PAUSE each try to end the round's process group, best effort. Each
  halts the run until someone resumes it, so the attempt frees the machine where it lands. A round
  not ended, or whose end is not confirmed, is narrated and the halt goes ahead; nothing fails,
  parks or blocks a resume on it. On resume, G.0 derives the label from the tree, and the next start
  reuses a finished verdict, joins a live run or starts a dead one again (decided 2026-12-01 for
  PAUSE, extended to STOP and the kill switch 2026-12-09). Nothing finds a process by its
  environment, and a process a gate moves out of the group, on the Seatbelt arm or unsandboxed, is
  not ended (`docs/sandbox-record.md` residual 13).
- A call of a typed run that ends on `GateRoundRunning` leaves the round running. A halt typed
  between two calls ends it in the next one, whose first poll checks the halts before the lane.
- A session or driver failure leaves the detached round running, and G.0 on resume reuses its
  verdict or waits on it.

`_end_round` reads the process table through `run_gate_round`'s `read_process_table`
keyword, a `ProcessTableReader` that defaults to running `PROCESS_TABLE_ARGV`; an `OSError` from the
reader is a cause, as one from the spawn is. It signals through the `signal_group` keyword, a
`GroupSignaller` that defaults to `os.killpg`. It finds the round in that table by exact `args`,
never through a lane file: a lane file is under the run copy, which the session writes.
- A round the launcher started is its supervisor, which leads its own process group:
  `bash <launcher's directory>/launch-sandboxed-gates.sh --supervise <resolved worktree> <label>`.
- An unsandboxed round is its worker, `bash <suite_path(…)> <label>`, which leads none: its group's
  leader was the run form, which has exited. A gate's subshell has the same `args`, so several
  lines in one group are one round. More than one group, or the driver's own group, is a cause and
  signals nothing.
- A typed run's round is looked for in both forms, since the session may have joined a round a
  headless run started. The one form found is ended as above; both found is a cause and signals
  nothing. A supervised round shows one form: its worker's `args` carry `--no-detach`.

It sends `TERM` to that process group, waits up to `GATE_RUN_STALE_SECONDS` for the group to go,
and narrates `ROUND_ENDED_LINE` when it went, `NO_ROUND_TO_END_LINE` when no such process is found
or its group is already gone, or `ROUND_NOT_ENDED_LINE` with the cause otherwise, each carrying the
trigger's name. It never raises, so the halt goes ahead and a round left running is found live by
the next start. Neither script is called to end a round.

`GATES_HEARTBEAT` and `GATES_VERDICT` are G.1 steps 1 and 4 of
`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`.

`gate_poll_seconds` reads `PD_GATE_POLL_SECS` as `run_control.backoff_seconds` reads
`PD_BACKOFF_SECS`: unset, empty or not a run of decimal digits is `GATE_POLL_SECONDS`, a larger
value is capped to it, and `0` is no sleep. It is a test-only override; a real run never sets it.

Deliberately not covered:
- Deciding the round and its arm: `host/gate_rounds.py`.
- The pause record and the halt: GraphScene's signals and the row runner.
- Which finished verdict is reused: `run-test-suite.sh`'s own `ONE RUN PER LABEL`, and, for a typed
  run over uncommitted files, `host/started_round.py`.
"""

import asyncio
import contextlib
import os
import re
import signal
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.host.run_control import (
    KILL_SWITCH_FILE,
    PAUSE_FILE,
    STOP_FILE,
    FileRunSignals,
    kill_switch_present,
)
from devscene_flow_host.host.started_round import recorded_start, verdict_stands
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.gate_lane import (
    FAIL_PREFIX,
    GATE_RUN_STALE_SECONDS,
    PASS_LINE,
    read_gate_lane,
)

LAUNCHER_SCRIPT: Final = "launch-sandboxed-gates.sh"
SUPERVISE_FLAG: Final = "--supervise"
SUITE_SCRIPT: Final = "run-test-suite.sh"
SUITE_WORKER_ENV: Final = "RUN_TEST_SUITE_WORKER"
PROCESS_TABLE_ARGV: Final = ("ps", "-A", "-ww", "-o", "pid=,pgid=,args=")
GATES_HEARTBEAT: Final = "[G · gates · round {gate_round}] → run-test-suite.sh"
GATES_VERDICT: Final = "[G · gates · round {gate_round}] {verdict}"
PENDING_VERDICT: Final = "pending"
UNSANDBOXED_LINE: Final = (
    "G: the main checkout's profile has the sandbox off; the driver runs {label} unsandboxed"
)
TERMINAL_LINE: Final = "G: the run is typed in a terminal; {label} runs unsandboxed"
RELAUNCH_LINE: Final = "G: no run in flight for {label}; launching it once more"
NO_RUN_ERROR: Final = "no run in flight for {label}"
ROUND_ENDED_LINE: Final = "G: {trigger} during {label}: ended the round's process group"
NO_ROUND_TO_END_LINE: Final = "G: {trigger} during {label}: no round in flight to end"
ROUND_NOT_ENDED_LINE: Final = "G: {trigger} during {label}: the round was not ended: {cause}"

GATE_POLL_SECONDS: Final = 5.0
GATE_PENDING_SECONDS: Final = 60.0
GATE_POLL_ENV: Final = "PD_GATE_POLL_SECS"

PASS_EXIT: Final = 0
FAIL_EXIT: Final = 1
REFUSED_EXIT: Final = 2
PENDING_EXIT: Final = 3
IN_SESSION_EXIT: Final = 4

_DECIMAL: Final = re.compile("[0-9]+")
_PROCESS_LINE: Final = re.compile(r"\s*(\d+)\s+(\d+)\s+(.*?)\s*")

GateRoundKind = Literal["pass", "fail", "interrupted"]


class GateRoundError(Exception):
    """One line naming why the round could not be launched or waited on."""


class GateRoundRunning(Exception):
    """The typed run's call is over and its round runs on, for a later call to collect."""

    def __init__(self, label: str, gate_round: int, relaunched: bool) -> None:
        super().__init__(f"{label} is still running")
        self.label = label
        self.gate_round = gate_round
        self.relaunched = relaunched


@dataclass(frozen=True)
class TerminalRound:
    """`resumed` and `relaunched` say what earlier calls did with this same round."""

    call_ends: Callable[[], bool]
    resumed: bool = False
    relaunched: bool = False


@dataclass(frozen=True)
class GateRoundRequest:
    main_repo: Path
    worktree: Path
    state_dir: str
    branch: str
    label: str
    gate_round: int
    narrate: Callable[[str], None]
    environ: Mapping[str, str]


@dataclass(frozen=True)
class GateRoundResult:
    kind: GateRoundKind
    line: str | None


@dataclass(frozen=True)
class _Answer:
    exit: int | None
    stdout: str
    stderr_line: str | None


@dataclass(frozen=True)
class ProcessTable:
    exit: int | None
    stdout: str


ProcessTableReader = Callable[[GateRoundRequest], Awaitable[ProcessTable]]
GroupSignaller = Callable[[int, int], None]


async def read_process_table(request: GateRoundRequest) -> ProcessTable:
    answer = await _run(PROCESS_TABLE_ARGV, cwd=request.main_repo, environ=request.environ)
    return ProcessTable(exit=answer.exit, stdout=answer.stdout)


def launcher_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / LAUNCHER_SCRIPT


def suite_path(main_repo: Path, worktree: Path) -> Path:
    # Absolute as the script's own logical `pwd` spells it, which `resolve` would not reproduce.
    return Path(os.path.abspath(worktree / read_config(main_repo).scripts_dir / SUITE_SCRIPT))


def gate_poll_seconds(environ: Mapping[str, str]) -> float:
    raw = environ.get(GATE_POLL_ENV, "")
    if _DECIMAL.fullmatch(raw) is None:
        return GATE_POLL_SECONDS
    return min(float(int(raw, 10)), GATE_POLL_SECONDS)


async def run_gate_round(
    request: GateRoundRequest,
    *,
    clock: Callable[[], float] = time.time,
    read_process_table: ProcessTableReader = read_process_table,
    signal_group: GroupSignaller = os.killpg,
    terminal: TerminalRound | None = None,
) -> GateRoundResult:
    narrate = request.narrate
    resumed = terminal is not None and terminal.resumed
    if not resumed:
        narrate(GATES_HEARTBEAT.format(gate_round=request.gate_round))
    launcher = launcher_path(request.main_repo)
    suite = suite_path(request.main_repo, request.worktree)

    async def start() -> bool:
        """`True` when the round in flight is unsandboxed, `False` when it is the launcher's."""
        if terminal is None:
            return await _launch(launcher, suite, request, clock)
        recorded = recorded_start(
            request.worktree, request.state_dir, request.branch, request.label
        )
        await _start_suite(suite, request, clock, TERMINAL_LINE, recorded)
        return True

    nothing_to_start = resumed or (
        terminal is not None
        and verdict_stands(
            request.worktree, request.state_dir, request.branch, request.label, now=clock()
        )
    )
    unsandboxed = True if nothing_to_start else await start()
    signals = FileRunSignals(request.worktree, request.state_dir)
    poll = gate_poll_seconds(request.environ)
    relaunched = terminal is not None and terminal.relaunched
    last_line = clock()
    while True:
        trigger = _halt_trigger(request, signals)
        if trigger is not None:
            await _end_round(
                launcher if terminal is not None or not unsandboxed else None,
                suite if unsandboxed else None,
                request,
                clock,
                read_process_table,
                signal_group,
                trigger,
            )
            return GateRoundResult(kind="interrupted", line=None)
        now = clock()
        lane = read_gate_lane(
            request.worktree, request.state_dir, request.branch, request.label, now=now
        )
        if lane.kind == "pass" or lane.kind == "fail":
            verdict = lane.line if lane.line is not None else lane.kind
            narrate(GATES_VERDICT.format(gate_round=request.gate_round, verdict=verdict))
            return GateRoundResult(kind=lane.kind, line=lane.line)
        if lane.kind == "pending":
            if terminal is not None and terminal.call_ends():
                raise GateRoundRunning(request.label, request.gate_round, relaunched)
            if now - last_line >= GATE_PENDING_SECONDS:
                narrate(
                    GATES_VERDICT.format(gate_round=request.gate_round, verdict=PENDING_VERDICT)
                )
                last_line = now
        else:
            if relaunched:
                raise GateRoundError(NO_RUN_ERROR.format(label=request.label))
            relaunched = True
            narrate(RELAUNCH_LINE.format(label=request.label))
            unsandboxed = await start()
            last_line = clock()
        await asyncio.sleep(poll)


def _halt_trigger(request: GateRoundRequest, signals: FileRunSignals) -> str | None:
    if signals.stop_requested():
        return STOP_FILE
    if kill_switch_present(request.main_repo):
        return KILL_SWITCH_FILE
    if (request.worktree / request.state_dir / PAUSE_FILE).exists():
        return PAUSE_FILE
    return None


async def _launch(
    launcher: Path, suite: Path, request: GateRoundRequest, clock: Callable[[], float]
) -> bool:
    """`run_gate_round`'s `start`, for a run not typed in a terminal."""
    answer = await _run(
        ["bash", str(launcher), str(request.worktree), request.label],
        cwd=request.main_repo,
        environ=request.environ,
    )
    if answer.exit == PENDING_EXIT and answer.stdout == PENDING_VERDICT:
        return False
    if answer.exit == IN_SESSION_EXIT and answer.stdout == "in-session":
        await _start_suite(suite, request, clock, UNSANDBOXED_LINE, contextlib.nullcontext())
        return True
    raise _start_error(LAUNCHER_SCRIPT, answer)


async def _start_suite(
    suite: Path,
    request: GateRoundRequest,
    clock: Callable[[], float],
    start_line: str,
    recorded: AbstractContextManager[None],
) -> None:
    """`recorded` is entered only when the script runs, and a failed start raises inside it."""
    request.narrate(start_line.format(label=request.label))
    with contextlib.suppress(RecordError):
        lane = read_gate_lane(
            request.worktree, request.state_dir, request.branch, request.label, now=clock()
        )
        if lane.kind == "pending":
            return
    environ = {name: text for name, text in request.environ.items() if name != SUITE_WORKER_ENV}
    with recorded:
        answer = await _run(
            ["bash", str(suite), request.label],
            cwd=request.worktree,
            environ=environ,
            start_new_session=True,
        )
        started = (
            (answer.exit == PENDING_EXIT and answer.stdout == PENDING_VERDICT)
            or (answer.exit == PASS_EXIT and answer.stdout == PASS_LINE)
            or (answer.exit == FAIL_EXIT and answer.stdout.startswith(FAIL_PREFIX))
        )
        if not started:
            raise _start_error(SUITE_SCRIPT, answer)


def _start_error(script: str, answer: _Answer) -> GateRoundError:
    if answer.exit != REFUSED_EXIT:
        return GateRoundError(f"{script} exited {answer.exit} with stdout '{answer.stdout}'")
    if answer.stderr_line is None:
        return GateRoundError(f"{script} exited {REFUSED_EXIT} with no message")
    return GateRoundError(answer.stderr_line)


def _supervisor_group(processes: Sequence[tuple[int, int]], label: str) -> int | str | None:
    """The process group to end, the cause it cannot be ended, or `None` for no round."""
    leaders = [pid for pid, pgid in processes if pid == pgid]
    if len(leaders) > 1:
        return f"more than one supervisor of {label} leads its own process group"
    if leaders:
        return leaders[0]
    if processes:
        return f"the supervisor of {label} does not lead its own process group"
    return None


def _worker_group(processes: Sequence[tuple[int, int]], label: str) -> int | str | None:
    """`_supervisor_group`'s answers, for an unsandboxed round's worker."""
    groups = {pgid for _, pgid in processes}
    if len(groups) > 1:
        return f"more than one process group runs {label}"
    if os.getpgrp() in groups:
        return f"{label} runs in the driver's own process group"
    return next(iter(groups), None)


async def _end_round(
    launcher: Path | None,
    suite: Path | None,
    request: GateRoundRequest,
    clock: Callable[[], float],
    read_process_table: ProcessTableReader,
    signal_group: GroupSignaller,
    trigger: str,
) -> None:
    """Looks for a supervisor when `launcher` is given and for a worker when `suite` is."""
    label = request.label

    def not_ended(cause: object) -> None:
        request.narrate(ROUND_NOT_ENDED_LINE.format(trigger=trigger, label=label, cause=cause))

    worker_args = None if suite is None else f"bash {suite} {label}"
    supervisor_args = None
    if launcher is not None:
        try:
            target = request.worktree.resolve(strict=True)
        except OSError as error:
            not_ended(error)
            return
        # The launch form's `script_dir` is the logical `pwd`, which `abspath` reproduces and
        # `resolve` would not.
        supervisor_args = (
            f"bash {os.path.abspath(launcher.parent)}/{LAUNCHER_SCRIPT} {SUPERVISE_FLAG} "
            f"{target} {label}"
        )
    try:
        answer = await read_process_table(request)
    except OSError as error:
        not_ended(error)
        return
    if answer.exit != 0:
        not_ended(f"ps exited {answer.exit}")
        return
    workers: list[tuple[int, int]] = []
    supervisors: list[tuple[int, int]] = []
    for line in answer.stdout.splitlines():
        match = _PROCESS_LINE.fullmatch(line)
        if match is None:
            continue
        process = (int(match.group(1)), int(match.group(2)))
        if match.group(3) == worker_args:
            workers.append(process)
        elif match.group(3) == supervisor_args:
            supervisors.append(process)
    if workers and supervisors:
        not_ended(f"both a supervisor and an unsandboxed worker run {label}")
        return
    group = _worker_group(workers, label) if workers else _supervisor_group(supervisors, label)
    if isinstance(group, str):
        not_ended(group)
        return
    if group is None:
        request.narrate(NO_ROUND_TO_END_LINE.format(trigger=trigger, label=label))
        return
    try:
        signal_group(group, signal.SIGTERM)
    except ProcessLookupError:
        request.narrate(NO_ROUND_TO_END_LINE.format(trigger=trigger, label=label))
        return
    except OSError as error:
        not_ended(f"cannot send TERM to the process group {group}: {error}")
        return
    deadline = clock() + GATE_RUN_STALE_SECONDS
    while True:
        try:
            signal_group(group, 0)
        except ProcessLookupError:
            request.narrate(ROUND_ENDED_LINE.format(trigger=trigger, label=label))
            return
        except OSError as error:
            not_ended(f"cannot probe the process group {group}: {error}")
            return
        if clock() >= deadline:
            not_ended(
                f"the process group {group} is still alive {GATE_RUN_STALE_SECONDS}s after TERM"
            )
            return
        await asyncio.sleep(1)


async def _run(
    argv: Sequence[str],
    *,
    cwd: Path,
    environ: Mapping[str, str],
    start_new_session: bool = False,
) -> _Answer:
    process = await asyncio.create_subprocess_exec(
        *argv,
        cwd=cwd,
        env=dict(environ),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        start_new_session=start_new_session,
    )
    try:
        stdout, stderr = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    lines = [line for line in stderr.decode("utf-8", errors="replace").splitlines() if line]
    return _Answer(
        exit=process.returncode,
        stdout=stdout.decode("utf-8", errors="replace").rstrip("\n"),
        stderr_line=lines[-1] if lines else None,
    )
