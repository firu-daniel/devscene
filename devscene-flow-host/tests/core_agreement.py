"""The rule this module exists to enforce: each harness graph with a row in `CORE_FOR_FLOW` — the
planning graph, the three setup graphs, the docs catalog documents graph, the fix-planning graph,
the user-review fixes graph, the user-review UI-test plan graph, the unit-loop graph, the two
review graphs, the branch review
graph, the skeptic review graph, the interactive-tests graph, the user-review round's
interactive-tests graph, the interactive-test fixes graph, the user-review round's
interactive-test fixes graph, the Run gates graph, the user-review
round's Run gates graph, the docs-survey graph, the user-review round's docs-survey graph, the
branch-statistics graph, the user-review round's branch-statistics graph,
the improvement-observations graph, the user-review round's improvement-observations graph, the
clarification-digest graph, the user-review round's clarification-digest graph, the run-complete
graph and the user-review round's run-complete graph —
agrees with the plugin documents it duplicates, and its flow's function table binds its functions.
`core_agreement_violations` returns the findings of these checks, in this order — check 16 in
check 10's place for a flow in `LOOP_FLOWS`, followed, for a flow whose
`host/loop_rows.py` → `LOOP_ROWS` row has a generator, by check 10 on `GENERATE_NODE` and, with a
`meta`, `META_NODE` alone, and check 17; for `task_run_gates`, check 10 then check 16 on
`host/fix_loop.py` → `IMPLEMENT_NODE` alone, and for `user_review_run_gates` the same on
`IMPLEMENT_NODE` and `host/entry_loop.py` → `REVIEW_NODE`:

- 4 — retired; its number is not reused.
- 5 `ledger-id-known`: every route edge's `milestone` is a task-engine entry of `LEDGER_DOC` →
  `### 1.3 Templates`.
- 6 `findings-folder-in-core`: every dispatch node's `findingsFolder`, and the directory of every
  round node's revision note, is a backticked path in the flow core's `## Setup` step 2 table,
  and the whole revision note appears in the core's `## Loop`. It runs, its refusal included,
  only on a graph with a dispatch node declaring `findingsFolder` or a round node declaring
  `revisionNote`, so a graph with nothing to compare is no finding. For
  `user_review_fix_planning`, whose core has no such table, each `findingsFolder` instead equals
  every `findings_folder:` line of the block the node's own `promptSource` cuts (skipped when that
  source is missing or unreadable, which check 10 reports), and the whole revision note equals
  every path the core states as `` `<revision_note>` is `<path>` ``.
- 7 `cap-matches-core`: `counters.iteration.cap` equals every integer the core's halt
  message states. It runs only on a graph with a round node declaring `writer` (a review loop) or
  a non-empty `counters`. For a flow in `LOOP_FLOWS` the one phrase is every
  `` `iteration >= <N>` `` in the core's `### Per-unit review step`, up to the next `### `. For a
  generator row with a `meta`, whose loop counts on `iteration`, the cap also equals every
  `` `>= <N>` `` under the `### ` heading `META_NODE`'s `promptSource` names, in the document it
  names, up to the next `### ` — never the flow core; the finding names that heading. A meta
  node with no parseable `promptSource` yields no value, a finding naming the node. For
  `task_run_gates` and `user_review_run_gates` the cap equals every `` `>= <N>` `` under the
  `### ` heading `host/gates_dispatch.py` → `ARCH_NODE`'s `promptSource` names, read the same
  way, and the core's safety phrase, which states the planning loop's cap, is not read; an
  `ARCH_NODE` with no parseable `promptSource`, or a heading yielding no value, is a finding
  naming the node or the heading. For `user_review_fix_planning` the cap equals every number in
  the core's
  `` `fix_round − cap_base` has reached <n> ``, and the `convergingFrom` of every review loop's
  round node equals every number in its `` `full` while `fix_round − cap_base < <n>` ``, reported
  at `nodes.<id>.convergingFrom`. Not run for `user_review_ui_test_plan`: its core states no cap
  for the `redo` counter, which check 21 holds.
- 10 `prompt-source-in-core`: every dispatch node's `promptSource` names the flow core or one of
  the flow's `PROMPT_SOURCE_DOCUMENTS`, a section and heading `read_prompt_blocks` finds there,
  and as many fenced blocks as the node's `prompts` (one with no `prompts`). Not run for a flow in
  `LOOP_FLOWS`, whose prompts are `host/loop_templates/`'s, save on a generator row's
  `GENERATE_NODE` and its meta-review's `META_NODE`; nor, for the same reason, on
  `task_run_gates`' `IMPLEMENT_NODE` or `user_review_run_gates`' `IMPLEMENT_NODE` and
  `REVIEW_NODE`.
- 16 `loop-dispatch`, for a flow in `LOOP_FLOWS`: every dispatch node's `agent` is
  `host/loop_prompts.py` → `IMPLEMENTER_AGENT` or `REVIEWER_AGENT`, reported at
  `nodes.<id>.agent`, and it declares no `promptSource`, reported at `nodes.<id>.promptSource`.
  For a generator row, `host/entry_loop.py` → `GENERATE_NODE` instead dispatches the
  generator's `agent` and declares a `promptSource`, reported at the same paths. With a `meta`,
  `META_NODE` likewise dispatches `meta.agent` and declares a `promptSource`, and `ANSWER_NODE`
  and `REVISE_NODE` dispatch the generator's `agent` and declare none. A graph lacking any of
  these dispatch nodes is reported at `nodes`. Check 10 then runs on `GENERATE_NODE` and
  `META_NODE` when they declare one, accepting `GENERATOR_CORE` through `PROMPT_SOURCE_DOCUMENTS`.
  For `task_run_gates`, `IMPLEMENT_NODE` alone is held: it dispatches `IMPLEMENTER_AGENT` and
  declares no `promptSource`, reported at the same paths, and a graph with no such dispatch node
  is reported at `nodes`. For `user_review_run_gates`, `REVIEW_NODE` is held the same way after
  it, dispatching `REVIEWER_AGENT`.
- 17 `generate-tokens`, for a generator row only, two ways over the block `GENERATE_NODE`'s
  `promptSource` cuts: every `<name>` of the generator's `tokens` occurs in it, and every
  lower-case `<name>` in it is `<default_branch>`, `<branch>` or a generator token — any other
  `<…>`, such as `<N>`, is literal text the builder leaves. With a `meta`, the same two ways over
  `META_NODE`'s block with `meta.tokens`, `<branch>` and `<meta_review_index>`. Both are reported
  at `nodes.<id>.promptSource` (skipped when that source is missing or unreadable, which checks
  16 and 10 report). Each token's template, written back, equals the backticked `Path` cell of
  its row of `GENERATOR_CORE` → `## Setup` step 2 table, reported at `rows.<flow>.tokens.<name>`,
  and each of `meta.tokens` at `rows.<flow>.meta.tokens.<name>`; and the row's `index` is one of
  the generator's token templates, reported at `rows.<flow>.index`. The row comes from the `rows`
  keyword, `LOOP_ROWS` by default.
- 11 `function-bound`: every function node's `function` is a key of the graph's own flow's
  table in `_FUNCTION_TABLES` — `host/planning_functions.py` → `FUNCTIONS` for
  `task_plan_writing`, `host/setup_functions.py` → `SETUP_FUNCTIONS` for `task_setup`,
  `user_review_setup` and `docs_catalog_setup`, `host/catalog_run.py` → `CATALOG_FUNCTIONS` for
  `docs_catalog_documents`,
  `host/fix_plan_functions.py` → `FIX_PLAN_FUNCTIONS` for
  `user_review_fix_planning`, `host/ui_test_plan_step.py` → `UI_TEST_PLAN_FUNCTIONS` for
  `user_review_ui_test_plan`,
  `host/entry_loop.py` → `FUNCTIONS` for every flow of `LOOP_FLOWS`,
  `host/test_round_functions.py` → `TEST_ROUND_FUNCTIONS` for `task_interactive_tests` and
  `user_review_interactive_tests`,
  `host/run_gates.py` →
  `RUN_GATES_FUNCTIONS` for `task_run_gates` and `user_review_run_gates`,
  `host/docs_survey_step.py` →
  `DOCS_SURVEY_FUNCTIONS` for `task_docs_survey` and `user_review_docs_survey`,
  `host/statistics_step.py` →
  `STATISTICS_FUNCTIONS` for `task_branch_statistics` and `user_review_branch_statistics`,
  `host/observations_step.py` →
  `OBSERVATIONS_FUNCTIONS` for `task_improvement_observations` and
  `user_review_improvement_observations`,
  `host/clarification_digest_step.py` → `CLARIFICATION_DIGEST_FUNCTIONS` for
  `task_clarification_digest` and `user_review_clarification_digest`,
  `host/run_complete_step.py` → `RUN_COMPLETE_FUNCTIONS` for `task_run_complete` and
  `user_review_run_complete` — so a flow with no table makes every function node a finding; and
  every `vocabulary.functions` name is bound by a function node, so no declared name escapes the
  first clause. Nodes come first, then the declared names in declaration order. GraphScene's own
  command line loads a graph with no host, so it cannot make this check.
- 12 `function-failure-resumes`: every function node's `host/call_failures.py` →
  `FAILURE_OUTCOME` edge is a binding edge to an interrupt binding resuming at the node itself,
  reported at `nodes.<id>.outcomes.<FAILURE_OUTCOME>`, or at `nodes.<id>.outcomes` when the edge
  is missing.
- 14 `function-park-resumes`: a function node whose `function` is one of the four commit
  functions of `host/planning_functions.py` owes a `LANDED_WRONG_OUTCOME` edge, and one whose
  `function` is `PUSH_BRANCH` owes a `PUSH_HELD_OUTCOME` edge, and one whose `function` is
  `host/setup_functions.py` → `CHECK_TASK_PROMPT` or `CHECK_REVIEW_FILE` owes a
  `MISSING_OUTCOME` edge, and one whose `function` is that module's `CHECK_TREE` owes a
  `MODIFIED_OUTCOME` edge, and one whose `function` is `host/docs_survey_step.py` →
  `SETTLE_DOCS_PHASE_OFF` owes a `PHASE_OFF_OUTCOME` edge and a `LANDED_WRONG_OUTCOME` edge, and
  one whose `function` is `host/setup_functions.py` → `COMMIT_LEDGER`, or `host/entry_loop.py` →
  `COMMIT_ENTRY`, `FLIP_ROW_ENTRY`, `COMMIT_REVIEW`, `COMMIT_QUESTIONS` or `FLIP_META_ENTRY`, or
  `host/run_gates.py` → `COMMIT_TEST_FIX_PLAN`, or `host/test_round_functions.py` →
  `COMMIT_TEST_PASS`, `COMMIT_TEST_FINDINGS` or `TICK_INTERACTIVE_TESTS`, or
  `host/docs_survey_step.py` →
  `TICK_DOCS_SURVEY`, or `host/statistics_step.py` → `TICK_STATISTICS`,
  or `host/observations_step.py` → `TICK_OBSERVATIONS`, or `host/clarification_digest_step.py` →
  `TICK_CLARIFICATION_DIGEST`, or `host/run_complete_step.py` → `TICK_RUN_COMPLETE`, or one of the
  four commit functions of `host/fix_plan_functions.py`, or one of the three functions of
  `host/ui_test_plan_step.py`, owes a
  `LANDED_WRONG_OUTCOME` edge — `COMMIT_DOCS_TARGETS`, `COMMIT_STATISTICS`, `COMMIT_OBSERVATIONS`,
  `COMMIT_CLARIFICATION_DIGEST` and `COMMIT_RUN_SUMMARY` owe none, because a refused or wrong
  commit there is the outcome `not_committed`, which goes to the tick — and neither do
  `COMMIT_DOCS_DOCUMENT`, `CLOSE_DOCS_TARGET` and `FINISH_DOCS_LIST`, because a commit refused there
  skips the document or is logged: no such step's commit blocks the run; nor does
  `host/catalog_run.py` → `COMMIT_CATALOG_ENTRY`, because a refused commit leaves the entry open,
  nor that module's `COMMIT_CATALOG_SUMMARY`, because a refused commit is `not_committed`, which
  ends the walk;
  each owed edge is a binding edge to an interrupt binding resuming at the node itself, reported
  as check 12 reports, at `nodes.<id>.outcomes` when it is missing. Every other outcome of a
  function node that is a binding edge to an interrupt binding resumes at the node itself — one
  to `REVIEW_ASK_BINDING` at `ANSWER_NODE` instead, one to `host/fix_plan_graph.py` →
  `QUESTIONS_BINDING` at `WRITER_NODE`, and one to `host/ui_test_plan_dispatch.py` →
  `WRITER_ASK_BINDING` at `UI_TESTS_WRITER_NODE` — reported at
  `nodes.<id>.outcomes.<outcome>`. For `user_review_fix_planning`,
  `PUSH_QUESTION_LESSONS_NODE`'s `PUSHED_OUTCOME` edge binds `QUESTIONS_BINDING`, reported as the
  `questions_push` edge below is, and no other outcome of any node binds it, reported at
  `nodes.<id>.outcomes.<outcome>`. On a row whose generator has a `questions_origin`,
  `tests/entry_loop_graph.py` → `QUESTIONS_PUSH_NODE`'s `PUSHED_OUTCOME` edge binds
  `REVIEW_ASK_BINDING`, reported at `nodes.questions_push.outcomes.pushed`, at
  `nodes.questions_push.outcomes` when the edge is missing, and at `nodes` when the function
  node is; with `verdicts`, that one park covers the questions of both verdicts. The
  `FAILURE_OUTCOME` edge is check 12's alone, so a misrouted failure is reported once.
- 18 `gate-stops`, for `task_run_gates` and `user_review_run_gates` only: the `gates` function
  node's `host/run_gates.py` → `ROUND_CAP_OUTCOME` edge is a binding edge to a stop binding with
  the reason `round_cap`, reported at `nodes.gates.outcomes.round_cap` when it routes to a node,
  binds elsewhere or carries another reason, at `nodes.gates.outcomes` when the edge is missing,
  and at `nodes` when the function node is.
- 19 `limit-guards-implement`, for `user_review_fixes` and `user_review_interactive_test_fixes`
  only: `host/entry_loop.py` → `LIMIT_NODE` is a function node whose `function` is
  `CHECK_REVIEW_LIMIT`, reported at `nodes.limit.function`; it declares `WITHIN_OUTCOME` and
  `SPENT_OUTCOME`, reported at `nodes.limit.outcomes`; its `SPENT_OUTCOME` edge is a
  binding edge to a stop binding with the reason `cap`, reported at
  `nodes.limit.outcomes.spent`; and every route, resume and skip to
  `IMPLEMENT_NODE` leaves `LIMIT_NODE`, reported at `nodes.<id>.outcomes.<outcome>` or
  `nodes.<id>.skip[<i>].to`. A graph with no `LIMIT_NODE` function node, whose finding replaces
  every other of this check, or with no `IMPLEMENT_NODE` dispatch node is reported at `nodes`.
- 20 `fix-row-in-core`, for `user_review_fixes` and `user_review_interactive_test_fixes` only: the
  flow's row in `_FIX_ROWS` — `host/fix_item_row.py` → `fix_item_row(1)` against row `UR-A`,
  `<per_item_findings_root>` and `item_<K>/`, and `host/test_round_fixes.py` →
  `review_test_round_fix_row(1, 2)` against row `E.3`, `<qa_fix_findings_root>` and `item_<N>/`.
  Its `findings_folder`, written back, equals that placeholder's path in `FIX_ITEMS_CORE` →
  `## Setup` step 2 table followed by that item folder, reported at `rows.<flow>.findings_folder`;
  and its `review_first_line` is backticked in that row of the flow core's
  `## Substitution table`, reported at `rows.<flow>.review_first_line`. A table or row that yields
  nothing is a finding.
- 21 `update-tick`, for `user_review_ui_test_plan` only: `UI_TESTS_WRITER_NODE`'s `no_ui` edge and
  `COMMIT_UPDATE_NODE`'s `nothing` edge route to `TICK_NODE`, and `COMMIT_UPDATE_NODE`'s `redo`
  edge routes to `UI_TESTS_WRITER_NODE`, reported at `nodes.<id>.outcomes.<outcome>`, at
  `nodes.<id>.outcomes` when the edge is missing, and at `nodes` when the node is. A `redo` route
  increments the counter `redo`, reported at `nodes.commit_update.outcomes.redo.increment`, and
  its `onCap` is a stop binding with the reason `host/ui_test_plan_exits.py` →
  `PLAN_CHANGED_REASON`, reported at `nodes.commit_update.outcomes.redo.onCap`. That counter's
  `cap` is 2, reported at `counters.redo.cap`, or at `counters` when the counter is missing.
- 22 `round-hand-off`, for `user_review_run_gates` only: the `resolve` function node's
  `host/run_gates.py` → `FIX_OUTCOME` edge routes to `host/entry_loop.py` → `PICK_NODE`, reported
  at `nodes.resolve.outcomes.fix` for a binding or a route to any other node, at
  `nodes.resolve.outcomes` when the edge is missing, and at `nodes` when the function node is.
- 23 `missing-checklist-stops`, for `docs_catalog_setup` only: `check_checklist` is a function
  node, reported at `nodes` when it is not, whose `function` is `host/setup_functions.py` →
  `CHECK_DOCS_CHECKLIST`, reported at `nodes.check_checklist.function`; and its
  `MISSING_OUTCOME` edge is a binding edge to a stop binding with the reason `missing`, reported
  at `nodes.check_checklist.outcomes.missing`, or at `nodes.check_checklist.outcomes` when the
  edge is missing.
- 24 `tests-round-cap`, for `task_interactive_tests` and `user_review_interactive_tests` only:
  `host/test_round_functions.py` → `ROUND_CAP`, the number of failed rounds from which the user is
  asked, equals every value of `` `MAX_QA_ROUNDS = <N>` `` in the core's `### E.4 Re-test` and, for
  `user_review_interactive_tests`, in `FIX_ITEMS_CORE` →
  `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`, reported at
  `rows.<flow>.round_cap`; and the `resolve` function node's `ROUND_CAP_OUTCOME`
  edge is a binding edge to a stop binding with the reason `round_cap`, reported at
  `nodes.resolve.outcomes.round_cap`, at `nodes.resolve.outcomes` when the edge is missing, and at
  `nodes` when the function node is.

`phase_table_violations` returns check 15's findings, first for each engine of `host/phases.py`
→ `PHASE_TABLES` in key order and each row in table order, then for `SETUP_TABLES` the same way:

- 15 `phase-table`: the engine's block exists in `LEDGER_DOC` → `### 1.3 Templates`, reported at
  `tables.<engine>` — for `DOCS_ENGINE`, which has no ledger, its rows instead own no ledger id,
  each one reported at `tables.docs[<i>].entries[<j>]`; the row's `flow` is a key of
  `CORE_FOR_FLOW` and has a graph in the mapping passed in, reported at `tables.<engine>[<i>]`;
  each row entry is an id of the block and of no earlier row, reported at
  `tables.<engine>[<i>].entries[<j>]`; and every `RouteEdge.milestone` of the row's graph is one of
  the row's entries, reported at `tables.<engine>[<i>]`. Then, for
  each engine of `host/phases.py` → `SETUP_TABLES` in key order and each row in table order: the
  engine is a key of the phase tables, reported at `setup.<engine>`; the row's `flow` is a key of
  `CORE_FOR_FLOW` and has a graph in the mapping passed in, reported at `setup.<engine>[<i>]`;
  the row owns no ledger id, reported at `setup.<engine>[<i>].entries[<j>]`; and its graph
  routes no `RouteEdge.milestone`, reported at `setup.<engine>[<i>]`.

An owner document, section or phrase that yields nothing is a finding, never an empty pass.
Within a check, nodes come in key order, and a node's skip entries and outcomes in declaration
order.

This is the harness's own dev-time check, never shipped: it reads `plugin/instructions/…` by
repo-relative path, and the package an adopter receives under `<scriptsDir>/python/` has no
`plugin/` beside it. So the flow-to-core table is `CORE_FOR_FLOW`, held here and never in the
graph.

Deliberately not covered:
- Checks 1–3, 8, 9 and 13: they are `graphscene.static_violations`, run inside every `load_graph`.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import (
    BindingEdge,
    DispatchNode,
    FlowGraph,
    FunctionNode,
    InterruptBinding,
    RoundNode,
    RouteEdge,
    StopBinding,
    Violation,
)

from devscene_flow_host.host import entry_loop
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.catalog_run import CATALOG_FUNCTIONS
from devscene_flow_host.host.clarification_digest_step import (
    CLARIFICATION_DIGEST_FUNCTIONS,
    TICK_CLARIFICATION_DIGEST,
)
from devscene_flow_host.host.docs_phase_off import PHASE_OFF_OUTCOME
from devscene_flow_host.host.docs_survey_step import (
    DOCS_SURVEY_FUNCTIONS,
    SETTLE_DOCS_PHASE_OFF,
    TICK_DOCS_SURVEY,
)
from devscene_flow_host.host.entry_loop import (
    ANSWER_NODE,
    CHECK_REVIEW_LIMIT,
    COMMIT_ENTRY,
    COMMIT_QUESTIONS,
    COMMIT_REVIEW,
    FLIP_META_ENTRY,
    FLIP_ROW_ENTRY,
    GENERATE_NODE,
    ITERATION_COUNTER,
    LIMIT_NODE,
    META_NODE,
    PICK_NODE,
    REVIEW_ASK_BINDING,
    REVIEW_NODE,
    REVISE_NODE,
    SPENT_OUTCOME,
    WITHIN_OUTCOME,
    LoopRow,
    ReviewGenerator,
)
from devscene_flow_host.host.fix_item_row import FIX_ITEMS_FLOW, fix_item_row
from devscene_flow_host.host.fix_loop import IMPLEMENT_NODE
from devscene_flow_host.host.fix_plan_functions import (
    COMMIT_FIX_PLAN,
    COMMIT_FIX_PLAN_DRAFT,
    COMMIT_FIX_PLAN_ROUND,
    COMMIT_LESSONS,
    FIX_PLAN_FUNCTIONS,
)
from devscene_flow_host.host.fix_plan_graph import (
    FIX_PLANNING_FLOW,
    PUSH_QUESTION_LESSONS_NODE,
    QUESTIONS_BINDING,
    REVIEW_ROUND_PLACEHOLDER,
    WRITER_NODE,
)
from devscene_flow_host.host.gates_dispatch import ARCH_NODE
from devscene_flow_host.host.interactive_tests_flow import (
    INTERACTIVE_TESTS_FLOW,
    REVIEW_INTERACTIVE_TESTS_FLOW,
)
from devscene_flow_host.host.loop_prompts import (
    BRANCH_TOKEN,
    DEFAULT_BRANCH_TOKEN,
    IMPLEMENTER_AGENT,
    META_REVIEW_INDEX_TOKEN,
    REVIEWER_AGENT,
)
from devscene_flow_host.host.loop_rows import (
    ARCHITECTURE_REVIEW_FLOW,
    BRANCH_REVIEW_FLOW,
    IMPLEMENTATION_FLOW,
    LOOP_ROWS,
    PARITY_REVIEW_FLOW,
    SKEPTIC_REVIEW_FLOW,
)
from devscene_flow_host.host.observations_step import OBSERVATIONS_FUNCTIONS, TICK_OBSERVATIONS
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES, Phase
from devscene_flow_host.host.planning_functions import (
    COMMIT_PLAN_ROUND,
    COMMIT_TASK_PLAN,
    COMMIT_UI_TEST_PLAN,
    FLIP_LEDGER,
    FUNCTIONS,
    LANDED_WRONG_OUTCOME,
    PUSH_BRANCH,
    PUSH_HELD_OUTCOME,
    PUSHED_OUTCOME,
)
from devscene_flow_host.host.review_complete_flow import REVIEW_COMPLETE_FLOW
from devscene_flow_host.host.review_digest_flow import REVIEW_DIGEST_FLOW
from devscene_flow_host.host.review_docs_flow import REVIEW_DOCS_FLOW
from devscene_flow_host.host.review_observations_flow import REVIEW_OBSERVATIONS_FLOW
from devscene_flow_host.host.review_statistics_flow import REVIEW_STATISTICS_FLOW
from devscene_flow_host.host.run_complete_step import RUN_COMPLETE_FUNCTIONS, TICK_RUN_COMPLETE
from devscene_flow_host.host.run_gates import (
    COMMIT_TEST_FIX_PLAN,
    FIX_OUTCOME,
    ROUND_CAP_OUTCOME,
    RUN_GATES_FUNCTIONS,
)
from devscene_flow_host.host.setup_functions import (
    CHECK_DOCS_CHECKLIST,
    CHECK_REVIEW_FILE,
    CHECK_TASK_PROMPT,
    CHECK_TREE,
    COMMIT_LEDGER,
    MISSING_OUTCOME,
    MODIFIED_OUTCOME,
    SETUP_FUNCTIONS,
)
from devscene_flow_host.host.statistics_step import STATISTICS_FUNCTIONS, TICK_STATISTICS
from devscene_flow_host.host.test_round_fixes import (
    REVIEW_TEST_ROUND_FIXES_FLOW,
    TEST_ROUND_FIXES_FLOW,
    review_test_round_fix_row,
)
from devscene_flow_host.host.test_round_functions import (
    COMMIT_TEST_FINDINGS,
    COMMIT_TEST_PASS,
    ROUND_CAP,
    TEST_ROUND_FUNCTIONS,
    TICK_INTERACTIVE_TESTS,
)
from devscene_flow_host.host.test_round_functions import (
    ROUND_CAP_OUTCOME as TESTS_ROUND_CAP_OUTCOME,
)
from devscene_flow_host.host.ui_test_plan_dispatch import (
    NO_UI_OUTCOME,
    UI_TEST_PLAN_FLOW,
    UI_TESTS_WRITER_NODE,
    WRITER_ASK_BINDING,
)
from devscene_flow_host.host.ui_test_plan_exits import PLAN_CHANGED_REASON
from devscene_flow_host.host.ui_test_plan_run import COMMIT_UPDATE_NODE, TICK_NODE
from devscene_flow_host.host.ui_test_plan_step import (
    COMMIT_UI_TEST_QUESTIONS,
    COMMIT_UI_TEST_UPDATE,
    NOTHING_OUTCOME,
    REDO_OUTCOME,
    TICK_UI_TEST_UPDATE,
    UI_TEST_PLAN_FUNCTIONS,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import DOCS_ENGINE
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks
from entry_loop_graph import QUESTIONS_PUSH_NODE

LEDGER_DOC: Final = "plugin/instructions/autonomous_pause_and_ledger.md"
RUN_GATES_FLOW: Final = "task_run_gates"
REVIEW_RUN_GATES_FLOW: Final = "user_review_run_gates"
# Each Run gates flow's fix-loop dispatch nodes and the agent each dispatches; check 10 skips them.
_FIX_LOOP_DISPATCHES: Final[Mapping[str, tuple[tuple[str, str], ...]]] = MappingProxyType(
    {
        RUN_GATES_FLOW: ((IMPLEMENT_NODE, IMPLEMENTER_AGENT),),
        REVIEW_RUN_GATES_FLOW: (
            (IMPLEMENT_NODE, IMPLEMENTER_AGENT),
            (REVIEW_NODE, REVIEWER_AGENT),
        ),
    }
)
DOCS_SURVEY_FLOW: Final = "task_docs_survey"
STATISTICS_FLOW: Final = "task_branch_statistics"
OBSERVATIONS_FLOW: Final = "task_improvement_observations"
CLARIFICATION_DIGEST_FLOW: Final = "task_clarification_digest"
RUN_COMPLETE_FLOW: Final = "task_run_complete"
DOCS_CATALOG_SETUP_FLOW: Final = "docs_catalog_setup"
DOCS_CATALOG_DOCUMENTS_FLOW: Final = "docs_catalog_documents"
CORE_FOR_FLOW: Final[Mapping[str, str]] = MappingProxyType(
    {
        "task_plan_writing": "plugin/instructions/task_plan_writing_instructions_core.md",
        # The setup graph moves this command's session-start steps 1–4.
        "task_setup": "plugin/commands/branch-start-plan-autonomous.md",
        # This command is the flow's entry and holds none of the graph's steps.
        "user_review_setup": "plugin/commands/branch-start-user-review-fix-autonomous.md",
        DOCS_CATALOG_SETUP_FLOW: "plugin/commands/branch-start-docs-autonomous.md",
        DOCS_CATALOG_DOCUMENTS_FLOW: (
            "plugin/instructions/docs_orchestration_instructions_autonomous.md"
        ),
        FIX_PLANNING_FLOW: "plugin/instructions/user_review_fix_plan_writing_instructions_core.md",
        FIX_ITEMS_FLOW: "plugin/instructions/unit_loop_core.md",
        UI_TEST_PLAN_FLOW: "plugin/instructions/user_review_fixes_instructions_core.md",
        IMPLEMENTATION_FLOW: "plugin/instructions/unit_loop_core.md",
        PARITY_REVIEW_FLOW: "plugin/instructions/unit_loop_core.md",
        ARCHITECTURE_REVIEW_FLOW: "plugin/instructions/unit_loop_core.md",
        BRANCH_REVIEW_FLOW: "plugin/instructions/unit_loop_core.md",
        SKEPTIC_REVIEW_FLOW: "plugin/instructions/unit_loop_core.md",
        INTERACTIVE_TESTS_FLOW: "plugin/instructions/plan_orchestration_instructions_core.md",
        # The user-review core runs this core's Phase E verbatim.
        REVIEW_INTERACTIVE_TESTS_FLOW: (
            "plugin/instructions/plan_orchestration_instructions_core.md"
        ),
        TEST_ROUND_FIXES_FLOW: "plugin/instructions/unit_loop_core.md",
        REVIEW_TEST_ROUND_FIXES_FLOW: "plugin/instructions/unit_loop_core.md",
        RUN_GATES_FLOW: "plugin/instructions/plan_orchestration_instructions_core.md",
        # The user-review core runs this core's Phase G verbatim.
        REVIEW_RUN_GATES_FLOW: "plugin/instructions/plan_orchestration_instructions_core.md",
        DOCS_SURVEY_FLOW: "plugin/instructions/docs_phase_instructions.md",
        REVIEW_DOCS_FLOW: "plugin/instructions/docs_phase_instructions.md",
        STATISTICS_FLOW: "plugin/instructions/plan_orchestration_instructions_core.md",
        REVIEW_STATISTICS_FLOW: "plugin/instructions/user_review_fixes_instructions_core.md",
        OBSERVATIONS_FLOW: LEDGER_DOC,
        REVIEW_OBSERVATIONS_FLOW: LEDGER_DOC,
        CLARIFICATION_DIGEST_FLOW: LEDGER_DOC,
        REVIEW_DIGEST_FLOW: LEDGER_DOC,
        RUN_COMPLETE_FLOW: LEDGER_DOC,
        REVIEW_COMPLETE_FLOW: LEDGER_DOC,
    }
)
# Flows whose dispatch prompts are built by `LoopPromptBuilder`, never cut from the core — a
# generator row's `GENERATE_NODE` excepted.
LOOP_FLOWS: Final = frozenset(
    {
        FIX_ITEMS_FLOW,
        IMPLEMENTATION_FLOW,
        PARITY_REVIEW_FLOW,
        ARCHITECTURE_REVIEW_FLOW,
        BRANCH_REVIEW_FLOW,
        SKEPTIC_REVIEW_FLOW,
        TEST_ROUND_FIXES_FLOW,
        REVIEW_TEST_ROUND_FIXES_FLOW,
    }
)
# The core whose `## Setup` step 2 table a review row's generator tokens restate.
GENERATOR_CORE: Final = "plugin/instructions/plan_orchestration_instructions_core.md"
# The core whose `## Setup` step 2 table the placeholders of row `UR-A` and, in a user-review round,
# of row `E.3` resolve from, and which states how many rounds of a user-review round's interactive
# tests may fail.
FIX_ITEMS_CORE: Final = "plugin/instructions/user_review_fixes_instructions_core.md"
# The shared modules a flow's dispatch nodes may cut their prompt from besides the flow core.
PROMPT_SOURCE_DOCUMENTS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        "task_setup": ("plugin/instructions/prompt_injection_screen.md",),
        "user_review_setup": ("plugin/instructions/prompt_injection_screen.md",),
        DOCS_CATALOG_SETUP_FLOW: ("plugin/instructions/prompt_injection_screen.md",),
        PARITY_REVIEW_FLOW: (GENERATOR_CORE,),
        ARCHITECTURE_REVIEW_FLOW: (GENERATOR_CORE,),
        BRANCH_REVIEW_FLOW: (GENERATOR_CORE,),
        SKEPTIC_REVIEW_FLOW: (GENERATOR_CORE,),
    }
)
_FUNCTION_TABLES: Final[Mapping[str, Mapping[str, str]]] = MappingProxyType(
    {
        "task_plan_writing": FUNCTIONS,
        "task_setup": SETUP_FUNCTIONS,
        "user_review_setup": SETUP_FUNCTIONS,
        DOCS_CATALOG_SETUP_FLOW: SETUP_FUNCTIONS,
        DOCS_CATALOG_DOCUMENTS_FLOW: CATALOG_FUNCTIONS,
        FIX_PLANNING_FLOW: FIX_PLAN_FUNCTIONS,
        FIX_ITEMS_FLOW: entry_loop.FUNCTIONS,
        UI_TEST_PLAN_FLOW: UI_TEST_PLAN_FUNCTIONS,
        IMPLEMENTATION_FLOW: entry_loop.FUNCTIONS,
        PARITY_REVIEW_FLOW: entry_loop.FUNCTIONS,
        ARCHITECTURE_REVIEW_FLOW: entry_loop.FUNCTIONS,
        BRANCH_REVIEW_FLOW: entry_loop.FUNCTIONS,
        SKEPTIC_REVIEW_FLOW: entry_loop.FUNCTIONS,
        INTERACTIVE_TESTS_FLOW: TEST_ROUND_FUNCTIONS,
        REVIEW_INTERACTIVE_TESTS_FLOW: TEST_ROUND_FUNCTIONS,
        TEST_ROUND_FIXES_FLOW: entry_loop.FUNCTIONS,
        REVIEW_TEST_ROUND_FIXES_FLOW: entry_loop.FUNCTIONS,
        RUN_GATES_FLOW: RUN_GATES_FUNCTIONS,
        REVIEW_RUN_GATES_FLOW: RUN_GATES_FUNCTIONS,
        DOCS_SURVEY_FLOW: DOCS_SURVEY_FUNCTIONS,
        REVIEW_DOCS_FLOW: DOCS_SURVEY_FUNCTIONS,
        STATISTICS_FLOW: STATISTICS_FUNCTIONS,
        REVIEW_STATISTICS_FLOW: STATISTICS_FUNCTIONS,
        OBSERVATIONS_FLOW: OBSERVATIONS_FUNCTIONS,
        REVIEW_OBSERVATIONS_FLOW: OBSERVATIONS_FUNCTIONS,
        CLARIFICATION_DIGEST_FLOW: CLARIFICATION_DIGEST_FUNCTIONS,
        REVIEW_DIGEST_FLOW: CLARIFICATION_DIGEST_FUNCTIONS,
        RUN_COMPLETE_FLOW: RUN_COMPLETE_FUNCTIONS,
        REVIEW_COMPLETE_FLOW: RUN_COMPLETE_FUNCTIONS,
    }
)

_TEMPLATES_HEADING: Final = "### 1.3 Templates"
_TASK_ENGINE: Final = "**Task engine**"
_USER_REVIEW_ENGINE: Final = "**User-review engine**"
_LEDGER_ENTRY: Final = re.compile(r"^- \[ \] ([A-Za-z0-9.]+)\.\s")
_AFTER_TEMPLATES: Final = "An existing ledger may hold lines"
# Each engine's template block: how the line opening it and the line ending it start.
_ENGINE_BLOCKS: Final[Mapping[str, tuple[str, str]]] = MappingProxyType(
    {
        "task": (_TASK_ENGINE, _USER_REVIEW_ENGINE),
        "user_review": (_USER_REVIEW_ENGINE, _AFTER_TEMPLATES),
    }
)
_SETUP_HEADING: Final = "## Setup (once per session)"
_PATHS_STEP: Final = "2. **Paths.**"
_GENERATOR_PATHS_STEP: Final = "2. **Establish file paths.**"
_NEXT_STEP: Final = "3. "
_SETUP_ROW: Final = re.compile(r"^\s*\| `<([a-z_]+)>` \| `([^`]*)` \|")
# A placeholder the prompt builder may render; any other `<…>`, such as `<N>`, stays literal.
_TOKEN: Final = re.compile(r"<([a-z_]+)>")
_LOOP_HEADING: Final = "## Loop"
_SAFETY_HEADING: Final = "## Safety contract — applies before EVERY Agent dispatch"
_HALT_PHRASE: Final = "Halted: exceeded MAX_TOTAL_DISPATCHES"
_REVIEW_STEP_HEADING: Final = "### Per-unit review step"
_META_CAP: Final = re.compile(r"`>= [0-9]+`")
_BACKTICKED: Final = re.compile(r"`[^`]*`")
_COUNTER: Final = "iteration"
_GATES_NODE: Final = "gates"
_RESOLVE_NODE: Final = "resolve"
_ROUND_CAP_REASON: Final = "round_cap"
_RETEST_HEADING: Final = "### E.4 Re-test"
_ROUND_TESTS_HEADING: Final = "### QA.1+ Run the QA loop (Phase E, E.0–E.4)"
_QA_ROUNDS: Final = re.compile(r"`MAX_QA_ROUNDS = ([0-9]+)`")
_SPENT_REASON: Final = "cap"
_CHECKLIST_NODE: Final = "check_checklist"
_NO_CHECKLIST_REASON: Final = "missing"
_ROWS_HEADING: Final = "## Substitution table"
# Above 1: test round 1's folder carries no suffix to compare with the table's `_<round>`.
_COMPARED_TEST_ROUND: Final = 2
_PLUGIN_DIRECTORY: Final = "plugin"
_OWED_PARK: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        COMMIT_PLAN_ROUND: (LANDED_WRONG_OUTCOME,),
        FLIP_LEDGER: (LANDED_WRONG_OUTCOME,),
        COMMIT_UI_TEST_PLAN: (LANDED_WRONG_OUTCOME,),
        COMMIT_TASK_PLAN: (LANDED_WRONG_OUTCOME,),
        PUSH_BRANCH: (PUSH_HELD_OUTCOME,),
        CHECK_TASK_PROMPT: (MISSING_OUTCOME,),
        CHECK_REVIEW_FILE: (MISSING_OUTCOME,),
        CHECK_TREE: (MODIFIED_OUTCOME,),
        COMMIT_LEDGER: (LANDED_WRONG_OUTCOME,),
        COMMIT_ENTRY: (LANDED_WRONG_OUTCOME,),
        FLIP_ROW_ENTRY: (LANDED_WRONG_OUTCOME,),
        COMMIT_REVIEW: (LANDED_WRONG_OUTCOME,),
        COMMIT_QUESTIONS: (LANDED_WRONG_OUTCOME,),
        FLIP_META_ENTRY: (LANDED_WRONG_OUTCOME,),
        COMMIT_TEST_FIX_PLAN: (LANDED_WRONG_OUTCOME,),
        COMMIT_TEST_PASS: (LANDED_WRONG_OUTCOME,),
        COMMIT_TEST_FINDINGS: (LANDED_WRONG_OUTCOME,),
        TICK_INTERACTIVE_TESTS: (LANDED_WRONG_OUTCOME,),
        TICK_DOCS_SURVEY: (LANDED_WRONG_OUTCOME,),
        SETTLE_DOCS_PHASE_OFF: (PHASE_OFF_OUTCOME, LANDED_WRONG_OUTCOME),
        TICK_STATISTICS: (LANDED_WRONG_OUTCOME,),
        TICK_OBSERVATIONS: (LANDED_WRONG_OUTCOME,),
        TICK_CLARIFICATION_DIGEST: (LANDED_WRONG_OUTCOME,),
        TICK_RUN_COMPLETE: (LANDED_WRONG_OUTCOME,),
        COMMIT_LESSONS: (LANDED_WRONG_OUTCOME,),
        COMMIT_FIX_PLAN_DRAFT: (LANDED_WRONG_OUTCOME,),
        COMMIT_FIX_PLAN_ROUND: (LANDED_WRONG_OUTCOME,),
        COMMIT_FIX_PLAN: (LANDED_WRONG_OUTCOME,),
        COMMIT_UI_TEST_UPDATE: (LANDED_WRONG_OUTCOME,),
        COMMIT_UI_TEST_QUESTIONS: (LANDED_WRONG_OUTCOME,),
        TICK_UI_TEST_UPDATE: (LANDED_WRONG_OUTCOME,),
    }
)
# The bindings whose park resumes at a fixed node rather than at the parked one.
_ASK_RESUMES: Final[Mapping[str, str]] = MappingProxyType(
    {
        REVIEW_ASK_BINDING: ANSWER_NODE,
        QUESTIONS_BINDING: WRITER_NODE,
        WRITER_ASK_BINDING: UI_TESTS_WRITER_NODE,
    }
)
# The UI-test plan update's routes: node, then each outcome and the node it leads to.
_UPDATE_ROUTES: Final[tuple[tuple[str, tuple[tuple[str, str], ...]], ...]] = (
    (UI_TESTS_WRITER_NODE, ((NO_UI_OUTCOME, TICK_NODE),)),
    (
        COMMIT_UPDATE_NODE,
        ((NOTHING_OUTCOME, TICK_NODE), (REDO_OUTCOME, UI_TESTS_WRITER_NODE)),
    ),
)
_UPDATE_COUNTER: Final = "redo"
_UPDATE_CAP: Final = 2
_BLOCK_FOLDER: Final = re.compile(r"^findings_folder: (.+)$", re.MULTILINE)
_STATED_NOTE: Final = re.compile(r"`<revision_note>` is `([^`]+)`")
_FIX_ROUND_CAP: Final = re.compile(r"`fix_round − cap_base` has reached ([0-9]+)")
_FULL_WHILE: Final = re.compile(r"`full` while `fix_round − cap_base < ([0-9]+)`")


# Label, source text, pattern.
_ANCHORS: Final[tuple[tuple[str, str, re.Pattern[str]], ...]] = (
    ("## Safety contract step 2 `<N>-revision caps`", "halt", re.compile(r"[0-9]+-revision caps")),
)
_LOOP_ANCHORS: Final[tuple[tuple[str, str, re.Pattern[str]], ...]] = (
    (
        "### Per-unit review step `iteration >= <N>`",
        "review",
        re.compile(r"`iteration >= [0-9]+`"),
    ),
)


def _read(repo_root: Path, relative: str) -> list[str]:
    """A missing document reads as empty, so its check refuses rather than passes."""
    try:
        return (repo_root / relative).read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []


def _between(lines: list[str], start: str, stop: str) -> list[str]:
    """The lines after the first line starting with `start`, up to the next starting with `stop`."""
    found: list[str] = []
    on = False
    for line in lines:
        if not on:
            on = line.startswith(start)
            continue
        if line.startswith(stop):
            break
        found.append(line)
    return found


def _setup_table(core_lines: list[str], step: str) -> list[str]:
    """The lines of the core's `## Setup` step opening with `step`, up to step 3."""
    return _between(_between(core_lines, _SETUP_HEADING, "## "), step, _NEXT_STEP)


