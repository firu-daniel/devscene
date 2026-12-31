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
5. The graph's `write`, `revise` and `arch` `heartbeat` each equal the inline heartbeat of the
   heading the core binds them to — `### G.2 Write and review the test fix plan` for `write`, and
   for `revise`, whose `### G.2.2` heading says "heartbeat as G.2's"; `### G.2.1 Architecture gate
   over the test fix plan` for `arch` — less `  (#<total_dispatches>)`, `<iteration>` written
   `{iteration}`.
6. `host/gate_rounds.py` → `MAX_GATE_ROUNDS` equals every integer the core states as
   `` `MAX_GATE_ROUNDS = <N>` ``.
7. `## Setup` step 2 table's `<test_fix_findings_dir>` and `<test_fix_review_folder>` path cells,
   their placeholders substituted, are `records/test_fix_plans.py` → `test_fix_findings_dir` and
   `test_fix_review_folder` for the same values.
8. Each of the two bullet lines and the two sentences after them under **The `fixable: 0` park's
   routes.** occurs, byte for byte, in the body `host/gates_parks.py` → `gates_park` renders from
   `host/gates_templates/not_fixable_park.md` for the task run's `not_fixable` park at
   `unfixable_push`, its `stateDir` given as `<state_dir>`, so the core's `G` is held.
9. The graph's `pick`, `implement`, `advance`, `commit` and `fix_push` are the canonical loop's
   (`tests/entry_loop_graph.py` → `entry_loop_document(review=False,
   already_passing_closes=True)`), its `push` renamed `fix_push` and `pick`'s `done` going to
   `resolve`.
10. `implement`'s `already_passing` goes to `advance` here alone: each flow of `LOOP_FLOWS` binds
    it to `<escalate>` with the reason `already_passing`. `implement`'s `park_point_landed` goes
    to exactly `{"to": "advance", "reset": "iteration"}` here and in each flow of `LOOP_FLOWS`.
11. `host/fix_loop.py` → `gate_fix_row(3)` is row `G.4` of `plugin/instructions/unit_loop_core.md`
    → `## Substitution table`: its index and detail file, rendered, are the row's cells resolved
    through the core's `## Setup` step 2 table, and its review first line, commit unit and
    heartbeat label are the row's.

Checks 7 and 10 run on the graph's `write`, `revise` and `arch` dispatch nodes and its
`counters`, check 7 reading the cap under `### G.2.1`; check 6 still finds nothing by its own run
condition, since no dispatch node declares a `findingsFolder`. A graph-side case plants one
changed copy of the graph under `tmp_path`. The literal checks are a source guard, the last resort
`.claude/context/conventions.md` → `## The testing bar` permits: no behavioural test starts a
session that reads the core. Each document is read through one helper per check taking its path; a
check's planted case copies it under `tmp_path` with one literal changed, so no such check can pass
vacuously. A mismatch is fixed in the copy that drifted, never here.

Deliberately not covered:
- Whether a live session prints the core's lines as written.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from graphscene import DispatchNode, Violation, load_graph_file

from core_agreement import LOOP_FLOWS, core_agreement_violations
from devscene_flow_host.host.entry_loop import loop_path
from devscene_flow_host.host.fix_loop import FIX_LOOP_NODES, gate_fix_row
from devscene_flow_host.host.gate_round import GATES_HEARTBEAT, GATES_VERDICT
from devscene_flow_host.host.gate_rounds import MAX_GATE_ROUNDS, TASK_GATE_KEY
from devscene_flow_host.host.gates_dispatch import (
    ARCH_NODE,
    NOT_FIXABLE_OUTCOME,
    REVISE_NODE,
    WRITE_NODE,
)
from devscene_flow_host.host.gates_parks import (
    NOT_FIXABLE_TEMPLATE,
    UNFIXABLE_PUSH_NODE,
    gates_park,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_dir as fix_findings_dir,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_plan_path as fix_plan_path,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_review_folder as fix_review_folder,
)
from entry_loop_graph import entry_loop_document

