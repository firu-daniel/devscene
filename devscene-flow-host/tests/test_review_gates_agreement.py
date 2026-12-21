"""The rule this file exists to enforce: the user-review round's Run gates graph,
`cli/templates/scripts/flows/user_review_run_gates.graph.json`, passes
`core_agreement_violations`, and stays equal to the documents and the graph it duplicates:
1. Check 22 `round-hand-off` holds each of its clauses: `resolve`'s `fix` and `gates`'s
   `in_session` end the walk at the terminal node, and no fix-loop node is in the graph.
2. `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2 table's
   `<gate_key>` value cell, `review_<n>` with `<n>` substituted, is
   `records/test_fix_plans.py` → `review_gate_key` for the same value.
3. The graph's `write`, `revise` and `arch` nodes equal `task_run_gates.graph.json`'s.

A graph-side case plants one changed copy of the graph under `tmp_path`; the `<gate_key>` case
plants a copy of the core with one literal changed, so neither check passes vacuously. A mismatch
is fixed in the copy that drifted, never here.

Deliberately not covered:
- Whether the engine session makes the round's fixes once the walk ends: the user-review core's.
"""

import json
from pathlib import Path
from typing import Any

from graphscene import Violation, load_graph_file

from core_agreement import core_agreement_violations
from devscene_flow_host.records.test_fix_plans import review_gate_key

_REPO_ROOT = Path(__file__).resolve().parents[2]
_FLOWS = _REPO_ROOT / "cli" / "templates" / "scripts" / "flows"
_GRAPH = _FLOWS / "user_review_run_gates.graph.json"
_TASK_GRAPH = _FLOWS / "task_run_gates.graph.json"
_CORE_RELATIVE = "plugin/instructions/user_review_fixes_instructions_core.md"
_CORE = _REPO_ROOT / _CORE_RELATIVE
_SETUP_HEADING = "## Setup (once per session)"
_PATHS_STEP = "2. **Establish file paths.**"
_GATE_KEY_ROW = "| `<gate_key>` | "
_SHARED_NODES = ("write", "revise", "arch")


def _graph_json(path: Path = _GRAPH) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


def _planted_graph(root: Path, graph: dict[str, Any]) -> Path:
    path = root / "user_review_run_gates.graph.json"
    path.write_text(json.dumps(graph), encoding="utf-8")
    return path


def _gate_key_mismatch(core: Path) -> str | None:
    """`## Setup` step 2's `<gate_key>` cell, `<n>` written `3`, against `review_gate_key(3)`."""
    stated: str | None = None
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
        if stripped.startswith(_GATE_KEY_ROW):
            stated = stripped[len(_GATE_KEY_ROW) :].split(" | ", 1)[0]
            break
    substituted = None if stated is None else stated.strip("`").replace("<n>", "3")
    if substituted == review_gate_key(3):
        return None
    return (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<gate_key>` row states {stated!r};"
        f" records/test_fix_plans.py → review_gate_key(3) is {review_gate_key(3)!r}"
    )


def test_the_shipped_graph_agrees_with_the_core_and_its_function_table() -> None:
    assert core_agreement_violations(load_graph_file(_GRAPH), _REPO_ROOT) == []


def test_a_fix_arm_sent_to_the_writer_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    graph["nodes"]["resolve"]["outcomes"]["fix"] = {"to": "write"}

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.resolve.outcomes.fix",
            "round-hand-off: node 'resolve' routes 'fix' to 'write', not to a terminal node",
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


def test_a_fix_loop_node_in_the_round_graph_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    graph["nodes"]["pick"] = {
        "kind": "function",
        "function": "resolve_gate_round",
        "outcomes": {
            "run": {"to": "gates"},
            "answer": {"to": "write"},
            "fix": {"to": "gates_end"},
            "error": {"binding": "<ask>", "resume": "pick"},
        },
    }
    graph["nodes"]["gates"]["outcomes"]["interrupted"] = {"to": "pick"}

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.pick",
            "round-hand-off: node 'pick' is a fix-loop node; a round's fixes are the engine"
            " session's",
        )
    ]


def test_the_setup_gate_key_is_review_gate_key() -> None:
    mismatch = _gate_key_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_a_gate_key_the_host_does_not_derive_is_reported(tmp_path: Path) -> None:
    text = _CORE.read_text(encoding="utf-8")
    old = "| `<gate_key>` | `review_<n>` |"
    assert old in text, f"{_CORE_RELATIVE} no longer carries {old!r}; this case needs a new change"
    planted = tmp_path / "core.md"
    planted.write_text(text.replace(old, "| `<gate_key>` | `round_<n>` |"), encoding="utf-8")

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
