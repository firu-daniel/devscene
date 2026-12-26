"""The rule this file exists to enforce: the branch-statistics graph,
`cli/templates/scripts/flows/task_branch_statistics.graph.json`, and the run driver's copies of the
literals of `plugin/instructions/plan_orchestration_instructions_core.md` →
`### D.1 Write the first branch-statistics file (pre-user-review)` stay equal to it:
1. The graph's `write` `heartbeat`, less ` · iter {iteration}`, is D.1's inline heartbeat, less
   `  (#<total_dispatches>)`. The flow-graph schema requires `{iteration}` in every dispatch
   heartbeat; D.1's single dispatch has no iteration to print.
2. `write`'s `not_written` and `error`, and `commit`'s `not_committed`, each route to `tick`, and
   none is a binding edge: a failed statistics step never parks the run.
3. The `Output:` path of the prompt `write`'s `promptSource` cuts, its placeholders filled, is
   `host/statistics_step.py` → `statistics_path` for the same values.
4. `host/statistics_step.py` → `CAUSE_FIELD` is a property of the `not_written` variant of
   `plugin/schemas/statistics-plan-writer.return.json`.

The checks are a source guard, the last resort `.claude/context/conventions.md` → `## The testing
bar` permits: no behavioural test starts a session that reads the core. Each check takes the path of
the document it reads; its planted case copies that document under `tmp_path` with one literal
changed, so no check can pass vacuously. A mismatch is fixed in the copy that drifted, never here.

Deliberately not covered:
- The checks every shipped graph passes: `tests/test_core_agreement.py` runs them on this graph.
- Whether a live writer session writes the path its prompt names.
"""

import json
import re
from pathlib import Path

from graphscene import DispatchNode, FunctionNode, RouteEdge, load_graph_file

from devscene_flow_host.host.statistics_step import (
    CAUSE_FIELD,
    NOT_WRITTEN_OUTCOME,
    statistics_path,
)
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PLUGIN = _REPO_ROOT / "plugin"
_GRAPH = _REPO_ROOT / "cli/templates/scripts/flows/task_branch_statistics.graph.json"
_CORE_DOCUMENT = "instructions/plan_orchestration_instructions_core.md"
_SCHEMA = _PLUGIN / "schemas/statistics-plan-writer.return.json"

_D1_HEADING = "### D.1 Write the first branch-statistics file (pre-user-review)"
_HEARTBEAT_LEAD = "Heartbeat: `"
_DISPATCH_SUFFIX = "  (#<total_dispatches>)"
_ITERATION_TAG = " · iter {iteration}"
_OUTPUT = re.compile(r"Output: (\S+)\.$", re.MULTILINE)
_BEST_EFFORT_EDGES = (("write", "not_written"), ("write", "error"), ("commit", "not_committed"))


def _write_node() -> DispatchNode:
    node = load_graph_file(_GRAPH).nodes["write"]
    assert isinstance(node, DispatchNode)
    return node


def _inline_heartbeat(core: Path) -> str | None:
    on = False
    for line in core.read_text(encoding="utf-8").splitlines():
        if line.startswith(("## ", "### ")):
            on = line == _D1_HEADING
        elif on and _HEARTBEAT_LEAD in line:
            return line.split(_HEARTBEAT_LEAD, 1)[1].split("`", 1)[0]
    return None


def _heartbeat_mismatch(plugin: Path) -> str | None:
    inline = _inline_heartbeat(plugin / _CORE_DOCUMENT)
    stated = None if inline is None else inline.removesuffix(_DISPATCH_SUFFIX)
    declared = _write_node().heartbeat.replace(_ITERATION_TAG, "")
    if stated == declared:
        return None
    return f"D.1 states heartbeat {stated!r}; nodes.write.heartbeat is {declared!r}"


def _parked_edges(graph_path: Path) -> list[str]:
    graph = load_graph_file(graph_path)
    found: list[str] = []
    for node_id, outcome in _BEST_EFFORT_EDGES:
        node = graph.nodes[node_id]
        assert isinstance(node, (DispatchNode, FunctionNode))
        edge = node.outcomes.get(outcome)
        if not isinstance(edge, RouteEdge) or edge.to != "tick":
            found.append(f"nodes.{node_id}.outcomes.{outcome} does not route to 'tick'")
    return found


