"""The rule this file exists to enforce: `run_gate_round` launches a Run gates round through the
main checkout's `launch-sandboxed-gates.sh`, waits on the round's lane, answers STOP and the kill
switch before PAUSE and PAUSE before the lane, tries to end the round's process group itself on
STOP, the kill switch and PAUSE, never through the launcher, and interrupts whether or not the
attempt lands, relaunches once on a first `no_run` and raises on a second, and narrates G.1's
heartbeat and verdict lines byte for byte. It starts the run copy's `run-test-suite.sh` itself only
when that launcher answers `in-session`, asked again on every start, joins a live round instead of
starting one, and ends such a round by its worker's process group, never the driver's own. With a
`TerminalRound` it asks no launcher, leaves a round running by `GateRoundRunning` when the call
ends, collects that round in a resumed call without starting it again, and ends a round of either
form, never two. A typed start over a standing verdict runs no script; one that runs the script
leaves the record `host/started_round.py` reads, and none when that start fails. A headless start
writes no such record.

Every launcher is planted through `fake_launcher.plant_launcher` under `tmp_path`, and every suite
but one through `plant_suite`, with `PD_GATE_POLL_SECS=0`; every expected value is a literal written
from the task plan's rules, never taken from the output of the code under test. A round-ending case
injects its process table and its group signaller: no case starts a real supervisor, requires a
process to be gone, or reads the host's process table. One case runs the real
`cli/templates/scripts/run-test-suite.sh`, copied with its library into a repository under
`tmp_path`; its gate records its own process group, which is the worker's, since a script's
background job stays in the script's group.

Deliberately not covered:
- A launcher that cannot be spawned at all (no `bash`): no portable way to plant one.
- `asyncio.CancelledError` mid-launch, which kills the child: no way to cancel between the spawn
  and its answer without hooking the code under test.
"""

import asyncio
import json
import os
import shlex
import shutil
import signal
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from types import MappingProxyType

import pytest

import fake_launcher
from devscene_flow_host.host.gate_round import (
    GATE_POLL_SECONDS,
    GateRoundError,
    GateRoundRequest,
    GateRoundResult,
    GateRoundRunning,
    GroupSignaller,
    ProcessTable,
    ProcessTableReader,
    TerminalRound,
    gate_poll_seconds,
    run_gate_round,
)
from devscene_flow_host.host.gate_round import (
    read_process_table as default_read_process_table,
)
from devscene_flow_host.host.started_round import StartedRoundStore
from devscene_flow_host.records.gate_lane import gate_lane_dir
from fake_launcher import LauncherStep
from round_fixtures import commit, git

_STATE = "harness-runs"
_BRANCH = "feat/x"
_LABEL = "task_round_1"
_HEARTBEAT = "[G · gates · round 1] → run-test-suite.sh"
_REPO_ROOT = Path(__file__).resolve().parents[2]
_LAUNCHER = "cli/templates/scripts/launch-sandboxed-gates.sh"
_SUITE = "cli/templates/scripts/run-test-suite.sh"
_SUITE_LIBRARY = "cli/templates/scripts/lib"
_UNSANDBOXED = (
    "G: the main checkout's profile has the sandbox off; the driver runs task_round_1 unsandboxed"
)


def _setup(tmp_path: Path, script: Sequence[LauncherStep]) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    (worktree / _STATE).mkdir(parents=True)
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    return main, worktree, record


def _never_signal(pgid: int, sig: int) -> None:
    raise AssertionError(f"a case that injects no signaller signalled the group {pgid}")


def _run(
    main: Path,
    worktree: Path,
    *,
    clock: Callable[[], float] | None = None,
    read_process_table: ProcessTableReader | None = None,
    signal_group: GroupSignaller | None = None,
    extra_environ: Mapping[str, str] = MappingProxyType({}),
    terminal: TerminalRound | None = None,
    narrated: list[str] | None = None,
) -> tuple[GateRoundResult, list[str]]:
    lines: list[str] = [] if narrated is None else narrated
    request = GateRoundRequest(
        main_repo=main,
        worktree=worktree,
        state_dir=_STATE,
        branch=_BRANCH,
        label=_LABEL,
        gate_round=1,
        narrate=lines.append,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0", **extra_environ},
    )
    result = asyncio.run(
        run_gate_round(
            request,
            clock=time.time if clock is None else clock,
            read_process_table=(
                default_read_process_table if read_process_table is None else read_process_table
            ),
            signal_group=_never_signal if signal_group is None else signal_group,
            terminal=terminal,
        )
    )
    return result, lines


