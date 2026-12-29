### Task 16 — Prove that a round's interrupted tests go on

**Goal:** A user-review round cut during its interactive tests goes on from there when the command is typed again, also with a question open and on a branch whose tests a session had begun by the older instructions.

**Depends on:** Task 12's planted round, with `kill_at_commit` for the tick of `R4`. Task 2: the round's own test rounds are read from the branch, and may have gaps. Task 3: an answer counts for its own round alone. Task 10: a typed `run` first stops the server an earlier session left.

**On the number of cases.** `test_terminal_tests_interruptions.py` proves each cut of the loop for a task run: at the commit of a pass, at that of a list, with a tester's leftovers. Do not repeat those for a round. STOP, the kill switch, PAUSE and an overloaded API run through the same row, and `test_interactive_tests_row.py` has a round's STOP. A case here depends on the round's own ledger, folders, questions or hand-over.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_interruptions.py` (new)

**Work:**

- [ ] The session cut while a tester is out in the round's first test round, on a branch with older test rounds. The next `run` stops that server and starts one, the test runs again in the same folder, and the older folders are untouched.
- [ ] A kill between the tick of `R4` and its commit. The tick is taken back at the next `run`, and the round makes the commit itself, with no test run again. In a task run the tick of `E` stays, so no other case proves this.
- [ ] A cut during the session's fixes, with one of two findings fixed: `run` names the same list, and the next test round starts only after the second fix.
- [ ] The question after the third failed test round, left open: `run` asks it again with nothing driven. After the answer the list is handed over, and a cut there does not bring the question back. In the next user-review round the same number of failed test rounds asks anew, so that answer did not reach it.
- [ ] A branch on which a session began the tests by the older instructions, with no record of the flow host's, after the one question about changed graphs:
  - one test ticked and committed in a folder that leaves a number out, and a tester's uncommitted files there. The round goes on in that folder, runs only the open tests and keeps the files as a copy;
  - a committed list with one finding open. It is handed over at once.

**Verification:**

- Across all cases no `chore: Mark UI test <N> passing for feat_x` appears twice for one test, and no list is committed twice.
- Each case ends with the ticks, files and ledger marks of an uninterrupted round, but for the copies under `scratch/` and the commits a question adds, which it asserts.
