"""The rule this file exists to enforce: `run_gate_round` launches a Run gates round through the
main checkout's `launch-sandboxed-gates.sh`, waits on the round's lane, answers STOP and the kill
switch before PAUSE and PAUSE before the lane, tries to end the round's process group itself on
STOP, the kill switch and PAUSE, never through the launcher, and interrupts whether or not the
attempt lands, relaunches once on a first `no_run` and raises on a second, and narrates G.1's
heartbeat and verdict lines byte for byte.

Every launcher is planted through `fake_launcher.plant_launcher` under `tmp_path`, with
`PD_GATE_POLL_SECS=0`; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test. A round-ending case injects its process table and
its group signaller: no case starts a real supervisor, requires a process to be gone, or reads the
host's process table.

Deliberately not covered:
- A launcher that cannot be spawned at all (no `bash`): no portable way to plant one.
- `asyncio.CancelledError` mid-launch, which kills the child: no way to cancel between the spawn
  and its answer without hooking the code under test.
"""

import asyncio
import os
import signal
import time
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest

import fake_launcher
from devscene_flow_host.host.gate_round import (
    GATE_POLL_SECONDS,
    GateRoundError,
    GateRoundRequest,
    GateRoundResult,
    GroupSignaller,
    ProcessTable,
    ProcessTableReader,
    gate_poll_seconds,
    run_gate_round,
)
from devscene_flow_host.host.gate_round import (
    read_process_table as default_read_process_table,
)
from devscene_flow_host.records.gate_lane import gate_lane_dir
from fake_launcher import LauncherStep

_STATE = "harness-runs"
_BRANCH = "feat/x"
_LABEL = "task_round_1"
_HEARTBEAT = "[G · gates · round 1] → run-test-suite.sh"
_REPO_ROOT = Path(__file__).resolve().parents[2]
_LAUNCHER = "cli/templates/scripts/launch-sandboxed-gates.sh"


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
) -> tuple[GateRoundResult, list[str]]:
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
    result = asyncio.run(
        run_gate_round(
            request,
            clock=time.time if clock is None else clock,
            read_process_table=(
                default_read_process_table if read_process_table is None else read_process_table
            ),
            signal_group=_never_signal if signal_group is None else signal_group,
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


def test_in_session_returns_in_session(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="in_session", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: the launcher answered in-session, so the engine session runs this round",
    ]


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
