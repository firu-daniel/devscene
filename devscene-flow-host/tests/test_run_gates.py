"""The rule this file exists to enforce: `RunGatesFunctions` derives the gate round from the tree on
every call; `resolve_gate_round` answers `run` or `hand_off` with G's narrated line per arm;
`run_gate_round` maps the gate round's four results to `passed` / `failed` / `in_session` /
`interrupted`, a launcher refusal to `Failed("agent", …)`, and a non-`run` arm to `interrupted`
without launching; `flip_run_gates` refuses a round with no `pass` verdict before touching the
ledger, and otherwise ticks `G` and makes one unpushed `--artifact ledger-flip --entry G` commit;
`RUN_GATES_FUNCTIONS` binds exactly the graph's four function names.

The worktree is a `git init` repository under `tmp_path`, the main checkout's launcher is planted
through `fake_launcher.plant_launcher` and its commit wrapper is a stub logging its argv, with
`PD_GATE_POLL_SECS=0`; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- `push_branch`: its mapping is `host/planning_functions.py` → `push_outcome`'s, asserted by
  `tests/test_planning_functions.py`.
- The gate round's launch, wait and round-ending step: `tests/test_gate_round.py`.
"""

import asyncio
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Failed, NodeResult

import fake_launcher
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates import (
    RUN_GATES_EXEMPT,
    RUN_GATES_FUNCTIONS,
    RunGatesFunctions,
)
from devscene_flow_host.records.gate_lane import gate_lane_dir
from fake_launcher import LauncherStep
from round_fixtures import commit, git

