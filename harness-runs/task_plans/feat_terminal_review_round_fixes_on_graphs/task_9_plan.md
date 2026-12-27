### Task 9 — Carry the other planning suites on to the implemented fixes

**Goal:** The two suites on a round's planning that interrupt it and that edit files during it hold again, now that both routes end after `R3`.

**Depends on:** Task 7: `round_planning_run.py` writes a plan whose findings are `[x]` by default, so `R3` is ticked with no implementer, and stops a headless drive once `R3` is ticked.

**Where this task stops.** The fixes themselves are covered by Tasks 10 to 12, in suites of their own. The observations suite is Task 13's.

### Targets

- `devscene-flow-host/tests/test_terminal_round_interruptions.py`
- `devscene-flow-host/tests/test_terminal_round_users_changes.py`

**Work:**

- [ ] `test_terminal_round_interruptions.py`: every run ends after `R3`, the ledger marks gain `R3`, and the commit list gains `chore: Flow progress R3 for feat_x`. The case in which a headless drive takes over once the plan has landed ends the same way.
- [ ] `test_terminal_round_users_changes.py`: the same end. A source file the user edited while the last gate was out no longer waits for a later command to ask about it: it stays as it is, and no commit holds it.
- [ ] Both docstrings say where a run ends and that no fix is left to implement.

**Verification:**

- Both suites pass, each with the cases it had.
- Their diffs touch the end of a run alone, and the one changed expectation named above.

**Deviations from plan:**

- `fixes_begun` in `host/fix_item_entry.py`, outside the targets, raised `RecordError` when the user had committed a fix plan index with no readiness section and then answered the question: `returned` failed instead of reviewing the plan. The index cases of `test_terminal_round_users_changes.py` found it. Such an index now counts as no fix begun, as `_left_by_an_earlier_drive` already treats it. `test_fix_item_entry.py` has the case.
- The index edited while the last gate is out is now a plan with its one finding `[x]`. No writer replaces that index, so the fix row reads it, and text without a readiness section cannot end the run after `R3`.
- A PAUSE placed while the last gate is out no longer stops nothing. The fix row has the usual stop before its first pick, so the run stops with the plan committed. The case is now `test_a_pause_placed_while_the_last_gate_is_out_stops_before_the_fixes`, and it goes on to `R3` by the command typed again.
- `test_terminal_round_users_changes.py` had no case for a source file edited while the last gate is out, so one was added, in both checkouts.
- `_assert_a_headless_drive_goes_to_the_first_finding` is gone: that case now ends like the others.
