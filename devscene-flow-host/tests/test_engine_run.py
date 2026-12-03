"""The rule this file exists to enforce: `host/engine_run.py` → `run_engine` acts on the main
checkout's kill switch through `act_on_exit` with the planning row's narration and runs nothing
else; refuses a missing ledger with `run_planning`'s exact message; returns `park` on a
graph-change park and `graph_stop` with the gate's detail on a `stop` answer, running no row
either way; skips a resolved planning row with `[run-drive] phase task_plan_writing: resolved`,
running neither the push nor the restore script, then hands off the ledger's first open entry, or
`done` when none is open, narrating `[run-drive] hand-off: next <entry>`; runs the planning row
when a saved unanswered function-node park keeps it unresolved, so `run_planning`'s `parked`
outcome becomes `park`; and refuses a row flow with no runner.

The graph is `cli/templates/scripts/flows/task_plan_writing.graph.json`, read-only. The
configuration, the ledger and the clarification pairs are planted under `tmp_path`, and the
recorded `- graph-hash:` line is computed in this file from the rule `records/graph_hash.py` states.
The commit wrapper is a planted bash script logging its argv; the push and restore scripts are
`drive_scripts.py`'s fakes, whose record is the marker that either ran. No case starts a node
session: the agent command is `false`, never launched. Every expected value is a literal written
from the task plan's contract, never taken from the code under test.

Deliberately not covered:
- Walking a whole planning row end to end, and the row-ended guard it would reach: the command
  suites', since every case here runs without a node session.
"""

import asyncio
import hashlib
import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import PLANNING_PHASE, Phase, table_graph_files
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from drive_scripts import drive_record, plant_drive_scripts

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_FLOW: Final = "task_plan_writing"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_OLD: Final = "sha256:" + "0" * 64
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
    """`records/graph_hash.py`'s rule over the one row's graph file."""
    parsed = json.loads((_FLOWS / (_FLOW + ".graph.json")).read_text(encoding="utf-8"))
    canonical = json.dumps(parsed, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    payload = _FLOW.encode("utf-8") + b"\n" + canonical.encode("utf-8") + b"\n"
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def _plant(
    tmp_path: Path,
    *,
    p1: str = "x",
    p2: str = "x",
    p3: str = "x",
    a: str = " ",
    recorded: str | None = None,
) -> Path:
    """Parity off and QA on; `recorded` defaults to the graphs' own digest, so the gate is
    `unchanged` and commits nothing."""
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
    return root


def _records(tmp_path: Path) -> Path:
    return tmp_path / "scripts"


def _wrapper_calls(root: Path) -> list[str]:
    log = root / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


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
        graphs={phase.flow: graph for phase in table},
        graph_files=table_graph_files(_FLOWS, (PLANNING_PHASE,)),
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


def test_a_missing_ledger_is_refused_with_run_plannings_message(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    ledger = root / _LEDGER
    ledger.unlink()
    with pytest.raises(RecordError) as caught:
        _run(_request(tmp_path, root, []))
    assert str(caught.value) == (
        f"the flow-progress ledger '{ledger}' does not exist; the setup session creates it"
    )


def test_a_graph_change_park_is_park_and_runs_no_row(tmp_path: Path) -> None:
    root = _plant(tmp_path, p3=" ", recorded=_OLD)
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("park")
    assert log == [f"[run-drive] graph: changed from {_OLD} to {_digest()}; parked"]
    assert (root / _CLARIFICATIONS / "question_1.md").exists()
    assert drive_record(_records(tmp_path)) == []
    assert _wrapper_calls(root) == []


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
    assert log == []
    assert drive_record(_records(tmp_path)) == []


def test_a_resolved_row_runs_nothing_and_hands_off_the_first_open_entry(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    log: list[str] = []
    outcome = _run(_request(tmp_path, root, log))
    assert outcome == EngineOutcome("handed_off", next_entry="A")
    assert log == [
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
