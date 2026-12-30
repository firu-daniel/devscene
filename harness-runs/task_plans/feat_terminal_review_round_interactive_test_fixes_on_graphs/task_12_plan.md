### Task 12 — Hold the fixes to what the session's steps leave

**Goal:** Prove that for the same list and the same answers of the agents the round leaves the ticks, review files, commits and ledger entries the session's steps left, with each difference stated.

**Depends on:** Task 8, whose `drive_session` plays the implementers through `fixes` and `answers`, whose `reviews_test_round_fix(n, i, *, folder, passed, layer)` scripts a review and whose unscripted reviews pass; Task 9, after which a round runs to its end with no hand-over.

**Do not repeat.** `test_terminal_fixes_agreement.py` proves for the round's other fixes, over the same loop: unusable returns, a review file that is missing, a prohibited fix, a park point, a refused commit, a commit with no work and a gone branch. `test_terminal_tests_agreement.py` proves the turn-taking of tests and fixes for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_agreement.py`

**Work:**

- [ ] The case of three test rounds: its finding over the layers `app` and `server` now has an implementer and a reviewer for each, in the order of its layers, and one commit with both reviews, `review_0.md` and `review_1.md`, in `item_<n>/` of the list's own folder. Assert every prompt of the fixes' agents as a literal: the finding's file is the one the list points at, and the reviewer's has the item folder and the next free number. Finding 1 of the second list starts again at `review_0.md` in its own folder. Each fix is ticked and committed on its own in the order of the list, the next tester goes out after the last one, and no dev server is alive while an agent of the fixes is out.
- [ ] A finding whose first review fails: the next implementer's prompt names that review, both reviews are in the fix's commit, and a finding that was closed without a fix has its cause in its commit's body.
- [ ] Questions, in one case over two test rounds: the fifth failed review of a layer is asked about, in a question that names the finding, the test round and the user-review round. The answer has the fix made again and is in that finding's prompt. Finding 1 of the next test round gets nothing of it.
- [ ] The header: the source of the expected values is `plugin/instructions/unit_loop_core.md`, row `E.3`, with its per-unit review, and the fixes fork as that file's history holds it. State each difference and the case that asserts it: a commit leaves out the user's files, where the session's took every changed file; a question is kept in a file, where the session asked live; an interrupted fix is put back; and the session's `dispatch-additions` commit is gone, since nothing is added to a prompt. Drop the note that the session fixes the findings.
- [ ] The case on the question after the third failed test round keeps its counts, with the agents of the fixes now among those sent out: any answer has the findings fixed, and marking `R4` still ends the tests.

**Verification:**

- `test_terminal_round_tests_agreement.py` passes.
- Its header names every difference the file asserts, and no case drops an assertion on a commit, a tick or a ledger mark that it held before.
