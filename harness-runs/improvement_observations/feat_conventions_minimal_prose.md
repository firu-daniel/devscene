## Implementers broke the single-file test-run form on most units, then re-ran the guard plainly
- **category:** agent-contract
- **evidence:** the `layer-implementer` returns of this run self-report a test run outside the bare single-file form before a plain re-run: Task 1, Task 2, Task 3, Task 4, Task 5 and Task 6 each piped one tree-guard run through `grep` (Task 3 and Task 4 also behind a `cd` prefix); code-review Finding 3's fix ran three guards in one `npm test --prefix … --workspace cli -- <files>` call and did not capture the exit status. That is 7 of the run's 12 implementer dispatches (`harness-runs/story_plans/feat_conventions_minimal_prose_story_plan.md`, `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review.md`, `harness-runs/skeptic_reviews/feat_conventions_minimal_prose_skeptic_review.md`).
- **cost this run:** on those units the first guard result's exit status was never read; each implementer re-ran the guard, so every unit's guard result rests on a second run (one rests on TAP counts alone).
- **hypothesis:** (guess) the single-file form in `.claude/context/cli.md` is read after the implementer has already reached for a filtered command.

## Repeated defect class: review fixes named tree-guard runs the test-run rule forbids (5 units)
- **category:** optimization
- **evidence:** `review-plan-reviewer` failed the first meta-review of both end-of-branch reviews for the same class — a fix that orders a tree-guard run the fix neither creates nor edits (`unit_loop_core.md` → `## The test-run rule` point 4): code-review Findings 1, 2, 3 and 4 (`harness-runs/review_plan_reviews/feat_conventions_minimal_prose/review_0.md`, verdict FAIL, 4 Must Fix) and skeptic Finding 1 (`harness-runs/skeptic_review_plan_reviews/feat_conventions_minimal_prose/review_0.md`, verdict FAIL, 1 Must Fix). Citing reviewer: `review-plan-reviewer`. Authoring reviewers: `branch-reviewer`, `skeptic-reviewer`.
- **cost this run:** 4 extra dispatches (one author re-dispatch and one meta re-review per review) to delete the run sentences; no finding's substance changed.

## Convergence churn: the plan needed 3 review rounds, each Must Fix net-new
- **category:** optimization
- **evidence:** plan rounds 0, 1 and 2 under `harness-runs/task_plan_reviews/feat_conventions_minimal_prose/` and `harness-runs/architecture_reviews/feat_conventions_minimal_prose/` (business-parity gate skipped, `phases.parity` false). Round 0 FAIL (`task-plan-reviewer`, 1 Must Fix: non-rule prose defined two ways); round 1 FAIL (`task-plan-reviewer`, 1 Must Fix: Task 6 asserts line contents Task 4 never required) — net-new, round 0's Must Fix reported resolved; round 2 PASS. Counts from the reviewers' returns.
- **cost this run:** 2 writer revisions and 4 extra gate dispatches (9 planning dispatches of a 40 cap).

## Reviewer overlap: two plan gates re-raised the same stale "(1)–(17)" sentence on the plan
- **category:** optimization
- **evidence:** `architecture-reviewer` (rounds 0, 1 and 2, Should Fix) and `task-plan-reviewer` (rounds 0 and 1, Should Fix) both reported that Task 4 left "a space disjoint from (1)–(17)" in `plugin/agents/conventions-reviewer.md` unchanged. The writer applies Must Fix only, so it stayed open through convergence; the Task 4 implementer changed it as a recorded `**Assumption:**` (`harness-runs/task_plans/feat_conventions_minimal_prose/task_4_plan.md`).
- **cost this run:** the same finding was written 5 times across 3 rounds without being acted on by the plan.

## Zero-yield reviewer: the architecture gate raised no Must Fix in any of its 4 runs
- **category:** optimization
- **evidence:** `architecture-reviewer` returned PASS on plan rounds 0, 1 and 2 (`harness-runs/architecture_reviews/feat_conventions_minimal_prose/review_0.md` … `review_2.md`) and on the implemented branch (`harness-runs/architecture_branch_reviews/feat_conventions_minimal_prose_arch_review.md`, no findings). 4 dispatches, no change made on its account.
- **cost this run:** 4 dispatches with no plan or code change attributable to them.
