### Task 7 — Run the fixes between two rounds of tests

**Goal:** Have `run_engine` go from a failed round of interactive tests through its fixes to the next round, and on to the gates, without handing a typed task run over.

**Depends on:** Tasks 1, 3, 4 and 6, by these contracts:

- Task 6 gave the flow its core in `core_agreement.py` → `CORE_FOR_FLOW` and loads the shipped graph in `test_core_agreement.py`, so the check of the phase tables accepts the new row.
- `host/test_round_fixes.py`: `TEST_ROUND_FIXES_FLOW`, `test_round_fix_row(number) -> LoopRow`, `names_test_round_fix(number) -> Callable[[str], bool]`.
- `LoopRequest.own_unit` and `LoopRequest.keeps_dispatch_count`, for this row `names_test_round_fix(number)` and `True`.
- The tests' graph ends its walk (`handed_off`) with `E` open and `read_test_round(…).fixing` set once a list is to be fixed. From the third failed round on it asks before that, so every path into the fixes goes through the tests' row, but for the two named below.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- The files whose literals state the task engine's rows: `test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py`, `test_terminal_round_starts.py`, `test_core_agreement.py`, `task_planning_run.py` and `test_terminal_task_run.py`, all under `devscene-flow-host/tests/`

**Work:**

- [ ] **The row.** `TEST_ROUND_FIXES_PHASE = Phase(TEST_ROUND_FIXES_FLOW, (), "[testfixes-drive] ")`, right after `INTERACTIVE_TESTS_PHASE` in the task engine's table. Its runner is `_drive_loop` over `test_round_fix_row(n)`, `n` being `read_test_round(…).failed`, with the two request fields above; `_drive_loop` takes them as parameters. The row is resolved when the drive has no `terminal`, when `E` holds a mark, and when `fixing` is `None` and no function park of its own is saved. The first two are asked before `read_test_round` is called.
- [ ] **The order.** With a `terminal` and `E` open, `_run_table` passes the tests' row over, with no walk and no server, when the drive `resumes` the fixes' flow, when the fixes' walk is saved at an `Interrupt` of a function node that resumes at itself, so that a commit or push that was asked about is finished before the next round, and when the tests' row ended in this pass with `fixing` set. When either of the two rows ends, the other leaves `ended`, so rounds can follow each other. The fixes' row that ends with `fixing` still set is a `ValueError` naming the list.
  - **A list that cannot be read.** `read_test_round` raises a `RecordError` when `HEAD`'s copy of the last list has no readiness section, or when the UI-test plan on disk cannot be read. With a `terminal` and `E` open, no call of it in the engine lets that error out. The tests' row is then not passed over, whatever the conditions above say, and does not count as `ended`. Its `resolve` meets the same file and asks about it, as it does today, and the fixes' row is not reached.
  - When that happens in a drive that `resumes` the fixes' flow, the implementer's return is dropped first, with `terminal.abandon()` and `observations.abandon_sessions()`, as `_end_marked_tests` does for a tester. Once the list is repaired, that finding is made again from its start, as after any interrupted implementer.
