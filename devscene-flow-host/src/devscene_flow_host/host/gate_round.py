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

A run-copy script is session-written, so none is run here, with one exception, the unsandboxed
start:
- The bound: the run copy's `run-test-suite.sh` alone, and only after the main checkout's launcher
  answered `in-session` for that same start, which it does only when the main checkout's own profile
  has the sandbox off. No profile, environment variable, run-copy configuration or earlier answer
  decides it. The launcher, the scripts directory's name and every other script come from the main
  checkout.
- Why the main checkout's copy cannot serve: the script takes its root from its own location, so
  that copy would gate the main checkout's tree, not the run's.
- `_start_suite` narrates `UNSANDBOXED_LINE`, then reads the lane. A `pending` round is joined and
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
- The reuse of a finished verdict: `run-test-suite.sh`'s own `ONE RUN PER LABEL`.
"""

import asyncio
import contextlib
import os
import re
import signal
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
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
) -> GateRoundResult:
    narrate = request.narrate
    narrate(GATES_HEARTBEAT.format(gate_round=request.gate_round))
    launcher = launcher_path(request.main_repo)
    suite = suite_path(request.main_repo, request.worktree)
    unsandboxed = await _launch(launcher, suite, request, clock)
    signals = FileRunSignals(request.worktree, request.state_dir)
    poll = gate_poll_seconds(request.environ)
    relaunched = False
    last_line = clock()
    while True:
        trigger = _halt_trigger(request, signals)
        if trigger is not None:
            await _end_round(
                launcher,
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
            unsandboxed = await _launch(launcher, suite, request, clock)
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
    """`True` when the round in flight is unsandboxed, `False` when it is the launcher's."""
    answer = await _run(
        ["bash", str(launcher), str(request.worktree), request.label],
        cwd=request.main_repo,
        environ=request.environ,
    )
    if answer.exit == PENDING_EXIT and answer.stdout == PENDING_VERDICT:
        return False
    if answer.exit == IN_SESSION_EXIT and answer.stdout == "in-session":
        await _start_suite(suite, request, clock)
        return True
    raise _start_error(LAUNCHER_SCRIPT, answer)


async def _start_suite(suite: Path, request: GateRoundRequest, clock: Callable[[], float]) -> None:
    request.narrate(UNSANDBOXED_LINE.format(label=request.label))
    with contextlib.suppress(RecordError):
        lane = read_gate_lane(
            request.worktree, request.state_dir, request.branch, request.label, now=clock()
        )
        if lane.kind == "pending":
            return
    answer = await _run(
        ["bash", str(suite), request.label],
        cwd=request.worktree,
        environ={name: text for name, text in request.environ.items() if name != SUITE_WORKER_ENV},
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
    launcher: Path,
    suite: Path | None,
    request: GateRoundRequest,
    clock: Callable[[], float],
    read_process_table: ProcessTableReader,
    signal_group: GroupSignaller,
    trigger: str,
) -> None:
    """`suite` is the script an unsandboxed round was started from, `None` for the launcher's."""
    label = request.label

    def not_ended(cause: object) -> None:
        request.narrate(ROUND_NOT_ENDED_LINE.format(trigger=trigger, label=label, cause=cause))

    if suite is not None:
        want = f"bash {suite} {label}"
    else:
        try:
            target = request.worktree.resolve(strict=True)
        except OSError as error:
            not_ended(error)
            return
        # The launch form's `script_dir` is the logical `pwd`, which `abspath` reproduces and
        # `resolve` would not.
        want = (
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
    processes: list[tuple[int, int]] = []
    for line in answer.stdout.splitlines():
        match = _PROCESS_LINE.fullmatch(line)
        if match is not None and match.group(3) == want:
            processes.append((int(match.group(1)), int(match.group(2))))
    if suite is not None:
        group = _worker_group(processes, label)
    else:
        group = _supervisor_group(processes, label)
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