def _setup_paths(core_lines: list[str]) -> dict[str, str]:
    """Each placeholder of the core's `## Setup` step 2 table to its backticked `Path` cell."""
    return {
        m.group(1): m.group(2)
        for line in _setup_table(core_lines, _GENERATOR_PATHS_STEP)
        if (m := _SETUP_ROW.match(line))
    }


def _written_back(template: str) -> str:
    return (
        template.replace("{state_dir}", "<state_dir>")
        .replace("{branch}", "<branch>")
        .replace("{round}", "<iteration>")
    )


def _template_ids(repo_root: Path, engine: str) -> list[str]:
    """An engine with no `_ENGINE_BLOCKS` row reads as no ids, so its check refuses."""
    block = _ENGINE_BLOCKS.get(engine)
    if block is None:
        return []
    templates = _between(_read(repo_root, LEDGER_DOC), _TEMPLATES_HEADING, "### ")
    section = _between(templates, *block)
    return [m.group(1) for line in section if (m := _LEDGER_ENTRY.match(line))]


def _ledger_violations(graph: FlowGraph, repo_root: Path) -> list[Violation]:
    ids = set(_template_ids(repo_root, "task"))
    if not ids:
        return [
            Violation(
                "",
                f"ledger-id-known: {LEDGER_DOC} yields no task-engine ledger ids; "
                "refusing to pass without them",
            )
        ]
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if isinstance(node, (DispatchNode, RoundNode)):
            for outcome, edge in node.outcomes.items():
                if isinstance(edge, RouteEdge) and edge.milestone is not None:
                    if edge.milestone not in ids:
                        found.append(
                            Violation(
                                f"nodes.{node_id}.outcomes.{outcome}.milestone",
                                f"ledger-id-known: ledger '{edge.milestone}' is not a task-engine "
                                f"entry of {LEDGER_DOC}",
                            )
                        )
    return found


