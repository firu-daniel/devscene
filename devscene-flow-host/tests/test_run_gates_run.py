"""The rule this file exists to enforce: `host/run_gates_run.py` → `run_gates_row` drives the
`task_run_gates` row to one of its exits and acts on it — a pass ticks `G` and hands off with no
entry; an in-session answer hands off at `G` with the ledger untouched; a fail runs G.2's writer and
gate, commits the plan and hands off at `G` on its open entry; a launcher refusal parks once,
raised by `task_run_gates gates`; a saved unanswered park runs nothing; an answered one re-runs the
launcher and is consumed; a writer's `questions` and a `fixable: 0` plan each write one G.2 park
naming round 1, and while either is unanswered a drive runs nothing; a `route` failure's park never
names the index, so no answer-mode drive binds its pair; an answer-mode drive reports
its pair in `consumed` only once its commit lands; a request missing `plugin_dir` or `scratch`
raises once the walk reaches the writer; PAUSE mid-wait tries to end the round and writes the `G`
pause record, and PAUSE pending at `gate` writes `dispatch gate`; STOP and the kill switch mid-wait
try to end the round and halt; a push's `branch_gone` parks.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json`, and the plugin
directory this checkout's `plugin/`, both read only. The worktree is a `git init` repository under
`tmp_path` with its own `devscene.config.json`; the main checkout's launcher is planted through
`fake_launcher.plant_launcher`, its commit wrapper is a stub logging its argv and committing the
whole worktree, and its push script a stub printing a planted line, with `PD_GATE_POLL_SECS=0`.
Every agent session is `fake_planning_agent.py`, scripted per case; a scripted writer `returned`
also writes the index it names. PAUSE, STOP and the kill switch are planted by the narrator when a
named heartbeat is narrated, so each lands at that step. The process table is
`_empty_process_table`, never the host's `ps`: the fake launcher starts no supervisor. Every
expected value is a literal written from the task plan's rules, never taken from the output of the
code under test.

Deliberately not covered:
- The function nodes' own outcomes: `tests/test_run_gates.py`.
- The gate round's launch, wait and round-ending step: `tests/test_gate_round.py`.
- A failed call's park text: `tests/test_call_failures.py`.
- G.2's prompts, return reading and park bodies: `tests/test_fix_plan_prompts.py`,
  `tests/test_fix_plan_executor.py` and `tests/test_gate_parks.py`.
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
from devscene_flow_host.records.clarifications import pairs_naming
from fake_launcher import LauncherStep
from fake_planning_agent import plant, read_calls
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER: Final = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_TICKED: Final = "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_INDEX_1: Final = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_INDEX_2: Final = "harness-runs/test_fix_plans/feat_x_task_round_2.md"
_FINDINGS_DIR_1: Final = "harness-runs/test_fix_plans/feat_x_task_round_1/"
_OPEN: Final = "# Index\n\n1. [ ] **Fix 1** — a\n"
_NOT_FIXABLE: Final = "# Index\n\nfixable: 0\n\n## Not fixable on this branch\n\n- a\n"
_ANSWERED: Final = "# Index\n\nPark answer consumed: question_1.md\n\n1. [ ] **Fix 1** — a\n"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_HEARTBEAT: Final = "[G · gates · round 1] → run-test-suite.sh"
_WRITER_HEARTBEAT: Final = "] → test-fix-plan-writer"
_FAIL: Final = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
_GONE: Final = "push-branch.sh: the remote no longer has feat_x"
_PARKED: Final = "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
_G2_STILL_PARKED: Final = "PARKED: feat_x — the park at G.2 is still unanswered; no node ran"
_WRITER_RAISER: Final = (
    "Raised by: Phase G test-fix-plan-writer (Run gates, round 1) (script-driven planning)\n"
)
_HAND_OFF: Final = "G: the engine session runs Phase G from here"
_WRAPPER: Final = """import subprocess, sys
git = ["git", "-c", "user.name=r", "-c", "user.email=r@r", "-c", "commit.gpgsign=false"]
subprocess.run([*git, "add", "-A"], check=True, stdout=sys.stderr)
subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "c"], check=True, stdout=sys.stderr)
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


def _request(
    tmp_path: Path,
    main: Path,
    worktree: Path,
    *,
    returns: dict[str, object] | None = None,
    plant_on: tuple[str, Path] | None = None,
    plugin_dir: Path | None = _PLUGIN_DIR,
    scratch: bool = True,
) -> tuple[RunGatesRequest, list[str]]:
    lines: list[str] = []

    def narrate(line: str) -> None:
        lines.append(line)
        if plant_on is not None and line.endswith(plant_on[0]):
            _write(plant_on[1], "")

    agent_dir = tmp_path / "agent"
    agent_dir.mkdir(exist_ok=True)
    scratch_dir = tmp_path / "scratch"
    scratch_dir.mkdir(exist_ok=True)
    command = plant(
        agent_dir, {"calls_log": str(agent_dir / "calls.jsonl"), "returns": returns or {}}
    )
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
        plugin_dir=plugin_dir,
        command=command,
        scratch=scratch_dir if scratch else None,
    )
    return request, lines


