"""Runs one Run gates round as G.1 does: launch it, wait on its lane, and try to end it on STOP,
the kill switch or PAUSE, best effort.

The rule: `run_gate_round` narrates `GATES_HEARTBEAT`, then runs the **main** checkout's launcher,
`bash <launcher_path(main_repo)> <worktree> <label>`, as one fixed argument vector with no shell,
the request's `environ` as given, stdout and stderr captured; clearing the flow host's own Python
variables from it is the row runner's (`host/run_gates_run.py`). Exit `3` with `pending` waits; exit
`4` with `in-session` narrates `IN_SESSION_LINE` and returns `in_session`; exit `2` raises
`GateRoundError` carrying the launcher's stderr line; any other exit or stdout raises naming both.
The wait polls every `gate_poll_seconds` and, on each poll, checks in this order STOP
(`FileRunSignals.stop_requested`), the kill switch (`kill_switch_present`) and PAUSE
(`<worktree>/<stateDir>/PAUSE`); each one runs `_end_round` naming that signal, then returns
`interrupted`. Then the lane is read with `read_gate_lane`. A `pass` or `fail` narrates
`GATES_VERDICT` with its line and is returned; a `pending` narrates `GATES_VERDICT` with `pending`
once each `GATE_PENDING_SECONDS` since the last line, so the watcher's stall watchdog
(`autonomous-watcher.sh` → `check_stalled_runs`) never reads the wait as silence; the first `no_run`
of a call narrates `RELAUNCH_LINE` and launches once more with the same handling, and a second
raises `GateRoundError`. A `RecordError` from the lane propagates.

What tries to end the round, case by case:
- STOP, the kill switch and PAUSE each try to end the round's process group, best effort. Each
  halts the run until someone resumes it, so the attempt frees the machine where it lands. A round
  not ended, or whose end is not confirmed, is narrated and the halt goes ahead; nothing fails,
  parks or blocks a resume on it. On resume, G.0 derives the label from the tree, and the launcher
  reuses a finished verdict, joins a live run or starts a dead one again (decided 2026-12-01 for
  PAUSE, extended to STOP and the kill switch 2026-12-09). Nothing finds a process by its
  environment, and a process a gate moves out of the group on the Seatbelt arm is not ended
  (`docs/sandbox-record.md` residual 13).
- A session or driver failure leaves the detached round running, and G.0 on resume reuses its
  verdict or waits on it.

`_end_round` reads the process table through `run_gate_round`'s `read_process_table`
keyword, a `ProcessTableReader` that defaults to running `PROCESS_TABLE_ARGV`; an `OSError` from the
reader is a cause, as one from the spawn is. It signals through the `signal_group` keyword, a
`GroupSignaller` that defaults to `os.killpg`. It finds the supervisor in that table by the exact
`args` the launch form gives it, `bash <launcher's directory>/launch-sandboxed-gates.sh --supervise
<resolved worktree> <label>`, never through a lane file: a lane file is under the run copy, which
the session writes. It sends `TERM` to that supervisor's process group, waits up to
`GATE_RUN_STALE_SECONDS` for the group to go, and narrates `ROUND_ENDED_LINE` when it went,
`NO_ROUND_TO_END_LINE` when no supervisor is found or its group is already gone, or
`ROUND_NOT_ENDED_LINE` with the cause otherwise, each carrying the trigger's name. It never raises,
so the halt goes ahead and a round left running is found live by the next launch. The launcher is
never called to end a round.

The run copy's `run-test-suite.sh` is never run here, in any form: a gate runs only sandboxed, and
a run-copy script is session-written. `GATES_HEARTBEAT` and `GATES_VERDICT` are G.1 steps 1 and 4
of `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`.

`gate_poll_seconds` reads `PD_GATE_POLL_SECS` as `run_control.backoff_seconds` reads
`PD_BACKOFF_SECS`: unset, empty or not a run of decimal digits is `GATE_POLL_SECONDS`, a larger
value is capped to it, and `0` is no sleep. It is a test-only override; a real run never sets it.

Deliberately not covered:
- Deciding the round and its arm: `host/gate_rounds.py`.
- The pause record and the halt: GraphScene's signals and the row runner.
- The launcher's reuse of a finished verdict: its own `ONE RUN PER LABEL`.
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
from devscene_flow_host.records.gate_lane import GATE_RUN_STALE_SECONDS, read_gate_lane

LAUNCHER_SCRIPT: Final = "launch-sandboxed-gates.sh"
SUPERVISE_FLAG: Final = "--supervise"
PROCESS_TABLE_ARGV: Final = ("ps", "-A", "-ww", "-o", "pid=,pgid=,args=")
GATES_HEARTBEAT: Final = "[G · gates · round {gate_round}] → run-test-suite.sh"
GATES_VERDICT: Final = "[G · gates · round {gate_round}] {verdict}"
PENDING_VERDICT: Final = "pending"
IN_SESSION_LINE: Final = (
    "G: the launcher answered in-session, so the engine session runs this round"
)
RELAUNCH_LINE: Final = "G: no run in flight for {label}; launching it once more"
NO_RUN_ERROR: Final = "no run in flight for {label}"
ROUND_ENDED_LINE: Final = "G: {trigger} during {label}: ended the round's process group"
NO_ROUND_TO_END_LINE: Final = "G: {trigger} during {label}: no round in flight to end"
ROUND_NOT_ENDED_LINE: Final = "G: {trigger} during {label}: the round was not ended: {cause}"

GATE_POLL_SECONDS: Final = 5.0
GATE_PENDING_SECONDS: Final = 60.0
GATE_POLL_ENV: Final = "PD_GATE_POLL_SECS"

PENDING_EXIT: Final = 3
IN_SESSION_EXIT: Final = 4
REFUSED_EXIT: Final = 2

_DECIMAL: Final = re.compile("[0-9]+")
_PROCESS_LINE: Final = re.compile(r"\s*(\d+)\s+(\d+)\s+(.*?)\s*")

GateRoundKind = Literal["pass", "fail", "in_session", "interrupted"]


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
    answer = await _run(PROCESS_TABLE_ARGV, request)
    return ProcessTable(exit=answer.exit, stdout=answer.stdout)


def launcher_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / LAUNCHER_SCRIPT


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
    if not await _launch(launcher, request):
        return GateRoundResult(kind="in_session", line=None)
    signals = FileRunSignals(request.worktree, request.state_dir)
    pause = request.worktree / request.state_dir / PAUSE_FILE
    poll = gate_poll_seconds(request.environ)
    relaunched = False
    last_line = clock()
    while True:
        if signals.stop_requested():
            await _end_round(launcher, request, clock, read_process_table, signal_group, STOP_FILE)
            return GateRoundResult(kind="interrupted", line=None)
        if kill_switch_present(request.main_repo):
            await _end_round(
                launcher, request, clock, read_process_table, signal_group, KILL_SWITCH_FILE
            )
            return GateRoundResult(kind="interrupted", line=None)
        if pause.exists():
            await _end_round(launcher, request, clock, read_process_table, signal_group, PAUSE_FILE)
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
            if not await _launch(launcher, request):
                return GateRoundResult(kind="in_session", line=None)
            last_line = clock()
        await asyncio.sleep(poll)


async def _launch(launcher: Path, request: GateRoundRequest) -> bool:
    """`True` when the round is pending, `False` when the engine session runs it."""
    answer = await _run(["bash", str(launcher), str(request.worktree), request.label], request)
    if answer.exit == PENDING_EXIT and answer.stdout == "pending":
        return True
    if answer.exit == IN_SESSION_EXIT and answer.stdout == "in-session":
        request.narrate(IN_SESSION_LINE)
        return False
    if answer.exit == REFUSED_EXIT:
        raise GateRoundError(
            answer.stderr_line
            if answer.stderr_line is not None
            else f"{LAUNCHER_SCRIPT} exited {REFUSED_EXIT} with no message"
        )
    raise GateRoundError(f"{LAUNCHER_SCRIPT} exited {answer.exit} with stdout '{answer.stdout}'")


async def _end_round(
    launcher: Path,
    request: GateRoundRequest,
    clock: Callable[[], float],
    read_process_table: ProcessTableReader,
    signal_group: GroupSignaller,
    trigger: str,
) -> None:
    label = request.label

    def not_ended(cause: object) -> None:
        request.narrate(ROUND_NOT_ENDED_LINE.format(trigger=trigger, label=label, cause=cause))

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
    leaders: list[int] = []
    followers = 0
    for line in answer.stdout.splitlines():
        match = _PROCESS_LINE.fullmatch(line)
        if match is None or match.group(3) != want:
            continue
        pid, pgid = int(match.group(1)), int(match.group(2))
        if pid == pgid:
            leaders.append(pid)
        else:
            followers += 1
    if len(leaders) > 1:
        not_ended(f"more than one supervisor of {label} leads its own process group")
        return
    if not leaders:
        if followers:
            not_ended(f"the supervisor of {label} does not lead its own process group")
        else:
            request.narrate(NO_ROUND_TO_END_LINE.format(trigger=trigger, label=label))
        return
    leader = leaders[0]
    try:
        signal_group(leader, signal.SIGTERM)
    except ProcessLookupError:
        request.narrate(NO_ROUND_TO_END_LINE.format(trigger=trigger, label=label))
        return
    except OSError as error:
        not_ended(f"cannot send TERM to the process group {leader}: {error}")
        return
    deadline = clock() + GATE_RUN_STALE_SECONDS
    while True:
        try:
            signal_group(leader, 0)
        except ProcessLookupError:
            request.narrate(ROUND_ENDED_LINE.format(trigger=trigger, label=label))
            return
        except OSError as error:
            not_ended(f"cannot probe the process group {leader}: {error}")
            return
        if clock() >= deadline:
            not_ended(
                f"the process group {leader} is still alive {GATE_RUN_STALE_SECONDS}s after TERM"
            )
            return
        await asyncio.sleep(1)


async def _run(argv: Sequence[str], request: GateRoundRequest) -> _Answer:
    process = await asyncio.create_subprocess_exec(
        *argv,
        cwd=request.main_repo,
        env=dict(request.environ),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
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
