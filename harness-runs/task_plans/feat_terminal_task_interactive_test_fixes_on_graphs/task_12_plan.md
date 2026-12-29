### Task 12 — Prove that the user's changes survive the fixes

**Goal:** Prove that a change of the user's is treated during these fixes as during the run's other fixes, in a run copy and in the main checkout, and that no dev server runs meanwhile.

**Depends on:** Task 8, whose `drive_session` takes `fixes`, `replies` and `while_out`, a function to call while agent `n` is out; Task 9, which removed the hand-over.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_users_changes.py`
- `devscene-flow-host/tests/test_terminal_tests_server.py`

**Work:**

- [ ] `test_terminal_tests_users_changes.py`: extend the case in which files the tests have no business with stay as the user has them, in a run copy and in the main checkout, so that the round's fixes run over those files too and leave them out of their commits. This is the one place both checkouts are run.
- [ ] Add a case for what only this list brings: an edit of the user's in the round's merged list, made while the first implementer is out, is asked about before that finding is committed, and an edit made between two findings is asked about before the next one starts.
- [ ] `test_terminal_tests_server.py`: bring the case that finds no server during the fixes and the gates in line, and hold there that none is alive while an implementer is out in each of two rounds.
- [ ] Say in the first file's header that a file both changed, a file under a git filter, an ignored file that comes to light and an edit of the task prompt are the loop's own behaviour, proved by `test_terminal_implementation_users_changes.py`, `test_terminal_reviews_users_changes.py` and `test_terminal_loop.py`, and add no case for them.

**Verification:**

- Both test files pass.
