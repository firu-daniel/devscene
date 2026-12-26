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

**Deviations from plan:**

- More than the typed end moves, because a planted ledger has `Do` ticked at `HEAD` (Task 9's first deviation), so each typed call commits its observations and a headless drive ends in `next: done`:
  - The two agreement suites of the gates and the documentation phase plant with `closes` and stop both routes with `stops_after`, in the planted cases too. Their typed end is `stopped: stop`, not `done`; the headless answers and the assertion that a typed run leaves no observations file are unchanged.
  - The six suites of the implementation and the reviews end before the closing steps, but plant a ledger and assert the same about the observations. They plant with `closes`; nothing else in them changes.
  - The interruption and users-changes suites of the gates and the documentation phase keep the ticked ledger and end in `done` with no `next:`. Their headless drives end in `0` and `next: done`, the interruption suites' ledgers show `Ds` to `D` ticked, and a killed drive's observations are no longer left uncommitted, since the next call commits them. In these suites the observations file is therefore in the branch before the end, its step counting as done.
  - In the interruption suites the headless drive killed at the statistics writer is gone: no such agent goes out with `Ds` ticked. The drive now runs to its end, which also checks its `consumed:` line. For a held push of `G` that line is `consumed: 2`, since the gates' row, which would use answer 1, does not run once `G` is committed; no case checked it before.
- The three `test_terminal_task_*` suites named in the targets are unchanged: their runs create their own ledger and end before the closing steps.
- **Evidence downgrade:** `test_terminal_reviews_interruptions.py` "passes on its own" was not established by a foreground run: the call reached the 600 s limit and was moved to the background, with 149 of its 152 cases passed and none failed in the output returned by then. The claim rests on that output and on the change being the `closes` argument alone; the Run gates phase runs the file.