def _drive(
    tmp_path: Path,
    main: Path,
    worktree: Path,
    *,
    returns: dict[str, object] | None = None,
    plant_on: tuple[str, Path] | None = None,
) -> tuple[RunGatesOutcome, list[str]]:
    request, lines = _request(tmp_path, main, worktree, returns=returns, plant_on=plant_on)
    return asyncio.run(run_gates_row(request)), lines


def _returned(index_text: str, *, fixable: int) -> dict[str, object]:
    return {
        "return": {
            "outcome": "returned",
            "fix_plan_file": _INDEX_1,
            "fix_plan_dir": _FINDINGS_DIR_1,
            "fixable": fixable,
            "not_fixable": 1 - fixable,
        },
        "writes": {_INDEX_1: index_text},
    }


def _writer(*entries: dict[str, object]) -> dict[str, object]:
    return {"test-fix-plan-writer": list(entries)}


def _agents(tmp_path: Path) -> list[object]:
    return [call["agent"] for call in read_calls(tmp_path / "agent" / "calls.jsonl")]


def _nodes(outcome: RunGatesOutcome) -> list[str]:
    return [row.split()[1] for row in outcome.session_rows]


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


def _plant_answer_mode(worktree: Path) -> None:
    commit(worktree, [_write(worktree / _INDEX_1, _NOT_FIXABLE)], "plant the round 1 index")
    _write(
        worktree / _CLARIFICATIONS / "question_1.md",
        f"# Phase G test-fix-plan-writer\n\n{_WRITER_RAISER}\nTest fix plan: {_INDEX_1}\n",
    )
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Mark it skipped.\n")


# --- End ----------------------------------------------------------------------------------------


def test_a_pass_ticks_g_and_hands_off_with_no_entry(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None, ())
    assert _ledger(worktree) == _TICKED
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines == [
        "G: round 1 runs its gates",
        _HEARTBEAT,
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} chore: Flow progress G for feat_x",
    ]


def test_an_in_session_answer_hands_off_at_g_with_the_ledger_untouched(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G", ())
    assert _ledger(worktree) == _LEDGER
    assert lines[-1] == _HAND_OFF


def test_a_fail_writes_and_gates_the_plan_then_hands_off_at_g(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    outcome, lines = _drive(tmp_path, main, worktree, returns=_writer(_returned(_OPEN, fixable=1)))
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("handed_off", (), "G")
    assert _nodes(outcome) == ["write", "gate"]
    assert _agents(tmp_path) == ["test-fix-plan-writer", "architecture-reviewer"]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _OPEN
    assert _ledger(worktree) == _LEDGER
    assert "G: round 1's test fix plan has open entries; the engine session runs G.4" in lines
    assert lines[-1] == _HAND_OFF


# --- the executor -------------------------------------------------------------------------------


@pytest.mark.parametrize("field", ["plugin_dir", "scratch"])
def test_a_request_missing_an_executor_field_raises_at_the_writer(
    tmp_path: Path, field: str
) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    request, _ = _request(
        tmp_path,
        main,
        worktree,
        plugin_dir=None if field == "plugin_dir" else _PLUGIN_DIR,
        scratch=field != "scratch",
    )
    with pytest.raises(ValueError) as raised:
        asyncio.run(run_gates_row(request))
    assert str(raised.value) == (
        f"RunGatesRequest.{field} is unset; the row cannot compose its executor"
    )
    assert _agents(tmp_path) == []


# --- parks --------------------------------------------------------------------------------------


def test_a_launcher_refusal_parks_raised_by_the_gates_node(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None, ())
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "launch-sandboxed-gates.sh: not a run copy" in question
    assert lines[-1] == _PARKED
    assert _ledger(worktree) == _LEDGER


def test_an_unanswered_saved_park_runs_nothing(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    _drive(tmp_path, main, worktree)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None, ())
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
    assert outcome == RunGatesOutcome("handed_off", (1,), None, ())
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
    assert outcome == RunGatesOutcome("park", (), None, ())
    question = _question(worktree, 1)
    assert question.startswith("# Planning escalated at push (branch_gone)\n")
    assert "Raised by: push (script-driven planning)\n" in question
    assert lines[-1] == _PARKED


# --- G.2's parks --------------------------------------------------------------------------------


def test_a_writer_questions_stop_writes_one_g2_park(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    returns = _writer({"return": {"outcome": "questions", "questions": ["Skip the flaky test?"]}})
    outcome, lines = _drive(tmp_path, main, worktree, returns=returns)
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("park", (), None)
    assert _nodes(outcome) == ["write"]
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(f"# Phase G test-fix-plan-writer\n\n{_WRITER_RAISER}")
    assert "## Q1 — Skip the flaky test?\n" in question
    assert lines[-1] == _PARKED


def _unfixable_round_one(tmp_path: Path) -> tuple[Path, Path, Path, RunGatesOutcome, list[str]]:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_NOT_FIXABLE, fixable=0))
    )
    return main, worktree, record, outcome, lines


