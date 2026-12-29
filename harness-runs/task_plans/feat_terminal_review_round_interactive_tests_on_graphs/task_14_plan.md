### Task 14 — Bring the suites from the gates on in line

**Goal:** The suites on a typed round's gates, observations and closing steps no longer have the session run the interactive tests.

**Depends on:** Task 12: a round planted with `phases.qa` on and no UI-test plan has its `R4` ticked by the run at once, in the commit `chore: Flow progress R4 for feat_x`; `with_ui_tests(titles)` with a scripted `qa-tester` where a case needs a test; `drive_session` has no `tests` argument.

### Targets

- `devscene-flow-host/tests/test_terminal_review_gates_agreement.py`
- `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py`
- `devscene-flow-host/tests/test_terminal_round_observations.py`
- `devscene-flow-host/tests/test_terminal_review_end_agreement.py`

**Work:**

- [ ] Change expectations and add no case. In the gates' agreement suite the commit of `R4` is the run's and stays a named difference from a headless round.
- [ ] `test_terminal_review_gates_users_changes.py`: the case whose changes are made during the interactive tests makes them while a tester is out. They stay as the user has them, through the tests and the gates.
- [ ] `test_terminal_round_observations.py`: the notes of a session are written where a session still writes them, while it makes a failed test round's fixes, or are planted as an older session's. The cases on two starts keep their two starts by a cut, not by a hand-over. What the notes prove stays: each is in the round's block once, and the file is gone after it.
- [ ] `test_terminal_review_end_agreement.py`: its rounds start with `R4` resolved, so only the docstring's reason changes: the run, not the session, runs the tests a headless round skips. The other suites of the docs phase, the closing steps and the interruptions plant `R4` resolved too, and stay as they are.

**Verification:**

- `grep -rnE "\.tests_pass\b|def tests_pass\b" devscene-flow-host/tests --include="*.py"` has no hit.
- No docstring of the four files says that the session ticks `R4`.

**Deviations from plan:**

- `test_terminal_round_observations.py`, `test_a_round_has_the_entries_of_every_part_and_the_sessions_note` with one session: its two sections still come of a hand-over, not of a cut. This is the case whose note is written while the session has a failed test round's fix to make, and the run hands over there. Every other case on two starts has a cut, and its note is planted as an older session's.