def _findings_folder_violations(
    graph: FlowGraph, core: str, core_lines: list[str]
) -> list[Violation]:
    """With no backticked path in the table, the refusal replaces every table comparison; the
    `## Loop` comparison still runs."""
    table = "\n".join(_setup_table(core_lines, _PATHS_STEP))
    loop = "\n".join(_between(core_lines, _LOOP_HEADING, "## "))
    has_table = _BACKTICKED.search(table) is not None
    found: list[Violation] = []
    if not has_table:
        found.append(
            Violation(
                "",
                f"findings-folder-in-core: {core} ## Setup step 2 table yields no backticked "
                "path; refusing to pass without it",
            )
        )
    else:
        for node_id, node in graph.nodes.items():
            if isinstance(node, DispatchNode) and node.findings_folder is not None:
                folder = _written_back(node.findings_folder)
                if f"`{folder}`" not in table:
                    found.append(
                        Violation(
                            f"nodes.{node_id}.findingsFolder",
                            f"findings-folder-in-core: findingsFolder '{folder}' is not in "
                            f"{core} ## Setup step 2 table",
                        )
                    )
    for node_id, node in graph.nodes.items():
        if not isinstance(node, RoundNode) or node.revision_note is None:
            continue
        template = graph.paths.get(node.revision_note)
        if template is None:
            continue
        note = _written_back(template)
        directory = note.rsplit("/", 1)[0] + "/"
        if has_table and f"`{directory}`" not in table:
            found.append(
                Violation(
                    f"nodes.{node_id}.revisionNote",
                    f"findings-folder-in-core: revision note '{directory}' is not in "
                    f"{core} ## Setup step 2 table",
                )
            )
        if note not in loop:
            found.append(
                Violation(
                    f"nodes.{node_id}.revisionNote",
                    f"findings-folder-in-core: revision note '{note}' is not in {core} ## Loop",
                )
            )
    return found


