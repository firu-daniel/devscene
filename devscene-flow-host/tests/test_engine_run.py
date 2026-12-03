"""The rule this file exists to enforce: `host/engine_run.py` → `run_engine` acts on the main
checkout's kill switch through `act_on_exit` with the planning row's narration and runs nothing
else; then checks the worktree's branch, a worktree on another branch being a `ValueError` worded
`the worktree is on branch '<current>', not '<branch>'` that writes nothing and runs no row, and a
detached HEAD propagating `read_current_branch`'s `RecordError`; then runs the setup row before the
ledger is read, a missing task prompt parking at `task_setup check_task_prompt` with no ledger
needed and no planning walk started, a screen park the script wrote ending the drive as `park`
before the ledger check and the gate, and a passing one narrating `[setup-drive] setup: passed`
first; refuses a missing ledger with `run_planning`'s exact message; returns `park` on a
graph-change park — a ledger recording the planning graph's digest alone included, since the
digest covers the setup graph too — and `graph_stop` with the gate's detail on a `stop` answer,
running no row either way; skips a resolved planning row with
`[run-drive] phase task_plan_writing: resolved`, running neither the push nor the restore script,
then hands off the ledger's first open entry, or `done` when none is open, narrating
`[run-drive] hand-off: next <entry>`; runs the planning row when a saved unanswered function-node
park keeps it unresolved, so `run_planning`'s `parked` outcome becomes `park`; and refuses a row
flow with no runner.

The graphs are `cli/templates/scripts/flows/task_setup.graph.json` and
`task_plan_writing.graph.json`, read-only. The configuration, the ledger, the task prompt and the
clarification pairs are planted under `tmp_path`, in a git repository on the run branch
(`drive_scripts.py` → `plant_run_branch`), and the recorded `- graph-hash:` line is
`drive_scripts.py` → `run_digest`'s, computed from the rule `records/graph_hash.py` states. The
commit wrapper is a planted bash script logging its argv; the push and restore scripts are
`drive_scripts.py`'s fakes, whose record is the marker that either ran. No case starts a node
session: the agent command is `false`, never launched. Every expected value is a literal written
from the task plan's contract, never taken from the code under test.

Deliberately not covered:
- Walking a whole planning row end to end, and the row-ended guard it would reach: the command
  suites', since every case here runs without a node session.
- The setup row's own re-entry and answered-park rules: `tests/test_setup_run.py`.
"""

import asyncio
import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import PLANNING_PHASE, SETUP_TABLES, Phase, table_graph_files
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from drive_scripts import (
    drive_record,
    plant_drive_scripts,
    plant_run_branch,
    plant_screen_script,
    run_digest,
    screen_record,
)
from round_fixtures import git

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_FLOW: Final = "task_plan_writing"
_SETUP_FLOW: Final = "task_setup"
_RUN_FLOWS: Final = (_SETUP_FLOW, _FLOW)
_PLUGIN_DIR: Final = _ROOT / "plugin"
_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_PLANNING_WALK: Final = "state/.flow_walker_state/task_plan_writing/feat_x.json"
_OLD: Final = "sha256:" + "0" * 64
_SETUP_PASSED: Final = "[setup-drive] setup: passed"
_LEDGER_TEMPLATE: Final = (
    "# Flow progress — feat_x\n"
    "\n"
    "## Run mode\n"
    "- skipped: none\n"
    "{hash_line}"
    "\n"
    "## Planning\n"
    "- [{p0}] P0. Untrusted input screened\n"
    "- [{p1}] P1. Task plan converged\n"
    "- [{p2}] P2. UI-test plan converged\n"
    "- [{p3}] P3. Planning committed\n"
    "\n"
    "## Implementation\n"
    "- [{a}] A. Units implemented\n"
)
_CHANGE_QUESTION: Final = (
    "# The run's graphs changed since this run recorded them\n"
    "\n"
    "Raised by: graph-hash (script-driven planning)\n"
    "\n"
    "## Q1 — Continue on the new graphs, or stop the run?\n"
)


def _digest() -> str:
    return run_digest(_FLOWS, _RUN_FLOWS)