- [ ] **The end of the hand-over.** On the `task` engine an open entry no longer ends a typed drive as a hand-off: it is the fault a headless drive raises (`_unowned_fault`, `_ended_fault`), so such a drive hands off at `NEXT_DONE` alone. `R4` of a round stays a hand-off. Remove what `_tests_are_not_run` did for a typed run; a headless drive's fault at an open `E` stays.
- [ ] **What surrounds it.** `_end_marked_tests` also abandons an implementer of the fixes that is still out once `E` is marked. `_reopen_loop_ticks`, with a `terminal` and `E` open, also reopens the ticks of the last failed round's list. It leaves a `RecordError` met there to the tests' row, as `host/interactive_tests_run.py` → `_reopen_ticks` does, because it runs before the gate and before any row, where the error would end the call. `_held` names the answered pairs of the fixes' graph as it does those of the tests' graph. Bring the module docstring's steps 6 to 9 and its paragraphs on a `task` drive in line.
- [ ] **Tests**, over planted rows as the suite does it: failed round, fixes, second round, gates in one drive, with both rows run twice after two failed rounds; a `returned` for an implementer that starts no walk of the tests; an answered push park of the last fix finished before the next round; `E` marked `[-]` while an implementer is out; an unowned open entry as a fault in a typed task drive and still a hand-off at `R4`; a headless drive that passes the row over; and, with the real tests' row in place of its stand-in, a committed list with no readiness section, which ends in `resolve`'s question with no agent started, both at a typed `run` and at a `returned` for an implementer of the fixes. `test_phases.py` holds the new row. The row also changes the run digest, the `resolved` lines of a headless drive and the indices of the rows after it, so bring the literals that state them in line:
  - put `task_interactive_test_fixes` right after `task_interactive_tests` in `_RUN_FLOWS` of `test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py` and `task_planning_run.py`, in `_HASHED_FLOWS` of `test_terminal_task_run.py` and in `_TASK_WALKS` of `test_terminal_round_starts.py`;
  - add `[run-drive] phase task_interactive_test_fixes: resolved` after the tests' line in the two whole lists of `test_run_driver_command.py` and the one of `test_run_driver_walk.py`;
  - in `test_core_agreement.py` → `test_a_row_with_no_graph_is_found`, add the violation of `task_interactive_test_fixes` at `tables.task[7]` and move the later `tables.task` indices up by one. Every whole map of graphs that file passes to `phase_table_violations` holds the new graph.

**Verification:**

- `test_phases.py`, `test_engine_run.py`, `test_run_driver_command.py`, `test_run_driver_control.py`, `test_run_driver_walk.py`, `test_terminal_round_starts.py` and `test_core_agreement.py` pass.
- `git grep -n -A1 -E '^ +"task_interactive_tests",$' -- devscene-flow-host/tests` shows `"task_interactive_test_fixes",` on the line after every match, and `git grep -n -A1 -F 'phase task_interactive_tests: resolved",' -- devscene-flow-host/tests` shows the new row's `resolved` line after every match.
- In `engine_run.py` no path of the `task` engine sets `next_entry` to an entry.

**Deviations from plan:**

- The plan passes the tests' row over whenever the drive `resumes` the fixes' flow. Implemented only while `fixing` is set: with `fixing` at `None`, which is a last finding the user ticked and committed while its implementer was out, the fixes' row is resolved by the plan's own rule, and passing the tests' row over too would start the gates with `E` open. The implementer's return is dropped there and the next round runs.
- The plan passes the tests' row over for a fixes' walk saved at a function node's park. Implemented only once a round has failed, since with none there is no list whose row could run.
- **Assumption:** a list that becomes unreadable between the tests' row and the fixes' row makes the fixes' row end without a walk, so that the table starts again and the tests' row asks about it. Reversible: it is one branch of `_run_test_round_fixes_row`.
- `test_a_prompt_edited_before_the_hand_off_at_e_is_screened_first` is deleted with the hand-off it tested. The cases of the partial tables that ended at an open entry in a typed task drive now resolve the entries no row of their table owns.
- `test_terminal_task_run.py`, edited here for `_HASHED_FLOWS` alone, has three failing cases, each asserting the removed hand-over at `E`: `test_the_last_reviews_fix_leads_through_two_rounds_of_tests_to_the_gates`, `test_the_end_at_e_commits_refused_reports_and_holds_the_observations_and_the_checks` and `test_a_later_steps_uncommitted_files_stay_as_they_are[tests]`. Task 9 owns the suite and removes the cases of the old hand-over.
- The third of these cases shows an open point. When the user ticks every finding of the round's list on disk and changes it in another way too, with no commit, `decide_loop_entry` reads the file on disk as done, so the fixes' row ends with no walk and this plan's `ValueError` naming the list ends the call, where an edit of the list met at `pick` is asked about. Task 9 has to decide what that case expects; a question instead of the fault needs a change in `host/loop_entry.py`, which is no target here.