def _raises(main: Path, worktree: Path) -> tuple[str, list[str]]:
    lines: list[str] = []
    request = GateRoundRequest(
        main_repo=main,
        worktree=worktree,
        state_dir=_STATE,
        branch=_BRANCH,
        label=_LABEL,
        gate_round=1,
        narrate=lines.append,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
    )
    with pytest.raises(GateRoundError) as raised:
        asyncio.run(run_gate_round(request))
    return str(raised.value), lines


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _supervisor_args(main: Path, worktree: Path) -> str:
    return (
        f"bash {os.path.abspath(fake_launcher.launcher_of(main).parent)}"
        f"/launch-sandboxed-gates.sh --supervise {worktree.resolve()} task_round_1"
    )


def _table(stdout: str) -> ProcessTableReader:
    async def read_process_table(request: GateRoundRequest) -> ProcessTable:
        return ProcessTable(exit=0, stdout=stdout)

    return read_process_table


class _Signaller:
    """Records every `(pgid, sig)`; `TERM` raises `term_error` when given, and the signal-`0`
    probe reports the group gone unless `alive`."""

    def __init__(self, *, term_error: OSError | None = None, alive: bool = False) -> None:
        self.calls: list[tuple[int, int]] = []
        self._term_error = term_error
        self._alive = alive

    def __call__(self, pgid: int, sig: int) -> None:
        self.calls.append((pgid, sig))
        if sig == signal.SIGTERM and self._term_error is not None:
            raise self._term_error
        if sig == 0 and not self._alive:
            raise ProcessLookupError


def _paused(tmp_path: Path) -> tuple[Path, Path]:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    return main, worktree


def test_pending_then_pass_returns_pass(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass", after=2)])
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, "[G · gates · round 1] pass"]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_pending_then_fail_returns_the_fail_line(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat-x/task_round_1.log"
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(fail, after=2)])
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="fail", line=fail)
    assert lines == [_HEARTBEAT, f"[G · gates · round 1] {fail}"]


def test_a_refusal_raises_with_the_exact_stderr_line(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    message, lines = _raises(main, worktree)
    assert message == "launch-sandboxed-gates.sh: not a run copy"
    assert lines == [_HEARTBEAT]


def test_stop_sends_term_to_the_rounds_group_and_interrupts(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "STOP").write_text("", encoding="utf-8")
    signaller = _Signaller()
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4242 4242 {_supervisor_args(main, worktree)}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT, "G: STOP during task_round_1: ended the round's process group"]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_the_kill_switch_sends_term_to_the_rounds_group_and_interrupts(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    (main / _STATE).mkdir(parents=True, exist_ok=True)
    (main / _STATE / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    signaller = _Signaller()
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4242 4242 {_supervisor_args(main, worktree)}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: AUTONOMOUS_STOP during task_round_1: ended the round's process group",
    ]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_stop_is_answered_before_pause(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "STOP").write_text("", encoding="utf-8")
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")

    async def read_process_table(request: GateRoundRequest) -> ProcessTable:
        return ProcessTable(exit=0, stdout="")

    result, lines = _run(main, worktree, read_process_table=read_process_table)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT, "G: STOP during task_round_1: no round in flight to end"]


def test_pause_sends_term_to_the_rounds_group_and_interrupts(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    signaller = _Signaller()
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4242 4242 {_supervisor_args(main, worktree)}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT, "G: PAUSE during task_round_1: ended the round's process group"]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_pause_with_no_round_in_flight_is_narrated(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")

    async def read_process_table(request: GateRoundRequest) -> ProcessTable:
        return ProcessTable(exit=0, stdout="")

    result, lines = _run(main, worktree, read_process_table=read_process_table)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT, "G: PAUSE during task_round_1: no round in flight to end"]


def test_a_supervisor_leading_no_group_is_not_ended(tmp_path: Path) -> None:
    main, worktree = _paused(tmp_path)
    signaller = _Signaller()
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4242 4000 {_supervisor_args(main, worktree)}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the round was not ended: "
        "the supervisor of task_round_1 does not lead its own process group",
    ]
    assert signaller.calls == []


def test_a_refused_term_is_narrated_and_interrupts(tmp_path: Path) -> None:
    main, worktree = _paused(tmp_path)
    signaller = _Signaller(term_error=PermissionError(1, "Operation not permitted"))
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4242 4242 {_supervisor_args(main, worktree)}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the round was not ended: "
        "cannot send TERM to the process group 4242: [Errno 1] Operation not permitted",
    ]
    assert signaller.calls == [(4242, signal.SIGTERM)]


