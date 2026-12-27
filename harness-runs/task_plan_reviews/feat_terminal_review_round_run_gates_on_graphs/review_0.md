# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_7_plan.md` — an existing suite that Task 5 breaks is in no task's targets**
   `devscene-flow-host/tests/test_terminal_ui_test_plan_users_changes.py` is named nowhere in the plan. Task 5 changes two behaviours its cases assert:
   - `_assert_updated_and_the_next_run_starts_the_newer_round` leaves round 1 with `R3` and `RU` resolved, `R4` and `RG` open, and round 2's review file on disk. It then expects the next typed `run` to hand out round 2's `fix_plan_writer`. Under Task 5's `fixing` rule that `run` stays with round 1 and hands over at `R4`. Two tests use the helper: `test_a_newer_review_file_dropped_while_the_writer_is_out_waits_for_the_next_run` and `test_a_newer_review_file_dropped_at_a_question_waits_for_the_older_rounds_update`, each in both kinds of checkout.
   - `test_an_edit_of_the_plan_made_before_a_session_takes_over_is_put_back` plants a headless ledger (`typed=False`, so `R4` is `[-]`) and expects a typed drive to end at `next: RG` (`self._next`). Under Task 5 that drive goes on to the gates.

   Task 7 lists only the sibling `test_terminal_ui_test_plan_interruptions.py`. The first behaviour also breaks `_assert_the_next_run_starts_the_newer_round` in `test_terminal_fixes_users_changes.py`, where `RU` is `[-]` and `RG` is open. Task 7 does target that file, but only "where a run's end changed", and it does not state Task 5's rule on a newer review file, which is what moves this expectation. Found by reading the code, not by a run.
   **Raised against:** "`test_terminal_ui_test_plan_interruptions.py` and `test_terminal_round_observations.py` beside it, only where a run's end changed"
   **Must hold:** every existing suite whose expectations Task 5 changes is a target of a task that says which expectation moves and why.
   **Class:** Wrong build
   **Failure:** If the implementer builds Tasks 5 to 12 as written, then the newer-review-file cases and the headless-takeover case of `test_terminal_ui_test_plan_users_changes.py` fail on the finished branch, and no task may repair them.
   **Fix:** In `task_7_plan.md`, add `test_terminal_ui_test_plan_users_changes.py` to `### Targets`. Restate Task 5's rule under `**Depends on:**`: with `R3` and `RU` resolved and `RG` open in `HEAD`, a fresh typed `run` goes by the ledger's round. Widen the last `**Work:**` bullet, the target line's "only where a run's end changed" and the second `**Verification:**` bullet to cover the cases, in this suite and in `test_terminal_fixes_users_changes.py`, that expected the next `run` to start the newer round. Such a case either asserts that round 1 stays at work, or commits a resolved `RG` first and then asserts that round 2 starts. The takeover case ends before the gates the way the other older suites do.

## Should Fix
1. **`task_5_plan.md`, `task_6_plan.md` — the suites left red until Tasks 7 and 8 are not named.** From Task 5's commit on, typed drives in `test_terminal_review_round.py` (repaired by Task 6), in the older round, fixes and UI-test plan suites (Task 7) and in `test_terminal_round_starts.py` (Task 8) no longer end at `next: RG`. Later tasks target them, so this is not a Must Fix. Name them in Task 5 with the task that repairs each, so its implementer and reviewer can tell an expected failure from a new one.
2. **`task_5_plan.md` — "Each keeps its other expectations" does not hold for every case.** In `test_engine_run.py`, the cases that call `_starts_the_newer_round` with `RG` still open also change which round the next `run` starts. Say so in that bullet.
3. **`task_5_plan.md` — a question open at the graph's `push` node after `RG` is committed.** The engine keeps the gates row unresolved for such a park, whatever `RG`'s mark says. With a newer review file on disk, the `run` that follows the user's answer finds `RG` resolved in `HEAD`, starts the newer round and discards the saved walk, so the older round's documentation phase and closing steps never run. Say whether that is meant. If it is, add it to the cost Task 22 records and to Task 21's text on a newer review file.
4. **`task_12_plan.md` — a file the task may edit is missing from `### Targets`.** The task tells the implementer to fix `devscene-flow-host/src/devscene_flow_host/host/observations.py` when a case fails for a reason in the source. List it there with that condition.
