### Task 13 — Prove takeovers and observations, and document the fixes

**Goal:** Prove what a headless run does that takes over in the middle of these fixes and what the committed observations then hold, and bring the flow host's README in line.

**Depends on:** Task 5, whose closing step adds one entry headed `QA finding <K> was closed without a fix (<short SHA>)` per such commit, unless a session's note already has that heading; Task 7, whose engine runs the row `task_interactive_test_fixes` only in a typed run with `E` open; Task 8, whose `drive_session` plays the implementers through `fixes` and `answers`.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_takeover.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] Takeover: the run is cut with an implementer of the round's second finding out. The headless drive marks `E` `[-]`, starts no tester, no server and no implementer for the open finding, leaves on disk what no commit holds, and goes on to the gates. The command typed after it fixes nothing and leaves `E` skipped. Replace the existing case in which a session had made one of two fixes, and keep the one cut at a tester.
- [ ] Observations: in the case of three sessions, one finding is closed without a fix in the first session and noted in the session's own scratch file under the heading above, and another in the third session with no note. The committed file has each once with its cause, and every other note the first session wrote.
- [ ] README, **A task run typed in a terminal.** and the places that repeat it: the table has fourteen rows; replace **The one hand-over** and what else says that the session fixes a round's findings; add the row of the fixes with its order, its answers, its state between two calls and the ticks it reopens; say in the paragraph on observations who adds the entry of Task 5; and drop `findings:` from the table of actions, where `next:` is left to a round's `R4`.
- [ ] README, the user's changes: they are treated in these fixes as in the run's other fixes. List what cannot be told apart, as `host/task_files.py` does, with the two cases of this row: what a session that made fixes in the old way left uncommitted counts as the user's; and so does what an implementer left who was out when `E` was marked by hand.
- [ ] README, `## The layers` and `## What it reads, answers and keeps`: name `records/finding_files.py` and `host/test_round_fixes.py` where their neighbours are named.

**Verification:**

- `test_terminal_tests_takeover.py` passes.
- `git grep -nE "session (fixes|makes only the fixes)|one hand-over|findings:. with" -- devscene-flow-host/README.md` prints no line about a task run.

**Deviations from plan:**

- The README also names the new row in its paragraphs on the phase table, the dispatch counter, the drive start and checks 7, 11 and 15, which list every row or graph and which the plan does not name.
- **Assumption:** the README says that the session of a task run writes no notes and that only a session of an earlier version left some, as Task 14 has the state-directory READMEs say. Reversible: it is prose in three places.
- The sessions of the observations case end with a tester out, since no call hands over at `E` any more. Each such end adds its own entry, `Work was redone after a resume`, which the case asserts besides the six.