_REPO_ROOT = Path(__file__).resolve().parents[2]
_FLOWS = _REPO_ROOT / "cli" / "templates" / "scripts" / "flows"
_GRAPH = _FLOWS / "task_run_gates.graph.json"
_CORE_RELATIVE = "plugin/instructions/plan_orchestration_instructions_core.md"
_CORE = _REPO_ROOT / _CORE_RELATIVE
_LOOP_CORE_RELATIVE = "plugin/instructions/unit_loop_core.md"
_LOOP_CORE = _REPO_ROOT / _LOOP_CORE_RELATIVE

_G1_HEADING = "### G.1 Run the gates"
_SETUP_HEADING = "## Setup (once per session)"
_PATHS_STEP = "2. **Establish file paths.**"
_STEP_1 = "1. Print `"
_STEP_4 = "4. Print `"
_GATE_KEY_ROW = "| `<gate_key>` | "
_FIX_PLAN_ROW = "| `<test_fix_plan_path>` | "
_FINDINGS_DIR_ROW = "| `<test_fix_findings_dir>` | "
_REVIEW_FOLDER_ROW = "| `<test_fix_review_folder>` | "
_G2_HEADING = "### G.2 Write and review the test fix plan"
_G21_HEADING = "### G.2.1 Architecture gate over the test fix plan"
# `### G.2.2` states "heartbeat as G.2's", so `revise` is held to G.2's line.
_HEARTBEAT_HEADINGS = {WRITE_NODE: _G2_HEADING, REVISE_NODE: _G2_HEADING, ARCH_NODE: _G21_HEADING}
_HEARTBEAT_LEAD = "Heartbeat: `"
_DISPATCH_SUFFIX = "  (#<total_dispatches>)"
_MAX_GATE_ROUNDS = re.compile(r"`MAX_GATE_ROUNDS = ([0-9]+)`")
_ROUTES_LEAD = "**The `fixable: 0` park's routes.**"
_TABLE_HEADING = "## Substitution table"
_TABLE_HEADER = "| Row | "
_G4_ROW = "| `G.4` | "
_INDEX_COLUMN = "Readiness index (sole iteration source)"
_DETAIL_COLUMN = "Detail file"
_FIRST_LINE_COLUMN = "Review prompt first line"
_COMMIT_UNIT_COLUMN = "commit unit"
_LABEL_COLUMN = "Heartbeat unit label"
_DETAIL_LEAD = "`<finding_file>` = "
_PLACEHOLDER = re.compile(r"<[a-z_]+>")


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


def _inline_heartbeat(lines: list[str], heading: str) -> str | None:
    for line in _section(lines, heading, "### "):
        if _HEARTBEAT_LEAD in line:
            span = line.split(_HEARTBEAT_LEAD, 1)[1].split("`", 1)[0]
            return span.removesuffix(_DISPATCH_SUFFIX).replace("<iteration>", "{iteration}")
    return None


def _heartbeat_mismatches(core: Path) -> list[str]:
    lines = core.read_text(encoding="utf-8").splitlines()
    graph = load_graph_file(_GRAPH)
    found: list[str] = []
    for node_id, heading in _HEARTBEAT_HEADINGS.items():
        stated = _inline_heartbeat(lines, heading)
        node = graph.nodes.get(node_id)
        declared = node.heartbeat if isinstance(node, DispatchNode) else None
        if stated is None or stated != declared:
            found.append(
                f"{_CORE_RELATIVE} {heading} states heartbeat {stated!r};"
                f" task_run_gates.graph.json → nodes.{node_id}.heartbeat is {declared!r}"
            )
    return found


def _max_gate_rounds_mismatch(core: Path) -> str | None:
    stated = [int(n) for n in _MAX_GATE_ROUNDS.findall(core.read_text(encoding="utf-8"))]
    if stated and all(n == MAX_GATE_ROUNDS for n in stated):
        return None
    return (
        f"{_CORE_RELATIVE} states `MAX_GATE_ROUNDS = <N>` as {stated};"
        f" host/gate_rounds.py → MAX_GATE_ROUNDS is {MAX_GATE_ROUNDS}"
    )