def test_a_group_still_alive_at_the_deadline_is_narrated_and_interrupts(tmp_path: Path) -> None:
    main, worktree = _paused(tmp_path)
    signaller = _Signaller(alive=True)

    def clock() -> float:
        # Past the deadline from the probe's first check on, so no second is slept.
        return 30.0 if (4242, 0) in signaller.calls else 0.0

    result, lines = _run(
        main,
        worktree,
        clock=clock,
        read_process_table=_table(f"4242 4242 {_supervisor_args(main, worktree)}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the round was not ended: "
        "the process group 4242 is still alive 30s after TERM",
    ]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]


def test_an_unreadable_process_table_is_narrated_and_interrupts(tmp_path: Path) -> None:
    main, worktree = _paused(tmp_path)
    signaller = _Signaller()

    async def read_process_table(request: GateRoundRequest) -> ProcessTable:
        raise OSError("ps: Operation not permitted")

    result, lines = _run(
        main, worktree, read_process_table=read_process_table, signal_group=signaller
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the round was not ended: ps: Operation not permitted",
    ]
    assert signaller.calls == []


def test_a_failed_process_table_read_is_narrated_and_interrupts(tmp_path: Path) -> None:
    main, worktree = _paused(tmp_path)
    signaller = _Signaller()

    async def read_process_table(request: GateRoundRequest) -> ProcessTable:
        return ProcessTable(exit=1, stdout="")

    result, lines = _run(
        main, worktree, read_process_table=read_process_table, signal_group=signaller
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the round was not ended: ps exited 1",
    ]
    assert signaller.calls == []


def test_two_supervisors_leading_groups_are_not_ended(tmp_path: Path) -> None:
    main, worktree = _paused(tmp_path)
    signaller = _Signaller()
    args = _supervisor_args(main, worktree)
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4242 4242 {args}\n4343 4343 {args}"),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the round was not ended: "
        "more than one supervisor of task_round_1 leads its own process group",
    ]
    assert signaller.calls == []


def test_the_supervisor_args_mirror_the_launcher() -> None:
    text = (_REPO_ROOT / _LAUNCHER).read_text(encoding="utf-8")
    message = (
        f"{_LAUNCHER} must launch its supervisor as the args "
        "devscene-flow-host/src/devscene_flow_host/host/gate_round.py → _end_round "
        "looks for, and must have no --stop form"
    )
    assert 'bash "$script_dir/launch-sandboxed-gates.sh" --supervise "$target" "$label"' in text, (
        message
    )
    assert "--stop" not in text, message


def test_the_worker_args_mirror_the_suite() -> None:
    text = (_REPO_ROOT / _SUITE).read_text(encoding="utf-8")
    assert 'exec bash "$script_dir/$(basename "${BASH_SOURCE[0]}")" "$label"\n' in text, (
        f"{_SUITE} must detach its worker as the args "
        "devscene-flow-host/src/devscene_flow_host/host/gate_round.py → _end_round looks for"
    )


def test_one_no_run_relaunches_once_and_reaches_pass(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending_dead(), fake_launcher.pending("pass")]
    )
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [
        _HEARTBEAT,
        "G: no run in flight for task_round_1; launching it once more",
        "[G · gates · round 1] pass",
    ]
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]


def test_two_no_run_reads_raise(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending_dead(), fake_launcher.pending_dead()]
    )
    message, lines = _raises(main, worktree)
    assert message == "no run in flight for task_round_1"
    assert lines == [_HEARTBEAT, "G: no run in flight for task_round_1; launching it once more"]
    assert len(_argv(record)) == 2


def test_pending_is_narrated_once_each_sixty_seconds(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending()])
    lane = gate_lane_dir(worktree, _STATE, _BRANCH)
    calls: list[float] = []

    def clock() -> float:
        # Called once at launch, then once per poll; the sixth call is the fifth poll.
        calls.append(30.0 * len(calls))
        if len(calls) == 6:
            (lane / "task_round_1.verdict").write_text("pass\n", encoding="utf-8")
        return calls[-1]

    result, lines = _run(main, worktree, clock=clock)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [
        _HEARTBEAT,
        "[G · gates · round 1] pending",
        "[G · gates · round 1] pending",
        "[G · gates · round 1] pass",
    ]


# --- an unsandboxed round -----------------------------------------------------------------------


def _unsandboxed(
    tmp_path: Path, suite_script: Sequence[LauncherStep], *, launches: int = 1
) -> tuple[Path, Path, Path, Path]:
    main, worktree, launcher = _setup(tmp_path, [fake_launcher.in_session()] * launches)
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, suite_script)
    return main, worktree, launcher, suite


def _worker_args(worktree: Path) -> str:
    return f"bash {os.path.abspath(worktree)}/scripts/run-test-suite.sh task_round_1"


def _lane_file(worktree: Path, suffix: str, text: str) -> Path:
    lane = gate_lane_dir(worktree, _STATE, _BRANCH)
    lane.mkdir(parents=True, exist_ok=True)
    path = lane / f"task_round_1{suffix}"
    path.write_text(text, encoding="utf-8")
    return path


