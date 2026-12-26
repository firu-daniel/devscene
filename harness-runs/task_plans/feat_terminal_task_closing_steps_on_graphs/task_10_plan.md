### Task 10 — End the older typed suites where they ended before

**Goal:** The suites written for a typed task run up to its documentation phase go on proving what they prove, now that the command drives the run to its end.

**Depends on:** Task 8, by which no typed run ends in `next: Ds` any more, and Task 9, by which a planted ledger has `Ds` to `D` ticked unless a case asks for them open.

**Where this task stops.** What a case expects changes only at its end: `next: Ds` becomes an end with no `next:` line. A case whose ledger the run itself creates, so that `Ds` is open, is stopped after `Dd` with `stops_after`, as its headless side already is. No case is removed and no other expectation moves; a case that needs more shows a fault in an earlier task.

### Targets

- `devscene-flow-host/tests/test_terminal_docs_phase_agreement.py`
- `devscene-flow-host/tests/test_terminal_docs_phase_interruptions.py`
- `devscene-flow-host/tests/test_terminal_docs_phase_users_changes.py`
- `devscene-flow-host/tests/test_terminal_gates_agreement.py`, `test_terminal_gates_interruptions.py`, `test_terminal_gates_users_changes.py`
- `devscene-flow-host/tests/test_terminal_reviews_agreement.py`, `test_terminal_reviews_interruptions.py`, `test_terminal_reviews_users_changes.py`
- `devscene-flow-host/tests/test_terminal_implementation_agreement.py`, `test_terminal_implementation_interruptions.py`, `test_terminal_implementation_users_changes.py`
- `devscene-flow-host/tests/test_terminal_task_agreement.py`, `test_terminal_task_interruptions.py`, `test_terminal_task_users_changes.py`

**Work:**

- [ ] Find each case by `git grep -nE "next: D|\"Ds\"" -- devscene-flow-host/tests` and by reading, in each suite above, where a typed run ends after `Dd`, and correct its end. A suite with no such case is left alone.
- [ ] Where a suite's docstring says that the session takes over after `Dd`, or that a typed run keeps no observations, it says what holds now: the run goes on to its closing steps, and until its own step the observations are held outside the branch.

**Verification:**

- Each file listed that changed passes on its own.
- The files on disk and the commits these suites expect up to `Dd` are unchanged, and no case finds an observations file in a typed run before the closing step.
