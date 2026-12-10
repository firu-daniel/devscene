"""The rule this file exists to enforce: `host/run_gates_run.py` → `run_gates_row` drives the
`task_run_gates` row to one of its exits and acts on it — a pass ticks `G` and hands off with no
entry; a fail or an in-session answer hands off at `G` with the ledger untouched; a launcher refusal
parks once, raised by `task_run_gates gates`; a saved unanswered park runs nothing; an answered one
re-runs the launcher and is consumed; PAUSE mid-wait tries to end the round and writes the `G`
pause record; STOP and the kill switch mid-wait try to end the round and halt; a push's
`branch_gone` parks.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json`, read only. The
worktree is a `git init` repository under `tmp_path` with its own `devscene.config.json`; the main
checkout's launcher is planted through `fake_launcher.plant_launcher`, its commit wrapper is a stub
logging its argv and its push script a stub printing a planted line, with `PD_GATE_POLL_SECS=0`.
PAUSE, STOP and the kill switch are planted by the narrator when the gates heartbeat is narrated,
so each lands mid-wait. The process table is `_empty_process_table`, never the host's `ps`: the
fake launcher starts no supervisor. Every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- The function nodes' own outcomes: `tests/test_run_gates.py`.
- The gate round's launch, wait and round-ending step: `tests/test_gate_round.py`.
- A failed call's park text: `tests/test_call_failures.py`.
"""

import asyncio
import json
import os
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

