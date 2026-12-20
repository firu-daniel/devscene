# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_1_plan.md` — the `redo` edge starts the writer again with no limit**
   `commit_update`'s `redo` edge leads back to `ui_tests_writer`, and the graph declares no counter, so this is an automatic retry with no bound. Nothing else bounds it: `host/run_control.py` → `planning_limits` sets `dispatch_cap=None`, GraphScene's attempt limit counts failed attempts and not completed ones, and a local run has no deadline. The edge is taken whenever the plan files differ from what the writer left, a case Task 5's own suite names ("a person's edit after the writer returned is `redo`"). `user_review_fixes.graph.json` has the same kind of edge, `no_work`, and caps it with a `redo` counter of 2. The plan repeats this entry of `harness-runs/lessons.md`: "Every automatic retry in an unattended path is bounded by a count or a deadline. When the bound is reached, send exactly one notification naming the error and the manual way on, then stop retrying." Confirmed by reading the graph table, `planning_limits` and GraphScene's run loop; no walk was run.
   **Raised against:** "no counters, no reports, no `ledger` edge" and "`redo` → `ui_tests_writer`"
   **Must hold:** the number of times one drive starts the writer again through `redo` is capped, and reaching the cap parks the round once, with the reason and the manual way on.
   **Class:** Broken contract
   **Failure:** If the run driver takes `commit_update`'s `redo` edge each time a plan file changes between the writer's return and its commit, then it starts another `ui-tests-plan-writer` session every time, with no count or deadline that stops it and no question to the user.
   **Fix:** In `task_1_plan.md`, declare a `redo` counter with a cap, as `user_review_fixes.graph.json` does, increment it on the `redo` edge, and give the edge an `onCap` to a stop binding with a reason. In `task_6_plan.md`, turn that stop into one park that carries the round line, a `user_review_ui_test_plan <node>` raiser, the cause and what to do. In `task_7_plan.md`, state where the drive enters once that park is answered. In `task_8_plan.md`, have the `update-tick` check hold the increment and the cap.

## Should Fix
1. **`task_5_plan.md`, `task_6_plan.md`, `task_7_plan.md` — a failed `commit_questions` is described in two ways.** Task 5 says a failed commit keeps the record "so the answered park runs that commit again alone", and `function_failure_park`'s text says that answering re-runs the node. Task 7 starts at the writer instead, because the questions are gone, and the writer's run first returns the plan to `HEAD`. Limit Task 5's sentence to `commit_update` and `tick`, and have Task 6 give this one park text that says the writer runs again from the committed plan.
2. **`task_11_plan.md` — the STOP case can contradict the design.** GraphScene reads STOP only before a set. A writer that returns after the STOP file appears is recorded, the walk halts at `commit_update`, and the next drive commits that update without starting the writer. State that the STOP case uses a writer run that did not deliver, or add the returned-then-stopped case with its own expectation.
3. **`task_9_plan.md` — a module docstring goes stale.** `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` lists every row's narration prefix, with `[fixes-drive] ` last for the `user_review` engine. Add `[uitests-drive] ` there.
4. **`task_12_plan.md` — two more README lists name every row's prefix.** The `--log` row of the command's argument table and the list of what the driver writes beside the log both need `[uitests-drive] `.
5. **Story index, `## Scope register` — one changed file has no row.** Task 13 changes `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a), and no derivation entry reaches it. Widen entry A with `user_review_fixes. origin` (the file's text reads "of any `user_review_fixes` origin") and add the `change` row, Task 13.
6. **Story index, derivation entry C — `\bRU\b` matches nothing with `git grep -E` on macOS.** `git grep -lw "RU"` finds files that the alternative alone does not. Every file it prints in the entry's scope is already a row, so no site is missing. Use a separate `git grep -lw "RU"` entry.

## Nice to Have
1. **`task_14_plan.md` — with `phases.qa` off, the hand-off prompt still says the UI-test plan update is done.** The ledger's `RU` is `[-]` there, so the session does the right thing. The clause could name the update only when the phase is on.
