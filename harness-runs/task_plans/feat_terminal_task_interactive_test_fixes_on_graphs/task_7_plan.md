### Task 7 — Run the fixes between two rounds of tests

**Goal:** Have `run_engine` go from a failed round of interactive tests through its fixes to the next round, and on to the gates, without handing a typed task run over.

**Depends on:** Tasks 1, 3 and 4, by these contracts:

- `host/test_round_fixes.py`: `TEST_ROUND_FIXES_FLOW`, `test_round_fix_row(number) -> LoopRow`, `names_test_round_fix(number) -> Callable[[str], bool]`.
- `LoopRequest.own_unit` and `LoopRequest.keeps_dispatch_count`, for this row `names_test_round_fix(number)` and `True`.
- The tests' graph ends its walk (`handed_off`) with `E` open and `read_test_round(…).fixing` set once a list is to be fixed. From the third failed round on it asks before that, so every path into the fixes goes through the tests' row, but for the two named below.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] **The row.** `TEST_ROUND_FIXES_PHASE = Phase(TEST_ROUND_FIXES_FLOW, (), "[testfixes-drive] ")`, right after `INTERACTIVE_TESTS_PHASE` in the task engine's table. Its runner is `_drive_loop` over `test_round_fix_row(n)`, `n` being `read_test_round(…).failed`, with the two request fields above; `_drive_loop` takes them as parameters. The row is resolved when the drive has no `terminal`, when `E` holds a mark, and when `fixing` is `None` and no function park of its own is saved.
- [ ] **The order.** With a `terminal` and `E` open, `_run_table` passes the tests' row over, with no walk and no server, when the drive `resumes` the fixes' flow, when the fixes' walk is saved at an `Interrupt` of a function node that resumes at itself, so that a commit or push that was asked about is finished before the next round, and when the tests' row ended in this pass with `fixing` set. When either of the two rows ends, the other leaves `ended`, so rounds can follow each other. The fixes' row that ends with `fixing` still set is a `ValueError` naming the list.
- [ ] **The end of the hand-over.** On the `task` engine an open entry no longer ends a typed drive as a hand-off: it is the fault a headless drive raises (`_unowned_fault`, `_ended_fault`), so such a drive hands off at `NEXT_DONE` alone. `R4` of a round stays a hand-off. Remove what `_tests_are_not_run` did for a typed run; a headless drive's fault at an open `E` stays.
- [ ] **What surrounds it.** `_end_marked_tests` also abandons an implementer of the fixes that is still out once `E` is marked. `_reopen_loop_ticks`, with a `terminal` and `E` open, also reopens the ticks of the last failed round's list. `_held` names the answered pairs of the fixes' graph as it does those of the tests' graph. Bring the module docstring's steps 6 to 9 and its paragraphs on a `task` drive in line.
- [ ] **Tests**, over planted rows as the suite does it: failed round, fixes, second round, gates in one drive, with both rows run twice after two failed rounds; a `returned` for an implementer that starts no walk of the tests; an answered push park of the last fix finished before the next round; `E` marked `[-]` while an implementer is out; an unowned open entry as a fault in a typed task drive and still a hand-off at `R4`; a headless drive that passes the row over. `test_phases.py` holds the new row.

**Verification:**

- `test_phases.py` and `test_engine_run.py` pass.
- In `engine_run.py` no path of the `task` engine sets `next_entry` to an entry.
