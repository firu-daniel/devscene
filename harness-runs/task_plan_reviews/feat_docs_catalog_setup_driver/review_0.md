# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_4_plan.md` — registering the `docs` engine breaks two existing cases in a suite the task does not edit**
   `host/phases.py` → `ENGINES` is `tuple(PHASE_TABLES)`, and `commands/run_driver.py` → `parse` renders it into the usage fault. `devscene-flow-host/tests/test_run_driver_command.py` → `test_a_malformed_command_line_is_a_usage_fault` asserts the exact texts `unknown engine 'review' (known: task, user_review)` and `unknown engine 'bogus' (known: task, user_review)`. The `PHASE_TABLES` row Task 4 adds changes both to `(known: task, user_review, docs)`. That suite is not among Task 4's targets, and Task 4 does not mention it. The update comes only in Task 6, so the commits of Tasks 4 and 5 leave the suite failing.
   **Raised against:** "the `PHASE_TABLES` row `DOCS_ENGINE: ()` after the other two"
   **Must hold:** The task that adds `docs` to `ENGINES` also updates every existing test expectation that addition changes, so no task's commit leaves an existing suite failing.
   **Class:** Wrong build
   **Failure:** If the implementer adds "the `PHASE_TABLES` row `DOCS_ENGINE: ()`" as Task 4 says, then `test_a_malformed_command_line_is_a_usage_fault` in `devscene-flow-host/tests/test_run_driver_command.py` fails for the engines `review` and `bogus`, and Task 4 neither edits nor names that file.
   **Fix:** In `task_4_plan.md`, add `devscene-flow-host/tests/test_run_driver_command.py` to `### Targets`, extend the `test_core_agreement.py` / `test_phases.py` Work bullet to change the two expected texts to `(known: task, user_review, docs)`, and name the suite under `**Verification:**`. In `task_6_plan.md`, drop the unknown-engine clause from the cases bullet, and say in `**Depends on:**` that Task 4 already updated those two texts.

2. **`task_15_plan.md` — `docs/instruction-files.md` is told to cite a file that no task creates**
   The third Work bullet has the implementer list the graph's copy under `scripts/flows/`. The story index says those copies "are re-rendered in a separate commit after the merge" and "No task edits them", and Task 1 forbids any change under `scripts/`. `scripts/flows/docs_catalog_setup.graph.json` therefore does not exist anywhere on this branch. The same task's Verification requires that "Every file, symbol and test the new text names exists", so the bullet and the check cannot both be met.
   **Raised against:** "add the graph and its copy under `scripts/flows/` to the citers of `plugin/instructions/prompt_injection_screen.md`"
   **Must hold:** Every path Task 15 has the documentation name exists on the branch when the task is committed, and the task's Work and Verification can both be satisfied.
   **Class:** Wrong build
   **Failure:** If the implementer follows "add the graph and its copy under `scripts/flows/`", then `docs/instruction-files.md` cites `scripts/flows/docs_catalog_setup.graph.json`, which does not exist on the branch, and the task's own check that every named file exists fails.
   **Fix:** In `task_15_plan.md`, have the bullet add only `cli/templates/scripts/flows/docs_catalog_setup.graph.json` to the citers, and state that the `scripts/flows/` copy is not cited because it does not exist until the re-render after the merge.

## Should Fix
1. **`task_8_plan.md`** — Task 7 states the header its new suite owes; Task 8 creates `test_docs_catalog_setup_interruptions.py` without saying so. `.claude/context/conventions.md` → `## The testing bar` requires the opening *"The rule this file exists to enforce"* and a list of what is left uncovered. Name it in the Work list.