def _substituted(cell: str) -> str:
    return (
        cell.strip("`")
        .replace("<state_dir>", "harness-runs")
        .replace("<branch>", "feat_x")
        .replace("<gate_key>", "task")
        .replace("<gate_round>", "3")
    )


def _setup_path_mismatches(core: Path) -> list[str]:
    setup = _section(core.read_text(encoding="utf-8").splitlines(), _SETUP_HEADING, "## ")
    rows = (
        (
            _FINDINGS_DIR_ROW,
            "test_fix_findings_dir",
            fix_findings_dir("harness-runs", "feat_x", "task", 3),
        ),
        (
            _REVIEW_FOLDER_ROW,
            "test_fix_review_folder",
            fix_review_folder("harness-runs", "feat_x", "task", 3),
        ),
    )
    found: list[str] = []
    for lead, name, derived in rows:
        stated = _cell(setup, lead)
        substituted = None if stated is None else _substituted(stated)
        if substituted != derived:
            found.append(
                f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<{name}>` row states {stated!r};"
                f" records/test_fix_plans.py → {name} gives {derived!r}"
            )
    return found


def _park_lines(lines: list[str]) -> list[str]:
    found: list[str] = []
    on = False
    for line in lines:
        if not on:
            on = line.startswith(_ROUTES_LEAD)
            continue
        if line.startswith("#"):
            break
        if line.strip():
            found.append(line)
    return found


def _park_line_mismatches(core: Path) -> list[str]:
    found = _park_lines(core.read_text(encoding="utf-8").splitlines())
    if len(found) != 4:
        return [f"{_CORE_RELATIVE} {_ROUTES_LEAD} yields {len(found)} line(s), not 4"]
    body = gates_park(
        NOT_FIXABLE_OUTCOME,
        node=UNFIXABLE_PUSH_NODE,
        gate_round=1,
        index_path="<index_path>",
        under_clause=False,
        questions=(),
        blocker=None,
        findings_file=None,
        cap=MAX_GATE_ROUNDS,
        state_dir="<state_dir>",
        failure=None,
    ).body.splitlines()
    return [
        f"{_CORE_RELATIVE} {_ROUTES_LEAD} route {line!r} is not a line of"
        f" host/gates_templates/{NOT_FIXABLE_TEMPLATE}"
        for line in found
        if line not in body
    ]


def _g4_cells(loop_core: Path) -> dict[str, str]:
    """Row `G.4`'s cells by column name, empty when the table has no such row."""
    table = _section(loop_core.read_text(encoding="utf-8").splitlines(), _TABLE_HEADING, "## ")
    header = next((line for line in table if line.startswith(_TABLE_HEADER)), None)
    row = next((line for line in table if line.startswith(_G4_ROW)), None)
    if header is None or row is None:
        return {}
    names, cells = (line.strip().strip("|").split(" | ") for line in (header, row))
    return {name.strip(): cell.strip() for name, cell in zip(names, cells, strict=True)}


def _rendered(cell: str, setup: list[str]) -> str | None:
    """The path of a cell's leading backticked span, its placeholders read from `## Setup`."""
    if not cell.startswith("`"):
        return None
    span = cell.split("`", 2)[1]
    for token in _PLACEHOLDER.findall(span):
        stated = _cell(setup, f"| `{token}` | ")
        if stated is not None:
            span = span.replace(token, stated.strip("`"))
    return _substituted(span).replace("<K>", "7")


def _g4_mismatches(loop_core: Path) -> list[str]:
    cells = _g4_cells(loop_core)
    setup = _section(_CORE.read_text(encoding="utf-8").splitlines(), _SETUP_HEADING, "## ")
    row = gate_fix_row(3)
    rows = (
        (
            _INDEX_COLUMN,
            _rendered(cells.get(_INDEX_COLUMN, ""), setup),
            loop_path(row.index, state_dir="harness-runs", branch="feat_x"),
        ),
        (
            _DETAIL_COLUMN,
            _rendered(cells.get(_DETAIL_COLUMN, "").removeprefix(_DETAIL_LEAD), setup),
            loop_path(row.detail_file, state_dir="harness-runs", branch="feat_x", k="7", n="2"),
        ),
        (_FIRST_LINE_COLUMN, cells.get(_FIRST_LINE_COLUMN), f"`{row.review_first_line}`"),
        (_COMMIT_UNIT_COLUMN, cells.get(_COMMIT_UNIT_COLUMN), f"`{row.commit_unit}`"),
        (
            _LABEL_COLUMN,
            cells.get(_LABEL_COLUMN, "").split(" — ", 1)[0],
            f"`{row.unit_label.format(k='<K>', n='<N>')}`",
        ),
    )
    return [
        f"{_LOOP_CORE_RELATIVE} {_TABLE_HEADING} row `G.4` `{column}` states {stated!r};"
        f" host/fix_loop.py → gate_fix_row gives {derived!r}"
        for column, stated, derived in rows
        if stated != derived
    ]


def _canonical_fix_loop() -> dict[str, Any]:
    """The canonical loop's nodes, renamed and re-routed as the Run gates graph holds them."""
    document: dict[str, Any] = entry_loop_document(review=False, already_passing_closes=True)
    nodes: dict[str, Any] = document["nodes"]
    del nodes["loop_end"]
    nodes["fix_push"] = nodes.pop("push")
    for node in nodes.values():
        for edge in node["outcomes"].values():
            for key in ("to", "resume"):
                if edge.get(key) == "push":
                    edge[key] = "fix_push"
    nodes["pick"]["outcomes"]["done"] = {"to": "resolve"}
    return nodes


def _planted_core(root: Path, old: str, new: str, *, source: Path = _CORE) -> Path:
    text = source.read_text(encoding="utf-8")
    assert old in text, f"{source.name} no longer carries {old!r}; this case needs a new change"
    planted = root / "core.md"
    planted.write_text(text.replace(old, new), encoding="utf-8")
    return planted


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


def test_the_fix_loop_nodes_are_the_canonical_loops() -> None:
    nodes = _graph_json()["nodes"]

    assert {name: nodes.get(name) for name in FIX_LOOP_NODES} == _canonical_fix_loop()


def test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow() -> None:
    routes = {
        flow: json.loads((_FLOWS / f"{flow}.graph.json").read_text(encoding="utf-8"))["nodes"][
            "implement"
        ]["outcomes"]["already_passing"]
        for flow in LOOP_FLOWS
    }
    escalates = {"binding": "<escalate>", "reason": "already_passing"}

    assert routes == {
        "task_implementation": escalates,
        "task_parity_review": escalates,
        "task_architecture_review": escalates,
        "task_branch_review": escalates,
        "task_skeptic_review": escalates,
        "task_interactive_test_fixes": escalates,
        "user_review_fixes": escalates,
        "user_review_interactive_test_fixes": escalates,
    }
    assert _graph_json()["nodes"]["implement"]["outcomes"]["already_passing"] == {
        "to": "advance",
        "reset": "iteration",
    }


def test_a_landed_park_point_advances_in_every_loop_flow_and_here() -> None:
    routes = {
        flow: json.loads((_FLOWS / f"{flow}.graph.json").read_text(encoding="utf-8"))["nodes"][
            "implement"
        ]["outcomes"].get("park_point_landed")
        for flow in LOOP_FLOWS
    }
    advances = {"to": "advance", "reset": "iteration"}

    assert routes == {
        "task_implementation": advances,
        "task_parity_review": advances,
        "task_architecture_review": advances,
        "task_branch_review": advances,
        "task_skeptic_review": advances,
        "task_interactive_test_fixes": advances,
        "user_review_fixes": advances,
        "user_review_interactive_test_fixes": advances,
    }
    assert _graph_json()["nodes"]["implement"]["outcomes"].get("park_point_landed") == advances


def test_row_g4_is_gate_fix_row() -> None:
    mismatches = _g4_mismatches(_LOOP_CORE)
    assert mismatches == [], "\n".join(mismatches)


def test_a_row_g4_cell_the_host_does_not_hold_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        "`<test_fix_findings_dir>finding_<K>.md`",
        "`<test_fix_findings_dir>item_<K>.md`",
        source=_LOOP_CORE,
    )

    assert _g4_mismatches(planted) == [
        "plugin/instructions/unit_loop_core.md ## Substitution table row `G.4` `Detail file`"
        " states 'harness-runs/test_fix_plans/feat_x_task_round_3/item_7.md'; host/fix_loop.py →"
        " gate_fix_row gives 'harness-runs/test_fix_plans/feat_x_task_round_3/finding_7.md'"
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
    substituted = _substituted(stated)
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


def test_the_g2_heartbeats_are_the_dispatch_nodes_heartbeats() -> None:
    mismatches = _heartbeat_mismatches(_CORE)
    assert mismatches == [], "\n".join(mismatches)


def test_a_gate_heartbeat_one_character_off_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        "Heartbeat: `[G · test-fix-plan · arch · iter <iteration>] → architecture-reviewer  (#",
        "Heartbeat: `[G · test-fix-plan · arch · iter <iteration>] → architecture-reviewers  (#",
    )

    assert _heartbeat_mismatches(planted) == [
        "plugin/instructions/plan_orchestration_instructions_core.md ### G.2.1 Architecture gate"
        " over the test fix plan states heartbeat '[G · test-fix-plan · arch · iter {iteration}]"
        " → architecture-reviewers'; task_run_gates.graph.json → nodes.arch.heartbeat is"
        " '[G · test-fix-plan · arch · iter {iteration}] → architecture-reviewer'"
    ]


