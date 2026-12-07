"""The canonical per-entry loop block: each phase's item copies `entry_loop_document(…)`'s output
into its own `cli/templates/scripts/flows/<flow>.graph.json`, and GraphScene has no include
construct, so this generator and the host classes of `host/entry_loop.py` and
`host/loop_prompts.py` are the one place the loop is built.

The rule:
- `entry_loop_document(review=, already_passing_closes=, closes_row=, generator=)` is a format-6
  graph, flow `entry_loop`, starting at `pick`: `pick` → `implement` → [`review`] → `advance` →
  `commit` → `push` → `pick`, `pick`'s `done` ending at the terminal.
- With `closes_row`, `pick`'s `done` goes to `close` instead, and function `flip_row_entry` is
  declared after `push_branch`: `close` (`flip_row_entry`) routes `committed` to `close_push`,
  `landed_wrong` and `error` to `<ask>` resuming at `close`; `close_push` (`push_branch`) routes
  `pushed` to the terminal, `push_held` and `error` to `<ask>` resuming at `close_push`, and
  `branch_gone` to `<escalate>` reason `branch_gone`. A shipped graph whose row closes is this
  variant with its own `flow` and `description`.
- With `generator=(agent, heartbeat, promptSource)`, valid only with `closes_row` (a `ValueError`
  otherwise), the document starts at `generate`, `entries` `generate` then `pick`; outcomes `PASS`
  and `FAIL` follow `blocker`, and functions `commit_review` and `flip_review_entry` follow
  `flip_row_entry`. Nodes `generate`, `commit_review`, `review_push` and `pass_flip` come first:
  `generate` (a dispatch carrying the three values) routes `PASS` to `pass_flip`, `FAIL` to
  `commit_review`, `blocker` and `error` to `<escalate>`; `commit_review` (`commit_review`) routes
  `committed` to `review_push`, `landed_wrong` and `error` to `<ask>` resuming at itself;
  `review_push` (`push_branch`) routes `pushed` to `pick`, `push_held` and `error` to `<ask>`
  resuming at itself, `branch_gone` to `<escalate>`; `pass_flip` (`flip_review_entry`) routes
  `committed` to `close`, `landed_wrong` and `error` to `<ask>` resuming at itself. A shipped
  generating graph is this variant with its own `flow` and `description`.
- Counters `layer` (cap 20) and `iteration` (cap 5). An edge resets at most one counter, so
  `layer` is reset on `pick`'s `next` and `iteration` on every edge into `advance`; every unit
  therefore reaches its first `implement` with both at 0.
- `implement` routes `implemented` to `review` when `review`, else to `advance`; `prohibited` to
  `advance`; `already_passing` to `advance` when `already_passing_closes`, else `<escalate>`
  reason `already_passing`; `blocker` and `error` to `<escalate>`. `review`'s `FAIL` returns to
  `implement` incrementing `iteration`, `onCap` `<escalate>` reason `cap`.
- `commit` is `atomicWithPredecessor`. `commit` and `push` route `landed_wrong`, `push_held` and
  `branch_gone` as `task_plan_writing.graph.json` routes them, and every function node routes
  `error` to `<ask>` resuming at itself.
- `commit`'s `no_work` returns to `pick` incrementing `redo` (cap 2), `onCap` `<escalate>` reason
  `no_work`, so a second refusal in a row stops instead of looping; `push`'s `pushed` resets
  `redo`.
- `entry_loop_graph(**kwargs)` passes every keyword through and loads the document through
  `graphscene.load_graph`.

Deliberately not covered:
- A row's findings folder, prompt sources and heartbeat wording beyond `{iteration}`: the phase's
  own graph file and its row.
"""

from typing import Final

from graphscene import FlowGraph, load_graph