def test_a_fixable_zero_plan_parks_naming_round_one_after_its_commit(tmp_path: Path) -> None:
    _, worktree, _, outcome, lines = _unfixable_round_one(tmp_path)
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("park", (), None)
    assert _nodes(outcome) == ["write"]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _NOT_FIXABLE
    question = _question(worktree, 1)
    assert _WRITER_RAISER in question
    assert f"Test fix plan: {_INDEX_1}\n" in question
    assert _INDEX_2 not in question
    assert "G: round 1's test fix plan has nothing the branch can fix" in lines
    assert lines[-1] == _PARKED


def test_a_route_failure_park_never_names_the_index(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    push = _write(
        main / fake_launcher.SCRIPTS_DIR / "push-branch.sh",
        f"#!/usr/bin/env bash\ngit -C '{worktree}' rm -q --cached -- '{_INDEX_1}'\n",
    )
    push.chmod(0o755)
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_NOT_FIXABLE, fixable=0))
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("park", (), None)
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates route (script-driven planning)\n" in question
    assert "round 1's test fix plan index is not committed" in question
    assert _INDEX_1 not in question
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Committed it.\n")
    assert pairs_naming(worktree, _STATE, _BRANCH, _INDEX_1) == ()
    assert lines[-1] == _PARKED


def test_an_unanswered_g2_park_runs_nothing(tmp_path: Path) -> None:
    main, worktree, record, _, _ = _unfixable_round_one(tmp_path)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None, ())
    assert lines == [_G2_STILL_PARKED]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _agents(tmp_path) == ["test-fix-plan-writer"]
    assert _questions(worktree) == ["question_1.md"]


# --- answer mode --------------------------------------------------------------------------------


def test_an_answer_mode_drive_reports_its_pair_once_its_commit_lands(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_answer_mode(worktree)
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_ANSWERED, fixable=1))
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("handed_off", (1,), "G")
    assert _nodes(outcome) == ["answer", "gate"]
    assert _argv(record) == []
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _ANSWERED
    assert lines[0] == (
        "G: round 1 is pending an answer; the driver writes its test fix plan in answer mode"
    )


def test_an_answer_mode_drive_paused_before_its_commit_reports_no_pair(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_answer_mode(worktree)
    outcome, _ = _drive(
        tmp_path,
        main,
        worktree,
        returns=_writer(_returned(_ANSWERED, fixable=1)),
        plant_on=(_WRITER_HEARTBEAT, worktree / _STATE / "PAUSE"),
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("pause", (), None)
    assert _nodes(outcome) == ["answer"]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _NOT_FIXABLE


# --- halts --------------------------------------------------------------------------------------


def test_pause_mid_wait_tries_to_end_the_round_and_writes_the_g_pause(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(
        tmp_path, main, worktree, plant_on=(_HEARTBEAT, worktree / _STATE / "PAUSE")
    )
    assert outcome == RunGatesOutcome("pause", (), None, ())
    assert _argv(record) == [f"{worktree} task_round_1"]
    progress = _pause_progress(worktree)
    assert "- phase: G\n- next step: call resolve\n" in progress
    assert lines[-1] == "PAUSED: feat_x — G"
    assert _ledger(worktree) == _LEDGER


def test_pause_pending_at_the_gate_writes_dispatch_gate(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    outcome, lines = _drive(
        tmp_path,
        main,
        worktree,
        returns=_writer(_returned(_OPEN, fixable=1)),
        plant_on=(_WRITER_HEARTBEAT, worktree / _STATE / "PAUSE"),
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("pause", (), None)
    assert _agents(tmp_path) == ["test-fix-plan-writer"]
    assert "- phase: G\n- next step: dispatch gate\n" in _pause_progress(worktree)
    assert lines[-1] == "PAUSED: feat_x — G"


def _halted(
    tmp_path: Path, plant_at: Callable[[Path, Path], Path]
) -> tuple[RunGatesOutcome, list[str], Path]:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(
        tmp_path, main, worktree, plant_on=(_HEARTBEAT, plant_at(main, worktree))
    )
    return outcome, lines, record


def test_stop_mid_wait_is_stop(tmp_path: Path) -> None:
    outcome, lines, record = _halted(tmp_path, lambda _, worktree: worktree / _STATE / "STOP")
    assert outcome == RunGatesOutcome("stop", (), None, ())
    assert lines[-2] == "G: STOP during task_round_1: no round in flight to end"
    assert lines[-1] == (
        "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue."
    )
    assert len(_argv(record)) == 1


def test_the_kill_switch_mid_wait_is_kill_switch(tmp_path: Path) -> None:
    outcome, lines, record = _halted(tmp_path, lambda main, _: main / _STATE / "AUTONOMOUS_STOP")
    assert outcome == RunGatesOutcome("kill_switch", (), None, ())
    assert lines[-2] == "G: AUTONOMOUS_STOP during task_round_1: no round in flight to end"
    assert lines[-1] == (
        f"halted: the global kill switch {tmp_path / 'main' / _STATE / 'AUTONOMOUS_STOP'} "
        "is present"
    )
    assert len(_argv(record)) == 1
