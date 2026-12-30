### Task 13 — Prove that a round's interrupted test fixes go on

**Goal:** Prove that a round interrupted at any step of these fixes goes on from there when the command is typed again: no committed fix is made twice, failed reviews still count, and nothing an interrupted agent left goes into another finding's commit.

**Depends on:** Task 8, whose `drive_session` takes `fixes`, `cut` and `replies`, and whose commit name for one fix of a list serves `kill_at_commit` and `hold_push_after`; Task 9, which removed the hand-over.

**Do not repeat.** STOP, the kill switch, PAUSE, three overloaded returns, a park point and an archived answer are the loop's own and are proved for the round's other fixes by `test_terminal_fixes_interruptions.py`. The header says so.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_interruptions.py`

**Work:**

- [ ] Replace the case of a session cut in its fixes that got the same list again. The first finding is committed and the second one's first review has failed when the session is cut with its next implementer out, after that one wrote. The next `run` puts the leftover back, keeps a copy, sends one implementer with the failed review in its prompt, and commits the second fix alone with both its reviews. The failed review made before the cut counts: with four more the limit's question comes, in a parameter of the same case or beside it, whichever is shorter.
- [ ] Kills at a fix's commit: before it landed, after which that fix is made again, and right after the last one landed, after which no agent of the fixes goes out, the commit is pushed and the next test round starts.
- [ ] Questions: a blocker of the second finding left open, asked again by the next session and answered there, whose answer reaches that finding; and a held push of the last fix, whose answer finishes that push before the next tester goes out.
- [ ] The list a session had begun in the old way (`at="a-finding-open"`): the first finding is committed by hand with its review, a half-made second fix and a failed review of it lie uncommitted. After the one question about changed graphs the round fixes the second finding alone. The failed review counts and is in the prompt. What the older session left uncommitted counts as the user's and is in no commit of the run.
- [ ] A cut inside the fixes of the third failed test round does not bring that round's question back.

**Verification:**

- `test_terminal_round_tests_interruptions.py` passes.
- Every case ends with the commits, ticks and ledger marks of the uninterrupted round, but for the differences its header names.