def _fix_plan_written_back(template: str) -> str:
    """The fix-planning core names the user-review round `<N>`, the review round `<fix_round>`."""
    return _written_back(
        template.replace(REVIEW_ROUND_PLACEHOLDER, "<N>").replace("{round}", "<fix_round>")
    )


def _fix_plan_folder_violations(
    graph: FlowGraph, core: str, core_lines: list[str], repo_root: Path
) -> list[Violation]:
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, DispatchNode) or node.findings_folder is None:
            continue
        cut = _cut_block(graph, node_id, repo_root)
        if cut is None:
            continue
        heading, block = cut
        at = f"nodes.{node_id}.findingsFolder"
        folder = _fix_plan_written_back(node.findings_folder)
        stated = _BLOCK_FOLDER.findall(block)
        if not stated:
            found.append(
                Violation(
                    at,
                    f"findings-folder-in-core: the block '{heading}' cuts yields no"
                    " `findings_folder:` line; refusing to pass without it",
                )
            )
        for value in stated:
            if value != folder:
                found.append(
                    Violation(
                        at,
                        f"findings-folder-in-core: findingsFolder is '{folder}', the block"
                        f" '{heading}' cuts states '{value}'",
                    )
                )
    notes = _STATED_NOTE.findall("\n".join(core_lines))
    if not notes:
        found.append(
            Violation(
                "",
                f"findings-folder-in-core: {core} yields no `<revision_note>` path;"
                " refusing to pass without it",
            )
        )
    for node_id, node in graph.nodes.items():
        if not isinstance(node, RoundNode) or node.revision_note is None:
            continue
        template = graph.paths.get(node.revision_note)
        if template is None:
            continue
        note = _fix_plan_written_back(template)
        for value in notes:
            if value != note:
                found.append(
                    Violation(
                        f"nodes.{node_id}.revisionNote",
                        f"findings-folder-in-core: revision note is '{note}', {core} states"
                        f" '{value}'",
                    )
                )
    return found