def _output_path_mismatch(plugin: Path) -> str | None:
    source = _write_node().prompt_source
    assert source is not None
    prompt = "\n".join(read_prompt_blocks(plugin, parse_prompt_source(source)))
    stated = [
        path.replace("<state_dir>", "harness-runs").replace("<branch>", "feat_x")
        for path in _OUTPUT.findall(prompt)
    ]
    derived = statistics_path("harness-runs", "feat_x")
    if stated == [derived]:
        return None
    return f"D.1's prompt states Output {stated}; statistics_path gives {derived!r}"


def _cause_mismatch(schema: Path) -> str | None:
    variants = [
        variant["properties"]
        for variant in json.loads(schema.read_text(encoding="utf-8"))["oneOf"]
        if variant["properties"]["outcome"]["const"] == NOT_WRITTEN_OUTCOME
    ]
    if len(variants) == 1 and CAUSE_FIELD in variants[0]:
        return None
    declared = [sorted(properties) for properties in variants]
    return f"the not_written variant declares {declared}, not '{CAUSE_FIELD}'"


def _planted(root: Path, source: Path, relative: str, old: str, new: str) -> Path:
    text = source.read_text(encoding="utf-8")
    assert text.count(old) == 1, (
        f"{source.name} carries {old!r} {text.count(old)} time(s), not once; this case needs a new"
        " change"
    )
    planted = root / relative
    planted.parent.mkdir(parents=True, exist_ok=True)
    planted.write_text(text.replace(old, new), encoding="utf-8")
    return planted


def test_the_write_heartbeat_is_d1s() -> None:
    mismatch = _heartbeat_mismatch(_PLUGIN)
    assert mismatch is None, mismatch


def test_a_d1_heartbeat_one_character_off_is_reported(tmp_path: Path) -> None:
    _planted(
        tmp_path,
        _PLUGIN / _CORE_DOCUMENT,
        _CORE_DOCUMENT,
        "`[D · statistics] → statistics-plan-writer  (#",
        "`[D · statistic] → statistics-plan-writer  (#",
    )

    assert _heartbeat_mismatch(tmp_path) == (
        "D.1 states heartbeat '[D · statistic] → statistics-plan-writer'; nodes.write.heartbeat is"
        " '[D · statistics] → statistics-plan-writer'"
    )
    assert _output_path_mismatch(tmp_path) is None


def test_a_failed_statistics_step_goes_to_the_tick() -> None:
    assert _parked_edges(_GRAPH) == []


def test_a_writer_failure_bound_to_a_park_is_reported(tmp_path: Path) -> None:
    graph = json.loads(_GRAPH.read_text(encoding="utf-8"))
    graph["nodes"]["write"]["outcomes"]["error"] = {"binding": "<ask>", "resume": "write"}
    planted = tmp_path / _GRAPH.name
    planted.write_text(json.dumps(graph), encoding="utf-8")

    assert _parked_edges(planted) == ["nodes.write.outcomes.error does not route to 'tick'"]


def test_the_committed_path_is_the_prompts_output_path() -> None:
    mismatch = _output_path_mismatch(_PLUGIN)
    assert mismatch is None, mismatch


def test_a_prompt_output_path_the_host_does_not_commit_is_reported(tmp_path: Path) -> None:
    _planted(
        tmp_path,
        _PLUGIN / _CORE_DOCUMENT,
        _CORE_DOCUMENT,
        "Output: <state_dir>/branch_statistics/<branch>/statistics.md.",
        "Output: <state_dir>/branch_statistics/<branch>/stats.md.",
    )

    assert _output_path_mismatch(tmp_path) == (
        "D.1's prompt states Output ['harness-runs/branch_statistics/feat_x/stats.md'];"
        " statistics_path gives 'harness-runs/branch_statistics/feat_x/statistics.md'"
    )
    assert _heartbeat_mismatch(tmp_path) is None


def test_the_not_written_return_declares_the_cause_field() -> None:
    mismatch = _cause_mismatch(_SCHEMA)
    assert mismatch is None, mismatch


def test_a_not_written_return_with_another_cause_field_is_reported(tmp_path: Path) -> None:
    planted = _planted(tmp_path, _SCHEMA, _SCHEMA.name, '"cause": {', '"reason": {')

    assert _cause_mismatch(planted) == (
        "the not_written variant declares [['outcome', 'reason']], not 'cause'"
    )
