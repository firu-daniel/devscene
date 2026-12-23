# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_1_plan.md` lets the watcher report a run as completed when the driver answered `stopped: unfinished` and no commit holds the `INDEX`** — `harness-runs/task_plans/feat_docs_catalog_index_driver/task_1_plan.md`.
   This was Should Fix 2 of round 0. It is regraded because it meets both conditions of `finding_grades.md`: a stated requirement is not met, and the failure sentence can be completed from the code. The code facts are the same as in round 0; they were confirmed by reading, not by a run.
   The path: `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py` → `save` ticks the box on disk, the commit is refused twice, and opening the box again fails. That failure is only logged (*"was not opened again"*), and the row answers `unfinished`. A full disk can cause both failures. The checklist on disk then reads as finished. In `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit`, the `finished:*` arm becomes `unfinished` only when a check is configured, so with none configured the run is `completed`. Today the still-open `INDEX` hides this; once the `INDEX` is the last box, nothing does. A completed run gets no next launch, so `reopen_uncommitted_ticks` never repairs the tick.
   With a check configured the status is right, but the detail says the end-of-run checks are owed, and Task 5 makes `/devscene:branch-status` tell the user that every entry is done.
   The task prompt decides otherwise: *"an index that cannot be written, or whose commit is refused, keeps its box open and ends the run as unfinished"*.
   **Raised against:** "so the arm depends on `hr_end_of_run_checks_configured "$MAIN_REPO"` alone"
   **Must hold:** A docs run whose driver answered `stopped: unfinished` is never classified `completed`, whatever the checklist on disk says and whether or not a check is configured, and its detail does not say that only the end-of-run checks are owed.
   **Class:** Wrong behaviour
   **Failure:** If the run driver does `save` for the `INDEX`, has its commit refused twice and cannot open the box again, then `classify_run_exit`, with no check configured, reads the ticked checklist and reports the run as `completed` although no commit holds the index.
   **Fix:** In `task_1_plan.md`, have `classify_run_exit` treat a `docs` run's finished checklist after `stopped: unfinished` as `unfinished` before it asks `hr_end_of_run_checks_configured`, with a detail that names the driver's stop and points to the run log. It must contain neither `the end-of-run checks are still owed` nor the claim that the checklist was read as open. Every other stop kind keeps the task's present rule. In the second Work bullet, replace the sentence that keeps the owed-checks detail for `stopped: unfinished`. In the tests bullet, change the `stopped: unfinished` case over a finished checklist to run with a check configured and with none, each expecting `paused` / `unfinished`, no `completed` notification and the new detail. Bring the comment bullet in line.

## Should Fix
1. **Story index (`feat_docs_catalog_index_driver_story_plan.md`) — the scope register misses one corpus target of the plan.** Raised in round 0 and still open.
   `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `` ## Final entry — `INDEX` `` is Task 4's target and has no row. The command, run again, lists the 24 files of rows 1 to 24 and not this one, and the procedure entry does not reach it. Task 4 already plans the work, so nothing is left undone.
   **Fix:** add a row with disposition `change`, Task 4, and widen the command by the alternative `Final entry — `, so the pattern ends `…|endOfRunChecks|end-of-run check|Final entry — `.
2. **`task_15_plan.md` — the classification it documents follows Task 1's present rule.** Its fourth background bullet says that with no check configured a finished checklist is `completed`. Once Must Fix 1 is applied, that is false after `stopped: unfinished`.
   **Fix:** add that exception to the bullet, so `docs/watcher.md` states it.

## Nice to Have
1. **`task_4_plan.md`** — in the first Work bullet, the sentence *"Where it exists" is needed because `docs-writer` returns a `blocker` …* follows "State beside it:" and can be read as text for the instruction file. The task's last Verification bullet excludes reasons, so mark the sentence as background for the implementer.