def _plant(
    tmp_path: Path,
    *,
    p1: str = "x",
    p2: str = "x",
    p3: str = "x",
    a: str = " ",
    recorded: str | None = None,
    branch: str = _BRANCH,
) -> Path:
    """Parity off and QA on; `recorded` defaults to the two graphs' digest, so the gate is
    `unchanged` and commits nothing; `branch` is the branch the repository is on."""
    root = tmp_path / "repo"
    root.mkdir()
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": False, "qa": True},
            }
        ),
        encoding="utf-8",
    )
    digest = _digest() if recorded is None else recorded
    ledger = root / _LEDGER
    ledger.parent.mkdir(parents=True)
    ledger.write_text(
        _LEDGER_TEMPLATE.format(
            hash_line=f"- graph-hash: {digest}\n", p0="x", p1=p1, p2=p2, p3=p3, a=a
        ),
        encoding="utf-8",
    )
    wrapper = root / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir()
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
        "exit 1\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    plant_drive_scripts(wrapper.parent, _records(tmp_path), branch=_BRANCH)
    plant_run_branch(root, branch)
    if branch != _BRANCH:
        (root / "state" / "task_prompts" / f"{branch}_task_prompt.md").rename(root / _PROMPT)
    return root


def _records(tmp_path: Path) -> Path:
    return tmp_path / "scripts"


def _wrapper_calls(root: Path) -> list[str]:
    log = root / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _questions(root: Path) -> list[str]:
    folder = root / _CLARIFICATIONS
    return sorted(path.name for path in folder.glob("question_*.md")) if folder.is_dir() else []


def _narrator(log: list[str]) -> Callable[[str], Callable[[str], None]]:
    def narrator(prefix: str) -> Callable[[str], None]:
        return lambda line: log.append(prefix + line)

    return narrator


def _request(
    tmp_path: Path,
    root: Path,
    log: list[str],
    *,
    table: tuple[Phase, ...] = (PLANNING_PHASE,),
) -> EngineRequest:
    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
    graph = load_graph_file(_FLOWS / (_FLOW + ".graph.json"))
    setup = SETUP_TABLES["task"]
    return EngineRequest(
        branch=_BRANCH,
        worktree=root,
        main_repo=root,
        plugin_dir=_PLUGIN_DIR,
        log_path=tmp_path / "planning.log",
        formatter="true",
        plugin_dir_added=False,
        command=("false",),
        shared_args=(),
        environ={"PATH": os.environ.get("PATH", "")},
        venv=None,
        scratch=scratch,
        observations=Observations(),
        engine="task",
        table=table,
        setup=setup,
        graphs={
            _SETUP_FLOW: load_graph_file(_FLOWS / (_SETUP_FLOW + ".graph.json")),
            **{phase.flow: graph for phase in table},
        },
        graph_files=table_graph_files(_FLOWS, setup + (PLANNING_PHASE,)),
        narrator=_narrator(log),
    )


def _run(request: EngineRequest) -> EngineOutcome:
    return asyncio.run(run_engine(request))


