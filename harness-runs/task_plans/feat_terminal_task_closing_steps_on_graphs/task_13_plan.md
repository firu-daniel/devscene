### Task 13 — Prove interruptions, stops and changes of route in the closing steps

**Goal:** Prove that a run cut at any closing step or during the end-of-run checks goes on from there, on the same route or the other, repeats no committed step, passes over none that was not committed, and asks about none of its own leftovers.

**Depends on:** Task 9's planted run: `commit_docs`, `checks`, the kills at a commit, the refused commits, the cut of a session at an agent, `drive(until="D")`.

**A limit that holds here:** a headless run starts from the observations record the session left in the main checkout, and a session from the one a headless run left there.

### Targets

- `devscene-flow-host/tests/test_terminal_closing_interruptions.py` (new)

**Work:**

- [ ] The session cut while the statistics writer is out, before it wrote and after, then the command typed again, and the same with a headless run going on. A headless drive cut there, with a session going on.
- [ ] A kill at the commit of the statistics, the observations, the digest, the summary, the end-of-run fixes, and at each tick made alone, before the commit and right after it landed, each in three orders: session then session, session then headless, headless then session. Also a kill between a check's fix and its commit.
- [ ] STOP, the kill switch and PAUSE while the writer is out and between two calls: its answer is kept before the run stops, and `action: stopped` names the file and the command. Three overloaded returns stop the run as `undelivered`. Each is then continued both ways.
- [ ] Each question of the closing steps and of the checks left open at the session's end, asked again by the next `run` with nothing driven, answered and gone on from on both routes; and an answer already written when the session ended. A `returned` typed after the other route went on exits `1` with nothing changed.
- [ ] A run finished by either route and started again by either: no commit but one an earlier refusal still owed, no agent, and in the terminal the note that it is finished.

**Verification:**

- Every case ends with the statistics, digest, summary, ticks and commit subjects of the uninterrupted run, and a clean tree but for what a refused commit left. An added commit is a literal where it occurs.
- Each commit holds only its own step's files: no statistics in the digest's commit, no fix in the summary's.
- In every case the observations hold each event once, and name the agents an interruption left running.

**Deviations from plan:**

- The kills at the commits of the four closing files have a third point: the tick is on disk and nothing is committed. There, and before the commit of a tick made alone, the next start commits the ledger as it is on disk, under the subject `chore: Add flow-progress ledger for feat_x`, and the step's file follows in its own commit. Each is a literal of the new suite.
- The questions about a change of the user's own, in a closing file or before a first fix, are left to Task 14, whose cases they are. The question about a check list that cannot be read is added.
- The commit an earlier refusal still owes a finished run is that of the observations, refused at their own step and at the end.
- **Assumption:** the clock of both commands is replaced by one that moves a minute per reading, as in `test_terminal_observations_agreement.py`, because two drives in one second share a section. Reversible: one fixture of the new suite.
