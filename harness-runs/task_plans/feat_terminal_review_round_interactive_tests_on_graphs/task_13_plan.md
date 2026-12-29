### Task 13 — Bring the suites up to the update in line

**Goal:** The suites on a typed round's start, planning, fixes and UI-test plan update expect the run to go on by itself at `R4`.

**Depends on:** Task 12: `with_ui_tests(titles)`, a scripted `qa-tester`, `drive_session` without `tests`, `stops_before_gates` after the tick of `R4`, and a round with no UI-test plan, whose `R4` the run ticks at once.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`
- `devscene-flow-host/tests/test_terminal_round_agreement.py`
- `devscene-flow-host/tests/test_terminal_fixes_agreement.py`
- `devscene-flow-host/tests/test_terminal_ui_test_plan_agreement.py`
- `devscene-flow-host/tests/test_terminal_ui_test_plan_interruptions.py`
- `devscene-flow-host/tests/test_terminal_ui_test_plan_users_changes.py`

**Work:**

- [ ] Change the expectations that end at `next: R4` with nothing tested, and add no case but the one named below. A case about an earlier step stops where that step ends: with `until` at the node `test`, or before the gates. A UI-test plan the run now reads needs the readiness section `records/readiness.py` reads; `_UI_PLAN` in `test_terminal_round_starts.py` has none.
- [ ] `test_terminal_round_starts.py`: `user_review_interactive_tests` joins `_LATER_WALKS`, between the update and the gates. The cases on the tests themselves:
  - an uncommitted tick of `R4` is taken back, and the tests come next: kept, with the run making them;
  - a newer review file dropped during the interactive tests: dropped while a tester is out. The round goes on to its end with the older round's files, and the next `run` starts round 2;
  - one that asserted what the session finds at the hand-over loses its subject. Remove it when the hand-over cases of `test_terminal_review_round.py` prove the same.
- [ ] One case added there: an edit of the current review file while a tester is out. Its return is taken, the file is screened, and only then does the next agent go out.
- [ ] The agreement suites compare with a headless round, whose tests are skipped. `with_qa_skipped(…, "R4")` stays, and the tick of `R4`, a commit of its own, is the difference each docstring names.

**Verification:**

- `grep -n "tests_pass"` over the six files has no hit, and no call of `drive_session` there passes `tests=`.
- Every docstring that gives the interactive tests to the session is corrected.
