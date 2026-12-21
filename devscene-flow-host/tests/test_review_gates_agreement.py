"""The rule this file exists to enforce: the user-review round's Run gates graph,
`cli/templates/scripts/flows/user_review_run_gates.graph.json`, passes
`core_agreement_violations`, and stays equal to the documents and the graph it duplicates:
1. Check 22 `round-hand-off` holds each of its clauses: `resolve`'s `fix` routes to `pick`, and
   `gates`'s `in_session` ends the walk at the terminal node.
2. `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2 table's
   `<gate_key>` value cell, `review_<n>` with `<n>` substituted, is
   `records/test_fix_plans.py` → `review_gate_key` for the same value.
3. The graph's `write`, `revise` and `arch` nodes equal `task_run_gates.graph.json`'s.
4. The graph's nodes in `host/fix_loop.py` → `REVIEWED_FIX_LOOP_NODES` are the canonical reviewed,
   limited loop's (`tests/entry_loop_graph.py` → `entry_loop_document(review=True,
   already_passing_closes=True, limited=True)`), its `push` renamed `fix_push` in node and edge,
   `loop_end` dropped and `pick`'s `done` going to `resolve`.
5. `host/fix_loop.py` → `review_gate_fix_row(3, 2)`'s `findings_folder`, rendered with `n` `1`, is
   the `<test_fix_findings_root>` cell of the same `## Setup` step 2 table, `<gate_key>` written
   `review_3` and `<gate_round>` `2`, followed by `item_1/`.
6. That row's `review_first_line` is row `G.4`'s `Review prompt first line` cell of
   `plugin/instructions/unit_loop_core.md` → `## Substitution table`.
7. The graph's `iteration` cap equals every `` `iteration >= <N>` `` of that core's
   `### Per-unit review step`, up to the next `### `.

A graph-side case plants one changed copy of the graph; a case moving `resolve`'s `fix` also routes
`gates`'s `interrupted` to `pick`, a route no check reads, so the loop stays reachable and the
mutant loads. Each document check has a case planting a copy of its document with one literal
changed, so none passes vacuously. A mismatch is fixed in the copy that drifted, never here.

Deliberately not covered:
- Walking the round's fix loop: `tests/test_fix_loop.py` and `tests/test_run_gates.py`.
"""

import json
import re
from pathlib import Path
from typing import Any

from graphscene import Violation, load_graph_file

from core_agreement import core_agreement_violations
from devscene_flow_host.host.entry_loop import loop_path
from devscene_flow_host.host.fix_loop import REVIEWED_FIX_LOOP_NODES, review_gate_fix_row
from devscene_flow_host.records.test_fix_plans import review_gate_key
from entry_loop_graph import entry_loop_document

_REPO_ROOT = Path(__file__).resolve().parents[2]
_FLOWS = _REPO_ROOT / "cli" / "templates" / "scripts" / "flows"
_GRAPH = _FLOWS / "user_review_run_gates.graph.json"
_TASK_GRAPH = _FLOWS / "task_run_gates.graph.json"
_CORE_RELATIVE = "plugin/instructions/user_review_fixes_instructions_core.md"
_CORE = _REPO_ROOT / _CORE_RELATIVE
_LOOP_CORE_RELATIVE = "plugin/instructions/unit_loop_core.md"
_LOOP_CORE = _REPO_ROOT / _LOOP_CORE_RELATIVE
_SETUP_HEADING = "## Setup (once per session)"
_PATHS_STEP = "2. **Establish file paths.**"
_GATE_KEY_ROW = "| `<gate_key>` | "
_FINDINGS_ROOT_ROW = "| `<test_fix_findings_root>` | "
_SHARED_NODES = ("write", "revise", "arch")
_TABLE_HEADING = "## Substitution table"
_TABLE_HEADER = "| Row | "
_G4_ROW = "| `G.4` | "
_FIRST_LINE_COLUMN = "Review prompt first line"
_REVIEW_STEP_HEADING = "### Per-unit review step"
_CONVERGENCE_CAP = re.compile(r"`iteration >= ([0-9]+)`")


def _graph_json(path: Path = _GRAPH) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


def _planted_graph(root: Path, graph: dict[str, Any]) -> Path:
    path = root / "user_review_run_gates.graph.json"
    path.write_text(json.dumps(graph), encoding="utf-8")
    return path


def _planted_core(root: Path, source: Path, old: str, new: str) -> Path:
    text = source.read_text(encoding="utf-8")
    assert old in text, f"{source.name} no longer carries {old!r}; this case needs a new change"
    planted = root / "core.md"
    planted.write_text(text.replace(old, new), encoding="utf-8")
    return planted


