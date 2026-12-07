# Script-driven planning — 2026-12-07T09:17:35Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #2 plan_writer (task-plan-writer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #3 architecture_review (architecture-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #4 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #6 architecture_review (architecture-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #7 plan_review (task-plan-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## Script-driven planning node sessions (devscene-run-driver returned 0)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 1 screen_review prompt-injection-reviewer 1/3 SAFE 5s 0.1609328; 2 plan_writer task-plan-writer 1/3 returned 870s 9.1753716; 3 architecture_review architecture-reviewer 1/3 FAIL 168s 2.381823; 4 plan_review task-plan-reviewer 1/3 FAIL 519s 7.170322799999998; 5 plan_writer task-plan-writer 1/3 returned 98s 0.7543288000000001; 6 architecture_review architecture-reviewer 1/3 PASS 132s 2.2446645999999997; 7 plan_review task-plan-reviewer 1/3 PASS 523s 6.526141000000001
- **cost this run:** 7 node session(s)

# Task run (Phase D)

## The same plan-format defect hit three review findings: a fix's Verification named tree guards the fix does not edit
- **category:** optimization
- **evidence:** review-plan-reviewer returned FAIL on `unit_loop_core.md` → `## The test-run rule` point 4 (a plan naming a tree guard the unit neither creates nor edits) for code-review finding 1 and code-review finding 2 (`harness-runs/review_plan_reviews/feat_phase_a_implementation/review_0.md`, must_fix_count 2) and for skeptic-review finding 1 (`harness-runs/skeptic_review_plan_reviews/feat_phase_a_implementation/review_0.md`, must_fix_count 1); each named `tests/test_boundary.py` and `tests/test_layers.py`. Category counted from the two meta-review returns, not from finding bodies.
- **cost this run:** one extra branch-reviewer and one extra skeptic-reviewer adjust dispatch, plus one extra review-plan-reviewer dispatch each (4 dispatches of 34 this session)

## Sub-agents' compound or utility commands were refused, and one unit's verification fell back to reading
- **category:** tooling-gap
- **evidence:** returns reported refusals: Task 11 implementer (a combined edit-then-test command, refused by the permission mode); Task 13 implementer (the plan's per-symbol `git grep -n` compound refused — "this check rests partly on reading rather than one grep per name"); code-review item 1 implementer (both tree guards in one command, refused; rerun one at a time); branch-reviewer adjust dispatch (shell edit refused, both finding files rewritten in full); test-fix-plan-writer (`printenv HOME` refused). Task 5 implementer instead ran six tree guards in one command piped through `tail`.
- **cost this run:** Task 13's cited-symbol verification is weaker than its plan asked; the other refusals cost retries only

## A sub-agent's scratch file could not be removed
- **category:** tooling-gap
- **evidence:** Task 1 implementer flag: "Scratch file harness-runs/scratch/gen_task_implementation_graph.py (gitignored) could not be removed because rm was refused"; the branch-reviewer and skeptic-reviewer also left probes at `harness-runs/scratch/unit_answers_retry_probe.py` and `harness-runs/scratch/skeptic_loop_consumed_probe.py`
- **cost this run:** three gitignored files left in the run copy for manual cleanup

## A task's change broke tests in a file it did not edit, surfacing only at Run gates
- **category:** flow-efficiency
- **evidence:** Task 12 (`3e4fa7e8`) added the `task_implementation` row to `PHASE_TABLES`; gate round 1 (`harness-runs/test_run_logs/feat_phase_a_implementation/task_round_1.log`) failed 3 tests in `devscene-flow-host/tests/test_core_agreement.py`, which Task 12 did not edit; fixed by `harness-runs/test_fix_plans/feat_phase_a_implementation_task_round_1.md` (3 findings), round 2 passed
- **cost this run:** one extra gate round and 5 dispatches (test-fix-plan-writer, architecture gate, 3 implementers)
