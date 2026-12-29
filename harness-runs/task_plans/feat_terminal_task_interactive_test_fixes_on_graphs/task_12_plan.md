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

**Deviations from plan:**

- The plan says that an edit of the round's list made while the first implementer is out is asked about before that finding is committed. It is not: `devscene-flow-host/src/devscene_flow_host/host/task_files.py` → *"What cannot be told apart"* counts an edit made while an implementer is out as the run's, for every row of the loop, and a run of the planned case committed the edit with no question. The case `test_an_edit_in_the_rounds_list_while_an_implementer_is_out_goes_into_the_fixs_commit` holds that behaviour, and the file's header lists it among what cannot be told apart. The question before the commit is proved for an edit made at the question of that fix's refused commit, which is a point where the loop can tell the edit from the implementer's work.
- **Assumption:** "the one place both checkouts are run" is read as a limit on the new cases, so the three about the round's list run in a run copy alone and the older cases of the file keep both checkouts. Reversible: it is one decorator per case.
- Cases of both files that ended at the removed hand-over at `E` now end where the first implementer is handed out.