def _setup_cell(core: Path, lead: str) -> str | None:
    """The value cell of `## Setup` step 2's row opening `lead`, `None` when there is none."""
    in_setup = in_step = False
    for line in core.read_text(encoding="utf-8").splitlines():
        if not in_setup:
            in_setup = line == _SETUP_HEADING
            continue
        if line.startswith("## "):
            break
        if not in_step:
            in_step = line.startswith(_PATHS_STEP)
            continue
        if line.startswith("3. "):
            break
        stripped = line.strip()
        if stripped.startswith(lead):
            return stripped[len(lead) :].split(" | ", 1)[0]
    return None


def _gate_key_mismatch(core: Path) -> str | None:
    """`## Setup` step 2's `<gate_key>` cell, `<n>` written `3`, against `review_gate_key(3)`."""
    stated = _setup_cell(core, _GATE_KEY_ROW)
    substituted = None if stated is None else stated.strip("`").replace("<n>", "3")
    if substituted == review_gate_key(3):
        return None
    return (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<gate_key>` row states {stated!r};"
        f" records/test_fix_plans.py → review_gate_key(3) is {review_gate_key(3)!r}"
    )


def _findings_root_mismatch(core: Path) -> str | None:
    stated = _setup_cell(core, _FINDINGS_ROOT_ROW)
    substituted = (
        None
        if stated is None
        else stated.strip("`")
        .replace("<state_dir>", "harness-runs")
        .replace("<branch>", "feat_x")
        .replace("<gate_key>", "review_3")
        .replace("<gate_round>", "2")
        + "item_1/"
    )
    folder = review_gate_fix_row(3, 2).findings_folder
    derived = (
        None
        if folder is None
        else loop_path(folder, state_dir="harness-runs", branch="feat_x", n="1")
    )
    if substituted is not None and substituted == derived:
        return None
    return (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<test_fix_findings_root>` row states"
        f" {stated!r}; host/fix_loop.py → review_gate_fix_row(3, 2) renders {derived!r}"
    )


def _section(lines: list[str], heading: str, stop: str) -> list[str]:
    found: list[str] = []
    on = False
    for line in lines:
        if not on:
            on = line.startswith(heading)
            continue
        if line.startswith(stop):
            break
        found.append(line)
    return found


def _first_line_mismatch(loop_core: Path) -> str | None:
    table = _section(loop_core.read_text(encoding="utf-8").splitlines(), _TABLE_HEADING, "## ")
    header = next((line for line in table if line.startswith(_TABLE_HEADER)), None)
    row = next((line for line in table if line.startswith(_G4_ROW)), None)
    stated: str | None = None
    if header is not None and row is not None:
        names, cells = (line.strip().strip("|").split(" | ") for line in (header, row))
        columns = {name.strip(): cell.strip() for name, cell in zip(names, cells, strict=True)}
        stated = columns.get(_FIRST_LINE_COLUMN)
    derived = f"`{review_gate_fix_row(3, 2).review_first_line}`"
    if stated == derived:
        return None
    return (
        f"{_LOOP_CORE_RELATIVE} {_TABLE_HEADING} row `G.4` `{_FIRST_LINE_COLUMN}` states"
        f" {stated!r}; host/fix_loop.py → review_gate_fix_row gives {derived!r}"
    )


def _convergence_cap_mismatch(loop_core: Path) -> str | None:
    step = _section(
        loop_core.read_text(encoding="utf-8").splitlines(), _REVIEW_STEP_HEADING, "### "
    )
    stated = [int(n) for line in step for n in _CONVERGENCE_CAP.findall(line)]
    cap = _graph_json()["counters"]["iteration"]["cap"]
    if stated and all(n == cap for n in stated):
        return None
    return (
        f"{_LOOP_CORE_RELATIVE} {_REVIEW_STEP_HEADING} states `iteration >= <N>` as {stated};"
        f" user_review_run_gates.graph.json → counters.iteration.cap is {cap}"
    )


def _canonical_reviewed_fix_loop() -> dict[str, Any]:
    """The canonical reviewed, limited loop's nodes, renamed and re-routed as this graph holds
    them."""
    document: dict[str, Any] = entry_loop_document(
        review=True, already_passing_closes=True, limited=True
    )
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


def _fix_loop_mismatches(nodes: dict[str, Any]) -> list[str]:
    canonical = _canonical_reviewed_fix_loop()
    return [
        f"user_review_run_gates.graph.json → nodes.{name} is not the canonical reviewed loop's"
        for name in sorted(REVIEWED_FIX_LOOP_NODES | canonical.keys())
        if nodes.get(name) != canonical.get(name)
    ]


def test_the_shipped_graph_agrees_with_the_core_and_its_function_table() -> None:
    assert core_agreement_violations(load_graph_file(_GRAPH), _REPO_ROOT) == []


def test_a_fix_arm_sent_to_the_writer_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    graph["nodes"]["resolve"]["outcomes"]["fix"] = {"to": "write"}
    graph["nodes"]["gates"]["outcomes"]["interrupted"] = {"to": "pick"}

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.resolve.outcomes.fix",
            "round-hand-off: node 'resolve' routes 'fix' to 'write', not to 'pick'",
        )
    ]


def test_a_fix_arm_sent_to_the_end_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    graph["nodes"]["resolve"]["outcomes"]["fix"] = {"to": "gates_end"}
    graph["nodes"]["gates"]["outcomes"]["interrupted"] = {"to": "pick"}

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.resolve.outcomes.fix",
            "round-hand-off: node 'resolve' routes 'fix' to 'gates_end', not to 'pick'",
        )
    ]


def test_a_missing_in_session_edge_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    del graph["nodes"]["gates"]["outcomes"]["in_session"]

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes",
            "round-hand-off: function node 'gates' declares no 'in_session' outcome",
        )
    ]


def test_the_setup_gate_key_is_review_gate_key() -> None:
    mismatch = _gate_key_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_a_gate_key_the_host_does_not_derive_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path, _CORE, "| `<gate_key>` | `review_<n>` |", "| `<gate_key>` | `round_<n>` |"
    )

    assert _gate_key_mismatch(planted) == (
        "plugin/instructions/user_review_fixes_instructions_core.md ## Setup (once per session)"
        " step 2 `<gate_key>` row states '`round_<n>`'; records/test_fix_plans.py →"
        " review_gate_key(3) is 'review_3'"
    )


def test_the_shared_dispatch_nodes_are_the_task_graphs() -> None:
    nodes = _graph_json()["nodes"]
    task_nodes = _graph_json(_TASK_GRAPH)["nodes"]

    assert {name: nodes.get(name) for name in _SHARED_NODES} == {
        name: task_nodes.get(name) for name in _SHARED_NODES
    }


def test_the_fix_loop_nodes_are_the_canonical_reviewed_loops() -> None:
    mismatches = _fix_loop_mismatches(_graph_json()["nodes"])
    assert mismatches == [], "\n".join(mismatches)


def test_an_escalating_already_passing_is_found() -> None:
    nodes = _graph_json()["nodes"]
    nodes["implement"]["outcomes"]["already_passing"] = {
        "binding": "<escalate>",
        "reason": "already_passing",
    }

    assert _fix_loop_mismatches(nodes) == [
        "user_review_run_gates.graph.json → nodes.implement is not the canonical reviewed loop's"
    ]


def test_the_setup_findings_root_is_the_rows_findings_folder() -> None:
    mismatch = _findings_root_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_a_findings_root_the_row_does_not_render_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        _CORE,
        "| `<test_fix_findings_root>` | `<state_dir>/test_fix_point_reviews/",
        "| `<test_fix_findings_root>` | `<state_dir>/test_fix_point_review/",
    )

    assert _findings_root_mismatch(planted) == (
        "plugin/instructions/user_review_fixes_instructions_core.md ## Setup (once per session)"
        " step 2 `<test_fix_findings_root>` row states"
        " '`<state_dir>/test_fix_point_review/<branch>_<gate_key>_round_<gate_round>/`';"
        " host/fix_loop.py → review_gate_fix_row(3, 2) renders"
        " 'harness-runs/test_fix_point_reviews/feat_x_review_3_round_2/item_1/'"
    )