def _fix_plan_cap_violations(
    graph: FlowGraph, core: str, core_lines: list[str], cap: int
) -> list[Violation]:
    text = "\n".join(core_lines)
    cap_label = "`fix_round − cap_base` has reached <n>"
    full_label = "`full` while `fix_round − cap_base < <n>`"
    caps = _FIX_ROUND_CAP.findall(text)
    fulls = _FULL_WHILE.findall(text)
    found = [
        Violation(
            "",
            f"cap-matches-core: {label} yields no value in {core}; refusing to pass without it",
        )
        for label, values in ((cap_label, caps), (full_label, fulls))
        if not values
    ]
    found.extend(
        Violation(
            f"counters.{_COUNTER}.cap",
            f"cap-matches-core: graph cap {cap}, core states {value} at {cap_label}",
        )
        for value in caps
        if int(value) != cap
    )
    found.extend(
        Violation(
            f"nodes.{node_id}.convergingFrom",
            f"cap-matches-core: graph convergingFrom {node.converging_from}, core states {value}"
            f" at {full_label}",
        )
        for node_id, node in graph.nodes.items()
        if isinstance(node, RoundNode) and node.writer is not None
        for value in fulls
        if int(value) != node.converging_from
    )
    return found


def _cap_violations(
    graph: FlowGraph,
    core: str,
    core_lines: list[str],
    repo_root: Path,
    generator: ReviewGenerator | None,
) -> list[Violation]:
    """On a generator with a `meta`, the meta-review loop's clause reads the document its meta
    node cuts, never the flow core, `unit_loop_core.md`, which carries no meta-review step."""
    counter = graph.counters.get(_COUNTER)
    if counter is None:
        return [Violation("counters", "cap-matches-core: graph has no counters.iteration")]
    if graph.flow in (RUN_GATES_FLOW, REVIEW_RUN_GATES_FLOW):
        return _heading_cap_violations(graph, ARCH_NODE, counter.cap, repo_root)
    if graph.flow == FIX_PLANNING_FLOW:
        return _fix_plan_cap_violations(graph, core, core_lines, counter.cap)
    if graph.flow in LOOP_FLOWS:
        anchors = _LOOP_ANCHORS
        sources = {"review": "\n".join(_between(core_lines, _REVIEW_STEP_HEADING, "### "))}
    else:
        anchors = _ANCHORS
        safety = _between(core_lines, _SAFETY_HEADING, "## ")
        sources = {"halt": "\n".join(line for line in safety if _HALT_PHRASE in line)}
    found: list[Violation] = []
    for label, source, pattern in anchors:
        values = [re.sub(r"[^0-9]", "", m) for m in pattern.findall(sources[source])]
        if not values:
            found.append(
                Violation(
                    "",
                    f"cap-matches-core: {label} yields no value in {core}; "
                    "refusing to pass without it",
                )
            )
        for value in values:
            if int(value) != counter.cap:
                found.append(
                    Violation(
                        "counters.iteration.cap",
                        f"cap-matches-core: graph cap {counter.cap}, core states {value} "
                        f"at {label}",
                    )
                )
    if generator is not None and generator.meta is not None:
        found.extend(_heading_cap_violations(graph, META_NODE, counter.cap, repo_root))
    return found


def _heading_cap_violations(
    graph: FlowGraph, node_id: str, cap: int, repo_root: Path
) -> list[Violation]:
    """The cap is read under the `### ` heading `node_id`'s `promptSource` names, in the document
    it names, up to the next `### `."""
    node = graph.nodes.get(node_id)
    source = None
    if isinstance(node, DispatchNode) and node.prompt_source is not None:
        try:
            source = parse_prompt_source(node.prompt_source)
        except ValueError:
            source = None
    if source is None:
        return [
            Violation(
                "",
                f"cap-matches-core: node '{node_id}' promptSource `>= <N>` yields no value;"
                " refusing to pass without it",
            )
        ]
    document = f"{_PLUGIN_DIRECTORY}/{source.document}"
    label = f"{source.heading} `>= <N>`"
    meta_step = "\n".join(_between(_read(repo_root, document), source.heading, "### "))
    values = [re.sub(r"[^0-9]", "", m) for m in _META_CAP.findall(meta_step)]
    if not values:
        return [
            Violation(
                "",
                f"cap-matches-core: {label} yields no value in {document};"
                " refusing to pass without it",
            )
        ]
    return [
        Violation(
            f"counters.{ITERATION_COUNTER}.cap",
            f"cap-matches-core: graph cap {cap}, {document} states {value} at {label}",
        )
        for value in values
        if int(value) != cap
    ]


def _prompt_source_violations(
    graph: FlowGraph, core: str, repo_root: Path, *, only: frozenset[str] | None = None
) -> list[Violation]:
    """With `only`, the nodes of those ids alone are checked."""
    plugin_dir = repo_root / _PLUGIN_DIRECTORY
    accepted = {core, *PROMPT_SOURCE_DOCUMENTS.get(graph.flow, ())}
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, DispatchNode) or (only is not None and node_id not in only):
            continue
        path = f"nodes.{node_id}.promptSource"
        if node.prompt_source is None:
            found.append(
                Violation(
                    path,
                    f"prompt-source-in-core: dispatch node '{node_id}' declares no promptSource",
                )
            )
            continue
        try:
            source = parse_prompt_source(node.prompt_source)
        except ValueError as error:
            found.append(Violation(path, f"prompt-source-in-core: {error}"))
            continue
        document = f"{_PLUGIN_DIRECTORY}/{source.document}"
        if document not in accepted:
            found.append(
                Violation(path, f"prompt-source-in-core: '{source.document}' is not {core}")
            )
            continue
        try:
            blocks = read_prompt_blocks(plugin_dir, source)
        except RecordError as error:
            found.append(Violation(path, f"prompt-source-in-core: {error}"))
            continue
        declared = len(node.prompts) if node.prompts is not None else 1
        if len(blocks) != declared:
            found.append(
                Violation(
                    path,
                    f"prompt-source-in-core: '{source.heading}' carries {len(blocks)} fenced"
                    f" block(s) in {document}, node '{node_id}' declares {declared} prompt(s)",
                )
            )
    return found


def _sourced_nodes(generator: ReviewGenerator | None) -> dict[str, tuple[str, str]]:
    """A generator row's dispatch nodes whose prompt is cut from the core: node id to the agent
    and the role a finding names."""
    if generator is None:
        return {}
    nodes = {GENERATE_NODE: (generator.agent, "generator")}
    if generator.meta is not None:
        nodes[META_NODE] = (generator.meta.agent, "meta-review")
    return nodes


def _templated_nodes(generator: ReviewGenerator | None) -> tuple[str, ...]:
    """A meta-reviewed generator's dispatch nodes whose prompt `host/loop_templates/` builds."""
    if generator is None or generator.meta is None:
        return ()
    return (ANSWER_NODE, REVISE_NODE)


