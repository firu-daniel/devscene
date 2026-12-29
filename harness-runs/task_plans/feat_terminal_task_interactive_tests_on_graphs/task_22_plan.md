### Task 22 — Prove that the user's changes survive the tests

**Goal:** In a run copy and in the main checkout, a change the run did not make is neither discarded nor committed by the flow host during the interactive tests.

**Depends on:** Task 11: a pass is refused while the UI-test index holds more than its tick, and the findings' commit names the only files it takes. Task 8: only files named for the test that goes out are moved aside. Task 18's planted run, with `main_checkout`.

**What the run cannot tell apart**, which the docstring lists and Tasks 24 and 32 document:

- A file of the user's in the round's folder that carries a name of the test going out, `qa_review_0_t<T>.md` or `finding_t<T>_<M>.md`: it is moved to a copy under `scratch/`.
- A file of the user's that stands where the round's merged index is written: the same.
- An edit of a file a tester wrote, made while that tester is still out: it counts as the tester's.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_users_changes.py` (new)

**Work:**

- [ ] One run with a failed and a passed round in both kinds of checkout, over a changed source file, a staged one, a new file, a new file in the round's folder and a deleted one. After each commit of the flow host all five are as they were, and none is in a commit. The session's fix commits are left out: they take every changed file, as today.
- [ ] The user's edit in the UI-test index: a passing test asks, names the file, asks again while the edit stands, and goes on once it is committed. The test is not run again.
- [ ] The user's edit in a finding file of a failed test, made after the tester returned: it is not committed as the tester's, and is kept as a copy when the test runs again.
- [ ] The three cases above that cannot be told apart, each with what happens to the file.

**Verification:**

- For the first case the bytes and the staged state of each file are compared before and after every call.
- Every copy the docstring speaks of exists under the state directory's `scratch/` with the user's bytes.

**Deviations from plan:**

- **Assumption:** In the first case the test commits the session's fix itself, with the page and the merged index alone, instead of through the session's wrapper. The wrapper takes every changed file, so the five changes would be gone before round 2. Reversible: it is one block of the new test file.