def test_an_unsandboxed_pass_runs_the_run_copys_suite(tmp_path: Path) -> None:
    main, worktree, launcher, suite = _unsandboxed(
        tmp_path, [fake_launcher.pending("pass", after=2)]
    )
    result, lines = _run(main, worktree, extra_environ={"RUN_TEST_SUITE_WORKER": "task_round_1"})
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _UNSANDBOXED, "[G · gates · round 1] pass"]
    assert _argv(launcher) == [f"{worktree} task_round_1"]
    assert _argv(suite) == ["task_round_1"]
    received = fake_launcher.received_environ(suite)
    assert "RUN_TEST_SUITE_WORKER" not in received
    assert received["PD_GATE_POLL_SECS"] == "0"
    assert Path(received["PWD"]).resolve() == worktree.resolve()


def test_an_unsandboxed_fail_returns_the_fail_line(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat-x/task_round_1.log"
    main, worktree, _, _ = _unsandboxed(tmp_path, [fake_launcher.pending(fail, after=2)])
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="fail", line=fail)
    assert lines == [_HEARTBEAT, _UNSANDBOXED, f"[G · gates · round 1] {fail}"]


def test_a_live_unsandboxed_round_is_joined_with_no_second_start(tmp_path: Path) -> None:
    main, worktree, _, suite = _unsandboxed(tmp_path, [])
    _lane_file(worktree, ".running", "4242\n")
    calls: list[float] = []

    def clock() -> float:
        # The start's lane read, the wait's own start, then one call per poll.
        calls.append(0.0)
        if len(calls) == 4:
            _lane_file(worktree, ".verdict", "pass\n")
        return 0.0

    result, lines = _run(main, worktree, clock=clock)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _UNSANDBOXED, "[G · gates · round 1] pass"]
    assert _argv(suite) == []


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("pass", "pass"),
        ("fail harness-runs/test_run_logs/feat-x/task_round_1.log", "fail"),
    ],
)
def test_a_verdict_the_suite_reuses_is_returned(tmp_path: Path, line: str, kind: str) -> None:
    main, worktree, _, suite = _unsandboxed(tmp_path, [fake_launcher.reused()])
    _lane_file(worktree, ".verdict", f"{line}\n")
    result, lines = _run(main, worktree)
    assert (result.kind, result.line) == (kind, line)
    assert lines == [_HEARTBEAT, _UNSANDBOXED, f"[G · gates · round 1] {line}"]
    assert _argv(suite) == ["task_round_1"]