from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.entry_loop import (
    ADVANCE_LAYER,
    COMMIT_ENTRY,
    COMMIT_REVIEW,
    DONE_OUTCOME,
    FLIP_REVIEW_ENTRY,
    FLIP_ROW_ENTRY,
    GENERATE_NODE,
    ITERATION_COUNTER,
    LAST_LAYER_OUTCOME,
    LAYER_COUNTER,
    MORE_LAYERS_OUTCOME,
    NEXT_OUTCOME,
    NO_WORK_OUTCOME,
    PICK_ENTRY,
    PICK_NODE,
    REDO_COUNTER,
)
from devscene_flow_host.host.loop_prompts import (
    ALREADY_PASSING_OUTCOME,
    FAIL_OUTCOME,
    IMPLEMENTED_OUTCOME,
    IMPLEMENTER_AGENT,
    PROHIBITED_OUTCOME,
    REVIEWER_AGENT,
)
from devscene_flow_host.host.planning_functions import (
    BRANCH_GONE_OUTCOME,
    COMMITTED_OUTCOME,
    LANDED_WRONG_OUTCOME,
    PUSH_BRANCH,
    PUSH_HELD_OUTCOME,
    PUSHED_OUTCOME,
)

FLOW: Final = "entry_loop"
IMPLEMENT_NODE: Final = "implement"
REVIEW_NODE: Final = "review"
ADVANCE_NODE: Final = "advance"
COMMIT_NODE: Final = "commit"
PUSH_NODE: Final = "push"
CLOSE_NODE: Final = "close"
CLOSE_PUSH_NODE: Final = "close_push"
COMMIT_REVIEW_NODE: Final = "commit_review"
REVIEW_PUSH_NODE: Final = "review_push"
PASS_FLIP_NODE: Final = "pass_flip"
END_NODE: Final = "loop_end"
ASK: Final = "<ask>"
ESCALATE: Final = "<escalate>"
END: Final = "<loop_end>"
PASS_OUTCOME: Final = "PASS"
BLOCKER_OUTCOME: Final = "blocker"
ANSWERED_OUTCOME: Final = "answered"
CAP_REASON: Final = "cap"
LAYER_CAP: Final = 20
ITERATION_CAP: Final = 5
REDO_CAP: Final = 2


def _escalate(reason: str) -> dict[str, object]:
    return {"binding": ESCALATE, "reason": reason}


def _ask(node: str) -> dict[str, object]:
    return {"binding": ASK, "resume": node}


def _into_advance() -> dict[str, object]:
    return {"to": ADVANCE_NODE, "reset": ITERATION_COUNTER}


def _generator_nodes(generator: tuple[str, str, str]) -> dict[str, object]:
    agent, heartbeat, prompt_source = generator
    return {
        GENERATE_NODE: {
            "kind": "dispatch",
            "agent": agent,
            "heartbeat": heartbeat,
            "promptSource": prompt_source,
            "outcomes": {
                PASS_OUTCOME: {"to": PASS_FLIP_NODE},
                FAIL_OUTCOME: {"to": COMMIT_REVIEW_NODE},
                BLOCKER_OUTCOME: _escalate(BLOCKER_OUTCOME),
                FAILURE_OUTCOME: _escalate(FAILURE_OUTCOME),
            },
        },
        COMMIT_REVIEW_NODE: {
            "kind": "function",
            "function": COMMIT_REVIEW,
            "outcomes": {
                COMMITTED_OUTCOME: {"to": REVIEW_PUSH_NODE},
                LANDED_WRONG_OUTCOME: _ask(COMMIT_REVIEW_NODE),
                FAILURE_OUTCOME: _ask(COMMIT_REVIEW_NODE),
            },
        },
        REVIEW_PUSH_NODE: {
            "kind": "function",
            "function": PUSH_BRANCH,
            "outcomes": {
                PUSHED_OUTCOME: {"to": PICK_NODE},
                PUSH_HELD_OUTCOME: _ask(REVIEW_PUSH_NODE),
                BRANCH_GONE_OUTCOME: _escalate(BRANCH_GONE_OUTCOME),
                FAILURE_OUTCOME: _ask(REVIEW_PUSH_NODE),
            },
        },
        PASS_FLIP_NODE: {
            "kind": "function",
            "function": FLIP_REVIEW_ENTRY,
            "outcomes": {
                COMMITTED_OUTCOME: {"to": CLOSE_NODE},
                LANDED_WRONG_OUTCOME: _ask(PASS_FLIP_NODE),
                FAILURE_OUTCOME: _ask(PASS_FLIP_NODE),
            },
        },
    }


