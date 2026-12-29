### Task 17 — Prove that the user's changes survive a round's tests

**Goal:** In a run copy and in the main checkout, a change the run did not make is neither discarded nor committed by the flow host during a round's interactive tests, and the suite states what the session's commits of the fixes still take.

**Depends on:** Task 12's planted round, with `main_checkout` and a session's stand-in that commits a fix with every changed file, as the real commit wrapper does for `--unit review_item`.

**On the number of cases.** `test_terminal_tests_users_changes.py` proves for a task run each file the run cannot tell from its own, over the same code. Only what a round does differently is here: its older test rounds, and fixes a session commits.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_users_changes.py` (new)

**Work:**

- [ ] One run in each kind of checkout, from the first tester to the tick of `R4`, with a failed and a passed test round. Uncommitted from the start: a changed, a staged, a new and a deleted source file, a new file in the round's own test folder, and a change to a file of an older test round. Up to the hand-over at `R4` each has its bytes and its staged state after every call, and none is in a commit.
- [ ] In the same run, the session's commit of the fix: it takes the user's files that are changed at that moment, as today. Assert which files that commit holds, so that the documentation can name them. A change the user makes after it, before the next test round, survives to the tick of `R4`.
- [ ] A user's edit in the UI-test index while a test that passes is out: the question names the file and the round, and the answer in the same session goes on once the edit is committed.

**Verification:**

- No commit the flow host made in these runs holds one of the user's files.
- The docstring lists what cannot be told apart by pointing at `test_terminal_tests_users_changes.py`, and names the session's commits as the one part of the tests that takes the user's files.
