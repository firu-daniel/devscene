# Script-driven planning — 2026-12-04T07:53:28Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #1 plan_writer (task-plan-writer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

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
- **evidence:** #5 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #6 plan_review (task-plan-reviewer): 3 denial(s)
- **cost this run:** 3 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #7 plan_writer (task-plan-writer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #9 plan_review (task-plan-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #12 plan_review (task-plan-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## Script-driven planning node sessions (devscene-run-driver returned 0)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 1 plan_writer task-plan-writer 1/3 returned 1159s 12.3799032; 2 architecture_review architecture-reviewer 1/3 FAIL 210s 3.2575; 3 plan_review task-plan-reviewer 1/3 FAIL 285s 3.1750608; 4 plan_writer task-plan-writer 1/3 returned 313s 2.1998542; 5 architecture_review architecture-reviewer 1/3 PASS 130s 2.2648805999999997; 6 plan_review task-plan-reviewer 1/3 FAIL 351s 4.948860000000001; 7 plan_writer task-plan-writer 1/3 returned 69s 0.6268514000000001; 8 architecture_review architecture-reviewer 1/3 PASS 45s 1.2666931999999997; 9 plan_review task-plan-reviewer 1/3 FAIL 73s 0.6554695999999999; 10 plan_writer task-plan-writer 1/3 returned 45s 0.36346880000000004; 11 architecture_review architecture-reviewer 1/3 PASS 34s 0.7477204; 12 plan_review task-plan-reviewer 1/3 PASS 54s 0.7590412
- **cost this run:** 12 node session(s)

# Task run (Phase D)

## Implementers disagreed on which tree guards a `plugin/**/*.md` edit selects
- **category:** agent-contract
- **evidence:** the `layer-implementer` returns for Task 3 (`plugin/instructions/autonomous_pause_and_ledger.md`) and Task 9 (eight `plugin/` files, including the deletion of `plugin/instructions/run_mode_instructions.md`) each reported "no tree guard was selected". The returns for Tasks 4, 6, 7 and 8, which edited files of the same kind under `plugin/instructions/`, each reported the six guards matched by `plugin/**/*.md` / `**/*.md` (including `test/untrusted-input-corpus.test.mjs`) as selected and run. So 2 of 6 plugin-layer units ran no guard.
- **cost this run:** Task 9 deleted a file `cli/test/untrusted-input-corpus.test.mjs` pins, and that guard did not run in Task 9's unit. The block the story index predicted for Task 9 (`## Context` → **Ordering**) never surfaced. The guard was checked only later, by the Run gates pass in round 2, after Task 10 had landed.

## A self-adopted re-copy could not use `cp`
- **category:** tooling-gap
- **evidence:** the Task 17 `layer-implementer` return says the permission profile refused a plain `cp` from `cli/templates/...` onto `scripts/flow-walker.sh`, `scripts/prompt-injection-screen.sh`, `scripts/flows/task_plan_writing.graph.json` and `harness-runs/flow_progress/README.md`. It re-applied each `git diff --no-index` with the Edit tool instead, then confirmed with `cmp`.
- **cost this run:** four byte-identical copies were rebuilt by hand edits instead of copied.

## Plan-named verification commands were refused in implementer units
- **category:** tooling-gap
- **evidence:** these `layer-implementer` returns report refused commands. Task 1: the plan's standalone JSON-parse check of `cli/templates/scripts/flows/task_plan_writing.graph.json`. Tasks 4 and 7: the plan's exact `## The markers` citation-count command, which contains backticks (both re-ran a shorter string). Task 12: a `for` loop over four test files (re-run file by file). G.4 test-fix Item 1: a Python edit script and a command opening with `cd`.
- **cost this run:** Task 1's graph-parse claim rests on indirect evidence (both walker suites loading the graph), not on the check the plan named.

## Implementers piped single-file test runs through `grep` / `tail`
- **category:** agent-contract
- **evidence:** these `layer-implementer` returns each say test or guard output was piped against the foreground no-pipe rule (`plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 6): Task 1 (`| tail -9` on four guards), Task 6 (six guards through `grep`), Task 7 (`untrusted-input-corpus` through `cd` and a pipe), Task 8 (six guards through `grep`, exit status not captured), Task 10 (two suites through `grep`), and Code-review Item 2's `cli` layer (first attempt, re-run plain). That is 6 units.
- **cost this run:** Task 8's guard run has no captured exit status. Task 1's guard results are, in its own words, not usable as gate evidence until re-run clean.

## The plan needed 4 review rounds to converge
- **category:** optimization
- **evidence:** `harness-runs/task_plan_reviews/chore_remove_run_mode/` and `harness-runs/architecture_reviews/chore_remove_run_mode/` each hold `review_0.md` through `review_3.md`, so there were 4 distinct round indices (no `business_parity_reviews/` folder, because parity is off). `verdict: FAIL` appears in task-plan rounds 0, 1 and 2 and in architecture round 0. Round 3 is PASS in both. The net-new vs re-raised split is not measurable: the round files list findings under `## Must Fix` / `## Should Fix` with no per-finding heading to match across rounds.
- **cost this run:** 3 failed plan rounds before convergence (see the script-driven planning block above for the node sessions they cost).
