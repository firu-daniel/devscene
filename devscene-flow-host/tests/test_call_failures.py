"""The rule this file exists to enforce: `host/call_failures.py` parks a failed function call
raised by the node itself, its title and body naming the node and its function and quoting the
call's failed reason — `Failed.reason`, else `Completed.detail`, else `not captured` — and ending
with one question to re-run the node; an answered pair's origin is a function node only when the
text of its `Raised by:` origin before the first space is a `FunctionNode` id of the graph, so a
dispatch agent, a round and `Phase G` are not; and a saved `Interrupt` at a function node is
answered only when it resumes at that node and an answered pair names it.

The graph is the real `cli/templates/scripts/flows/task_plan_writing.graph.json`, read only, and
every pair and interrupt is built by hand. Every expected value is a literal written from the
rule, never taken from the code under test.

Deliberately not covered:
- Writing the park file and the entry decision: `tests/test_run_exits.py` and
  `tests/test_planning_entry.py`.
"""

from pathlib import Path
from typing import Final

from graphscene import (
    Completed,
    Failed,
    FlowGraph,
    FunctionNode,
    Interrupt,
    load_graph_file,
)

from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    FunctionPark,
    answered_function_interrupt,
    function_failure_park,
    function_origin,
)
from devscene_flow_host.records.clarifications import AnsweredPair

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_plan_writing.graph.json"
)


def _graph() -> FlowGraph:
    return load_graph_file(_GRAPH)


def _function(graph: FlowGraph, node_id: str) -> FunctionNode:
    node = graph.nodes[node_id]
    assert isinstance(node, FunctionNode), node
    return node


def _pair(n: int, raised_by: str | None) -> AnsweredPair:
    return AnsweredPair(
        index=n,
        question=f"state/clarifications/feat_x/question_{n}.md",
        answer=f"state/clarifications/feat_x/answer_{n}.md",
        raised_by=raised_by,
    )


def _interrupt(node: str, resume: str) -> Interrupt:
    return Interrupt("<ask>", node, None, resume, "answered", ())


def test_the_failure_outcome_is_error() -> None:
    assert FAILURE_OUTCOME == "error"


def test_a_failed_call_parks_raised_by_its_node_with_its_reason() -> None:
    node = _function(_graph(), "commit_task_plan")
    reason = "commit-on-branch.sh --artifact task-plan exited 1: no remote"
    assert function_failure_park(node, Failed("agent", reason)) == FunctionPark(
        raised_by="commit_task_plan",
        title="A call failed at commit_task_plan (commit_task_plan)",
        body=(
            "The function `commit_task_plan` at `commit_task_plan` failed:\n"
            "\n"
            "```text\n"
            "commit-on-branch.sh --artifact task-plan exited 1: no remote\n"
            "```\n"
            "\n"
            "## Q1 — Re-run `commit_task_plan`?\n"
            "\n"
            "Answering re-runs `commit_task_plan` once its cause is fixed; the function checks"
            " before it acts.\n"
        ),
    )


def test_a_completed_result_parks_its_detail() -> None:
    node = _function(_graph(), "flip_p1")
    park = function_failure_park(node, Completed("error", "the ledger is locked"))
    assert park.title == "A call failed at flip_p1 (flip_ledger)"
    assert park.body.startswith(
        "The function `flip_ledger` at `flip_p1` failed:\n\n```text\nthe ledger is locked\n```\n"
    )


def test_no_result_parks_not_captured() -> None:
    node = _function(_graph(), "commit_round_fail")
    park = function_failure_park(node, None)
    assert park.raised_by == "commit_round_fail"
    assert park.body.startswith(
        "The function `commit_plan_round` at `commit_round_fail` failed:\n\n"
        "```text\nnot captured\n```\n"
    )


def test_an_empty_failed_reason_parks_not_captured() -> None:
    node = _function(_graph(), "flip_p3")
    park = function_failure_park(node, Failed("agent", ""))
    assert "```text\nnot captured\n```\n" in park.body


def test_a_pair_raised_by_a_function_node_names_it() -> None:
    pair = _pair(1, "commit_task_plan (script-driven planning)")
    assert function_origin(_graph(), pair) == "commit_task_plan"


def test_a_pair_from_a_dispatch_node_a_round_or_phase_g_is_not_a_function_origin() -> None:
    graph = _graph()
    for raised_by in (
        "task-plan-writer",
        "plan_writer",
        "plan_round (script-driven planning)",
        "Phase G (implementation review)",
        None,
    ):
        assert function_origin(graph, _pair(1, raised_by)) is None, raised_by


def test_an_interrupt_at_a_function_node_with_its_pair_is_answered() -> None:
    graph = _graph()
    pairs = (_pair(1, "task-plan-writer"), _pair(2, "commit_task_plan (script-driven planning)"))
    assert answered_function_interrupt(
        graph, _interrupt("commit_task_plan", "commit_task_plan"), pairs
    )


def test_an_interrupt_with_no_pair_from_its_node_is_not_answered() -> None:
    graph = _graph()
    pairs = (_pair(1, "commit_task_plan (script-driven planning)"),)
    assert not answered_function_interrupt(
        graph, _interrupt("commit_round_pass", "commit_round_pass"), pairs
    )


def test_an_interrupt_resuming_elsewhere_is_not_answered() -> None:
    graph = _graph()
    pairs = (_pair(1, "commit_task_plan (script-driven planning)"),)
    assert not answered_function_interrupt(graph, _interrupt("commit_task_plan", "flip_p3"), pairs)


def test_an_interrupt_at_a_dispatch_node_is_not_a_function_interrupt() -> None:
    graph = _graph()
    pairs = (_pair(1, "plan_writer (script-driven planning)"),)
    assert not answered_function_interrupt(graph, _interrupt("plan_writer", "plan_writer"), pairs)
