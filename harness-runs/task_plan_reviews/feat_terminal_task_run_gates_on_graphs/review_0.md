# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — `verdict_stands` asks for a file the gate script never writes over uncommitted files**
   Task 2 exists for the case where the user has uncommitted files outside the state directory. In that case the lane never holds `<label>.commit`: `cli/templates/scripts/run-test-suite.sh` sets `start_commit` and `finish_commit` through `clean_tree_commit_var`, which leaves both empty when `git status` lists anything outside the state directory, and it writes `$commit_file` only when both are non-empty (header, `BESIDE THE LOG`: `.commit` is written "only by a worker that found the tree clean outside the state directory at its start and its finish"). So `verdict_stands` is false in every case the task is for, and true only on a clean tree, where the script already reuses the verdict itself. The task's second verification bullet pins the defect ("It does not stand … without the `.commit` file"), while its first asks that the verdict stand "with an unchanged uncommitted file"; a planted suite that writes `.commit` over uncommitted files would pass both and hide it. The index's first `Top risks:` entry and Tasks 5, 12 and 13 ("The round is not started again after the answer") rest on this rule.
   The reason the task gives also fails there: `host/gates_templates/rerun_note.md` tells the user to delete `<commit_path>`, a file that does not exist after a round over uncommitted files.
   **Raised against:** "the lane's `<label>.commit` file is there"
   **Must hold:** After a round that ran over the user's uncommitted files, for which `run-test-suite.sh` writes no `.commit`, the finished verdict stands while nothing the gates read has changed; and the step a round-cap or writer question gives for a fresh run in the same checkout does start one, over a clean tree and over uncommitted files alike.
   **Class:** Wrong build
   **Failure:** If the implementer builds `verdict_stands` as Task 2 states it, then a typed run with one uncommitted file of the user's runs the whole suite again after every answered question of a failed round, because `run-test-suite.sh` wrote no `.commit` for that round.
   **Fix:** In `task_2_plan.md`, drop the `.commit` condition from `verdict_stands` and its verification case. Decide instead from the started-round record, the lane's verdict, `same_content_outside` and the fingerprints. State how the user's "fresh run" step works for a typed round: either a file that exists in both cases is the one the question names (the `started_rounds` record, for example, with its deletion making the verdict not stand and the script's own reuse not apply), or the record notes whether the round left a `.commit` and the question names what to delete accordingly. Add the template and the module that fills it to the targets if their text changes, and keep the headless text as it is. Add a verification case with a lane that holds a verdict and no `.commit` over an unchanged uncommitted file, where the verdict stands, and one where the question's step was taken, where it does not.

## Should Fix
- **`task_4_plan.md` — "unless `HEAD` holds that plan complete" has two readings.** `host/gate_rounds.py` calls an index complete when it is tracked and has no open entry. By that meaning a plan just committed with open findings is not complete, so a call killed between that commit and the walk's next step leaves the plan unit open. Say which test applies at `commit_plan`, for a fresh plan and for one in answer mode, whose earlier version `HEAD` already holds.
- **`task_9_plan.md`, `task_10_plan.md`, `task_14_plan.md` — the test-only variable that shortens a call has no name.** Task 9 creates it, Task 10's planted run needs it to make a round outlast a call, and Task 14 documents it. Name it in all three.
- **Story index, `## Context` — two sentences state contracts between tasks.** The new action's name and the session's second issue of the first command are the interface of Tasks 3, 9 and 16, which already restate them. The Context can say that a call may end while a round runs, and that the session hands back after the interactive tests.
- **Story index, `## Scope register`, rows 22, 26 and 27 — some sites are bare file names.** `docs_catalog/README.md`, `legs-detached.sh` and others do not resolve as written. Give each its full path.

## Nice to Have
- **Story index, `## Scope register`, row 3.** No derivation entry reaches `plugin/instructions/terminal_walk.md`. Adding `action: dispatch` to entry A's pattern would reach it.
