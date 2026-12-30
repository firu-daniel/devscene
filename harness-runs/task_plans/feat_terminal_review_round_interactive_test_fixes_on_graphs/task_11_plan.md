### Task 11 — Bring the round's other suites in line

**Goal:** Correct the suites of the round's other parts where a case still has the session fix a finding of the interactive tests, or expects the round to stop for it.

**Depends on:** Tasks 5 and 7, after which the fixes run in the same drive and their problems are derived at the round's end; Tasks 8 and 10, whose stand-in plays the implementers through `fixes` and passes every review a case does not script, and whose `Action` has no `next_entry`.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`
- `devscene-flow-host/tests/test_terminal_round_starts.py`
- `devscene-flow-host/tests/test_terminal_fixes_agreement.py`, `test_terminal_review_gates_agreement.py`, `test_terminal_review_gates_users_changes.py`, `test_terminal_ui_test_plan_agreement.py`, `test_terminal_ui_test_plan_interruptions.py`, `test_terminal_ui_test_plan_users_changes.py`, `test_terminal_round_agreement.py`, `test_terminal_review_end_agreement.py` in the same folder, each only where it names the hand-over or the session's fixes

**Work:**

- [ ] `test_terminal_round_observations.py` → `test_a_round_has_the_entries_of_every_part_and_the_sessions_note`: the one session no longer stops at `R4`, so its rows are those of one drive, with the implementer and the reviewer of the finding among them. The clean reviews of the interactive tests' fixes join the item list of `A phase or reviewer changed nothing`. The note is planted before the drive, as one an earlier version's session left, and still has its entry once.
- [ ] The other files: run each one, and correct what fails because of the changed order and nothing else. In each header, correct a sentence that gives these fixes, or the hand-over at `R4`, to the session.
- [ ] Add no case here. Where an old case only proved the hand-over, delete it.

**Verification:**

- Every file in the targets passes.
- `git grep -nE "handed over at .?R4|hands? over at .?R4|session (fixes|has them fixed|makes the fixes)" -- devscene-flow-host/tests` prints no line that states it of the present flow, but for the four suites `test_terminal_round_tests_*.py` that Tasks 12 to 15 change.
