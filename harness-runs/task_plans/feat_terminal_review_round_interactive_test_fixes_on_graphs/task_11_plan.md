### Task 11 — Bring the round's other suites in line

**Goal:** Correct the suites of the round's other parts where a case still has the session fix a finding of the interactive tests, or expects the round to stop for it.

**Depends on:** Tasks 5 and 7, after which the fixes run in the same drive and their problems are derived at the round's end; Tasks 8 and 10, whose stand-in plays the implementers through `fixes` and passes every review a case does not script, and whose `Action` has no `next_entry`.

### Targets

- `devscene-flow-host/tests/test_terminal_round_observations.py`
- `devscene-flow-host/tests/test_terminal_round_starts.py` — one line of the docstring

**Work:**

- [ ] `test_terminal_round_observations.py` → `test_a_round_has_the_entries_of_every_part_and_the_sessions_note`: the one session no longer stops at `R4`, so its rows are those of one drive, with the implementer and the reviewer of the finding among them. The clean reviews of the interactive tests' fixes join the item list of `A phase or reviewer changed nothing`. The note is planted before the drive, as one an earlier version's session left, and still has its entry once.
- [ ] The header of `test_terminal_round_observations.py`: the difference between the routes that names *"a round handed over for the fixes of a failed test round, which is typed again after them and so has one section more"* becomes the testers and the implementers and reviewers of a failed test round's fixes, which a headless run does not start. What it says of the session's notes is of notes an earlier version's session left.
- [ ] `test_terminal_round_starts.py` → *"Deliberately not covered"*: the bullet *"A failed test round, which hands the round over to the session"* says instead that a failed test round and its fixes are proved in `test_terminal_review_round.py`.
- [ ] Add no case here.

**Verification:**

- `test_terminal_round_observations.py` and `test_terminal_round_starts.py` pass.
- `git grep -nE "handed over (at|for)|hands? over at .?R4|hands the round over|session (fixes|has them fixed|makes the fixes)" -- devscene-flow-host/tests` prints no line that states it of the present flow, but for the four suites `test_terminal_round_tests_*.py` that Tasks 12 to 15 change.
