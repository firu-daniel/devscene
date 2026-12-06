# Script-driven planning — 2026-12-05T16:12:01Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #2 plan_writer (task-plan-writer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #3 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #4 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #6 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #7 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #8 plan_writer (task-plan-writer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #9 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## Script-driven planning node sessions (devscene-run-driver returned 0)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 1 screen_review prompt-injection-reviewer 1/3 SAFE 5s 0.1199792; 2 plan_writer task-plan-writer 1/3 returned 1183s 10.712351199999999; 3 architecture_review architecture-reviewer 1/3 FAIL 185s 2.2852810000000003; 4 plan_review task-plan-reviewer 1/3 FAIL 323s 4.756993000000001; 5 plan_writer task-plan-writer 1/3 returned 136s 1.0443302; 6 architecture_review architecture-reviewer 1/3 FAIL 180s 2.2286597999999995; 7 plan_review task-plan-reviewer 1/3 FAIL 455s 5.327235999999999; 8 plan_writer task-plan-writer 1/3 returned 47s 0.5066086000000001; 9 architecture_review architecture-reviewer 1/3 PASS 41s 1.1964704; 10 plan_review task-plan-reviewer 1/3 PASS 48s 0.5085632
- **cost this run:** 10 node session(s)

# Task run (Phase D)

## The plan needed 3 review rounds to converge
- **category:** optimization
- **evidence:** plan-review round files `harness-runs/task_plan_reviews/feat_entry_loops_budget_stop/review_0.md`–`review_2.md` and `harness-runs/architecture_reviews/feat_entry_loops_budget_stop/review_0.md`–`review_2.md` (no business-parity folder, `phases.parity` false): rounds 0 and 1 carry `verdict: FAIL`, round 2 `verdict: PASS`. Round 1 against round 0, by numbered finding title: task-plan-reviewer 3 net-new, 0 re-raised; architecture-reviewer 3 net-new (`task_14_plan.md` `planning_limits()` location, `task_14_plan.md` test-helper import, `task_11_plan.md` `EntryLoopExecutor` placement), 4 re-raised (`task_15_plan.md` `LOOP_STOP_LINE`, the new-module docstring callouts, `task_10_plan.md` shared mappings, `task_14_plan.md` `LoopRequest`)
- **cost this run:** 2 extra plan rounds (4 extra reviewer node sessions and 2 extra writer node sessions, per the driver's node table above)

## The orchestrator's brace-expanded `grep` over the per-task files was refused
- **category:** tooling-gap
- **evidence:** at Phase A start, `grep -m1 -h "^### Task" harness-runs/task_plans/feat_entry_loops_budget_stop/task_{1,2,…,17}_plan.md` was refused with "Permission to use Bash has been denied because Claude Code is running in don't ask mode"; the same `grep` on one literal file path ran
- **cost this run:** 17 separate heading reads instead of one

## `bash -n` on an edited shell template was refused in two implementer units
- **category:** tooling-gap
- **evidence:** harvested from `layer-implementer` returns: Task 1 (`cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/lib/harness-run-lib.sh`) and Task 2 (`cli/templates/scripts/remote-run.sh`) each report their plan's `bash -n` check "refused by the tool layer"; both fell back to `bash scripts/typecheck.sh`'s shell-parse step
- **cost this run:** two units' planned parse checks replaced by the whole-tree typecheck's parse step; recorded as plan deviations in `task_1_plan.md` and `task_2_plan.md`

## `cp`, a `cd` compound and a two-file test command were refused in implementer units
- **category:** tooling-gap
- **evidence:** harvested from `layer-implementer` returns: Task 17 reports `cp` refused when re-copying the three self-adopted scripts from `cli/templates/scripts/` (applied with the file tools, confirmed by `cmp`) and a `cd` compound refused (re-run as `git -C <repo_root> grep …`); architecture Finding 2's unit reports `bash scripts/python-service.sh --package devscene-flow-host test` with two test files in one call refused, then each file run alone passed
- **cost this run:** one unit's script re-copy done by hand-applied diffs; extra refused calls in two units

# User-review fix round 1 — a resumed commit park can no longer tick a loop unit without its work

## The per-unit layer-reviewer's test, lint and typecheck runs were refused
- **category:** tooling-gap
- **evidence:** harvested from the `layer-reviewer` return for Finding 1, layer `devscene-flow-host` (`harness-runs/user_review_fix_plan_point_reviews/feat_entry_loops_budget_stop_fix_plan/item_1/review_0.md`): "the tool layer refused my runs of the package's tests, lint and typecheck, so I ran none of them" — its PASS rests on reading alone
- **cost this run:** one per-unit review graded without executing any check; the implementer's own runs and Phase G round 1's `pass` are the only executed evidence for the unit

## Two reviewers ran on every unit and produced no change
- **category:** optimization
- **evidence:** `layer-reviewer` ran on 1 of 1 fix units (Finding 1, 2 layer passes: `item_1/review_0.md`, `item_1/review_1.md`), both `PASS` at iteration 0; the fix-plan `architecture-reviewer` gate ran on 1 of 1 fix plans, `PASS` at round 0 (`harness-runs/architecture_user_review_reviews/feat_entry_loops_budget_stop/user_review_1/review_0.md`, the only round file; no business-parity folder, `phases.parity` false)
- **cost this run:** 3 reviewer dispatches that changed nothing; their Should Fix / Nice to Have findings were left unactioned by design
