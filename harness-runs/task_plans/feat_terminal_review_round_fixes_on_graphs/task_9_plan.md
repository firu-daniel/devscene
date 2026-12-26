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