def test_row_g4_states_the_rows_review_first_line() -> None:
    mismatch = _first_line_mismatch(_LOOP_CORE)
    assert mismatch is None, mismatch


def test_a_review_first_line_the_row_does_not_hold_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        _LOOP_CORE,
        "| `Review the in-progress review item.` | `review_item` |",
        "| `Review the in-progress item.` | `review_item` |",
    )

    assert _first_line_mismatch(planted) == (
        "plugin/instructions/unit_loop_core.md ## Substitution table row `G.4` `Review prompt"
        " first line` states '`Review the in-progress item.`'; host/fix_loop.py →"
        " review_gate_fix_row gives '`Review the in-progress review item.`'"
    )


def test_the_iteration_cap_is_the_per_unit_convergence_cap() -> None:
    mismatch = _convergence_cap_mismatch(_LOOP_CORE)
    assert mismatch is None, mismatch


def test_a_convergence_cap_the_graph_does_not_hold_is_reported(tmp_path: Path) -> None:
    planted = _planted_core(
        tmp_path,
        _LOOP_CORE,
        "**If `iteration >= 5`, `<escalate>`**",
        "**If `iteration >= 6`, `<escalate>`**",
    )

    assert _convergence_cap_mismatch(planted) == (
        "plugin/instructions/unit_loop_core.md ### Per-unit review step states"
        " `iteration >= <N>` as [6]; user_review_run_gates.graph.json → counters.iteration.cap"
        " is 5"
    )