def entry_loop_document(
    *,
    review: bool,
    already_passing_closes: bool,
    closes_row: bool = False,
    generator: tuple[str, str, str] | None = None,
) -> dict[str, object]:
    if generator is not None and not closes_row:
        raise ValueError("generator needs closes_row: the PASS route ends at close")
    outcomes: dict[str, object] = {
        NEXT_OUTCOME: {},
        DONE_OUTCOME: {},
        IMPLEMENTED_OUTCOME: {},
        PROHIBITED_OUTCOME: {},
        ALREADY_PASSING_OUTCOME: {},
        MORE_LAYERS_OUTCOME: {},
        LAST_LAYER_OUTCOME: {},
        COMMITTED_OUTCOME: {},
        NO_WORK_OUTCOME: {},
        LANDED_WRONG_OUTCOME: {},
        PUSHED_OUTCOME: {},
        PUSH_HELD_OUTCOME: {},
        BRANCH_GONE_OUTCOME: {},
        FAILURE_OUTCOME: {"held": True},
        BLOCKER_OUTCOME: {"held": True},
    }
    if review or generator is not None:
        outcomes[PASS_OUTCOME] = {"verdict": "pass"}
        outcomes[FAIL_OUTCOME] = {"verdict": "fail"}
    already_passing: dict[str, object] = (
        _into_advance() if already_passing_closes else _escalate(ALREADY_PASSING_OUTCOME)
    )
    nodes: dict[str, object] = _generator_nodes(generator) if generator is not None else {}
    nodes |= {
        PICK_NODE: {
            "kind": "function",
            "function": PICK_ENTRY,
            "outcomes": {
                NEXT_OUTCOME: {"to": IMPLEMENT_NODE, "reset": LAYER_COUNTER},
                DONE_OUTCOME: {"to": CLOSE_NODE if closes_row else END_NODE},
                FAILURE_OUTCOME: _ask(PICK_NODE),
            },
        },
        IMPLEMENT_NODE: {
            "kind": "dispatch",
            "agent": IMPLEMENTER_AGENT,
            "heartbeat": f"[entry-loop · iter {{iteration}}] → {IMPLEMENTER_AGENT}",
            "outcomes": {
                IMPLEMENTED_OUTCOME: {"to": REVIEW_NODE} if review else _into_advance(),
                PROHIBITED_OUTCOME: _into_advance(),
                ALREADY_PASSING_OUTCOME: already_passing,
                BLOCKER_OUTCOME: _escalate(BLOCKER_OUTCOME),
                FAILURE_OUTCOME: _escalate(FAILURE_OUTCOME),
            },
        },
    }
    if review:
        nodes[REVIEW_NODE] = {
            "kind": "dispatch",
            "agent": REVIEWER_AGENT,
            "heartbeat": f"[entry-loop · iter {{iteration}}] → {REVIEWER_AGENT}",
            "outcomes": {
                PASS_OUTCOME: _into_advance(),
                FAIL_OUTCOME: {
                    "to": IMPLEMENT_NODE,
                    "increment": ITERATION_COUNTER,
                    "onCap": {
                        "binding": ESCALATE,
                        "reason": CAP_REASON,
                        "summary": "{cap} layer-review iterations did not converge",
                    },
                },
                BLOCKER_OUTCOME: _escalate(BLOCKER_OUTCOME),
                FAILURE_OUTCOME: _escalate(FAILURE_OUTCOME),
            },
        }
    nodes[ADVANCE_NODE] = {
        "kind": "function",
        "function": ADVANCE_LAYER,
        "outcomes": {
            MORE_LAYERS_OUTCOME: {
                "to": IMPLEMENT_NODE,
                "increment": LAYER_COUNTER,
                "onCap": {
                    "binding": ESCALATE,
                    "reason": CAP_REASON,
                    "summary": "the unit names more layers than the {cap}-layer cap",
                },
            },
            LAST_LAYER_OUTCOME: {"to": COMMIT_NODE},
            FAILURE_OUTCOME: _ask(ADVANCE_NODE),
        },
    }
    nodes[COMMIT_NODE] = {
        "kind": "function",
        "function": COMMIT_ENTRY,
        "atomicWithPredecessor": True,
        "outcomes": {
            COMMITTED_OUTCOME: {"to": PUSH_NODE},
            NO_WORK_OUTCOME: {
                "to": PICK_NODE,
                "increment": REDO_COUNTER,
                "onCap": {
                    "binding": ESCALATE,
                    "reason": NO_WORK_OUTCOME,
                    "summary": "the unit's commit found no work file {cap} times",
                },
            },
            LANDED_WRONG_OUTCOME: _ask(COMMIT_NODE),
            FAILURE_OUTCOME: _ask(COMMIT_NODE),
        },
    }
    nodes[PUSH_NODE] = {
        "kind": "function",
        "function": PUSH_BRANCH,
        "outcomes": {
            PUSHED_OUTCOME: {"to": PICK_NODE, "reset": REDO_COUNTER},
            PUSH_HELD_OUTCOME: _ask(PUSH_NODE),
            BRANCH_GONE_OUTCOME: _escalate(BRANCH_GONE_OUTCOME),
            FAILURE_OUTCOME: _ask(PUSH_NODE),
        },
    }
    if closes_row:
        nodes[CLOSE_NODE] = {
            "kind": "function",
            "function": FLIP_ROW_ENTRY,
            "outcomes": {
                COMMITTED_OUTCOME: {"to": CLOSE_PUSH_NODE},
                LANDED_WRONG_OUTCOME: _ask(CLOSE_NODE),
                FAILURE_OUTCOME: _ask(CLOSE_NODE),
            },
        }
        nodes[CLOSE_PUSH_NODE] = {
            "kind": "function",
            "function": PUSH_BRANCH,
            "outcomes": {
                PUSHED_OUTCOME: {"to": END_NODE},
                PUSH_HELD_OUTCOME: _ask(CLOSE_PUSH_NODE),
                BRANCH_GONE_OUTCOME: _escalate(BRANCH_GONE_OUTCOME),
                FAILURE_OUTCOME: _ask(CLOSE_PUSH_NODE),
            },
        }
    nodes[END_NODE] = {"kind": "terminal", "binding": END}
    functions: dict[str, object] = {
        PICK_ENTRY: {},
        ADVANCE_LAYER: {},
        COMMIT_ENTRY: {},
        PUSH_BRANCH: {},
    }
    if closes_row:
        functions[FLIP_ROW_ENTRY] = {}
    if generator is not None:
        functions[COMMIT_REVIEW] = {}
        functions[FLIP_REVIEW_ENTRY] = {}
    return {
        "formatVersion": 6,
        "flow": FLOW,
        "description": (
            "The per-entry loop over a readiness index's first [ ] entry: one implementer "
            "dispatch per layer, bottom-up from the layer counter, an optional per-unit review, "
            "then one unit commit and a push, repeated until no entry is open."
        ),
        "vocabulary": {
            "outcomes": outcomes,
            "bindings": {
                ASK: {"primitive": "interrupt", "resumeOutcome": ANSWERED_OUTCOME},
                ESCALATE: {
                    "primitive": "stop",
                    "reasons": [
                        CAP_REASON,
                        FAILURE_OUTCOME,
                        BLOCKER_OUTCOME,
                        ALREADY_PASSING_OUTCOME,
                        BRANCH_GONE_OUTCOME,
                        NO_WORK_OUTCOME,
                    ],
                },
                END: {"primitive": "end"},
            },
            "predicates": {},
            "functions": functions,
        },
        "start": GENERATE_NODE if generator is not None else PICK_NODE,
        "entries": [GENERATE_NODE, PICK_NODE] if generator is not None else [PICK_NODE],
        "counters": {
            LAYER_COUNTER: {"cap": LAYER_CAP},
            ITERATION_COUNTER: {"cap": ITERATION_CAP},
            REDO_COUNTER: {"cap": REDO_CAP},
        },
        "paths": {},
        "reports": [],
        "nodes": nodes,
    }


def entry_loop_graph(
    *,
    review: bool,
    already_passing_closes: bool,
    closes_row: bool = False,
    generator: tuple[str, str, str] | None = None,
) -> FlowGraph:
    return load_graph(
        entry_loop_document(
            review=review,
            already_passing_closes=already_passing_closes,
            closes_row=closes_row,
            generator=generator,
        )
    )