def test_an_unreadable_verdict_still_starts_the_suite(tmp_path: Path) -> None:
    main, worktree, _, suite = _unsandboxed(tmp_path, [fake_launcher.pending("pass")])
    _lane_file(worktree, ".verdict", "nonsense\n")
    result, _ = _run(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert _argv(suite) == ["task_round_1"]


def test_a_suite_refusal_raises_with_the_exact_stderr_line(tmp_path: Path) -> None:
    main, worktree, _, _ = _unsandboxed(
        tmp_path, [fake_launcher.refuse("no current branch (detached HEAD?)")]
    )
    message, lines = _raises(main, worktree)
    assert message == "run-test-suite.sh: no current branch (detached HEAD?)"
    assert lines == [_HEARTBEAT, _UNSANDBOXED]


def test_a_missing_suite_raises_naming_its_exit(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    message, _ = _raises(main, worktree)
    assert message == "run-test-suite.sh exited 127 with stdout ''"


def test_an_answer_the_suite_never_gives_raises_naming_it(tmp_path: Path) -> None:
    main, worktree, _, _ = _unsandboxed(tmp_path, [fake_launcher.in_session()])
    message, _ = _raises(main, worktree)
    assert message == "run-test-suite.sh exited 4 with stdout 'in-session'"


def test_a_launcher_refusal_never_starts_the_suite(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, [fake_launcher.pending("pass")])
    message, lines = _raises(main, worktree)
    assert message == "launch-sandboxed-gates.sh: not a run copy"
    assert lines == [_HEARTBEAT]
    assert _argv(suite) == []


def test_a_dead_unsandboxed_round_is_relaunched_through_the_launcher(tmp_path: Path) -> None:
    main, worktree, launcher, suite = _unsandboxed(
        tmp_path, [fake_launcher.pending_dead(), fake_launcher.pending("pass")], launches=2
    )
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [
        _HEARTBEAT,
        _UNSANDBOXED,
        "G: no run in flight for task_round_1; launching it once more",
        _UNSANDBOXED,
        "[G · gates · round 1] pass",
    ]
    assert _argv(launcher) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    assert _argv(suite) == ["task_round_1", "task_round_1"]


def test_a_relaunch_the_launcher_refuses_starts_no_second_suite(tmp_path: Path) -> None:
    main, worktree, _ = _setup(
        tmp_path, [fake_launcher.in_session(), fake_launcher.refuse("not a run copy")]
    )
    suite = fake_launcher.plant_suite(
        worktree, _STATE, _BRANCH, [fake_launcher.pending_dead(), fake_launcher.pending("pass")]
    )
    message, _ = _raises(main, worktree)
    assert message == "launch-sandboxed-gates.sh: not a run copy"
    assert _argv(suite) == ["task_round_1"]


def test_two_dead_unsandboxed_rounds_raise(tmp_path: Path) -> None:
    main, worktree, _, suite = _unsandboxed(
        tmp_path, [fake_launcher.pending_dead(), fake_launcher.pending_dead()], launches=2
    )
    message, _ = _raises(main, worktree)
    assert message == "no run in flight for task_round_1"
    assert _argv(suite) == ["task_round_1", "task_round_1"]


@pytest.mark.parametrize(
    ("root", "name"), [("copy", "STOP"), ("main", "AUTONOMOUS_STOP"), ("copy", "PAUSE")]
)
def test_each_halt_ends_the_workers_group(tmp_path: Path, root: str, name: str) -> None:
    main, worktree, _, suite = _unsandboxed(tmp_path, [fake_launcher.pending()])
    signal_file = tmp_path / root / _STATE / name
    signal_file.parent.mkdir(parents=True, exist_ok=True)
    signal_file.write_text("", encoding="utf-8")
    signaller = _Signaller()
    args = _worker_args(worktree)
    # The worker and its gate's subshell, whose group leader has exited, among other processes.
    table = (
        f" 4243  4242 {args}\n 4250  4242 {args}\n"
        f" 4300  4300 {args}0\n 4301  4301 {_supervisor_args(main, worktree)}\n"
    )
    result, lines = _run(main, worktree, read_process_table=_table(table), signal_group=signaller)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        _UNSANDBOXED,
        f"G: {name} during task_round_1: ended the round's process group",
    ]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]
    assert _argv(suite) == ["task_round_1"]


def _paused_unsandboxed(
    tmp_path: Path, table: Callable[[str], str]
) -> tuple[list[str], _Signaller]:
    main, worktree, _, _ = _unsandboxed(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    signaller = _Signaller()
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(table(_worker_args(worktree))),
        signal_group=signaller,
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines[:2] == [_HEARTBEAT, _UNSANDBOXED]
    return lines[2:], signaller


def test_no_unsandboxed_worker_is_narrated(tmp_path: Path) -> None:
    lines, signaller = _paused_unsandboxed(tmp_path, lambda args: "")
    assert lines == ["G: PAUSE during task_round_1: no round in flight to end"]
    assert signaller.calls == []


def test_two_groups_of_unsandboxed_workers_are_not_ended(tmp_path: Path) -> None:
    lines, signaller = _paused_unsandboxed(
        tmp_path, lambda args: f"4243 4242 {args}\n4343 4342 {args}\n"
    )
    assert lines == [
        "G: PAUSE during task_round_1: the round was not ended: "
        "more than one process group runs task_round_1"
    ]
    assert signaller.calls == []


def test_the_drivers_own_group_is_never_signalled(tmp_path: Path) -> None:
    lines, signaller = _paused_unsandboxed(tmp_path, lambda args: f"4243 {os.getpgrp()} {args}\n")
    assert lines == [
        "G: PAUSE during task_round_1: the round was not ended: "
        "task_round_1 runs in the driver's own process group"
    ]
    assert signaller.calls == []


def test_the_real_suite_reaches_a_verdict_in_a_group_of_its_own(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    scripts = worktree / "scripts"
    shutil.copytree(_REPO_ROOT / _SUITE_LIBRARY, scripts / "lib")
    shutil.copy(_REPO_ROOT / _SUITE, scripts / "run-test-suite.sh")
    gate = "import os; open('harness-runs/group.txt', 'w').write(str(os.getpgrp()))"
    config = worktree / "devscene.config.json"
    config.write_text(
        json.dumps(
            {
                "version": 1,
                "projectName": "planted",
                "defaultBranch": "main",
                "stateDir": _STATE,
                "scriptsDir": "scripts",
                "commands": {
                    "typecheck": "<none>",
                    "test": f"{shlex.quote(sys.executable)} -c {shlex.quote(gate)}",
                },
            }
        ),
        encoding="utf-8",
    )
    git(worktree, "init", "-q", "-b", _BRANCH)
    commit(worktree, [config, scripts], "plant the run copy")

    result, lines = _run(main, worktree)

    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _UNSANDBOXED, "[G · gates · round 1] pass"]
    group = int((worktree / _STATE / "group.txt").read_text(encoding="utf-8"))
    assert group != os.getpgrp()


# --- a round of a run typed in a terminal --------------------------------------------------------


_TYPED = "G: the run is typed in a terminal; task_round_1 runs unsandboxed"
_RELAUNCH = "G: no run in flight for task_round_1; launching it once more"


def _typed(tmp_path: Path, suite_script: Sequence[LauncherStep]) -> tuple[Path, Path, Path, Path]:
    """The launcher has no step, so a call to it would refuse and be on its record."""
    main, worktree, launcher = _setup(tmp_path, [])
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, suite_script)
    git(worktree, "init", "-q", "-b", _BRANCH)
    # The fake suite writes its own play record beside itself, which must not dirty the tree.
    (worktree / ".gitignore").write_text("/scripts/\n", encoding="utf-8")
    (worktree / "app.py").write_text("one\n", encoding="utf-8")
    commit(worktree, [worktree / ".gitignore", worktree / "app.py"], "plant the checkout")
    return main, worktree, launcher, suite


