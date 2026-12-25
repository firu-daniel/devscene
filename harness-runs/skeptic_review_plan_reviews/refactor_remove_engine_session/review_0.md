# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 2's exclusion list leaves out the implementation row and the four review rows, so the defect it reports survives its own fix** — refers to review finding #2. File: `harness-runs/skeptic_reviews/refactor_remove_engine_session_skeptic_review/finding_2.md`, `**Fix.**` step 1.

   The finding says the driver raises `<flow> <node>` "for each later row", and that "The driver never gives these to the plan writer". Its fix text names only `graph-hash`, `held-push`, `end-of-run-checks`, `task_setup`, `task_run_gates`, `task_docs_survey`, `task_branch_statistics`, `task_improvement_observations`, `task_clarification_digest`, `task_run_complete` and the prefixes `commit_`, `push_`, `flip_`. Five task flows under `cli/templates/scripts/flows/` are missing: `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review` and `task_skeptic_review`.

   These rows do park. `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` (`_raised_by`) returns `f"{self._graph.flow} {node}"` for every loop park, and its docstring states "Every park is raised by `<flow> <node>`". `task_implementation.graph.json` has function nodes `commit`, `push`, `advance` and `close` with `<ask>` outcomes, so a failed commit writes `Raised by: task_implementation commit (script-driven planning)`. That line opens with the flow id, so the `commit_` prefix does not match it. Nothing already in case (a) excludes it either: the review-question exclusion covers only a park naming `Phase B review questions` or `Phase C2 review questions`, not a commit, push, blocker or cap park of the same rows.

   The finding does not say that the five are left out on purpose. The sibling rule it cites as the model does exclude its implementation row: `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Override 2 — resumability` case (a) names `user_review_fixes`.

   Confirmed by reading the graph files, `loop_exits.py` and case (a); no probe or live session was run.
   **Class:** Wrong build
   **Failure:** If the implementer applies `finding_2.md`'s `**Fix.**` step 1 as written, then case (a) still appends an answered pair whose question file opens `Raised by: task_implementation commit` to a `task-plan-writer` dispatch on a branch whose `P1` is `[x]`.
   **Fix:** In `finding_2.md`, `**Fix.**` step 1, add `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review` and `task_skeptic_review` to the list of `Raised by: ` openings in the quoted text. Keep the existing Phase G, screen and review-question exclusions as they are. If the author means an answered `layer-implementer` blocker (`task_implementation implement`) to keep going to the plan writer, state that exception and its reason in the finding, and still exclude every other node of these five flows. Add at least one of the five to the `**Problem.**` list of origins, so the list and the fix agree. The index needs no change.

## Should Fix
1. **The index gives no clean-pass statement for the `devscene-run-report` layer** — refers to Structure. File: `harness-runs/skeptic_reviews/refactor_remove_engine_session_skeptic_review.md`, `## Context`.

   The `**Reviewed:**` line lists the run report, but the paragraph that says what holds speaks only of the watcher and the run driver, and no finding touches that layer. The diff there is docstrings and one renamed test, so no missed defect was found; this is a gap in the record only.
   **Fix:** Add one sentence to `## Context` saying that the run report's changes are docstrings and one test name, and that they were checked and found clean. Say the same of the flow host's source changes, which are docstrings, comments and the two ledger templates.
