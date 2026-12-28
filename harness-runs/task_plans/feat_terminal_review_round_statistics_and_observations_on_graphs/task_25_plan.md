### Task 25 — Document how a typed round takes the two steps

**Goal:** `docs/cli.md` tells an adopter how the statistics and the improvement observations of a user-review round typed in a terminal run, what they are asked, what happens to their own changes, which round goes on beside a newer review file, and which parts of the round the session still does from its instructions.

**Depends on:** Tasks 1 to 5 for the behaviour, and Tasks 10, 12 and 13, whose suites show it. The facts:

- After the documentation phase, or after the gates where that phase is off, the same calls go straight on. One agent updates the branch statistics. The flow host commits them with `R5s`, then writes and commits the observations with `R5o`. The user types nothing. The session then does the clarification digest, the completion check and the round's summary from its own instructions. There are no end-of-run checks.
- A step that wrote or committed nothing does not stop the round. The session shows a note about it.
- The user is asked about a step that failed outright, a commit of the ledger that failed, a push that was held, and a change of their own in one of the two files.
- A writer that was interrupted, or whose file was not committed yet, is started again. No committed step is repeated.
- The ledger's round stays at work until `R5o` is committed, also when a question is answered or the command is typed again. The next command starts the newer round, and the older round's digest and summary are then not made. A headless run goes by the newest file at once: the older round's statistics are then not updated, and its derived observations and the session's notes are not written; what the flow host had noticed goes into the file under its own dated heading.
- What a run observed, and the notes, stay on the machine and in the checkout until `R5o`.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §5, **A user-review round typed in a terminal**: the opening; a bullet on the two steps between the documentation phase and what follows; **What follows the documentation phase.**, which becomes what follows the observations; **What you are asked.** and **What ends the round with no question.**
- [ ] **Your own changes during the closing steps.** and the observations item under *At any time*: the run asks about the two files as in a task run, and about nothing after `R5o`. Under **When the run cannot tell your edit from its own.**, the cases that hold for a round, from the docstrings of `host/closing_files.py` and `host/statistics_run.py` under `devscene-flow-host/src/devscene_flow_host/` and from Task 13's suite, in the reader's words.
- [ ] Every passage on a newer review file, in one place each with pointers to it: which round goes on when the file comes during the two steps, beside a question, after `R5o`, and with a headless run.
- [ ] **Changing routes.** and **Starting again.** for the two steps. The command that removes an unfinished run's notes, in the part on a task run, removes a round's notes too: `<stateDir>/scratch/session_observations/<branch>/`, in its own fenced block, one command per line.
- [ ] The rows on `flow-walker.sh` in §5, and any other place that says how far the flow host takes a round or names the removed call.

**Verification:**

- `git grep -nE "flow-walker\.sh observations|until its documentation phase is over|until .R5d. is|closing steps" -- docs/cli.md`: no hit offers the call or ends the flow host's part of a round at its documents. Hits on a task run's closing steps stay.
- Every question the two steps can raise in Task 11's suite has its line, and so has every case of Task 13's that cannot be told apart.
- `docs/config.md` §5 stays true: a round typed in a terminal gets no end-of-run checks.

**Deviations from plan:**

- The bullet **Your own changes during the closing steps.** is now **Your own changes during the statistics and the observations.**, because a typed round no longer has closing steps of its own. No other file cites the old heading.
- The list of cases that cannot be told apart also has one that Task 11 names and Task 13 does not: observations whose commit and tick were both refused while no commit holds the file.