def _loop_dispatch_violations(
    graph: FlowGraph, generator: ReviewGenerator | None
) -> list[Violation]:
    sourced = _sourced_nodes(generator)
    templated = _templated_nodes(generator)
    found: list[Violation] = []
    for node_id in (*sourced, *templated):
        if not isinstance(graph.nodes.get(node_id), DispatchNode):
            found.append(
                Violation(
                    "nodes",
                    f"loop-dispatch: flow '{graph.flow}' has a generator row and no"
                    f" '{node_id}' dispatch node",
                )
            )
    for node_id, node in graph.nodes.items():
        if not isinstance(node, DispatchNode):
            continue
        if node_id in sourced:
            agent, role = sourced[node_id]
            if node.agent != agent:
                found.append(
                    Violation(
                        f"nodes.{node_id}.agent",
                        f"loop-dispatch: dispatch node '{node_id}' dispatches '{node.agent}',"
                        f" not the {role}'s '{agent}'",
                    )
                )
            if node.prompt_source is None:
                found.append(
                    Violation(
                        f"nodes.{node_id}.promptSource",
                        f"loop-dispatch: dispatch node '{node_id}' declares no promptSource;"
                        f" a {role}'s prompt is cut from its core",
                    )
                )
            continue
        if generator is not None and node_id in templated:
            if node.agent != generator.agent:
                found.append(
                    Violation(
                        f"nodes.{node_id}.agent",
                        f"loop-dispatch: dispatch node '{node_id}' dispatches '{node.agent}',"
                        f" not the generator's '{generator.agent}'",
                    )
                )
            if node.prompt_source is not None:
                found.append(
                    Violation(
                        f"nodes.{node_id}.promptSource",
                        f"loop-dispatch: dispatch node '{node_id}' declares promptSource"
                        f" '{node.prompt_source}'; a generator's revision and answer prompts"
                        " are host/loop_templates/'s",
                    )
                )
            continue
        if node.agent not in (IMPLEMENTER_AGENT, REVIEWER_AGENT):
            found.append(
                Violation(
                    f"nodes.{node_id}.agent",
                    f"loop-dispatch: dispatch node '{node_id}' dispatches '{node.agent}', which is"
                    f" neither '{IMPLEMENTER_AGENT}' nor '{REVIEWER_AGENT}'",
                )
            )
        if node.prompt_source is not None:
            found.append(
                Violation(
                    f"nodes.{node_id}.promptSource",
                    f"loop-dispatch: dispatch node '{node_id}' declares promptSource"
                    f" '{node.prompt_source}'; a loop flow's prompts are host/loop_templates/'s",
                )
            )
    return found


def _fix_loop_dispatch_violations(graph: FlowGraph) -> list[Violation]:
    found: list[Violation] = []
    for node_id, agent in _FIX_LOOP_DISPATCHES[graph.flow]:
        node = graph.nodes.get(node_id)
        if not isinstance(node, DispatchNode):
            found.append(
                Violation(
                    "nodes",
                    f"loop-dispatch: flow '{graph.flow}' has a fix loop and no '{node_id}'"
                    " dispatch node",
                )
            )
            continue
        if node.agent != agent:
            found.append(
                Violation(
                    f"nodes.{node_id}.agent",
                    f"loop-dispatch: dispatch node '{node_id}' dispatches '{node.agent}',"
                    f" not the fix loop's '{agent}'",
                )
            )
        if node.prompt_source is not None:
            found.append(
                Violation(
                    f"nodes.{node_id}.promptSource",
                    f"loop-dispatch: dispatch node '{node_id}' declares promptSource"
                    f" '{node.prompt_source}'; a loop flow's prompts are host/loop_templates/'s",
                )
            )
    return found


def _cut_block(graph: FlowGraph, node_id: str, repo_root: Path) -> tuple[str, str] | None:
    """The node's prompt source's heading and its blocks joined; `None` when the node declares no
    readable source, which checks 16 and 10 report."""
    node = graph.nodes.get(node_id)
    if not isinstance(node, DispatchNode) or node.prompt_source is None:
        return None
    try:
        source = parse_prompt_source(node.prompt_source)
        blocks = read_prompt_blocks(repo_root / _PLUGIN_DIRECTORY, source)
    except (ValueError, RecordError):
        return None
    return source.heading, "\n".join(blocks)


def _block_token_violations(
    graph: FlowGraph,
    node_id: str,
    repo_root: Path,
    tokens: tuple[tuple[str, str], ...],
    fixed: tuple[str, ...],
) -> list[Violation]:
    """Two ways: every name of `tokens` occurs in the block, and every placeholder in the block is
    a name of `tokens` or of `fixed`."""
    cut = _cut_block(graph, node_id, repo_root)
    if cut is None:
        return []
    heading, block = cut
    at = f"nodes.{node_id}.promptSource"
    if not block.strip():
        return [
            Violation(
                at,
                f"generate-tokens: '{heading}' yields no prompt text; refusing to pass without it",
            )
        ]
    found: list[Violation] = []
    names = [name for name, _ in tokens]
    for name in names:
        if f"<{name}>" not in block:
            found.append(
                Violation(
                    at, f"generate-tokens: '<{name}>' does not occur in the block '{heading}' cuts"
                )
            )
    renderable = {*names, *fixed}
    for name in dict.fromkeys(_TOKEN.findall(block)):
        if name not in renderable:
            found.append(
                Violation(
                    at,
                    f"generate-tokens: '<{name}>' occurs in the block '{heading}' cuts, and the"
                    " builder renders no such token",
                )
            )
    return found


def _setup_token_violations(
    at: str, tokens: tuple[tuple[str, str], ...], table: Mapping[str, str]
) -> list[Violation]:
    found: list[Violation] = []
    for name, template in tokens:
        stated = table.get(name)
        written = _written_back(template)
        if stated is None:
            found.append(
                Violation(
                    f"{at}.{name}",
                    f"generate-tokens: '<{name}>' is not a row of {GENERATOR_CORE}"
                    " ## Setup step 2 table",
                )
            )
        elif written != stated:
            found.append(
                Violation(
                    f"{at}.{name}",
                    f"generate-tokens: '<{name}>' is '{written}', {GENERATOR_CORE}"
                    f" ## Setup step 2 table states '{stated}'",
                )
            )
    return found


def _generate_tokens_violations(
    graph: FlowGraph, row: LoopRow, generator: ReviewGenerator, repo_root: Path
) -> list[Violation]:
    meta = generator.meta
    found = _block_token_violations(
        graph, GENERATE_NODE, repo_root, generator.tokens, (DEFAULT_BRANCH_TOKEN, BRANCH_TOKEN)
    )
    if meta is not None:
        found.extend(
            _block_token_violations(
                graph, META_NODE, repo_root, meta.tokens, (BRANCH_TOKEN, META_REVIEW_INDEX_TOKEN)
            )
        )
    table = _setup_paths(_read(repo_root, GENERATOR_CORE))
    if not table:
        found.append(
            Violation(
                "",
                f"generate-tokens: {GENERATOR_CORE} ## Setup step 2 table yields no row;"
                " refusing to pass without it",
            )
        )
    else:
        found.extend(_setup_token_violations(f"rows.{graph.flow}.tokens", generator.tokens, table))
        if meta is not None:
            found.extend(
                _setup_token_violations(f"rows.{graph.flow}.meta.tokens", meta.tokens, table)
            )
    if row.index not in (template for _, template in generator.tokens):
        found.append(
            Violation(
                f"rows.{graph.flow}.index",
                f"generate-tokens: index '{_written_back(row.index)}' is none of the generator's"
                " token templates",
            )
        )
    return found


def _function_bound_violations(graph: FlowGraph) -> list[Violation]:
    table = _FUNCTION_TABLES.get(graph.flow, {})
    found: list[Violation] = []
    bound: set[str] = set()
    for node_id, node in graph.nodes.items():
        if not isinstance(node, FunctionNode):
            continue
        bound.add(node.function)
        if node.function not in table:
            found.append(
                Violation(
                    f"nodes.{node_id}.function",
                    f"function-bound: node '{node_id}' names function '{node.function}', which"
                    " the flow host's function table does not hold",
                )
            )
    for name in graph.vocabulary.functions or {}:
        if name not in bound:
            found.append(
                Violation(
                    f"vocabulary.functions.{name}",
                    f"function-bound: function '{name}' is declared and bound by no node",
                )
            )
    return found


def _function_failure_violations(graph: FlowGraph) -> list[Violation]:
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, FunctionNode):
            continue
        edge = node.outcomes.get(FAILURE_OUTCOME)
        if edge is None:
            found.append(
                Violation(
                    f"nodes.{node_id}.outcomes",
                    f"function-failure-resumes: function node '{node_id}' declares no"
                    f" '{FAILURE_OUTCOME}' outcome",
                )
            )
            continue
        at = f"nodes.{node_id}.outcomes.{FAILURE_OUTCOME}"
        if not isinstance(edge, BindingEdge):
            found.append(
                Violation(
                    at,
                    f"function-failure-resumes: node '{node_id}' routes '{FAILURE_OUTCOME}' to a"
                    " node, not to an interrupt binding",
                )
            )
        elif not isinstance(graph.vocabulary.bindings.get(edge.binding), InterruptBinding):
            found.append(
                Violation(
                    at,
                    f"function-failure-resumes: node '{node_id}' binds '{FAILURE_OUTCOME}' to"
                    f" '{edge.binding}', which is not an interrupt binding",
                )
            )
        elif edge.resume != node_id:
            found.append(
                Violation(
                    at,
                    f"function-failure-resumes: node '{node_id}' resumes '{FAILURE_OUTCOME}' at"
                    f" '{edge.resume}', not at itself",
                )
            )
    return found


def _function_park_violations(
    graph: FlowGraph, generator: ReviewGenerator | None
) -> list[Violation]:
    """A park on a binding of `_ASK_RESUMES` resumes at that row's node; every other at its own."""
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, FunctionNode):
            continue
        owed = _OWED_PARK.get(node.function, ())
        found.extend(
            Violation(
                f"nodes.{node_id}.outcomes",
                f"function-park-resumes: function node '{node_id}' declares no '{outcome}' outcome",
            )
            for outcome in owed
            if outcome not in node.outcomes
        )
        for outcome, edge in node.outcomes.items():
            if outcome == FAILURE_OUTCOME:
                continue
            at = f"nodes.{node_id}.outcomes.{outcome}"
            if not isinstance(edge, BindingEdge):
                if outcome in owed:
                    found.append(
                        Violation(
                            at,
                            f"function-park-resumes: node '{node_id}' routes '{outcome}' to a"
                            " node, not to an interrupt binding",
                        )
                    )
                continue
            if not isinstance(graph.vocabulary.bindings.get(edge.binding), InterruptBinding):
                if outcome in owed:
                    found.append(
                        Violation(
                            at,
                            f"function-park-resumes: node '{node_id}' binds '{outcome}' to"
                            f" '{edge.binding}', which is not an interrupt binding",
                        )
                    )
                continue
            resume = _ASK_RESUMES.get(edge.binding)
            if resume is not None:
                if edge.resume != resume:
                    found.append(
                        Violation(
                            at,
                            f"function-park-resumes: node '{node_id}' parks '{outcome}' on"
                            f" '{edge.binding}' resuming at '{edge.resume}', not at"
                            f" '{resume}'",
                        )
                    )
            elif edge.resume != node_id:
                found.append(
                    Violation(
                        at,
                        f"function-park-resumes: node '{node_id}' parks '{outcome}' resuming at"
                        f" '{edge.resume}', not at itself",
                    )
                )
    if generator is not None and generator.questions_origin is not None:
        found.extend(_question_park_violations(graph, QUESTIONS_PUSH_NODE, REVIEW_ASK_BINDING))
    if graph.flow == FIX_PLANNING_FLOW:
        found.extend(
            _question_park_violations(graph, PUSH_QUESTION_LESSONS_NODE, QUESTIONS_BINDING)
        )
        found.extend(_other_question_bindings(graph))
    return found


