"""The rule this file exists to enforce: `run_gate_round` launches a Run gates round through the
main checkout's `launch-sandboxed-gates.sh`, waits on the round's lane, answers STOP and the kill
switch before PAUSE and PAUSE before the lane, stops the round's process group through `--stop`
only on PAUSE, relaunches once on a first `no_run` and raises on a second, and narrates G.1's
heartbeat and verdict lines byte for byte.

Every launcher is planted through `fake_launcher.plant_launcher` under `tmp_path`, with
`PD_GATE_POLL_SECS=0`; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- A launcher that cannot be spawned at all (no `bash`): no portable way to plant one.
- `asyncio.CancelledError` mid-launch, which kills the child: no way to cancel between the spawn
  and its answer without hooking the code under test.
"""

import asyncio
import os
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest

import fake_launcher
from devscene_flow_host.host.gate_round import (
    GATE_POLL_SECONDS,
    GateRoundError,
    GateRoundRequest,
    GateRoundResult,
    gate_poll_seconds,
    run_gate_round,
)
from devscene_flow_host.records.gate_lane import gate_lane_dir
from fake_launcher import LauncherStep

_STATE = "harness-runs"
_BRANCH = "feat/x"
_LABEL = "task_round_1"
_HEARTBEAT = "[G · gates · round 1] → run-test-suite.sh"


def _setup(tmp_path: Path, script: Sequence[LauncherStep]) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    (worktree / _STATE).mkdir(parents=True)
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    return main, worktree, record


def _run(
    main: Path, worktree: Path, *, clock: Callable[[], float] | None = None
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
    if clock is None:
        result = asyncio.run(run_gate_round(request))
    else:
        result = asyncio.run(run_gate_round(request, clock=clock))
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


def test_stop_interrupts_and_leaves_the_round_running(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "STOP").write_text("", encoding="utf-8")
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_the_kill_switch_interrupts_and_leaves_the_round_running(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    (main / _STATE).mkdir(parents=True)
    (main / _STATE / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_pause_stops_the_process_group_and_interrupts(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending(), fake_launcher.stopped()])
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT, "G: PAUSE during task_round_1: stopped its process group"]
    assert _argv(record) == [f"{worktree} task_round_1", f"--stop {worktree} task_round_1"]


def test_pause_with_no_process_group_is_narrated(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(), fake_launcher.none()])
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [_HEARTBEAT, "G: PAUSE during task_round_1: no process group to stop"]


def test_pause_with_a_refused_stop_is_narrated(tmp_path: Path) -> None:
    main, worktree, _ = _setup(
        tmp_path, [fake_launcher.pending(), fake_launcher.refuse("no worker recorded")]
    )
    (worktree / _STATE / "PAUSE").write_text("", encoding="utf-8")
    result, lines = _run(main, worktree)
    assert result == GateRoundResult(kind="interrupted", line=None)
    assert lines == [
        _HEARTBEAT,
        "G: PAUSE during task_round_1: the stop was refused: "
        "launch-sandboxed-gates.sh: no worker recorded",
    ]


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
