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
- With `limited=True`, valid only with `review` and `closes_row` (a `ValueError` otherwise),
  outcomes `within` then `spent` follow `FAIL`, function `check_review_limit` follows
  `flip_row_entry`, and node `limit` follows `pick`: `limit` (`check_review_limit`) routes
  `within` to `implement`, `spent` to `<escalate>` reason `cap`, and `error` to `<ask>` resuming
  at itself. `pick`'s `next`, `advance`'s `more_layers` and `review`'s `FAIL` go to `limit` in
  place of `implement`, their counters unchanged, so `iteration`'s cap stays a second stop inside
  one drive. A shipped graph whose review limit outlives a drive is this variant with its own
  `flow` and `description`.
- With `generator=(agent, heartbeat, promptSource)`, valid only with `closes_row` (a `ValueError`
  otherwise), the document starts at `generate`, `entries` `generate` then `pick`; outcomes `PASS`
  and `FAIL` follow `blocker`, and function `commit_review` follows `flip_row_entry`. Nodes
  `generate`, `commit_review` and `review_push` come first: `generate` (a dispatch carrying the
  three values) routes `PASS` and `FAIL` to `commit_review`, `blocker` and `error` to
  `<escalate>`; `commit_review` (`commit_review`) routes `committed` to `review_push`,
  `landed_wrong` and `error` to `<ask>` resuming at itself; `review_push` (`push_branch`) routes
  `pushed` to `pick`, `push_held` and `error` to `<ask>` resuming at itself, `branch_gone` to
  `<escalate>`. A `PASS` index lists no entry, so `pick` answers `done` and the row closes. A
  shipped generating graph is this variant with its own `flow` and `description`.
- With `meta_review=(agent, heartbeat, promptSource)`, valid only with `generator` (a `ValueError`
  otherwise), outcomes `returned` then `questions` follow `FAIL`; binding `<review_ask>`
  (`resumeOutcome` `answered`) follows `<ask>`; functions `commit_questions` then
  `flip_meta_entry` follow `commit_review`; `entries` are
  `generate`, `answer`, `meta_flip`, `pick`; the counters are unchanged, the meta-review loop
  counting on `iteration`. Nodes `generate`, `answer`, `revise`, `meta`, `commit_questions`,
  `questions_push`, `commit_review`, `meta_flip` and `review_push` come first. `generate`,
  `answer` and `revise` dispatch the generator's agent, routing
  `returned` to `meta`, `questions` to `commit_questions`, `blocker` and `error` to `<escalate>`;
  only `generate` carries the `promptSource`; `revise` takes the generator's heartbeat and
  `answer` the same with ` · answers` inserted before ` · iter ` (a `ValueError` when absent).
  `meta` (a dispatch carrying the meta-reviewer's three values) routes `PASS` to `commit_review`
  resetting `iteration`, so the meta-review's count never reaches the fix loop's first dispatch,
  `FAIL` to `revise` incrementing `iteration`, `onCap` `<escalate>` reason `cap`, `blocker` and
  `error` to `<escalate>`. `commit_questions` (`commit_questions`) routes `committed` to
  `questions_push`; `questions_push` (`push_branch`) routes `pushed` to `<review_ask>` resuming
  at `answer`, `push_held` to `<ask>`, `branch_gone` to `<escalate>`; `commit_review` routes
  `committed` to `meta_flip`; `meta_flip` (`flip_meta_entry`) routes `committed` to
  `review_push`; `review_push` is the generating variant's. Every one of these function nodes
  routes `landed_wrong` and `error` to `<ask>` resuming at itself. A shipped meta-reviewed graph
  is this variant with its own `flow` and `description`.
- With `verdicts=True`, valid only with `meta_review` (a `ValueError` otherwise), outcomes
  `questions` alone follows `FAIL`, and the writer nodes route `PASS` and `FAIL` in place of
  `returned`: `generate` and `answer` route `PASS` to `commit_review`, skipping `meta`, and `FAIL`
  to `meta`; `revise` routes both to `meta`. `questions` covers both verdicts. Everything else,
  the functions and nodes included, is the meta-reviewed variant's. A shipped clean-pass
  meta-reviewed graph is this variant with its own `flow` and `description`.
- With `meta_cap_summary=`, valid only with `meta_review` (a `ValueError` otherwise), `meta`'s
  `FAIL` `onCap` `summary` is that string; left `None` it is
  `"the review plan did not pass its meta-review in {cap} iterations"`.
- Counters `layer` (cap 20) and `iteration` (cap 5). An edge resets at most one counter, so
  `layer` is reset on `pick`'s `next` and `iteration` on every edge into `advance`; every unit
  therefore reaches its first `implement` with both at 0.
- `implement` routes `implemented` to `review` when `review`, else to `advance`; `prohibited` to
  `advance`; `already_passing` to `advance` when `already_passing_closes`, else `<escalate>`
  reason `already_passing`; `park_point_landed` to `advance` on every variant; `blocker` and
  `error` to `<escalate>`. `review`'s `FAIL` returns to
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
    ANSWER_NODE,
    CHECK_REVIEW_LIMIT,
    COMMIT_ENTRY,
    COMMIT_QUESTIONS,
    COMMIT_REVIEW,
    DONE_OUTCOME,
    FLIP_META_ENTRY,
    FLIP_ROW_ENTRY,
    GENERATE_NODE,
    ITERATION_COUNTER,
    LAST_LAYER_OUTCOME,
    LAYER_COUNTER,
    LIMIT_NODE,
    META_FLIP_NODE,
    META_NODE,
    MORE_LAYERS_OUTCOME,
    NEXT_OUTCOME,
    NO_WORK_OUTCOME,
    PICK_ENTRY,
    PICK_NODE,
    QUESTIONS_OUTCOME,
    REDO_COUNTER,
    RETURNED_OUTCOME,
    REVIEW_ASK_BINDING,
    REVISE_NODE,
    SPENT_OUTCOME,
    WITHIN_OUTCOME,
)
from devscene_flow_host.host.loop_prompts import (
    ALREADY_PASSING_OUTCOME,
    FAIL_OUTCOME,
    IMPLEMENTED_OUTCOME,
    IMPLEMENTER_AGENT,
    PARK_POINT_LANDED_OUTCOME,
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
COMMIT_QUESTIONS_NODE: Final = "commit_questions"
QUESTIONS_PUSH_NODE: Final = "questions_push"
REVIEW_PUSH_NODE: Final = "review_push"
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
_ITER_MARK: Final = " · iter "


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
                PASS_OUTCOME: {"to": COMMIT_REVIEW_NODE},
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
    }


