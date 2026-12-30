### Task 5 — Run the fixes between two test rounds

**Goal:** Have `run_engine` go from a failed test round of a typed user-review round through its fixes to the next test round, and on to the gates, without handing the round over.

**Depends on:** Tasks 1 to 4, by these contracts:

- `host/test_round_fixes.py`: `REVIEW_TEST_ROUND_FIXES_FLOW`, `review_test_round_fix_row(review_round, number) -> LoopRow`, `names_review_test_round_fix(review_round, number)` for `LoopRequest.own_unit`, and `names_a_review_test_round_fix` for `FixItems.names`.
- `core_agreement.py` → `CORE_FOR_FLOW` holds the flow, so the check of the phase tables accepts its row.
- `read_review_test_round(…, <review round>)` gives `last_failed`, the number of the last failed test round, and `fixing`, its list while a finding is open. The tests' graph ends its walk (`handed_off`) with `R4` open and `fixing` set once a list is to be fixed, and asks before that from the third failed test round on.

**Where this task stops.** `EngineOutcome.next_entry` stays and is never set: Task 9 removes it together with what prints it. Task 6 has a headless drive clear away an interrupted fix.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- The files whose literals state the user-review engine's rows: `test_core_agreement.py`, `test_run_driver_command.py`, `test_terminal_review_round.py` and `test_terminal_round_starts.py`, all under `devscene-flow-host/tests/`

**Work:**

- [ ] **The row.** `REVIEW_TEST_ROUND_FIXES_PHASE = Phase(REVIEW_TEST_ROUND_FIXES_FLOW, (), "[roundtestfixes-drive] ")`, right after `REVIEW_INTERACTIVE_TESTS_PHASE`. Its runner is `_drive_loop` over the row of the ledger's round and `last_failed`, with `FixItems(unfinished=False, round_number=<the round>, names=…)`, `own_unit` and `keeps_dispatch_count=True`. Like the task run's row it is resolved with no `terminal`, once `R4` holds a mark, and when `fixing` is `None` and no function park of its own is saved; a list that cannot be read keeps it open, and its runner then ends with no walk. It joins `_LEDGER_ROUND_FLOWS`.
- [ ] **The order.** `_fixes_come_first`, the turn-taking of `ended`, `FIXES_LEFT_OPEN` and `_end_marked_tests` serve both engines, each tests' row being paired with its fixes' row, its ledger entry and its reader of the test round. So the tests' row is passed over only for a fix's returned agent while a finding is open, for an answered park of a function node of the fixes, and after it ended with a list to fix. A list that cannot be read is asked about by the tests' row in a round too. While `R4` is open, a typed start also takes back the uncommitted ticks of the ledger round's last failed list, leaving a `RecordError` to the tests' row.
- [ ] **The end of the hand-over.** Remove `_rounds_fixes_wait` and the hand-off at `R4`. A typed round then hands off at `NEXT_DONE` alone, and an open `R4` with no list to fix stays step 8's fault. Rename `_hand_to_the_session` for what is left of it. Bring the module docstring's steps 6 to 9 and its paragraphs on a `user_review` drive in line.
- [ ] **Tests** in `test_engine_run.py`, only for what the shared order does not already prove for a task run: two failed test rounds fixed and tested again up to the gates in one drive, with the request each fixes' row got (round, test round, names, `own_unit`); a returned agent of the fixes that starts no test; the last fix's answered push finished before the next test round; an open finding in an older list of the task run or an earlier round, which is not fixed; a newer review file that waits while a fix is open; and a headless drive that passes the row over. The cases that expect `next_entry="R4"` change to this order, and `_RoundRun.tests_fail` gets a stand-in for the fixes.
- [ ] **Literals.** `test_phases.py` holds the row. In `test_engine_run.py`, `_ROUND_FLOWS` and every list of `resolved` lines get the flow right after the round's tests. In `test_core_agreement.py` → `test_a_row_with_no_graph_is_found`, add its violation and move the later `tables.user_review` indices up by one; every whole map of graphs that file passes to `phase_table_violations` holds the new graph. Add its `resolved` line and its name in `test_run_driver_command.py`, its `resolved` line in `test_terminal_review_round.py`, and its name in `_LATER_WALKS` of `test_terminal_round_starts.py`.

**Verification:**

- `test_phases.py`, `test_engine_run.py`, `test_core_agreement.py`, `test_run_driver_command.py` and `test_terminal_round_starts.py` pass. `test_terminal_review_round.py` still expects the hand-over in one case, which Task 9 changes.
- `git grep -n -A1 -F 'phase user_review_interactive_tests: resolved",' -- devscene-flow-host/tests` shows the new row's `resolved` line, or a constant that holds it, after every match.
- In `engine_run.py` no path sets `next_entry`.

**Deviations from plan:**

- `test_engine_run.py` holds one case more than the Tests bullet lists: a typed round takes back an uncommitted tick of its last failed list. No other case reaches that call, since a round's start is not a task run's.
- The `r4-open` case of the test that a fixed round goes on to its end is removed, not changed: the new two-round case and `test_a_failed_test_round_whose_fixes_wait_starts_no_gate_round_in_a_terminal` cover it.
- **Assumption:** the plan asks for an open finding of "an earlier round"; the case plants it under the ledger of another round, numbered 2, before round 1's. It is reversible, since only the ledger's header decides which test rounds are the round's own.
