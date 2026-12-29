### Task 20 — Prove that interrupted tests go on

**Goal:** A run cut at any step of the interactive tests goes on from there when the command is typed again. It repeats no test whose pass is committed and no round whose findings are committed, and it commits nothing an interrupted tester left as another test's result.

**Depends on:** Task 18's planted run, with `kill_at_commit` for a pass, for a round's findings and for the tick of `E`. Task 4: results of the round at work are kept, and one whose files changed is dropped. Task 11: `resolve` finds the place from the branch.

**On the number of cases.** The task prompt asks for no combination that proves nothing new. The engine's own handling of a record, a refused return and a lost walk is covered by the suites of the reviews and the gates; do not repeat it here.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_interruptions.py` (new)

**Work:**

- [ ] The session cut while a tester is out, once before it wrote anything and once after it wrote an index and two finding files, one of which the second run does not write. The test runs again, the leftovers are copied aside, and the round's findings commit does not hold the extra file.
- [ ] The session cut with one test failed and one still to run: the failed test is not run again, and the round's list has its findings. The same after the user changed the failed test's finding file: that test runs again.
- [ ] A kill at the commit of a pass and at the commit of the findings, each between the tick or the written list and the commit, and right after the commit landed; and at the tick of `E`. Every end has the commits of the uninterrupted run, each once.
- [ ] A cut during the session's fixes, with one of two findings fixed: `run` prints the hand-over again and round 2 starts only after the second. A cut after the answer to the third failed round's question, before a fix: the question is not asked again. A question left open: it is asked again with nothing driven.
- [ ] A branch on which a session began the tests from its instructions, with no record of the flow host's: one test ticked, a tester's uncommitted files, and in a second case a committed merged index with a finding open. Both go on, after the one question about the changed graphs.

**Verification:**

- Across all cases no `chore: Mark UI test <N> passing for feat_x` appears twice for one test.
- Every case ends with the ticks, files and ledger marks of the uninterrupted run, but for the copies under the state directory's `scratch/`.

**Deviations from plan:**

- A kill between the tick of `E` and its commit does not end with the uninterrupted run's `chore: Flow progress E for feat_x`. The next start commits the ledger as it is on disk, as `chore: Add flow-progress ledger for feat_x`, with `E` ticked once. This is the documented rule of `host/engine_run.py` for every entry but a loop row's, which `test_terminal_gates_interruptions.py` asserts for `G`; the new suite asserts it for `E` as an allowed difference. No source was changed.
- `devscene-flow-host/tests/task_planning_run.py` is changed too: its commit wrapper's stand-in now takes `--artifact graph-hash`, which the cases with changed graphs commit.
- **Assumption:** the kill at `E` runs over a plan of one passing test, because `drive_session_until_killed` makes no fixes. Reversible: one case's plan.
- An answered question adds the commits of its screened answer (`chore: Flow progress P0 for feat_x`) and, for the changed graphs, of the graph hash. Both are asserted.