import fake_launcher
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates_run import (
    RunGatesOutcome,
    RunGatesRequest,
    run_gates_row,
)
from fake_launcher import LauncherStep
from round_fixtures import git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER: Final = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_TICKED: Final = "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_HEARTBEAT: Final = "[G · gates · round 1] → run-test-suite.sh"
_FAIL: Final = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
_GONE: Final = "push-branch.sh: the remote no longer has feat_x"
_WRAPPER: Final = """import pathlib, sys
print("commit_sha: 0123456789abcdef0123456789abcdef01234567")
print("subject: chore: Flow progress G for feat_x")
print("files_committed: 1")
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _setup(
    tmp_path: Path, script: Sequence[LauncherStep], *, push_line: str = ""
) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    _write(
        worktree / "devscene.config.json",
        json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "scripts"}),
    )
    _write(worktree / _LEDGER_REL, _LEDGER)
    git(worktree, "init", "-q", "-b", _BRANCH)
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    scripts = main / fake_launcher.SCRIPTS_DIR
    _write(scripts / "wrapper.py", _WRAPPER)
    wrapper = _write(
        scripts / "commit-on-branch.sh",
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
        f'exec "{sys.executable}" "$here/wrapper.py" "$@"\n',
    )
    wrapper.chmod(0o755)
    push = _write(scripts / "push-branch.sh", f"#!/usr/bin/env bash\necho '{push_line}'\n")
    push.chmod(0o755)
    return main, worktree, record


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


def _drive(
    tmp_path: Path,
    main: Path,
    worktree: Path,
    *,
    on_heartbeat: Path | None = None,
) -> tuple[RunGatesOutcome, list[str]]:
    lines: list[str] = []

    def narrate(line: str) -> None:
        lines.append(line)
        if on_heartbeat is not None and line == _HEARTBEAT:
            _write(on_heartbeat, "")

    request = RunGatesRequest(
        branch=_BRANCH,
        worktree=worktree,
        main_repo=main,
        state_dir=_STATE,
        graph=load_graph_file(_GRAPH),
        log_path=tmp_path / "logs" / "run.log",
        formatter="true",
        observations=Observations(),
        narrate=narrate,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        read_process_table=_empty_process_table,
    )
    return asyncio.run(run_gates_row(request)), lines


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _ledger(worktree: Path) -> str:
    return (worktree / _LEDGER_REL).read_text(encoding="utf-8")


def _question(worktree: Path, index: int) -> str:
    return (worktree / _CLARIFICATIONS / f"question_{index}.md").read_text(encoding="utf-8")


def _questions(worktree: Path) -> list[str]:
    return sorted(path.name for path in (worktree / _CLARIFICATIONS).glob("question_*.md"))


def _pause_progress(worktree: Path) -> str:
    return (worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")


# --- End ----------------------------------------------------------------------------------------


def test_a_pass_ticks_g_and_hands_off_with_no_entry(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _ledger(worktree) == _TICKED
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines == [
        "G: round 1 runs its gates",
        _HEARTBEAT,
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} chore: Flow progress G for feat_x",
    ]


@pytest.mark.parametrize(
    "step",
    [fake_launcher.pending(_FAIL), fake_launcher.in_session()],
    ids=["fail", "in_session"],
)
def test_a_fail_or_in_session_hands_off_at_g_with_the_ledger_untouched(
    tmp_path: Path, step: LauncherStep
) -> None:
    main, worktree, _ = _setup(tmp_path, [step])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G")
    assert _ledger(worktree) == _LEDGER
    assert lines[-1] == "G: the engine session runs Phase G from here"


# --- parks --------------------------------------------------------------------------------------


def test_a_launcher_refusal_parks_raised_by_the_gates_node(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "launch-sandboxed-gates.sh: not a run copy" in question
    assert lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
    assert _ledger(worktree) == _LEDGER


def test_an_unanswered_saved_park_runs_nothing(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    _drive(tmp_path, main, worktree)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at gates is still unanswered; no node ran"]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _questions(worktree) == ["question_1.md"]


def test_an_answered_park_reissues_the_launcher_and_is_consumed(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.refuse("not a run copy"), fake_launcher.pending("pass")]
    )
    _drive(tmp_path, main, worktree)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    assert _ledger(worktree) == _TICKED


def test_an_engine_session_phase_g_pair_is_never_consumed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")])
    _write(worktree / _CLARIFICATIONS / "question_1.md", "Raised by: Phase G gates\n\nWhy?\n")
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Ship it.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome.consumed == ()


def test_a_push_branch_gone_parks(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")], push_line=_GONE)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert question.startswith("# Planning escalated at push (branch_gone)\n")
    assert "Raised by: push (script-driven planning)\n" in question
    assert lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"


# --- halts mid-wait -----------------------------------------------------------------------------


def test_pause_mid_wait_tries_to_end_the_round_and_writes_the_g_pause(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=worktree / _STATE / "PAUSE")
    assert outcome == RunGatesOutcome("pause", (), None)
    assert _argv(record) == [f"{worktree} task_round_1"]
    progress = _pause_progress(worktree)
    assert "- phase: G\n- next step: call resolve\n" in progress
    assert lines[-1] == "PAUSED: feat_x — G"
    assert _ledger(worktree) == _LEDGER


def _halted(
    tmp_path: Path, plant: Callable[[Path, Path], Path]
) -> tuple[RunGatesOutcome, list[str], Path]:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=plant(main, worktree))
    return outcome, lines, record


def test_stop_mid_wait_is_stop(tmp_path: Path) -> None:
    outcome, lines, record = _halted(tmp_path, lambda _, worktree: worktree / _STATE / "STOP")
    assert outcome == RunGatesOutcome("stop", (), None)
    assert lines[-2] == "G: STOP during task_round_1: no round in flight to end"
    assert lines[-1] == (
        "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue."
    )
    assert len(_argv(record)) == 1


def test_the_kill_switch_mid_wait_is_kill_switch(tmp_path: Path) -> None:
    outcome, lines, record = _halted(tmp_path, lambda main, _: main / _STATE / "AUTONOMOUS_STOP")
    assert outcome == RunGatesOutcome("kill_switch", (), None)
    assert lines[-2] == "G: AUTONOMOUS_STOP during task_round_1: no round in flight to end"
    assert lines[-1] == (
        f"halted: the global kill switch {tmp_path / 'main' / _STATE / 'AUTONOMOUS_STOP'} "
        "is present"
    )
    assert len(_argv(record)) == 1
