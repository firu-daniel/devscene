### Task 11 — Prove that interrupted fixes go on

**Goal:** Prove that a run interrupted at any step of the fixes goes on from there when the command is typed again: no committed fix is made twice, and nothing an interrupted agent left goes into another finding's commit.

**Depends on:** Task 8, whose `drive_session` takes `fixes`, `cut=SessionCut(…)` and `replies`, whose `drive_session_until_killed` and `kill_at_commit` can end a call at a finding's commit, and whose `answers` give an implementer's blocker; Task 9, which removed the hand-over.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_interruptions.py`

**Work:**

- [ ] Replace the case of a session cut between two fixes that got the hand-over again. The list now has two findings, and the run is cut with the second one's implementer out, after it wrote. The next run puts the leftover back, keeps a copy, makes the second fix alone and starts round 2.
- [ ] Kills at a fix's commit: before the tick is committed, and right after the last fix's commit landed. In the second, no implementer goes out again, the commit is pushed and the next round starts.
- [ ] Questions: a blocker of the second finding left open, asked again by the next session and answered there, whose answer reaches that finding; and a held push of the last fix, whose answer finishes that push before round 2 starts. In a case with three failed rounds, a cut inside the third round's fixes does not bring that round's question back.
- [ ] A list a session had begun in the old way: the first finding is ticked and committed by hand in the form `fix: QA finding 1 — <title>`, with a session's half-made second fix uncommitted on disk. The run fixes the second one only. What was on disk is in no commit of the run, since the run counts it as the user's.
- [ ] A PAUSE placed while an implementer is out waits for that finding's commit and stops before the next finding, no dev server is alive, and the command typed after it goes on with the next finding. The header says that STOP, the kill switch and three overloaded returns are the loop's own, proved by `test_terminal_implementation_interruptions.py` and `test_terminal_reviews_interruptions.py`, and are not repeated here.

**Verification:**

- `test_terminal_tests_interruptions.py` passes.
- Every case ends with the commits, ticks and ledger marks of the uninterrupted run, but for the differences its header names.

**Deviations from plan:**

- **Assumption:** the half-made second fix of the list begun in the old way is a new file, `app/left.txt`, which the run's own implementer does not write. The plan does not say which files it touched. A leftover in a file that the implementer changes too holds changes of both, which is the subject of Task 12. Reversible: it is one line of the case.
