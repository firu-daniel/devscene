"""A failed function call's park and its resume, for any flow whose function nodes route
`FAILURE_OUTCOME` to an interrupt resuming at the node itself.

The rule:
- `FAILURE_OUTCOME` is the outcome a run records for a failed call or dispatch.
- `function_failure_park(node, result)` is the park of an `Interrupt` taken at the function node
  `node`: raised by the node's id, never an agent and never a round; its title and body name the
  node and its `function`, and its body quotes the call's failed reason — `Failed.reason`, else
  `Completed.detail`, else `NOT_CAPTURED` — and ends with one question: answering re-runs the node
  once its cause is fixed, and the function checks before it acts.
- `function_origin(graph, pair)` is the id of the `FunctionNode` of `graph` an answered pair was
  raised by: the text of `AnsweredPair.raised_by` before its first space, the park's line being
  `Raised by: <node> (script-driven planning)`; else `None`.
- `answered_function_interrupt(graph, interrupt, pairs)` holds when the interrupt's node is a
  `FunctionNode` of `graph`, its `resume` is that node, and an answered pair's origin names it.

Deliberately not covered:
- Writing the park and acting on the entry: the driver's, `host/run_exits.py` and
  `host/planning_entry.py` for planning.
- Which answered pair is the park of the saved interrupt: any answered pair naming the node counts,
  so a repeat failure after an earlier answer is re-run on the next drive without a new answer.
- A failure at a dispatch node, and a graph that routes a failure anywhere else.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final

from graphscene import Completed, Failed, FlowGraph, FunctionNode, Interrupt, NodeResult

from devscene_flow_host.records.clarifications import AnsweredPair

FAILURE_OUTCOME: Final = "error"
NOT_CAPTURED: Final = "not captured"
FAILURE_TITLE: Final = "A call failed at {node} ({function})"
FAILURE_BODY: Final = (
    "The function `{function}` at `{node}` failed:\n"
    "\n"
    "```text\n{reason}\n```\n"
    "\n"
    "## Q1 — Re-run `{node}`?\n"
    "\n"
    "Answering re-runs `{node}` once its cause is fixed; the function checks before it acts.\n"
)


@dataclass(frozen=True)
class FunctionPark:
    raised_by: str
    title: str
    body: str


def function_failure_park(node: FunctionNode, result: NodeResult | None) -> FunctionPark:
    reason: str | None = None
    if isinstance(result, Failed):
        reason = result.reason or None
    elif isinstance(result, Completed):
        reason = result.detail or None
    return FunctionPark(
        raised_by=node.id,
        title=FAILURE_TITLE.format(node=node.id, function=node.function),
        body=FAILURE_BODY.format(
            node=node.id, function=node.function, reason=reason or NOT_CAPTURED
        ),
    )


def function_origin(graph: FlowGraph, pair: AnsweredPair) -> str | None:
    origin = (pair.raised_by or "").split(" ", 1)[0]
    return origin if isinstance(graph.nodes.get(origin), FunctionNode) else None


def answered_function_interrupt(
    graph: FlowGraph, interrupt: Interrupt, pairs: Iterable[AnsweredPair]
) -> bool:
    if not isinstance(graph.nodes.get(interrupt.node), FunctionNode):
        return False
    if interrupt.resume != interrupt.node:
        return False
    return any(function_origin(graph, pair) == interrupt.node for pair in pairs)
