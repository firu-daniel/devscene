### Task 10 — Keep the round's statistics, observations and digest drive suites on their subject once the completion row exists

**Goal:** The suites that drive a round's branch statistics, closing observations and clarification digest end to end keep testing those steps alone once Task 11 adds the completion row: their planted ledger carries `R5` `[x]`, so a drive past them hands off `done`.

**Why it is `[x]`.** With `R5` open, each of those drives would also run the completion step, whose commits those suites do not test. With `R5` `[x]` and no saved walk the row is resolved and runs nothing. That already holds before Task 11's row exists: every entry is then resolved, and the drive answers `next: done`. The planted main checkout configures no end-of-run check.

**Where this task stops.** It changes no source. Tasks 13 and 14 plant `R5` open through the keyword this task adds. The Run gates, fix and UI-test plan suites hand off earlier and are not edited.

### Targets

- `devscene-flow-host/tests/review_gates_drive_run.py`
- `devscene-flow-host/tests/review_statistics_drive_run.py`
- `devscene-flow-host/tests/review_observations_drive_run.py`
- `devscene-flow-host/tests/review_digest_drive_run.py`
- `devscene-flow-host/tests/test_user_review_statistics_drive.py`
- `devscene-flow-host/tests/test_user_review_statistics_interruptions.py`
- `devscene-flow-host/tests/test_user_review_observations_drive.py`
- `devscene-flow-host/tests/test_user_review_observations_interruptions.py`
- `devscene-flow-host/tests/test_user_review_digest_drive.py`
- `devscene-flow-host/tests/test_user_review_digest_interruptions.py`

**Work:**

- [ ] **`review_gates_drive_run.py`.** `plant_round` gains the keyword `complete_mark: str = " "`, written as `R5`'s mark in `_LEDGER_TEXT`, as `digest_mark` is `R5c`'s; its docstring and the module's name it.
- [ ] **The three other harnesses.** `ReviewStatisticsRun`, `ReviewObservationsRun` and `ReviewDigestRun` each gain `complete_mark: str = "x"`, handed on beside `digest_mark` on every path that plants a round, and applied where `ReviewStatisticsRun` edits the planted ledger's open lines (`- [ ] R5.` occurs once there). Each docstring says that a drive past the last step it tests hands off `done`.
- [ ] **The six suites.** Every expected hand-off `next: R5` becomes `next: done`, `_NEXT_R5` becomes `_NEXT_DONE`, a test name saying `r5` as the hand-off says `done`, and each header or helper line naming the hand-off says that `R5` is planted `[x]`. Every other assertion stays as it is.
- [ ] **The run-summary cases of `test_user_review_digest_interruptions.py`.** Remove `test_a_summary_an_engine_session_left_uncommitted_does_not_park_the_relaunch` and `test_a_kill_between_the_round_complete_tick_and_its_commit_hands_off_at_the_round_again`, with what only they use: from Task 11 on the driver itself commits that section, and Task 14 holds both states. Keep `test_a_modified_summary_parks_the_next_rounds_launch_once_the_round_is_complete`, ticking `R5c` alone since `R5` is planted. The header drops the two removed statements.

**Verification:**

- Each of the six suites passes on its own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "next: R5.n" -- devscene-flow-host/tests` prints no line of the six suites.