def _other_question_bindings(graph: FlowGraph) -> list[Violation]:
    """Every node kind is read: a dispatch node parking on its own `questions` would leave the
    writer's lessons uncommitted."""
    return [
        Violation(
            f"nodes.{node_id}.outcomes.{outcome}",
            f"function-park-resumes: node '{node_id}' binds '{outcome}' to '{QUESTIONS_BINDING}',"
            f" which only '{PUSH_QUESTION_LESSONS_NODE}' binds, on '{PUSHED_OUTCOME}'",
        )
        for node_id, node in graph.nodes.items()
        if isinstance(node, (DispatchNode, FunctionNode, RoundNode))
        for outcome, edge in node.outcomes.items()
        if isinstance(edge, BindingEdge)
        and edge.binding == QUESTIONS_BINDING
        and (node_id, outcome) != (PUSH_QUESTION_LESSONS_NODE, PUSHED_OUTCOME)
    ]


def _question_park_violations(graph: FlowGraph, push_node: str, binding: str) -> list[Violation]:
    """`push_node`'s `pushed` binds `binding`, a key of `_ASK_RESUMES`; where it resumes is
    `_function_park_violations`'."""
    node = graph.nodes.get(push_node)
    if not isinstance(node, FunctionNode):
        return [
            Violation(
                "nodes",
                f"function-park-resumes: flow '{graph.flow}' has a question park and no"
                f" '{push_node}' function node",
            )
        ]
    edge = node.outcomes.get(PUSHED_OUTCOME)
    if edge is None:
        return [
            Violation(
                f"nodes.{push_node}.outcomes",
                f"function-park-resumes: function node '{push_node}' declares no"
                f" '{PUSHED_OUTCOME}' outcome",
            )
        ]
    if isinstance(edge, BindingEdge) and edge.binding == binding:
        return []
    target = (
        f"binds '{PUSHED_OUTCOME}' to '{edge.binding}'"
        if isinstance(edge, BindingEdge)
        else f"routes '{PUSHED_OUTCOME}' to a node"
    )
    return [
        Violation(
            f"nodes.{push_node}.outcomes.{PUSHED_OUTCOME}",
            f"function-park-resumes: node '{push_node}' {target}, not to"
            f" '{binding}' resuming at '{_ASK_RESUMES[binding]}'",
        )
    ]


def _undeclared_outcome(check: str, node: FunctionNode, outcome: str) -> Violation:
    return Violation(
        f"nodes.{node.id}.outcomes",
        f"{check}: function node '{node.id}' declares no '{outcome}' outcome",
    )


def _stop_violations(
    check: str, graph: FlowGraph, node: FunctionNode, outcome: str, reason: str
) -> list[Violation]:
    """`node`'s `outcome` edge is a binding edge to a stop binding with the reason `reason`."""
    edge = node.outcomes.get(outcome)
    if edge is None:
        return [_undeclared_outcome(check, node, outcome)]
    if not isinstance(edge, BindingEdge):
        problem = f"routes '{outcome}' to a node, not to a stop binding"
    elif not isinstance(graph.vocabulary.bindings.get(edge.binding), StopBinding):
        problem = f"binds '{outcome}' to '{edge.binding}', which is not a stop binding"
    elif edge.reason != reason:
        problem = f"stops '{outcome}' with reason '{edge.reason}', not '{reason}'"
    else:
        return []
    return [
        Violation(f"nodes.{node.id}.outcomes.{outcome}", f"{check}: node '{node.id}' {problem}")
    ]


def _gate_stop_violations(graph: FlowGraph) -> list[Violation]:
    node = graph.nodes.get(_GATES_NODE)
    if not isinstance(node, FunctionNode):
        return [
            Violation(
                "nodes", f"gate-stops: flow '{graph.flow}' has no '{_GATES_NODE}' function node"
            )
        ]
    return _stop_violations("gate-stops", graph, node, ROUND_CAP_OUTCOME, _ROUND_CAP_REASON)


def _stated_round_cap_violations(
    check: str, flow: str, document: str, lines: list[str], heading: str
) -> list[Violation]:
    label = f"{heading} `MAX_QA_ROUNDS = <N>`"
    # Each step read here is its phase's last, so the next `## ` heading ends it.
    values = _QA_ROUNDS.findall("\n".join(_between(lines, heading, "## ")))
    if not values:
        return [
            Violation(
                "", f"{check}: {label} yields no value in {document}; refusing to pass without it"
            )
        ]
    return [
        Violation(
            f"rows.{flow}.round_cap",
            f"{check}: the user is asked from {ROUND_CAP} failed rounds, {document} states {value}"
            f" at {label}",
        )
        for value in values
        if int(value) != ROUND_CAP
    ]


def _tests_round_cap_violations(
    graph: FlowGraph, core: str, core_lines: list[str], repo_root: Path
) -> list[Violation]:
    check = "tests-round-cap"
    found = _stated_round_cap_violations(check, graph.flow, core, core_lines, _RETEST_HEADING)
    if graph.flow == REVIEW_INTERACTIVE_TESTS_FLOW:
        found.extend(
            _stated_round_cap_violations(
                check,
                graph.flow,
                FIX_ITEMS_CORE,
                _read(repo_root, FIX_ITEMS_CORE),
                _ROUND_TESTS_HEADING,
            )
        )
    node = graph.nodes.get(_RESOLVE_NODE)
    if isinstance(node, FunctionNode):
        found.extend(
            _stop_violations(check, graph, node, TESTS_ROUND_CAP_OUTCOME, _ROUND_CAP_REASON)
        )
    else:
        found.append(
            Violation(
                "nodes", f"{check}: flow '{graph.flow}' has no '{_RESOLVE_NODE}' function node"
            )
        )
    return found


def _missing_checklist_violations(graph: FlowGraph) -> list[Violation]:
    check = "missing-checklist-stops"
    node = graph.nodes.get(_CHECKLIST_NODE)
    if not isinstance(node, FunctionNode):
        return [
            Violation(
                "nodes", f"{check}: flow '{graph.flow}' has no '{_CHECKLIST_NODE}' function node"
            )
        ]
    found: list[Violation] = []
    if node.function != CHECK_DOCS_CHECKLIST:
        found.append(
            Violation(
                f"nodes.{_CHECKLIST_NODE}.function",
                f"{check}: node '{_CHECKLIST_NODE}' runs '{node.function}', not"
                f" '{CHECK_DOCS_CHECKLIST}'",
            )
        )
    found.extend(_stop_violations(check, graph, node, MISSING_OUTCOME, _NO_CHECKLIST_REASON))
    return found


def _hand_off_violations(graph: FlowGraph) -> list[Violation]:
    check = "round-hand-off"
    node = graph.nodes.get(_RESOLVE_NODE)
    if not isinstance(node, FunctionNode):
        return [
            Violation(
                "nodes", f"{check}: flow '{graph.flow}' has no '{_RESOLVE_NODE}' function node"
            )
        ]
    edge = node.outcomes.get(FIX_OUTCOME)
    if edge is None:
        return [_undeclared_outcome(check, node, FIX_OUTCOME)]
    if isinstance(edge, BindingEdge):
        problem = f"binds '{FIX_OUTCOME}' to '{edge.binding}', not to '{PICK_NODE}'"
    elif edge.to != PICK_NODE:
        problem = f"routes '{FIX_OUTCOME}' to '{edge.to}', not to '{PICK_NODE}'"
    else:
        return []
    return [
        Violation(
            f"nodes.{_RESOLVE_NODE}.outcomes.{FIX_OUTCOME}",
            f"{check}: node '{_RESOLVE_NODE}' {problem}",
        )
    ]


def _ways_into(graph: FlowGraph, target: str) -> list[tuple[str, str]]:
    """The source node and the path of each route, resume and skip to `target`."""
    found: list[tuple[str, str]] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, (DispatchNode, FunctionNode, RoundNode)):
            continue
        for outcome, edge in node.outcomes.items():
            if (edge.to if isinstance(edge, RouteEdge) else edge.resume) == target:
                found.append((node_id, f"nodes.{node_id}.outcomes.{outcome}"))
        if not isinstance(node, RoundNode):
            for index, entry in enumerate(node.skip or ()):
                if entry.to == target:
                    found.append((node_id, f"nodes.{node_id}.skip[{index}].to"))
    return found


def _limit_violations(graph: FlowGraph) -> list[Violation]:
    check = "limit-guards-implement"
    limit = graph.nodes.get(LIMIT_NODE)
    if not isinstance(limit, FunctionNode):
        return [
            Violation("nodes", f"{check}: flow '{graph.flow}' has no '{LIMIT_NODE}' function node")
        ]
    found: list[Violation] = []
    if limit.function != CHECK_REVIEW_LIMIT:
        found.append(
            Violation(
                f"nodes.{LIMIT_NODE}.function",
                f"{check}: node '{LIMIT_NODE}' runs '{limit.function}', not '{CHECK_REVIEW_LIMIT}'",
            )
        )
    if WITHIN_OUTCOME not in limit.outcomes:
        found.append(_undeclared_outcome(check, limit, WITHIN_OUTCOME))
    found.extend(_stop_violations(check, graph, limit, SPENT_OUTCOME, _SPENT_REASON))
    if not isinstance(graph.nodes.get(IMPLEMENT_NODE), DispatchNode):
        found.append(
            Violation(
                "nodes", f"{check}: flow '{graph.flow}' has no '{IMPLEMENT_NODE}' dispatch node"
            )
        )
    found.extend(
        Violation(
            at, f"{check}: node '{node_id}' leads to '{IMPLEMENT_NODE}' without '{LIMIT_NODE}'"
        )
        for node_id, at in _ways_into(graph, IMPLEMENT_NODE)
        if node_id != LIMIT_NODE
    )
    return found


@dataclass(frozen=True)
class _FixRow:
    """A flow's `LoopRow` and what check 20 compares it with; `spelling` maps each remaining part
    of the row's findings folder to the text the core writes for it."""

    row: LoopRow
    row_id: str
    findings_root: str
    item_folder: str
    spelling: tuple[tuple[str, str], ...]


_FIX_ROWS: Final[Mapping[str, _FixRow]] = MappingProxyType(
    {
        FIX_ITEMS_FLOW: _FixRow(
            row=fix_item_row(1),
            row_id="UR-A",
            findings_root="per_item_findings_root",
            item_folder="item_<K>/",
            spelling=(("{k}", "<K>"),),
        ),
        REVIEW_TEST_ROUND_FIXES_FLOW: _FixRow(
            row=review_test_round_fix_row(1, _COMPARED_TEST_ROUND),
            row_id="E.3",
            findings_root="qa_fix_findings_root",
            item_folder="item_<N>/",
            spelling=((f"_{_COMPARED_TEST_ROUND}/", "_<round>/"), ("{n}", "<N>")),
        ),
    }
)


def _fix_row_violations(
    flow: str, core: str, core_lines: list[str], repo_root: Path
) -> list[Violation]:
    fix_row = _FIX_ROWS[flow]
    row = fix_row.row
    found: list[Violation] = []
    root = _setup_paths(_read(repo_root, FIX_ITEMS_CORE)).get(fix_row.findings_root)
    folder = _written_back(row.findings_folder or "")
    for part, written in fix_row.spelling:
        folder = folder.replace(part, written)
    if root is None:
        found.append(
            Violation(
                "",
                f"fix-row-in-core: `<{fix_row.findings_root}>` yields no path in {FIX_ITEMS_CORE}"
                " ## Setup step 2 table; refusing to pass without it",
            )
        )
    elif folder != root + fix_row.item_folder:
        found.append(
            Violation(
                f"rows.{flow}.findings_folder",
                f"fix-row-in-core: findings folder is '{folder}', {FIX_ITEMS_CORE}"
                f" ## Setup step 2 table gives '{root}{fix_row.item_folder}'",
            )
        )
    stated = [
        line
        for line in _between(core_lines, _ROWS_HEADING, "## ")
        if line.startswith(f"| `{fix_row.row_id}` |")
    ]
    if not stated:
        found.append(
            Violation(
                "",
                f"fix-row-in-core: {core} {_ROWS_HEADING} yields no row `{fix_row.row_id}`;"
                " refusing to pass without it",
            )
        )
    elif f"`{row.review_first_line}`" not in stated[0]:
        found.append(
            Violation(
                f"rows.{flow}.review_first_line",
                f"fix-row-in-core: review first line '{row.review_first_line}' is not in row"
                f" `{fix_row.row_id}` of {core} {_ROWS_HEADING}",
            )
        )
    return found