def _started_rounds(worktree: Path) -> list[str]:
    folder = worktree / _STATE / ".flow_walker_state" / "started_rounds"
    return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []


def _never_ends() -> bool:
    return False


def _out_of_time() -> bool:
    return True


def _left_running(
    main: Path, worktree: Path, terminal: TerminalRound
) -> tuple[GateRoundRunning, list[str]]:
    lines: list[str] = []
    with pytest.raises(GateRoundRunning) as raised:
        _run(main, worktree, terminal=terminal, narrated=lines)
    return raised.value, lines


def test_a_typed_start_runs_the_suite_and_calls_no_launcher(tmp_path: Path) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [fake_launcher.pending("pass", after=2)])
    result, lines = _run(
        main,
        worktree,
        terminal=TerminalRound(_never_ends),
        extra_environ={"RUN_TEST_SUITE_WORKER": "task_round_1"},
    )
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _TYPED, "[G · gates · round 1] pass"]
    assert _argv(launcher) == []
    assert _argv(suite) == ["task_round_1"]
    assert "RUN_TEST_SUITE_WORKER" not in fake_launcher.received_environ(suite)


def test_a_typed_start_refused_by_the_suite_raises_its_line(tmp_path: Path) -> None:
    main, worktree, _, _ = _typed(tmp_path, [fake_launcher.refuse("no current branch")])
    lines: list[str] = []
    with pytest.raises(GateRoundError) as raised:
        _run(main, worktree, terminal=TerminalRound(_never_ends), narrated=lines)
    assert str(raised.value) == "run-test-suite.sh: no current branch"
    assert lines == [_HEARTBEAT, _TYPED]


def test_a_typed_start_joins_a_live_round(tmp_path: Path) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [])
    _lane_file(worktree, ".running", "4242\n")
    asked: list[None] = []

    def call_ends() -> bool:
        # The first poll has read the lane as pending; the second one reads this verdict.
        asked.append(None)
        _lane_file(worktree, ".verdict", "pass\n")
        return False

    result, lines = _run(main, worktree, terminal=TerminalRound(call_ends))
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _TYPED, "[G · gates · round 1] pass"]
    assert len(asked) == 1
    assert _argv(launcher) == []
    assert _argv(suite) == []
    assert _started_rounds(worktree) == []


def _typed_start(main: Path, worktree: Path) -> tuple[GateRoundResult, list[str]]:
    return _run(main, worktree, terminal=TerminalRound(_never_ends))


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("pass", "pass"),
        ("fail harness-runs/test_run_logs/feat-x/task_round_1.log", "fail"),
    ],
)
def test_a_typed_start_over_a_standing_verdict_runs_no_script(
    tmp_path: Path, line: str, kind: str
) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [fake_launcher.pending(line)])
    (worktree / "app.py").write_text("two\n", encoding="utf-8")
    _typed_start(main, worktree)
    result, lines = _typed_start(main, worktree)
    assert (result.kind, result.line) == (kind, line)
    assert lines == [_HEARTBEAT, f"[G · gates · round 1] {line}"]
    assert _argv(launcher) == []
    assert _argv(suite) == ["task_round_1"]


