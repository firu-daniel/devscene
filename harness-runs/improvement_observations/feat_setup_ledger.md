# Script-driven planning — 2026-12-04T12:30:48Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #2 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #3 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #4 plan_writer (task-plan-writer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #5 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #6 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## Script-driven planning node sessions (devscene-run-driver returned 0)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 1 plan_writer task-plan-writer 1/3 returned 647s 5.9715717999999995; 2 architecture_review architecture-reviewer 1/3 PASS 134s 2.1576048000000005; 3 plan_review task-plan-reviewer 1/3 FAIL 419s 5.585778000000001; 4 plan_writer task-plan-writer 1/3 returned 307s 2.0767965999999998; 5 architecture_review architecture-reviewer 1/3 PASS 164s 2.3029729999999997; 6 plan_review task-plan-reviewer 1/3 PASS 278s 4.868367400000001
- **cost this run:** 6 node session(s)

# Task run (Phase D)

## The plan's `graphscene check` verification was refused for the Task 4 implementer
- **category:** tooling-gap
- **evidence:** the Task 4 `layer-implementer` (cli) reported that the plan's `graphscene check` command was refused because the session was in don't-ask mode, and recorded the skipped check as a deviation note in `harness-runs/task_plans/feat_setup_ledger/task_4_plan.md`. It parsed the graph with `node -e` instead.
- **cost this run:** the graph-check agreement rules 11, 12, 14 and 15 were not machine-verified for `cli/templates/scripts/flows/task_setup.graph.json` at unit time; the Run gates phase was the first run of them.

## `cp` was refused for the Task 9 implementer re-copying the self-adopted scripts
- **category:** tooling-gap
- **evidence:** the Task 9 `layer-implementer` (general) reported that the plan's `cp` of `cli/templates/scripts/autonomous-watcher.sh` and `cli/templates/scripts/flows/task_setup.graph.json` onto `scripts/` was refused, so it rebuilt both copies by editing the files and confirmed them with two `cmp` runs (deviation note in `harness-runs/task_plans/feat_setup_ledger/task_9_plan.md`).
- **cost this run:** two byte-copies were done by hand-editing instead of a copy command.

## `printenv HOME` was refused for the test-fix-plan writer
- **category:** tooling-gap
- **evidence:** the Phase G round-1 `test-fix-plan-writer` reported that it was not allowed to run `printenv HOME`, and took the home directory from its environment instead when checking its plan for machine paths (`harness-runs/test_fix_plans/feat_setup_ledger_task_round_1.md`).
- **cost this run:** the writer's own machine-path self-check rested on an inferred home directory, not a read one.

## Run gates round 1 failed on machine paths the branch inherited from the default branch
- **category:** shared-state
- **evidence:** `harness-runs/test_run_logs/feat_setup_ledger/task_round_1.log` failed gate `6a no machine paths` on `docs/run-state-record-research/_brief.md` and `docs/run-state-record-research/_review_brief.md`, which arrived with commit `e3d008e5` (already on `origin/dev`), not with this branch's work. The fix landed as `a561260c`, and round 2 passed.
- **cost this run:** one extra Run gates round (round 1 ran about 59 minutes, 15:54 to 16:53 by the log timestamps), plus 3 dispatches (test-fix-plan-writer, architecture-reviewer, layer-implementer).
- **hypothesis:** (a guess) the commit that introduced the paths reached the default branch without this gate running over it.

# User-review fix round 1 — move the §1.3 task-ledger template into a shipped package-data file

## The user-review engine found a task-engine ledger, which the per-round create / re-seed / resume rule does not name
- **category:** agent-contract
- **evidence:** at this round's start, `harness-runs/flow_progress/feat_setup_ledger_progress.md` carried the header `# Flow progress — feat_setup_ledger   (engine: task)`, with no round number. `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.4 Creation` (main checkout) decides the user-review engine's path only by comparing round numbers: same round means resume, older round means re-seed, absent means create. None of the three covers a ledger written by the other engine. The orchestrator treated it as re-seed, carrying P0's `screened:` line under R0, and committed it as `ec0936f9`.
- **cost this run:** none measured. The choice was the orchestrator's reading of the spec, not something the spec states.

## The statistics writer counted the review's three "Leads" bullets as separate user-review issues
- **category:** agent-contract
- **evidence:** the `statistics-plan-writer` return for this round reported `user_review_issues: 4`, `issue_cost_total: 20`, `success_rate: 87.1%`. In its own notes it said the review holds one finding followed by three unindented "Leads" bullets, and that its top-level list-item rule counted each bullet as an issue. Counted as one issue, the rate would have been 96.8%. Committed as `914753db` (`harness-runs/branch_statistics/feat_setup_ledger/statistics.md`).
- **cost this run:** the post-user-review success rate is understated by 9.7 points.

## Zero-yield: the fix plan's architecture gate and the per-unit layer reviewer passed every unit with no findings
- **category:** optimization
- **evidence:** the fix-plan architecture gate ran 1 round over 1 unit (the fix plan): `harness-runs/architecture_user_review_reviews/feat_setup_ledger/user_review_1/review_0.md`, PASS. The per-unit `layer-reviewer` ran over 1 of 1 fix items (Finding 1): PASS, and no `harness-runs/user_review_fix_plan_point_reviews/feat_setup_ledger_fix_plan/item_1/` folder was written. Neither caused a change this round.
- **cost this run:** 2 of this session's dispatches (the fix-plan half's #2 and the fix half's #2).