def _update_tick_violations(graph: FlowGraph) -> list[Violation]:
    check = "update-tick"
    found: list[Violation] = []
    for node_id, routes in _UPDATE_ROUTES:
        node = graph.nodes.get(node_id)
        if not isinstance(node, (DispatchNode, FunctionNode)):
            found.append(
                Violation("nodes", f"{check}: flow '{graph.flow}' has no '{node_id}' step node")
            )
            continue
        for outcome, target in routes:
            at = f"nodes.{node_id}.outcomes.{outcome}"
            edge = node.outcomes.get(outcome)
            if edge is None:
                found.append(
                    Violation(
                        f"nodes.{node_id}.outcomes",
                        f"{check}: node '{node_id}' declares no '{outcome}' outcome",
                    )
                )
                continue
            if isinstance(edge, BindingEdge):
                found.append(
                    Violation(
                        at,
                        f"{check}: node '{node_id}' binds '{outcome}' to '{edge.binding}', not to"
                        f" the node '{target}'",
                    )
                )
                continue
            if edge.to != target:
                found.append(
                    Violation(
                        at,
                        f"{check}: node '{node_id}' routes '{outcome}' to '{edge.to}', not to"
                        f" '{target}'",
                    )
                )
            if outcome == REDO_OUTCOME:
                found.extend(_redo_cap_violations(check, graph, at, edge))
    counter = graph.counters.get(_UPDATE_COUNTER)
    if counter is None:
        found.append(Violation("counters", f"{check}: graph has no counters.{_UPDATE_COUNTER}"))
    elif counter.cap != _UPDATE_CAP:
        found.append(
            Violation(
                f"counters.{_UPDATE_COUNTER}.cap",
                f"{check}: graph cap {counter.cap}, not {_UPDATE_CAP}",
            )
        )
    return found


def _redo_cap_violations(check: str, graph: FlowGraph, at: str, edge: RouteEdge) -> list[Violation]:
    found: list[Violation] = []
    if edge.increment != _UPDATE_COUNTER:
        problem = (
            "increments no counter" if edge.increment is None else f"increments '{edge.increment}'"
        )
        found.append(
            Violation(f"{at}.increment", f"{check}: the edge {problem}, not '{_UPDATE_COUNTER}'")
        )
    on_cap = edge.on_cap
    if on_cap is None:
        problem = "the edge declares no onCap"
    elif not isinstance(graph.vocabulary.bindings.get(on_cap.binding), StopBinding):
        problem = f"onCap binds '{on_cap.binding}', which is not a stop binding"
    elif on_cap.reason != PLAN_CHANGED_REASON:
        problem = f"onCap stops with reason '{on_cap.reason}', not '{PLAN_CHANGED_REASON}'"
    else:
        return found
    found.append(Violation(f"{at}.onCap", f"{check}: {problem}"))
    return found


def _has_findings_folder(graph: FlowGraph) -> bool:
    return any(
        (isinstance(node, DispatchNode) and node.findings_folder is not None)
        or (isinstance(node, RoundNode) and node.revision_note is not None)
        for node in graph.nodes.values()
    )


def _has_cap(graph: FlowGraph) -> bool:
    """The UI-test plan update's core states no cap; `_update_tick_violations` holds its counter."""
    if graph.flow == UI_TEST_PLAN_FLOW:
        return False
    return bool(graph.counters) or any(
        isinstance(node, RoundNode) and node.writer is not None for node in graph.nodes.values()
    )


def core_agreement_violations(
    graph: FlowGraph, repo_root: Path, *, rows: Mapping[str, LoopRow] = LOOP_ROWS
) -> list[Violation]:
    found = _ledger_violations(graph, repo_root)
    fix_findings: list[Violation] = []
    round_cap_findings: list[Violation] = []
    core = CORE_FOR_FLOW.get(graph.flow)
    row = rows.get(graph.flow) if graph.flow in LOOP_FLOWS else None
    generator = row.generator if row is not None else None
    if core is None:
        if _has_findings_folder(graph):
            found.append(
                Violation(
                    "flow",
                    f"findings-folder-in-core: flow '{graph.flow}' has no core in CORE_FOR_FLOW",
                )
            )
        if _has_cap(graph):
            found.append(
                Violation(
                    "flow", f"cap-matches-core: flow '{graph.flow}' has no core in CORE_FOR_FLOW"
                )
            )
        found.append(
            Violation(
                "flow",
                f"prompt-source-in-core: flow '{graph.flow}' has no core in CORE_FOR_FLOW",
            )
        )
    else:
        core_lines = _read(repo_root, core)
        if graph.flow == FIX_PLANNING_FLOW:
            found.extend(_fix_plan_folder_violations(graph, core, core_lines, repo_root))
        elif _has_findings_folder(graph):
            found.extend(_findings_folder_violations(graph, core, core_lines))
        if _has_cap(graph):
            found.extend(_cap_violations(graph, core, core_lines, repo_root, generator))
        if graph.flow in LOOP_FLOWS:
            found.extend(_loop_dispatch_violations(graph, generator))
            if row is not None and generator is not None:
                sourced = frozenset(
                    node_id
                    for node_id in _sourced_nodes(generator)
                    if isinstance(node := graph.nodes.get(node_id), DispatchNode)
                    and node.prompt_source is not None
                )
                if sourced:
                    found.extend(_prompt_source_violations(graph, core, repo_root, only=sourced))
                found.extend(_generate_tokens_violations(graph, row, generator, repo_root))
        elif graph.flow in _FIX_LOOP_DISPATCHES:
            sourced = frozenset(graph.nodes) - {
                node_id for node_id, _ in _FIX_LOOP_DISPATCHES[graph.flow]
            }
            found.extend(_prompt_source_violations(graph, core, repo_root, only=sourced))
            found.extend(_fix_loop_dispatch_violations(graph))
        else:
            found.extend(_prompt_source_violations(graph, core, repo_root))
        if graph.flow in _FIX_ROWS:
            fix_findings = [
                *_limit_violations(graph),
                *_fix_row_violations(graph.flow, core, core_lines, repo_root),
            ]
        if graph.flow in (INTERACTIVE_TESTS_FLOW, REVIEW_INTERACTIVE_TESTS_FLOW):
            round_cap_findings = _tests_round_cap_violations(graph, core, core_lines, repo_root)
    return (
        found
        + _function_bound_violations(graph)
        + _function_failure_violations(graph)
        + _function_park_violations(graph, generator)
        + (
            _gate_stop_violations(graph)
            if graph.flow in (RUN_GATES_FLOW, REVIEW_RUN_GATES_FLOW)
            else []
        )
        + fix_findings
        + (_update_tick_violations(graph) if graph.flow == UI_TEST_PLAN_FLOW else [])
        + (_hand_off_violations(graph) if graph.flow == REVIEW_RUN_GATES_FLOW else [])
        + (_missing_checklist_violations(graph) if graph.flow == DOCS_CATALOG_SETUP_FLOW else [])
        + round_cap_findings
    )


def _row_route_violations(at: str, row: Phase, graph: FlowGraph) -> list[Violation]:
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, (DispatchNode, FunctionNode, RoundNode)):
            continue
        for outcome, edge in node.outcomes.items():
            if not isinstance(edge, RouteEdge) or edge.milestone is None:
                continue
            if edge.milestone not in row.entries:
                found.append(
                    Violation(
                        at,
                        f"phase-table: flow '{row.flow}' routes ledger '{edge.milestone}' at"
                        f" nodes.{node_id}.outcomes.{outcome}, which its row does not own",
                    )
                )
    return found


def phase_table_violations(
    repo_root: Path,
    graphs: Mapping[str, FlowGraph],
    *,
    tables: Mapping[str, tuple[Phase, ...]] = PHASE_TABLES,
    setup_tables: Mapping[str, tuple[Phase, ...]] = SETUP_TABLES,
) -> list[Violation]:
    """With no template block, the refusal — for `DOCS_ENGINE`, the finding on each owned id —
    replaces the engine's entry-in-template comparisons; every other clause still runs."""
    found: list[Violation] = []
    for engine, table in tables.items():
        ids = set(_template_ids(repo_root, engine))
        if engine == DOCS_ENGINE:
            found.extend(
                Violation(
                    f"tables.{engine}[{index}].entries[{position}]",
                    f"phase-table: engine '{engine}' has no ledger, and its row '{row.flow}' owns"
                    f" ledger id '{entry}'",
                )
                for index, row in enumerate(table)
                for position, entry in enumerate(row.entries)
            )
        elif not ids:
            found.append(
                Violation(
                    f"tables.{engine}",
                    f"phase-table: {LEDGER_DOC} yields no '{engine}' engine template block;"
                    " refusing to pass without it",
                )
            )
        owner: dict[str, int] = {}
        for index, row in enumerate(table):
            at = f"tables.{engine}[{index}]"
            if row.flow not in CORE_FOR_FLOW:
                found.append(
                    Violation(at, f"phase-table: flow '{row.flow}' has no core in CORE_FOR_FLOW")
                )
            for position, entry in enumerate(row.entries):
                entry_at = f"{at}.entries[{position}]"
                if ids and entry not in ids:
                    found.append(
                        Violation(
                            entry_at,
                            f"phase-table: ledger id '{entry}' is not a '{engine}' engine entry"
                            f" of {LEDGER_DOC}",
                        )
                    )
                if entry in owner and owner[entry] != index:
                    found.append(
                        Violation(
                            entry_at,
                            f"phase-table: ledger id '{entry}' is already owned by"
                            f" tables.{engine}[{owner[entry]}]",
                        )
                    )
                else:
                    owner.setdefault(entry, index)
            graph = graphs.get(row.flow)
            if graph is None:
                found.append(Violation(at, f"phase-table: flow '{row.flow}' has no graph to check"))
            else:
                found.extend(_row_route_violations(at, row, graph))
    for engine, setup_rows in setup_tables.items():
        if engine not in tables:
            found.append(
                Violation(
                    f"setup.{engine}",
                    f"phase-table: setup engine '{engine}' has no table in the phase tables",
                )
            )
        for index, row in enumerate(setup_rows):
            at = f"setup.{engine}[{index}]"
            if row.flow not in CORE_FOR_FLOW:
                found.append(
                    Violation(at, f"phase-table: flow '{row.flow}' has no core in CORE_FOR_FLOW")
                )
            for position, entry in enumerate(row.entries):
                found.append(
                    Violation(
                        f"{at}.entries[{position}]",
                        f"phase-table: setup row '{row.flow}' owns ledger id '{entry}'",
                    )
                )
            graph = graphs.get(row.flow)
            if graph is None:
                found.append(Violation(at, f"phase-table: flow '{row.flow}' has no graph to check"))
            else:
                found.extend(_row_route_violations(at, row, graph))
    return found