def test_the_kill_switch_is_acted_on_with_todays_narration_and_runs_nothing(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    (root / "state" / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("kill_switch")
    assert log == [
        f"[plan-drive] halted: the global kill switch {root}/state/AUTONOMOUS_STOP is present"
    ]
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


def test_a_worktree_on_another_branch_is_refused_writing_nothing(tmp_path: Path) -> None:
    root = _plant(tmp_path, p3=" ", recorded=_OLD, branch="feat_other")
    log: list[str] = []
    with pytest.raises(ValueError) as caught:
        _run(_request(tmp_path, root, log))
    assert str(caught.value) == "the worktree is on branch 'feat_other', not 'feat_x'"
    assert log == []
    assert _questions(root) == []
    assert not (root / "state" / ".flow_walker_state").exists()
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


def test_a_detached_head_propagates_the_branch_readers_record_error(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    git(root, "checkout", "-q", "--detach")
    with pytest.raises(RecordError) as caught:
        _run(_request(tmp_path, root, []))
    assert str(caught.value) == f"{root}: HEAD is detached; no current branch"


def test_a_missing_prompt_parks_at_the_setup_row_before_the_ledger_is_read(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    (root / _PROMPT).unlink()
    (root / _LEDGER).unlink()
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("park")
    assert _questions(root) == ["question_1.md"]
    lines = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# The task prompt is missing"
    assert lines[2] == "Raised by: task_setup check_task_prompt (script-driven planning)"
    assert log == ["[setup-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"]
    assert not (root / _PLANNING_WALK).exists()
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


def test_a_setup_screen_park_is_park_before_the_ledger_check_and_the_gate(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, recorded=_OLD)
    (root / _LEDGER).unlink()
    plant_screen_script(
        root / "bin",
        _records(tmp_path),
        plan=f"unsafe {_PROMPT} {'ab' * 32} prescan\nplan: unsafe 1",
        plan_exit=1,
        park=f"parked: {_PROMPT}",
    )
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("park")
    assert log == ["[setup-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"]
    assert screen_record(_records(tmp_path)) == [
        "prompt-injection-screen.sh plan --branch feat_x --engine task",
        "prompt-injection-screen.sh plan --branch feat_x --engine task",
        "prompt-injection-screen.sh park --branch feat_x --engine task",
    ]
    assert _questions(root) == []
    assert not (root / _PLANNING_WALK).exists()
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


def test_a_missing_ledger_is_refused_with_run_plannings_message(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    ledger = root / _LEDGER
    ledger.unlink()
    log: list[str] = []
    with pytest.raises(RecordError) as caught:
        _run(_request(tmp_path, root, log))
    assert str(caught.value) == (
        f"the flow-progress ledger '{ledger}' does not exist; the setup session creates it"
    )
    assert log == [_SETUP_PASSED]


def test_a_graph_change_park_is_park_and_runs_no_row(tmp_path: Path) -> None:
    root = _plant(tmp_path, p3=" ", recorded=_OLD)
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("park")
    assert log == [_SETUP_PASSED, f"[run-drive] graph: changed from {_OLD} to {_digest()}; parked"]
    assert (root / _CLARIFICATIONS / "question_1.md").exists()
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


def test_a_ledger_recording_the_planning_graph_alone_parks_once_on_the_graph_change(
    tmp_path: Path,
) -> None:
    one_graph = run_digest(_FLOWS, (_FLOW,))
    root = _plant(tmp_path, recorded=one_graph)
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("park")
    assert log == [
        _SETUP_PASSED,
        f"[run-drive] graph: changed from {one_graph} to {_digest()}; parked",
    ]
    assert _questions(root) == ["question_1.md"]
    question = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# The run's graphs changed since this run recorded them\n"
        "\n"
        "Raised by: graph-hash (script-driven planning)\n"
    ), question
    assert drive_record(_records(tmp_path)) == []


def test_a_stop_answer_is_graph_stop_with_its_detail_and_runs_no_row(tmp_path: Path) -> None:
    root = _plant(tmp_path, p3=" ", recorded=_OLD)
    pairs = root / _CLARIFICATIONS
    pairs.mkdir(parents=True)
    (pairs / "question_1.md").write_text(_CHANGE_QUESTION, encoding="utf-8")
    (pairs / "answer_1.md").write_text("Stop.\n", encoding="utf-8")
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome(
        "graph_stop",
        consumed=(1,),
        detail=(
            f"the run's graphs changed ({_OLD} to {_digest()}) and the park was answered 'stop'"
        ),
    )
    assert log == [_SETUP_PASSED]
    assert drive_record(_records(tmp_path)) == []


def test_the_setup_row_then_a_resolved_row_run_nothing_and_hand_off_the_first_open_entry(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("handed_off", next_entry="A")
    assert log == [
        _SETUP_PASSED,
        "[run-drive] phase task_plan_writing: resolved",
        "[run-drive] hand-off: next A",
    ]
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


def test_every_entry_resolved_hands_off_done(tmp_path: Path) -> None:
    root = _plant(tmp_path, a="x")
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("handed_off", next_entry="done")
    assert log == [
        _SETUP_PASSED,
        "[run-drive] phase task_plan_writing: resolved",
        "[run-drive] hand-off: next done",
    ]


def test_an_unanswered_function_park_after_p3_runs_the_row_to_its_parked_outcome(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    walker = open_walker(root, _BRANCH, load_graph_file(_FLOWS / (_FLOW + ".graph.json")))
    walker.start("commit_task_plan")
    walker.next("committed", "commit_task_plan")
    walker.next("push_held", "push_task_plan")
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("park")
    assert "[run-drive] phase task_plan_writing: resolved" not in log
    assert log[-1] == (
        "[plan-drive] PARKED: feat_x — the park at push_task_plan is still unanswered; no node ran"
    )
    assert drive_record(_records(tmp_path)) == [
        f"push-branch.sh --hold-workflows {root}",
        f"restore-run-copy.sh {root}",
    ]
    assert not (root / _CLARIFICATIONS / "question_1.md").exists()


def test_a_row_flow_with_no_runner_is_refused(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    other = Phase("other_flow", ("A",), "[other] ")
    with pytest.raises(ValueError) as caught:
        _run(_request(tmp_path, root, [], table=(other,)))
    assert str(caught.value) == "no runner for phase 'other_flow'"