def test_a_typed_start_over_a_changed_file_starts_the_round_and_records_it(
    tmp_path: Path,
) -> None:
    main, worktree, _, suite = _typed(
        tmp_path, [fake_launcher.pending("pass"), fake_launcher.pending("pass")]
    )
    (worktree / "app.py").write_text("two\n", encoding="utf-8")
    _typed_start(main, worktree)
    (worktree / "app.py").write_text("three\n", encoding="utf-8")
    result, lines = _typed_start(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _TYPED, "[G · gates · round 1] pass"]
    assert _argv(suite) == ["task_round_1", "task_round_1"]
    assert _started_rounds(worktree) == ["feat%2Fx.json"]
    started = StartedRoundStore(worktree, _STATE, _BRANCH).read()
    assert started is not None
    assert started.label == "task_round_1"
    assert started.head == git(worktree, "rev-parse", "HEAD").strip()
    blob = git(worktree, "hash-object", "app.py").strip()
    assert started.changes == {"app.py": f"100644 {blob}"}


def test_a_failed_typed_start_does_not_make_an_older_verdict_stand(tmp_path: Path) -> None:
    main, worktree, _, suite = _typed(
        tmp_path, [fake_launcher.refuse("no current branch"), fake_launcher.pending("pass")]
    )
    _lane_file(worktree, ".verdict", "fail an-older-run.log\n")
    (worktree / "app.py").write_text("two\n", encoding="utf-8")
    with pytest.raises(GateRoundError):
        _typed_start(main, worktree)
    assert _started_rounds(worktree) == []
    result, _ = _typed_start(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert _argv(suite) == ["task_round_1", "task_round_1"]


@pytest.mark.parametrize("uncommitted", [True, False])
def test_a_typed_start_after_the_verdict_was_deleted_runs_the_script(
    tmp_path: Path, uncommitted: bool
) -> None:
    main, worktree, _, suite = _typed(
        tmp_path, [fake_launcher.pending("pass"), fake_launcher.pending("pass")]
    )
    if uncommitted:
        (worktree / "app.py").write_text("two\n", encoding="utf-8")
    _typed_start(main, worktree)
    if not uncommitted:
        _lane_file(worktree, ".commit", git(worktree, "rev-parse", "HEAD"))
    (gate_lane_dir(worktree, _STATE, _BRANCH) / "task_round_1.verdict").unlink()
    result, lines = _typed_start(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _TYPED, "[G · gates · round 1] pass"]
    assert _argv(suite) == ["task_round_1", "task_round_1"]


def test_a_typed_start_over_a_clean_tree_leaves_the_reuse_to_the_script(tmp_path: Path) -> None:
    main, worktree, _, suite = _typed(
        tmp_path, [fake_launcher.pending("pass"), fake_launcher.reused()]
    )
    _typed_start(main, worktree)
    result, lines = _typed_start(main, worktree)
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == [_HEARTBEAT, _TYPED, "[G · gates · round 1] pass"]
    assert _argv(suite) == ["task_round_1", "task_round_1"]


def test_a_headless_start_writes_no_started_round(tmp_path: Path) -> None:
    main, worktree, _, suite = _unsandboxed(tmp_path, [fake_launcher.pending("pass")])
    _run(main, worktree)
    assert _argv(suite) == ["task_round_1"]
    assert _started_rounds(worktree) == []


def test_a_call_ends_while_the_round_runs_and_a_resumed_one_takes_the_verdict(
    tmp_path: Path,
) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [fake_launcher.pending()])
    running, lines = _left_running(main, worktree, TerminalRound(_out_of_time))
    assert (running.label, running.gate_round, running.relaunched) == ("task_round_1", 1, False)
    assert lines == [_HEARTBEAT, _TYPED]

    running, lines = _left_running(main, worktree, TerminalRound(_out_of_time, resumed=True))
    assert (running.label, running.gate_round, running.relaunched) == ("task_round_1", 1, False)
    assert lines == []

    def call_ends() -> bool:
        _lane_file(worktree, ".verdict", "pass\n")
        return False

    result, lines = _run(main, worktree, terminal=TerminalRound(call_ends, resumed=True))
    assert result == GateRoundResult(kind="pass", line="pass")
    assert lines == ["[G · gates · round 1] pass"]
    assert _argv(launcher) == []
    assert _argv(suite) == ["task_round_1"]


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("pass", "pass"),
        ("fail harness-runs/test_run_logs/feat-x/task_round_1.log", "fail"),
    ],
)
def test_a_round_finished_between_two_calls_is_collected_by_a_call_out_of_time(
    tmp_path: Path, line: str, kind: str
) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [fake_launcher.pending()])
    _left_running(main, worktree, TerminalRound(_out_of_time))
    _lane_file(worktree, ".verdict", f"{line}\n")
    result, lines = _run(main, worktree, terminal=TerminalRound(_out_of_time, resumed=True))
    assert (result.kind, result.line) == (kind, line)
    assert lines == [f"[G · gates · round 1] {line}"]
    assert _argv(launcher) == []
    assert _argv(suite) == ["task_round_1"]