def _writer_outcomes(*, verdicts: bool, revising: bool) -> dict[str, object]:
    if not verdicts:
        routes: dict[str, object] = {RETURNED_OUTCOME: {"to": META_NODE}}
    elif revising:
        routes = {PASS_OUTCOME: {"to": META_NODE}, FAIL_OUTCOME: {"to": META_NODE}}
    else:
        routes = {PASS_OUTCOME: {"to": COMMIT_REVIEW_NODE}, FAIL_OUTCOME: {"to": META_NODE}}
    routes[QUESTIONS_OUTCOME] = {"to": COMMIT_QUESTIONS_NODE}
    routes[BLOCKER_OUTCOME] = _escalate(BLOCKER_OUTCOME)
    routes[FAILURE_OUTCOME] = _escalate(FAILURE_OUTCOME)
    return routes


def _meta_generator_nodes(
    generator: tuple[str, str, str],
    meta_review: tuple[str, str, str],
    *,
    verdicts: bool,
    meta_cap_summary: str | None,
) -> dict[str, object]:
    agent, heartbeat, prompt_source = generator
    meta_agent, meta_heartbeat, meta_prompt_source = meta_review
    if _ITER_MARK not in heartbeat:
        raise ValueError(f"the generator's heartbeat carries no {_ITER_MARK!r} to mark answers at")
    answers_heartbeat = heartbeat.replace(_ITER_MARK, f" · answers{_ITER_MARK}", 1)
    return {
        GENERATE_NODE: {
            "kind": "dispatch",
            "agent": agent,
            "heartbeat": heartbeat,
            "promptSource": prompt_source,
            "outcomes": _writer_outcomes(verdicts=verdicts, revising=False),
        },
        ANSWER_NODE: {
            "kind": "dispatch",
            "agent": agent,
            "heartbeat": answers_heartbeat,
            "outcomes": _writer_outcomes(verdicts=verdicts, revising=False),
        },
        REVISE_NODE: {
            "kind": "dispatch",
            "agent": agent,
            "heartbeat": heartbeat,
            "outcomes": _writer_outcomes(verdicts=verdicts, revising=True),
        },
        META_NODE: {
            "kind": "dispatch",
            "agent": meta_agent,
            "heartbeat": meta_heartbeat,
            "promptSource": meta_prompt_source,
            "outcomes": {
                PASS_OUTCOME: {"to": COMMIT_REVIEW_NODE, "reset": ITERATION_COUNTER},
                FAIL_OUTCOME: {
                    "to": REVISE_NODE,
                    "increment": ITERATION_COUNTER,
                    "onCap": {
                        "binding": ESCALATE,
                        "reason": CAP_REASON,
                        "summary": (
                            "the review plan did not pass its meta-review in {cap} iterations"
                            if meta_cap_summary is None
                            else meta_cap_summary
                        ),
                    },
                },
                BLOCKER_OUTCOME: _escalate(BLOCKER_OUTCOME),
                FAILURE_OUTCOME: _escalate(FAILURE_OUTCOME),
            },
        },
        COMMIT_QUESTIONS_NODE: {
            "kind": "function",
            "function": COMMIT_QUESTIONS,
            "outcomes": {
                COMMITTED_OUTCOME: {"to": QUESTIONS_PUSH_NODE},
                LANDED_WRONG_OUTCOME: _ask(COMMIT_QUESTIONS_NODE),
                FAILURE_OUTCOME: _ask(COMMIT_QUESTIONS_NODE),
            },
        },
        QUESTIONS_PUSH_NODE: {
            "kind": "function",
            "function": PUSH_BRANCH,
            "outcomes": {
                PUSHED_OUTCOME: {"binding": REVIEW_ASK_BINDING, "resume": ANSWER_NODE},
                PUSH_HELD_OUTCOME: _ask(QUESTIONS_PUSH_NODE),
                BRANCH_GONE_OUTCOME: _escalate(BRANCH_GONE_OUTCOME),
                FAILURE_OUTCOME: _ask(QUESTIONS_PUSH_NODE),
            },
        },
        COMMIT_REVIEW_NODE: {
            "kind": "function",
            "function": COMMIT_REVIEW,
            "outcomes": {
                COMMITTED_OUTCOME: {"to": META_FLIP_NODE},
                LANDED_WRONG_OUTCOME: _ask(COMMIT_REVIEW_NODE),
                FAILURE_OUTCOME: _ask(COMMIT_REVIEW_NODE),
            },
        },
        META_FLIP_NODE: {
            "kind": "function",
            "function": FLIP_META_ENTRY,
            "outcomes": {
                COMMITTED_OUTCOME: {"to": REVIEW_PUSH_NODE},
                LANDED_WRONG_OUTCOME: _ask(META_FLIP_NODE),
                FAILURE_OUTCOME: _ask(META_FLIP_NODE),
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
    }


def entry_loop_document(
    *,
    review: bool,
    already_passing_closes: bool,
    closes_row: bool = False,
    generator: tuple[str, str, str] | None = None,
    meta_review: tuple[str, str, str] | None = None,
    verdicts: bool = False,
    meta_cap_summary: str | None = None,
    limited: bool = False,
) -> dict[str, object]:
    if generator is not None and not closes_row:
        raise ValueError("generator needs closes_row: the PASS route ends at close")
    if meta_review is not None and generator is None:
        raise ValueError(
            "meta_review needs generator: the meta-review checks the generator's index"
        )
    if verdicts and meta_review is None:
        raise ValueError("verdicts needs meta_review: the verdicts route into the meta-review")
    if meta_cap_summary is not None and meta_review is None:
        raise ValueError("meta_cap_summary needs meta_review: it is the meta node's cap summary")
    if limited and not review:
        raise ValueError("limited needs review: the limit counts a layer's failed reviews")
    if limited and not closes_row:
        raise ValueError("limited needs closes_row: only a closing row's graph carries the limit")
    into_layer = LIMIT_NODE if limited else IMPLEMENT_NODE
    outcomes: dict[str, object] = {
        NEXT_OUTCOME: {},
        DONE_OUTCOME: {},
        IMPLEMENTED_OUTCOME: {},
        PROHIBITED_OUTCOME: {},
        ALREADY_PASSING_OUTCOME: {},
        PARK_POINT_LANDED_OUTCOME: {},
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
    if limited:
        outcomes[WITHIN_OUTCOME] = {}
        outcomes[SPENT_OUTCOME] = {}
    if meta_review is not None:
        if not verdicts:
            outcomes[RETURNED_OUTCOME] = {}
        outcomes[QUESTIONS_OUTCOME] = {}
    already_passing: dict[str, object] = (
        _into_advance() if already_passing_closes else _escalate(ALREADY_PASSING_OUTCOME)
    )
    nodes: dict[str, object] = {}
    if generator is not None:
        nodes = (
            _meta_generator_nodes(
                generator, meta_review, verdicts=verdicts, meta_cap_summary=meta_cap_summary
            )
            if meta_review is not None
            else _generator_nodes(generator)
        )
    nodes |= {
        PICK_NODE: {
            "kind": "function",
            "function": PICK_ENTRY,
            "outcomes": {
                NEXT_OUTCOME: {"to": into_layer, "reset": LAYER_COUNTER},
                DONE_OUTCOME: {"to": CLOSE_NODE if closes_row else END_NODE},
                FAILURE_OUTCOME: _ask(PICK_NODE),
            },
        },
    }
    if limited:
        nodes[LIMIT_NODE] = {
            "kind": "function",
            "function": CHECK_REVIEW_LIMIT,
            "outcomes": {
                WITHIN_OUTCOME: {"to": IMPLEMENT_NODE},
                SPENT_OUTCOME: {
                    "binding": ESCALATE,
                    "reason": CAP_REASON,
                    "summary": "the layer's review limit is spent",
                },
                FAILURE_OUTCOME: _ask(LIMIT_NODE),
            },
        }
    nodes[IMPLEMENT_NODE] = {
        "kind": "dispatch",
        "agent": IMPLEMENTER_AGENT,
        "heartbeat": f"[entry-loop · iter {{iteration}}] → {IMPLEMENTER_AGENT}",
        "outcomes": {
            IMPLEMENTED_OUTCOME: {"to": REVIEW_NODE} if review else _into_advance(),
            PROHIBITED_OUTCOME: _into_advance(),
            ALREADY_PASSING_OUTCOME: already_passing,
            PARK_POINT_LANDED_OUTCOME: _into_advance(),
            BLOCKER_OUTCOME: _escalate(BLOCKER_OUTCOME),
            FAILURE_OUTCOME: _escalate(FAILURE_OUTCOME),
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
                    "to": into_layer,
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
                "to": into_layer,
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
    if limited:
        functions[CHECK_REVIEW_LIMIT] = {}
    if generator is not None:
        functions[COMMIT_REVIEW] = {}
    if meta_review is not None:
        functions[COMMIT_QUESTIONS] = {}
        functions[FLIP_META_ENTRY] = {}
    bindings: dict[str, object] = {
        ASK: {"primitive": "interrupt", "resumeOutcome": ANSWERED_OUTCOME},
    }
    if meta_review is not None:
        bindings[REVIEW_ASK_BINDING] = {"primitive": "interrupt", "resumeOutcome": ANSWERED_OUTCOME}
    bindings[ESCALATE] = {
        "primitive": "stop",
        "reasons": [
            CAP_REASON,
            FAILURE_OUTCOME,
            BLOCKER_OUTCOME,
            ALREADY_PASSING_OUTCOME,
            BRANCH_GONE_OUTCOME,
            NO_WORK_OUTCOME,
        ],
    }
    bindings[END] = {"primitive": "end"}
    entries = [PICK_NODE]
    if meta_review is not None:
        entries = [GENERATE_NODE, ANSWER_NODE, META_FLIP_NODE, PICK_NODE]
    elif generator is not None:
        entries = [GENERATE_NODE, PICK_NODE]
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
            "bindings": bindings,
            "predicates": {},
            "functions": functions,
        },
        "start": GENERATE_NODE if generator is not None else PICK_NODE,
        "entries": entries,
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
    meta_review: tuple[str, str, str] | None = None,
    verdicts: bool = False,
    meta_cap_summary: str | None = None,
    limited: bool = False,
) -> FlowGraph:
    return load_graph(
        entry_loop_document(
            review=review,
            already_passing_closes=already_passing_closes,
            closes_row=closes_row,
            generator=generator,
            meta_review=meta_review,
            verdicts=verdicts,
            meta_cap_summary=meta_cap_summary,
            limited=limited,
        )
    )
