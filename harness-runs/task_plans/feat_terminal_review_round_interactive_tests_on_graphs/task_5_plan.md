### Task 5 — Take the agent-free steps for a round too

**Goal:** `TestRoundFunctions` runs the steps of a test round for the scope it is given, with the same effects as in a task run and no change to those.

**Depends on:**

- Task 3: `QaScope` with `flow`, `entry`, `review_round` and `test_round(repo_root, state_dir, branch) -> TestRound`; `TASK_QA`; `round_qa(number)`; `RoundResultsStore(repo_root, state_dir, branch, review_round=None)` and `test_results_path` with the same argument.
- Task 2: `TestRound.last_failed`, the number of the last failed round, where `failed` is only how many there are.
- Task 4: `note_blocked` and `note_unchecked_server` with `review_round=`; `RoundTestReportStore(repo_root, state_dir, branch, review_round)` with `set_blocked(causes)` and `set_unchecked_server()`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_test_round_functions.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `TestRoundFunctions(…, scope: QaScope = TASK_QA)`. The round comes from `scope.test_round`, the results from the scope's store, and `tick_interactive_tests` flips and commits `scope.entry`, `R4` for a round, whose subject the commit wrapper builds. Every narrated line opens with `scope.entry` where it opens with `E` today.
- [ ] `commit_points.py`: `flip_ledger_entry`, which the tick calls, refuses `R4` today. Add `REVIEW_QA_ENTRY` (`records/ledger.py`) to `_FLIPPABLE_ENTRIES` between `UI_TEST_PLAN_ENTRY` and `USER_REVIEW_RUN_GATES_ENTRY`, `R4` to the `ValueError` text between `RU` and `RG`, and the entry to the module docstring. In `test_commit_points.py`, `test_the_rounds_qa_entry_is_still_refused` is replaced by a case that flips `R4` and leaves its neighbours open. The two cases that refuse an unknown entry, `P4` and `B`, stay and expect the new text, and the header names `R4` among the flipped entries, no longer among the refused.
- [ ] `cap_answered` takes the flow the question was raised in. A merged index path is unique on the branch, so the `Test round:` line keeps the answer to its own list. The cap counts `failed` of the scope's round alone.
- [ ] With a `review_round`: `conclude_test_round` calls `set_blocked` with the causes of the round that ended, an empty mapping included, before it answers; `start_dev_server` calls `set_unchecked_server` where it notes the server. Causes have passed `clean`. `tick_interactive_tests` does not call `note_rounds`, because Task 11 derives that entry at the round's end, whoever resolved `R4`.
- [ ] The cases, over one repository with committed test rounds of a task run: a failed test of round 1 writes its merged index in the first folder after those; three failed rounds of the task run and one of the round's own is `fix`, and three of its own is `round_cap`; the tick commits `R4` alone and clears the round's results; the report after a blocked test, and after that test passed.

**Verification:**

- The existing cases of `test_test_round_functions.py` pass with no expected value changed.
- `grep -n '"E: ' devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py` has no hit.

**Deviations from plan:**

- `devscene-flow-host/src/devscene_flow_host/host/interactive_tests_run.py` is not in Targets but is changed too: its `_stop_server` formats `SERVER_LEFT_LINE`, which now takes `entry`, so it passes `QA_ENTRY`. Its narrated line is the same as before.
