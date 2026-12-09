"""The rule this file exists to enforce: the Run gates graph,
`cli/templates/scripts/flows/task_run_gates.graph.json`, passes `core_agreement_violations`, and
the run driver's copies of the core's literals stay equal to
`plugin/instructions/plan_orchestration_instructions_core.md`:
1. `### G.1 Run the gates` step 1's printed line, `<gate_round>` written `{gate_round}`, is
   `host/gate_round.py` → `GATES_HEARTBEAT`.
2. Step 4's printed line, `<the verdict line>` also written `{verdict}`, is `GATES_VERDICT`.
3. `## Setup` step 2 table's `<gate_key>` value cell is `host/gate_rounds.py` → `TASK_GATE_KEY`.
4. That table's `<test_fix_plan_path>` path cell, its placeholders substituted, is
   `records/test_fix_plans.py` → `test_fix_plan_path` for the same values.

The graph has no dispatch node, no `findingsFolder` and no counters, so checks 6, 7 and 10 find
nothing by their own run conditions; a graph-side case plants one changed copy of the graph under
`tmp_path`. The literal checks are a source guard, the last resort `.claude/context/conventions.md`
→ `## The testing bar` permits: no behavioural test starts a session that reads the core. The core
is read through one helper taking its path; the planted case copies it under `tmp_path` with the
step-1 line changed by one character, so the check cannot pass vacuously. A mismatch is fixed in
the copy that drifted, never here.

Deliberately not covered:
- The graph's row in `host/phases.py` → `PHASE_TABLES` and check 15: the row joins in a later
  change, with its `tests/test_core_agreement.py` expectations.
- Whether a live engine session prints the core's lines as written.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from graphscene import Violation, load_graph_file

from core_agreement import core_agreement_violations
from devscene_flow_host.host.gate_round import GATES_HEARTBEAT, GATES_VERDICT
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY
from devscene_flow_host.records.test_fix_plans import (
    test_fix_plan_path as fix_plan_path,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_GRAPH = _REPO_ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_CORE_RELATIVE = "plugin/instructions/plan_orchestration_instructions_core.md"
_CORE = _REPO_ROOT / _CORE_RELATIVE

_G1_HEADING = "### G.1 Run the gates"
_SETUP_HEADING = "## Setup (once per session)"
_PATHS_STEP = "2. **Establish file paths.**"
_STEP_1 = "1. Print `"
_STEP_4 = "4. Print `"
_GATE_KEY_ROW = "| `<gate_key>` | "
_FIX_PLAN_ROW = "| `<test_fix_plan_path>` | "


@dataclass(frozen=True)
class _CoreLiterals:
    """Each field is `None` when the core yields no such line, which the checks report."""

    heartbeat: str | None
    verdict: str | None
    gate_key: str | None
    fix_plan_path: str | None


def _section(lines: list[str], heading: str, stop: str) -> list[str]:
    found: list[str] = []
    on = False
    for line in lines:
        if not on:
            on = line == heading
            continue
        if line.startswith(stop):
            break
        found.append(line)
    return found


def _first_backticked(lines: list[str], lead: str) -> str | None:
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(lead):
            return stripped[len(lead) :].split("`", 1)[0]
    return None


def _cell(lines: list[str], lead: str) -> str | None:
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(lead):
            return stripped[len(lead) :].split(" | ", 1)[0]
    return None


def _core_literals(core: Path) -> _CoreLiterals:
    lines = core.read_text(encoding="utf-8").splitlines()
    g1 = _section(lines, _G1_HEADING, "### ")
    setup = _section(lines, _SETUP_HEADING, "## ")
    heartbeat = _first_backticked(g1, _STEP_1)
    verdict = _first_backticked(g1, _STEP_4)
    return _CoreLiterals(
        heartbeat=None if heartbeat is None else heartbeat.replace("<gate_round>", "{gate_round}"),
        verdict=None
        if verdict is None
        else verdict.replace("<gate_round>", "{gate_round}").replace(
            "<the verdict line>", "{verdict}"
        ),
        gate_key=_cell(setup, _GATE_KEY_ROW),
        fix_plan_path=_cell(setup, _FIX_PLAN_ROW),
    )


def _heartbeat_mismatch(core: Path) -> str | None:
    stated = _core_literals(core).heartbeat
    if stated == GATES_HEARTBEAT:
        return None
    return (
        f"{_CORE_RELATIVE} {_G1_HEADING} step 1 states {stated!r}; host/gate_round.py →"
        f" GATES_HEARTBEAT is {GATES_HEARTBEAT!r}"
    )


def _verdict_mismatch(core: Path) -> str | None:
    stated = _core_literals(core).verdict
    if stated == GATES_VERDICT:
        return None
    return (
        f"{_CORE_RELATIVE} {_G1_HEADING} step 4 states {stated!r}; host/gate_round.py →"
        f" GATES_VERDICT is {GATES_VERDICT!r}"
    )


def _graph_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _planted_graph(root: Path, graph: dict[str, Any]) -> Path:
    path = root / "task_run_gates.graph.json"
    path.write_text(json.dumps(graph), encoding="utf-8")
    return path


def test_the_shipped_graph_agrees_with_the_core_and_its_function_table() -> None:
    assert core_agreement_violations(load_graph_file(_GRAPH), _REPO_ROOT) == []


def test_a_failure_routed_back_to_resolve_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    graph["nodes"]["gates"]["outcomes"]["error"] = {"to": "resolve"}

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes.error",
            "function-failure-resumes: node 'gates' routes 'error' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_an_unbound_flip_function_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    functions = graph["vocabulary"]["functions"]
    del functions["flip_run_gates"]
    functions["flip_elsewhere"] = {}
    graph["nodes"]["flip"]["function"] = "flip_elsewhere"

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.flip.function",
            "function-bound: node 'flip' names function 'flip_elsewhere', which the flow host's"
            " function table does not hold",
        )
    ]


def test_the_g1_heartbeat_line_is_gates_heartbeat() -> None:
    mismatch = _heartbeat_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_the_g1_verdict_line_is_gates_verdict() -> None:
    mismatch = _verdict_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_the_setup_gate_key_is_task_gate_key() -> None:
    stated = _core_literals(_CORE).gate_key
    assert stated == "`task`", (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<gate_key>` row states {stated!r}, not '`task`'"
    )
    assert stated == f"`{TASK_GATE_KEY}`", (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<gate_key>` row states {stated!r};"
        f" host/gate_rounds.py → TASK_GATE_KEY is {TASK_GATE_KEY!r}"
    )


def test_the_setup_test_fix_plan_path_is_test_fix_plan_path() -> None:
    stated = _core_literals(_CORE).fix_plan_path
    assert stated is not None, (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 yields no `<test_fix_plan_path>` row"
    )
    substituted = (
        stated.strip("`")
        .replace("<state_dir>", "harness-runs")
        .replace("<branch>", "feat_x")
        .replace("<gate_key>", "task")
        .replace("<gate_round>", "3")
    )
    assert substituted == fix_plan_path("harness-runs", "feat_x", "task", 3), (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<test_fix_plan_path>` row states {stated!r};"
        " records/test_fix_plans.py → test_fix_plan_path disagrees"
    )


def test_a_heartbeat_line_one_character_off_is_reported(tmp_path: Path) -> None:
    text = _CORE.read_text(encoding="utf-8")
    line = "1. Print `[G · gates · round <gate_round>] → run-test-suite.sh`."
    assert line in text, (
        f"{_CORE_RELATIVE} no longer carries {line!r}; this case needs a new change"
    )
    planted = tmp_path / "core.md"
    planted.write_text(
        text.replace(line, "1. Print `[G · gates · round <gate_round>] → run-test-suites.sh`."),
        encoding="utf-8",
    )

    assert _heartbeat_mismatch(planted) == (
        "plugin/instructions/plan_orchestration_instructions_core.md ### G.1 Run the gates step 1"
        " states '[G · gates · round {gate_round}] → run-test-suites.sh'; host/gate_round.py →"
        " GATES_HEARTBEAT is '[G · gates · round {gate_round}] → run-test-suite.sh'"
    )