_STATE = "harness-runs"
_BRANCH = "feat_x"
_INDEX_1 = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_OPEN = "# Index\n\nEach entry opens `[ ]`.\n\n1. [ ] **Fix 1** — a\n"
_NOT_FIXABLE = "# Index\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
_LEDGER_REL = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_SHA = "0123456789abcdef0123456789abcdef01234567"
_HEARTBEAT = "[G · gates · round 1] → run-test-suite.sh"
_WRAPPER = """import pathlib, sys
here = pathlib.Path(sys.argv[0]).parent
status = int((here / "status.txt").read_text())
if status == 0:
    print("commit_sha: 0123456789abcdef0123456789abcdef01234567")
    print("subject: chore: Flow progress G for feat_x")
    print("files_committed: 1")
sys.exit(status)
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _setup(
    tmp_path: Path, script: Sequence[LauncherStep] = (), *, status: int = 0
) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    (worktree / _STATE).mkdir(parents=True)
    git(worktree, "init", "-q", "-b", _BRANCH)
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    scripts = main / fake_launcher.SCRIPTS_DIR
    (scripts / "wrapper.py").write_text(_WRAPPER, encoding="utf-8")
    (scripts / "status.txt").write_text(str(status), encoding="utf-8")
    wrapper = scripts / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
        f'exec "{sys.executable}" "$here/wrapper.py" "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return main, worktree, record


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _verdict(worktree: Path, line: str) -> None:
    lane = gate_lane_dir(worktree, _STATE, _BRANCH)
    lane.mkdir(parents=True, exist_ok=True)
    (lane / "task_round_1.verdict").write_text(f"{line}\n", encoding="utf-8")


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


def _run(main: Path, worktree: Path, node: str, function: str) -> tuple[NodeResult, list[str]]:
    lines: list[str] = []
    functions = RunGatesFunctions(
        repo_root=worktree,
        main_repo=main,
        state_dir=_STATE,
        branch=_BRANCH,
        narrate=lines.append,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        observations=Observations(),
        read_process_table=_empty_process_table,
    )
    call = Call(node, function, MappingProxyType({}), MappingProxyType({}), (), ())
    return asyncio.run(functions.run(call)), lines


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _wrapper_calls(main: Path) -> list[str]:
    log = main / fake_launcher.SCRIPTS_DIR / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


# --- the tables ---------------------------------------------------------------------------------


def test_the_table_binds_exactly_the_graphs_four_functions() -> None:
    assert dict(RUN_GATES_FUNCTIONS) == {
        "resolve_gate_round": "run",
        "run_gate_round": "passed",
        "flip_run_gates": "committed",
        "push_branch": "pushed",
    }
    assert RUN_GATES_EXEMPT == frozenset({"run_gate_round"})


def test_an_unknown_function_is_a_value_error(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    with pytest.raises(ValueError) as raised:
        _run(main, worktree, "x", "flip_ledger")
    assert str(raised.value) == "RunGatesFunctions provides no function 'flip_ledger'"


# --- resolve_gate_round -------------------------------------------------------------------------


def test_resolve_with_no_index_runs_round_one(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    result, lines = _run(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("run")
    assert lines == ["G: round 1 runs its gates"]


def test_resolve_pending_an_answer_hands_off_to_g2(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _NOT_FIXABLE)], "plant index")
    _write(
        worktree,
        "harness-runs/clarifications/feat_x/question_1.md",
        f"Raised by: Phase G gates\n\n{_INDEX_1}\n",
    )
    _write(worktree, "harness-runs/clarifications/feat_x/answer_1.md", "Ship it.\n")
    result, lines = _run(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("hand_off")
    assert lines == ["G: round 1 is pending an answer; the engine session resumes at G.2"]


def test_resolve_with_a_fix_plan_in_flight_hands_off_to_g4(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _OPEN)], "plant index")
    result, lines = _run(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("hand_off")
    assert lines == ["G: round 1's test fix plan is in flight; the engine session resumes at G.4"]


# --- run_gate_round -----------------------------------------------------------------------------


def test_a_pass_is_passed(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    result, lines = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("passed")
    assert lines == [_HEARTBEAT, "[G · gates · round 1] pass"]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_a_fail_is_failed(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(fail)])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("failed")


def test_in_session_is_in_session(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("in_session")


def test_a_stop_is_interrupted(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "STOP").write_text("", encoding="utf-8")
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("interrupted")


def test_a_refusal_is_an_agent_failure(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Failed("agent", "launch-sandboxed-gates.sh: not a run copy")


def test_a_fix_arm_is_interrupted_and_never_launches(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    commit(worktree, [_write(worktree, _INDEX_1, _OPEN)], "plant index")
    result, lines = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("interrupted")
    assert lines == []
    assert _argv(record) == []


# --- flip_run_gates -----------------------------------------------------------------------------


def test_flip_with_no_pass_verdict_fails_and_leaves_the_ledger(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _LEDGER_REL, _LEDGER)
    _verdict(worktree, "fail harness-runs/test_run_logs/feat_x/task_round_1.log")
    result, lines = _run(main, worktree, "flip", "flip_run_gates")
    assert result == Failed("agent", "flip_run_gates at 'flip': round 1 has no pass verdict")
    assert lines == []
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == _LEDGER
    assert _wrapper_calls(main) == []


def test_flip_with_a_pass_ticks_g_and_commits_it(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _LEDGER_REL, _LEDGER)
    _verdict(worktree, "pass")
    result, lines = _run(main, worktree, "flip", "flip_run_gates")
    assert result == Completed("committed")
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == (
        "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
    )
    assert _wrapper_calls(main) == [f"--repo {worktree} --artifact ledger-flip --entry G"]
    assert lines == [f"G: ledger entry G ticked: {_SHA} chore: Flow progress G for feat_x"]


def test_flip_rerun_on_a_ticked_g_reads_committed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, status=3)
    ticked = "# Flow progress\n\n- [x] G.      Run gates passed\n"
    _write(worktree, _LEDGER_REL, ticked)
    _verdict(worktree, "pass")
    result, _ = _run(main, worktree, "flip", "flip_run_gates")
    assert result == Completed("committed")
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == ticked
    assert _wrapper_calls(main) == [f"--repo {worktree} --artifact ledger-flip --entry G"]
