### Task 6 — Move the fix-planning, fixes and UI-test plan suites off the `RG` hand-off

**Goal:** The suites that drive a round's earlier rows end at a stop the driver still has, since a drive no longer hands off at `RG`.

**Depends on:** Task 5. Its contract: an `in-session` answer makes the driver run the run copy's `run-test-suite.sh`; no drive answers `next: RG`. A launcher step `fake_launcher.refuse(<reason>)` makes the round's Run gates row park, and the drive answers exit `3` with `stopped: park`, then its `consumed:` and `held:` lines where it has any.

These suites check fix planning, fixes and the UI-test plan update, not the gates. Their shared fixture answers `in-session` to every gate round only to stop the drive there.

### Targets

- `devscene-flow-host/tests/fix_plan_drive_run.py`
- `devscene-flow-host/tests/fix_item_drive_run.py`
- `devscene-flow-host/tests/ui_test_plan_drive_run.py`
- `devscene-flow-host/tests/test_user_review_fix_plan_drive.py`
- `devscene-flow-host/tests/test_user_review_fix_plan_interruptions.py`
- `devscene-flow-host/tests/test_user_review_fixes_drive.py`
- `devscene-flow-host/tests/test_user_review_fixes_interruptions.py`
- `devscene-flow-host/tests/test_user_review_ui_test_plan_drive.py`
- `devscene-flow-host/tests/test_user_review_ui_test_plan_interruptions.py`

**Work:**

- [ ] `fix_plan_drive_run.py`: script the launcher to refuse every gate round, and state in the docstring that the round's Run gates row parks there. Its question is the row's own, so the helper's `questions()` leaves out a question raised by `user_review_run_gates`, and a case that counts questions keeps counting its own row's. Expose the expected stop as one shared constant.
- [ ] The two helpers built on it: adjust only what the changed stop reaches.
- [ ] The six suites: replace each expected `next: RG` answer with the shared stop, with `consumed:` where the case consumed a pair. Leave every assertion about sessions, commits, marks and prompts as it is. A second drive over the open Run gates park answers `stopped: park` again and runs nothing more in that row.

**Verification:**

- The six suites pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `grep -rn 'next: RG' devscene-flow-host/tests` prints nothing.
- No case was deleted, and no assertion about a row before Run gates was loosened: `git diff` shows changes to expected stops and to the shared fixture only.

**Deviations from plan:**

- `questions()` leaves out a `user_review_run_gates` question only when it carries the fixture's own refusal reason. `ReviewGatesRun` inherits the helper, and its suites count that row's questions.
- `files()` leaves the same question out, so the cases asserting that the clarification folder is unchanged keep their assertion as it was.
- A pair another phase raised is now printed as `held:` at the stop, so four expected stops carry a `held:` line.
- Two cases whose names said the drive hands off were renamed, and three suite headers reworded; the cases' bodies change only in the expected stop.
- The shared stop has the same text as any earlier row's park, so the answer alone no longer proves that the drive reached Run gates. The cases' unchanged assertions on commits, marks and questions carry that where they exist.
- `fix_item_drive_run.py` and `ui_test_plan_drive_run.py` needed no change.
