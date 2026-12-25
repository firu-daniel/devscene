### 2. A task flow typed in a terminal hands the answers to the run driver's own parks to the plan writer

**File:** `plugin/instructions/task_plan_writing_instructions_autonomous.md` (`## Override 2 — resumability`, case (a)) — "**resume the writer with every such question file and its answer appended**"; and `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`### <escalate> — the clarification reroute`) — "returns through the planner's Override 2(a)"
**Class:** Wrong behaviour
**Failure:** If a user answers a park the run driver raised at `end-of-run-checks` and types `/devscene:branch-start-plan-autonomous`, then case (a) fires on a branch whose planning, implementation and reviews are finished, and `task-plan-writer` is dispatched to revise the committed plan with an answer about a formatting check.

**Problem.** This branch makes the run driver the one writer of question files besides the prompt-injection screen, and says that a terminal session "reads the pairs a parked run left" (`## Clarification channel — file format (canonical, single source of truth)`). It also adds the sentence that every such pair returns through Override 2(a) "except two kinds": Phase G pairs and review-question pairs.

The driver raises more kinds of park than that, and most have nothing to do with planning. Their `Raised by: ` lines, from `devscene-flow-host/src/devscene_flow_host/host/`:

- `graph-hash` (`graph_change.py` → `GRAPH_CHANGE_RAISER`), `held-push` (`push_points.py` → `HELD_PUSH_RAISER`), `end-of-run-checks` (`end_of_run_step.py` → `RAISED_BY`);
- `task_setup <node>` (`setup_run.py`), such as an uncommitted edit found at the start;
- `<flow> <node>` for the implementation row and the four review rows (`loop_exits.py` → `_raised_by`): `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review` and `task_skeptic_review`. A failed commit in the implementation row writes `Raised by: task_implementation commit (script-driven planning)`;
- `<flow> <node>` for each later row, such as `task_docs_survey` or `task_run_complete` (`row_walk.py`, `call_failures.py`);
- the bare id of a function node of the planning graph, such as `commit_task_plan` (`run_exits.py`).

The driver never gives these to the plan writer. `planning_entry.py` → `_writer_pairs` drops the `graph-hash`, `held-push`, setup and planning function-node origins by name, and `decide_planning_entry` returns `PlanningDone` before it looks at any pair for the writer once `P1`, `P2` and `P3` are resolved.

Case (a) drops only the Phase G, screen and review-question origins. It is tested before case (b), so it fires with `P1` `[x]`, and `## Override 5` confirms that: "The clarification-answer resume (Override 2(a)) still fires independently". The new text of case (c) appends the same pairs to a first draft.

The sibling fork already has the rule. `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability` case (a) says "Never append a pair of any other `user_review_fix_planning` origin, or of any `user_review_fixes`, … `user_review_docs_survey`, … or `user_review_run_complete` origin." It excludes its implementation row, `user_review_fixes`, whole.

The state is reachable whenever the person types the command in the run copy before the watcher resumes the run, for example with the watcher stopped or the kill switch up. The task prompt covers it: *"also on a branch where the run driver already did part of the work"*. The gap in case (a) is older than this branch. The branch's own sentence about the two exceptions now states it as the rule. Confirmed by reading; no live session was run.

**Fix.** Edit text only.

1. In `plugin/instructions/task_plan_writing_instructions_autonomous.md`, at the end of case (a), add:

   "**A top-level answered pair whose `question_<n>.md` has a `Raised by: ` line opening with `graph-hash`, `held-push`, `end-of-run-checks`, `task_setup`, `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review`, `task_skeptic_review`, `task_run_gates`, `task_docs_survey`, `task_branch_statistics`, `task_improvement_observations`, `task_clarification_digest` or `task_run_complete`, or with `commit_`, `push_` or `flip_`, is NOT appended to any writer dispatch**: the run driver asked it about a step of its own. Leave the pair where it is, and tell it from its `question_<n>.md` alone. When only such pairs are pending — alone or with Phase G, screen or review-question pairs — this case does not fire either."

   The three prefixes `commit_`, `push_` and `flip_` cover every function node of `cli/templates/scripts/flows/task_plan_writing.graph.json`. They do not cover the function nodes of the other graphs, whose `Raised by: ` line opens with the flow id. Case (c) needs no edit, because it takes the pairs "case (a) does not exclude".

   The five implementation and review flows are excluded for every node, `task_implementation implement` included. An answered `layer-implementer` blocker therefore no longer goes to the plan writer: the typed flow dispatches the open unit again, and a blocker that still stands is asked live, by `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `### <escalate> — the clarification reroute`.

2. In `plugin/instructions/plan_orchestration_instructions_autonomous.md`, in the paragraph opening "A question and answer pair a parked run left", change "except two kinds: a pair whose" to "except the pairs that case leaves out, a pair whose". Leave the rest of the sentence as it is.

Do not change the existing exclusions in case (a): `cli/test/run-gates-park-answer.test.mjs` and `cli/test/review-questions-park.test.mjs` read that section and pin their text.
