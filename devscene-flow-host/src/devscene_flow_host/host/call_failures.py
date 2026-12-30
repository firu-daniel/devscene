"""A failed function call's park and its resume, for any flow whose function nodes route
`FAILURE_OUTCOME` to an interrupt resuming at the node itself.

The rule:
- `FAILURE_OUTCOME` is the outcome a run records for a failed call or dispatch.
- `function_failure_park(node, result, entry=…)` is the park of an `Interrupt` taken at the function
  node `node`: raised by the node's id, never an agent and never a round, whichever text it carries.
  Its text is picked by the result: a `Completed` `push_held` is `PUSH_HELD_TITLE` /
  `PUSH_HELD_BODY`, quoting the held workflow paths from `detail`; a `Completed` `landed_wrong` is
  `LANDED_WRONG_TITLE` / `LANDED_WRONG_BODY`, quoting the `commit_sha:` reason from `detail`; a
  `Completed` `incomplete` is `host/run_complete_park.py` → `incomplete_park`'s text, quoting the
  completion check's `detail` and naming `entry`, the ledger entry the failed check leaves open,
  `RUN_COMPLETE_ENTRY` when not given and used by no other text; a `Completed` `phase_off` is
  `host/docs_phase_off_park.py` → `docs_phase_off_park`'s text, quoting `detail`; any other result
  is `FAILURE_TITLE` / `FAILURE_BODY`, quoting `Failed.reason`, else `Completed.detail`. A
  quote with nothing to quote is `NOT_CAPTURED`. Every body names the node and ends with one
  `## Q1 — …` question whose answer re-runs the node.
- `raised_by_node(raised_by)` is a question's origin node as a park writes it: the text before its
  first space, the park's line being `Raised by: <node> (script-driven planning)`; `""` for
  `None`. It is the bare-node reading.
- `origin_node(graph, raised_by)` is a question's origin node read against `graph`: the second
  space-separated word when there are at least two, the first equals `graph.flow` and the second is
  a node of `graph` — a loop park's line being `Raised by: <flow> <node> (script-driven planning)`,
  since loop graphs share node ids; otherwise `raised_by_node(raised_by)`.
- `function_origin(graph, pair)` is the id of the `FunctionNode` of `graph` an answered pair was
  raised by: `origin_node(graph, AnsweredPair.raised_by)`; else `None`.
- `setup_origin(pair)` is the `(flow, node)` a setup park was raised by: `AnsweredPair.raised_by`
  with a trailing `run_records.RAISED_BY_SUFFIX` stripped must be exactly two space-separated
  words, `flow` in `host/phases.py` → `SETUP_FLOWS`; else `None`. A setup park's line is
  `Raised by: <flow> <node> (script-driven planning)`.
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

from devscene_flow_host.host.docs_phase_off import PHASE_OFF_OUTCOME
from devscene_flow_host.host.docs_phase_off_park import docs_phase_off_park
from devscene_flow_host.host.phases import SETUP_FLOWS
from devscene_flow_host.host.planning_functions import LANDED_WRONG_OUTCOME, PUSH_HELD_OUTCOME
from devscene_flow_host.host.run_complete_park import INCOMPLETE_OUTCOME, incomplete_park
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.ledger import RUN_COMPLETE_ENTRY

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
PUSH_HELD_TITLE: Final = "A push was held at {node} ({function})"
PUSH_HELD_BODY: Final = (
    "The push at `{node}` was held: the commits to send change these workflow files:\n"
    "\n"
    "```text\n{paths}\n```\n"
    "\n"
    "Nothing was pushed. Push the commits by hand in a supervised session, then answer.\n"
    "\n"
    "## Q1 — Have the held commits been pushed by hand?\n"
    "\n"
    "Answering re-runs `{node}`, which then finds nothing to send.\n"
)
LANDED_WRONG_TITLE: Final = "A commit landed wrong at {node} ({function})"
LANDED_WRONG_BODY: Final = (
    "The commit `{function}` made at `{node}` landed, but not as asked:\n"
    "\n"
    "```text\n{reason}\n```\n"
    "\n"
    "A landed commit is never repaired by the run; inspect it on the branch.\n"
    "\n"
    "## Q1 — Continue past `{node}`?\n"
    "\n"
    "Answering re-runs `{node}`, which finds the commit landed and continues.\n"
)


@dataclass(frozen=True)
class FunctionPark:
    raised_by: str
    title: str
    body: str


def function_failure_park(
    node: FunctionNode, result: NodeResult | None, *, entry: str = RUN_COMPLETE_ENTRY
) -> FunctionPark:
    reason: str | None = None
    if isinstance(result, Failed):
        reason = result.reason or None
    elif isinstance(result, Completed):
        reason = result.detail or None
    quoted = reason or NOT_CAPTURED
    if isinstance(result, Completed) and result.outcome == INCOMPLETE_OUTCOME:
        incomplete_title, incomplete_body = incomplete_park(node.id, quoted, entry)
        return FunctionPark(raised_by=node.id, title=incomplete_title, body=incomplete_body)
    if isinstance(result, Completed) and result.outcome == PHASE_OFF_OUTCOME:
        off_title, off_body = docs_phase_off_park(node.id, quoted)
        return FunctionPark(raised_by=node.id, title=off_title, body=off_body)
    title, body = FAILURE_TITLE, FAILURE_BODY
    if isinstance(result, Completed) and result.outcome == PUSH_HELD_OUTCOME:
        title, body = PUSH_HELD_TITLE, PUSH_HELD_BODY
    elif isinstance(result, Completed) and result.outcome == LANDED_WRONG_OUTCOME:
        title, body = LANDED_WRONG_TITLE, LANDED_WRONG_BODY
    return FunctionPark(
        raised_by=node.id,
        title=title.format(node=node.id, function=node.function),
        body=body.format(node=node.id, function=node.function, reason=quoted, paths=quoted),
    )


def raised_by_node(raised_by: str | None) -> str:
    return (raised_by or "").split(" ", 1)[0]


def origin_node(graph: FlowGraph, raised_by: str | None) -> str:
    words = (raised_by or "").split(" ")
    if len(words) >= 2 and words[0] == graph.flow and words[1] in graph.nodes:
        return words[1]
    return raised_by_node(raised_by)


def function_origin(graph: FlowGraph, pair: AnsweredPair) -> str | None:
    origin = origin_node(graph, pair.raised_by)
    return origin if isinstance(graph.nodes.get(origin), FunctionNode) else None


def setup_origin(pair: AnsweredPair) -> tuple[str, str] | None:
    if pair.raised_by is None:
        return None
    words = pair.raised_by.removesuffix(RAISED_BY_SUFFIX).split(" ")
    if len(words) != 2 or not all(words) or words[0] not in SETUP_FLOWS:
        return None
    return words[0], words[1]


def answered_function_interrupt(
    graph: FlowGraph, interrupt: Interrupt, pairs: Iterable[AnsweredPair]
) -> bool:
    if not isinstance(graph.nodes.get(interrupt.node), FunctionNode):
        return False
    if interrupt.resume != interrupt.node:
        return False
    return any(function_origin(graph, pair) == interrupt.node for pair in pairs)
