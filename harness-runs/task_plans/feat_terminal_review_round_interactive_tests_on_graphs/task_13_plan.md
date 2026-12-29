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

**Deviations from plan:**

- `bash scripts/typecheck.sh`, run as written over the whole tree, prints `FAIL: typecheck (exit 1)`. Its one failing check is `python-service: check: devscene-flow-host typecheck`, with 9 `mypy` errors, all uses of the `tests_pass` and `tests=` that Task 12 removed, in three suites of Task 14: `tests/test_terminal_round_observations.py`, `tests/test_terminal_review_gates_users_changes.py` and `tests/test_terminal_review_gates_agreement.py`. None is in a file this task edited. The whole-tree run of the Run gates phase verifies it.
- `test_terminal_round_starts.py`: `test_the_hand_off_after_an_update_leaves_what_the_session_needs` is removed, since no session takes over after the update. What it held is in other cases: the update's commit and the open `R4` in `test_terminal_review_round.py` → `test_the_last_fix_hands_out_the_updates_writer_and_its_commit_hands_out_the_first_tester`, the four endings of an update in `test_terminal_ui_test_plan_agreement.py`, the cut writer in `test_terminal_ui_test_plan_interruptions.py`, and the answered pair of a later step in `test_a_round_with_and_without_findings_is_committed_up_to_its_gates`.
- `test_no_gate_round_starts_until_the_tick_of_the_interactive_tests_is_committed` had the session tick `R4` and fail to commit it. The run ticks it now, so the case has that commit refused instead.
- **Assumption:** a case of `test_terminal_round_starts.py` about the update stops through the `STOP` file after the tick of `RU`, with the suite's own `last="RU"`, not with `until` at `test`, which needs a dev server. Reversible: one argument per case.
- `test_terminal_ui_test_plan_agreement.py`, a deleted remote branch: a typed run whose branch stays deleted now exits `1` after the update, with `publish: the remote deleted this run's branch`, because the row of the interactive tests publishes before it starts. The gates' row does the same. The case has the branch back before the update's answer, and only the update's own push find it deleted again.
- `test_terminal_ui_test_plan_interruptions.py`: a PAUSE placed while the update's writer is out now stops the round after the update's commit, before the interactive tests. It stopped nothing before.