def test_a_dead_round_is_started_once_more_on_resume(tmp_path: Path) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [fake_launcher.pending()])
    running, lines = _left_running(main, worktree, TerminalRound(_out_of_time, resumed=True))
    assert running.relaunched is True
    assert lines == [_RELAUNCH, _TYPED]
    assert _argv(launcher) == []
    assert _argv(suite) == ["task_round_1"]


def test_a_dead_round_already_relaunched_raises_on_resume(tmp_path: Path) -> None:
    main, worktree, launcher, suite = _typed(tmp_path, [fake_launcher.pending("pass")])
    lines: list[str] = []
    with pytest.raises(GateRoundError) as raised:
        _run(
            main,
            worktree,
            terminal=TerminalRound(_never_ends, resumed=True, relaunched=True),
            narrated=lines,
        )
    assert str(raised.value) == "no run in flight for task_round_1"
    assert lines == []
    assert _argv(launcher) == []
    assert _argv(suite) == []


@pytest.mark.parametrize(
    ("root", "name"), [("copy", "STOP"), ("main", "AUTONOMOUS_STOP"), ("copy", "PAUSE")]
)
def test_each_halt_in_a_resumed_call_ends_the_workers_group(
    tmp_path: Path, root: str, name: str
) -> None:
    main, worktree, _, suite = _typed(tmp_path, [])
    _lane_file(worktree, ".running", "4243\n")
    signal_file = tmp_path / root / _STATE / name
    signal_file.parent.mkdir(parents=True, exist_ok=True)
    signal_file.write_text("", encoding="utf-8")
    signaller = _Signaller()
    args = _worker_args(worktree)
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(f"4243 4242 {args}\n4250 4242 {args}\n"),
        signal_group=signaller,
        terminal=TerminalRound(_out_of_time, resumed=True),
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [f"G: {name} during task_round_1: ended the round's process group"]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]
    assert _argv(suite) == []


def _paused_typed(
    tmp_path: Path, table: Callable[[Path, Path], str]
) -> tuple[list[str], _Signaller]:
    main, worktree, _, _ = _typed(tmp_path, [])
    _lane_file(worktree, ".running", "4242\n")
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    signaller = _Signaller()
    result, lines = _run(
        main,
        worktree,
        read_process_table=_table(table(main, worktree)),
        signal_group=signaller,
        terminal=TerminalRound(_never_ends, resumed=True),
    )
    assert result == GateRoundResult(kind="interrupted", line=None)
    return lines, signaller


def test_a_typed_run_ends_a_supervisors_round(tmp_path: Path) -> None:
    # A supervised round's own worker carries `--no-detach`, so it is not the unsandboxed form.
    lines, signaller = _paused_typed(
        tmp_path,
        lambda main, worktree: (
            f"4242 4242 {_supervisor_args(main, worktree)}\n"
            f"4250 4242 bash {os.path.abspath(worktree)}/scripts/run-test-suite.sh"
            " --no-detach task_round_1\n"
        ),
    )
    assert lines == ["G: PAUSE during task_round_1: ended the round's process group"]
    assert signaller.calls == [(4242, signal.SIGTERM), (4242, 0)]


def test_a_typed_run_with_both_forms_in_flight_signals_nothing(tmp_path: Path) -> None:
    lines, signaller = _paused_typed(
        tmp_path,
        lambda main, worktree: (
            f"4242 4242 {_supervisor_args(main, worktree)}\n4343 4342 {_worker_args(worktree)}\n"
        ),
    )
    assert lines == [
        "G: PAUSE during task_round_1: the round was not ended: "
        "both a supervisor and an unsandboxed worker run task_round_1"
    ]
    assert signaller.calls == []


def test_a_typed_run_with_no_round_in_flight_is_narrated(tmp_path: Path) -> None:
    lines, signaller = _paused_typed(tmp_path, lambda main, worktree: "")
    assert lines == ["G: PAUSE during task_round_1: no round in flight to end"]
    assert signaller.calls == []


@pytest.mark.parametrize(
    ("environ", "seconds"),
    [
        ({}, 5.0),
        ({"PD_GATE_POLL_SECS": ""}, 5.0),
        ({"PD_GATE_POLL_SECS": "0"}, 0.0),
        ({"PD_GATE_POLL_SECS": "3"}, 3.0),
        ({"PD_GATE_POLL_SECS": "61"}, 5.0),
        ({"PD_GATE_POLL_SECS": "-1"}, 5.0),
    ],
)
def test_the_poll_override_is_digits_only_and_capped(
    environ: dict[str, str], seconds: float
) -> None:
    assert gate_poll_seconds(environ) == seconds
    assert GATE_POLL_SECONDS == 5.0
