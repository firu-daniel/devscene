# Script-driven planning — 2026-12-03T09:18:01Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #1 plan_writer (task-plan-writer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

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
- **evidence:** #5 architecture_review (architecture-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #6 plan_review (task-plan-reviewer): 4 denial(s)
- **cost this run:** 4 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #7 plan_writer (task-plan-writer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #8 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #9 plan_review (task-plan-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## Script-driven planning node sessions (devscene-planning-driver returned 0)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 1 plan_writer task-plan-writer 1/3 returned 1236s 10.445535400000002; 2 architecture_review architecture-reviewer 1/3 FAIL 194s 2.48032; 3 plan_review task-plan-reviewer 1/3 FAIL 413s 5.177424400000001; 4 plan_writer task-plan-writer 1/3 returned 83s 0.8379186; 5 architecture_review architecture-reviewer 1/3 PASS 141s 2.339275; 6 plan_review task-plan-reviewer 1/3 FAIL 445s 5.456535999999999; 7 plan_writer task-plan-writer 1/3 returned 502s 2.8920186; 8 architecture_review architecture-reviewer 1/3 PASS 35s 0.6116130000000001; 9 plan_review task-plan-reviewer 1/3 PASS 189s 1.6016125999999997
- **cost this run:** 9 node session(s)

# Task run (Phase D)

## The plan needed 3 review rounds to converge
- **category:** optimization
- **evidence:** 3 distinct round indices across the plan gates: `harness-runs/task_plan_reviews/feat_phase_driver/review_0.md` (verdict: FAIL), `review_1.md` (FAIL), `review_2.md` (PASS); `harness-runs/architecture_reviews/feat_phase_driver/review_0.md` (FAIL), `review_1.md` (PASS), `review_2.md` (PASS); parity gate off. The net-new vs re-raised split could not be established: the round files carry severity headings only (`## Must Fix` / `## Should Fix` / `## Nice to Have`), no per-finding headings to match across rounds.
- **cost this run:** 2 FAIL rounds before the PASS round (9 planning node sessions, per the script-driven block above)

## Two end-of-branch reviewers raised the same open-mark duplication finding
- **category:** optimization
- **evidence:** Phase A2 `architecture-reviewer` return (outcome PASS, no file written) listed advisory Should Fix "the open-mark value is retyped outside its owner" (`host/phases.py` / `host/engine_run.py` `_OPEN`); Phase B `branch-reviewer` index `harness-runs/code_reviews/feat_phase_driver_code_review.md` → `### 2. The ledger's open mark and the graph-file suffix are retyped in second modules instead of imported from one owner`. Fixed once, in commit 7c510c3a.
- **cost this run:** one finding produced by two reviewer dispatches

## A clean architecture PASS dropped advisory findings, one of which no later reviewer re-raised
- **category:** silent-failure
- **evidence:** Phase A2 `architecture-reviewer` returned outcome PASS and, per its contract, wrote no file; its return text carried 2 Should Fix and 1 Nice to Have. Should Fix "a new watcher mirror is not declared by its owner and no test holds the two equal" (`cli/templates/scripts/autonomous-watcher.sh` → `PLANNING_DRIVER_RAISED_BY_SUFFIX` vs `devscene-flow-host/src/devscene_flow_host/host/run_records.py` → `RAISED_BY_SUFFIX`) does not appear in `harness-runs/code_reviews/feat_phase_driver_code_review.md`, and the Phase C2 `skeptic-reviewer` returned PASS with no net-new findings; the Nice to Have (`host/engine_run.py` → `run_engine` calling `planning_resolved` for every row) likewise appears in neither.
- **cost this run:** one Should Fix and one Nice to Have exist only in the session transcript and are unaddressed on the branch
- **hypothesis:** (guess) Should Fix items carried only in a PASS return have no durable artifact for the later reviewers to reconcile against.

## The permission profile refused a byte copy during the self-adopted script re-render
- **category:** tooling-gap
- **evidence:** Task 13 `layer-implementer` return: "`cp` was refused by the permission profile"; it re-applied the branch's template diff to `scripts/autonomous-watcher.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/unit-commit-lib.sh`, `scripts/commit-on-branch.sh` and `scripts/run-analytics.sh` hunk by hunk with the Edit tool, then verified byte equality with `git diff --no-index --quiet`.
- **cost this run:** a copy task done as manual hunk edits (Task 13: 56 tool uses)

## An implementer could not delete its own scratch probe file
- **category:** tooling-gap
- **evidence:** Task 5 `layer-implementer` return: the probe it ran via `bash scripts/scratch-run.sh harness-runs/scratch/task5_digest.py` "is still under the scratch directory: deleting it was refused"; the file is git-ignored.
- **cost this run:** one stray untracked file left under `harness-runs/scratch/`
