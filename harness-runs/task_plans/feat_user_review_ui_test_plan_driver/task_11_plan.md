### Task 11 — Prove that an interrupted update is done again

**Goal:** Show that a stop, a pause, an overload, a park or a lost session costs no committed update, commits no half-written one and does not park the next launch.

**Depends on:** Task 10, which writes `tests/ui_test_plan_drive_run.py` → `UiTestPlanRun`. From its base classes it has `killed_drive(at, …)`, which kills a drive at an agent's session, leaving the given files, or at a named commit; `lose_walk`; `publish_for_real`; and `clone_afresh`.

**What the code under test does.** The record `state/.flow_walker_state/open_ui_test_update/feat_x.json` says that an update is unfinished and what its writer left. The next drive restores the plan from `HEAD` and runs the writer again, or commits exactly what the record names. `lose_walk` removes that record with the walks, so a case for a discarded walk removes `state/.flow_walker_state/user_review_ui_test_plan/` alone.

### Targets

- `devscene-flow-host/tests/test_user_review_ui_test_plan_interruptions.py` (new)

**Work:**

- [ ] Cut off while the writer runs, by a STOP, by three undelivered runs and by a kill, each with half-written edits to a committed plan and with a half-written first plan, and with the walk kept and discarded. The next drive does not park, starts the writer from the committed plan and lands one update. `git log -S` finds the half-written text in no commit.
- [ ] Killed at the `ui-test-plan` commit, with `RU` ticked on disk alone. No later commit carries that tick without the plan, and the update lands once. A commit refused once parks, and its answer runs that commit again with no writer started.
- [ ] A new job in a fresh clone: with the record and the saved walk copied in, and the new per-test files but not the changed index, as the state bundle restores them, the writer runs again and no mixed plan is committed. After a landed update, a fresh clone with nothing copied in starts no writer.
- [ ] The time limit: a drive that implemented the round's fixes stops `budget` before the writer when `HARNESS_JOB_DEADLINE_EPOCH` is too near, with every fix pushed; the next drive runs the update first, whatever time it has left.
- [ ] With no unfinished update, a person's modified plan file parks the launch and stays as it is: before the first update has started, and after a questions park whose edits were committed. With an unfinished one, a modified source file still parks.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_ui_test_plan_interruptions.py` passes.
- A drive is cut off at an agent's session or at a commit, never after a time.
