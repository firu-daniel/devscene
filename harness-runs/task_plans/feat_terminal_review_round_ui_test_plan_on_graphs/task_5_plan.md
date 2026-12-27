### Task 5 — Let the shared planted round update its UI-test plan

**Goal:** `round_planning_run.py` can have a round's UI-test plan updated on both routes, and the agreement suites of the planning and the fixes hold again with `phases.qa` on.

**Depends on:** Task 4. With `phases.qa` on, a typed round ends in `action: done` once `RU` is ticked, its `next:` the first open entry after it.

**What is there.** `RoundPlanningRun` drives a round headless or through a stand-in for the session. Its commit wrapper writes a `STOP` file once the commit that ticks `R3` landed, which ends a headless drive where a typed round ended until now. Kills, refusals and held pushes are named by a finding's number. `task_planning_run.py` has `UI_WRITER`, `UI_INDEX` and `writes_ui_tests`, and `ui_test_plan_drive_run.py` scripts the writer for headless drives alone.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/test_terminal_round_agreement.py`
- `devscene-flow-host/tests/test_terminal_fixes_agreement.py`

**Work:**

- [ ] A headless drive ends after the commit that ticks `RU` when the run has `qa`, whether `ui-test-plan` or `ledger-flip` made it, and after `R3`'s otherwise. `ui-tests-plan-writer` is scripted on both routes, with an answer for each return: a plan, nothing to add, `no_ui`, questions with and without an edit, a blocker.
- [ ] `plant_fixed` commits a round whose fixes are done: `plant_planned`'s files with every finding `[x]` and `R3` ticked, and, when given, a UI-test plan. With `typed` its ledger is a session's, else a headless round's with `R4` `[-]`.
- [ ] `refuse_commit_of`, `hold_push_after`, `lose_branch_after` and `kill_at_push_after` also take an artifact's kind, as `kill_at_commit` does. A headless drive can be cut at the writer.
- [ ] `plant_finished_round(typed=True)` with `qa` leaves the update's saved walk as well.
- [ ] The cases of the two agreement suites with `qa` on script the writer and end after `RU`. Their comparison covers the update, and their literals gain its prompt, its commit and its tick. No other expectation changes.

**Verification:**

- The two agreement suites pass with the cases they had. Their diffs touch the `qa` cases alone.
- The module docstring says where a drive stops with and without `qa`, and what `plant_fixed` commits.

**Deviations from plan:**

- **Assumption:** after a finding's commit, `hold_push_after` and `lose_branch_after` still leave the wrapper's own pushes landing, as before; only after an artifact's commit do they answer `held` or `gone` too. Reversible: one marker file in the planted wrapper decides it, and changing it for findings could move expectations of suites this task does not edit.
- `plant_fixed`, the kinds the four failure methods take, a headless cut at the writer, the saved walk of `plant_finished_round` and the writer's answers no agreement case uses were run by a scratch probe on both routes, since the two suites keep the cases they had. Tasks 6 to 10 hold them in committed cases.
- A held push of the update asks its question only when the branch has an unpushed commit that changes a workflow file and a ref of `origin`, which the planted run has neither of. `hold_push_after` alone makes the update narrate `the push did not land: held` and end.