def test_max_gate_rounds_is_the_cores() -> None:
    mismatch = _max_gate_rounds_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_a_max_gate_rounds_the_host_does_not_hold_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path, "`MAX_GATE_ROUNDS = 5`. Increment", "`MAX_GATE_ROUNDS = 6`. Increment"
    )

    assert _max_gate_rounds_mismatch(planted) == (
        "plugin/instructions/plan_orchestration_instructions_core.md states"
        " `MAX_GATE_ROUNDS = <N>` as [6, 5]; host/gate_rounds.py → MAX_GATE_ROUNDS is 5"
    )


def test_the_setup_test_fix_folders_are_the_derived_paths() -> None:
    mismatches = _setup_path_mismatches(_CORE)
    assert mismatches == [], "\n".join(mismatches)


def test_a_setup_review_folder_the_host_does_not_derive_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        "| `<test_fix_review_folder>` | `<state_dir>/test_fix_plan_reviews/",
        "| `<test_fix_review_folder>` | `<state_dir>/test_fix_plan_review/",
    )

    assert _setup_path_mismatches(planted) == [
        "plugin/instructions/plan_orchestration_instructions_core.md ## Setup (once per session)"
        " step 2 `<test_fix_review_folder>` row states"
        " '`<state_dir>/test_fix_plan_review/<branch>_<gate_key>_round_<gate_round>/`';"
        " records/test_fix_plans.py → test_fix_review_folder gives"
        " 'harness-runs/test_fix_plan_reviews/feat_x_task_round_3/'"
    ]


def test_the_not_fixable_routes_are_lines_of_the_park_template() -> None:
    mismatches = _park_line_mismatches(_CORE)
    assert mismatches == [], "\n".join(mismatches)


def test_a_route_the_park_template_does_not_carry_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        "- Authorise fixing named failures on this branch",
        "- Authorize fixing named failures on this branch",
    )

    assert _park_line_mismatches(planted) == [
        "plugin/instructions/plan_orchestration_instructions_core.md **The `fixable: 0` park's"
        " routes.** route '- Authorize fixing named failures on this branch, naming each one:"
        " the writer moves each named failure into the readiness list.' is not a line of"
        " host/gates_templates/not_fixable_park.md"
    ]


def test_a_sentence_the_park_template_does_not_carry_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        "Going on to Phase D with the gate failing is not a route",
        "Moving on to Phase D with the gate failing is not a route",
    )

    assert _park_line_mismatches(planted) == [
        "plugin/instructions/plan_orchestration_instructions_core.md **The `fixable: 0` park's"
        " routes.** route 'Moving on to Phase D with the gate failing is not a route: `G` ticks"
        " only on `pass`, and Phase D halts while any entry is `[ ]`.' is not a line of"
        " host/gates_templates/not_fixable_park.md"
    ]
