### Task 24 — Document how a typed round takes its docs phase

**Goal:** `docs/cli.md` tells an adopter how the documentation phase of a user-review round typed in a terminal runs, what they are asked, what happens to their own changes, and which parts of the round the session still does from its instructions.

**Depends on:** Tasks 2 to 4 for the behaviour, and Tasks 7, 9 and 10, whose suites show it. The facts:

- When a gate round passes, the same calls go straight on to the documentation phase where `phases.docs` is on. The user types nothing. With the phase off, the round goes to the closing steps.
- The survey covers what changed since the branch's last survey, or the whole branch when there is none. Documents an earlier survey left open are taken over. Each document is written, reviewed, revised three times at most and committed with its tick in the target list, the documentation index last.
- A failed survey, a skipped document and a refused commit do not stop the round. The session tells the user about them.
- The user is asked about: the phase found off in the middle of the round, where `phases.docs` set back to `true` and committed writes the documents, and `false` finishes without them; a step that failed outright; a commit of the ledger that failed; a push that was held; and a change of the user's in a file the phase would put back or commit.
- The round in the ledger stays at work until `R5d` is committed. A newer review file waits until then, also when a question is answered or the command is typed again. The next command starts the newer round, and the older round's closing steps are then not done. A headless run goes by the newest file at once, and the documents the older round still had open are taken over by the newer round's own documentation phase.
- After an interruption nothing committed is done again. After `R5d` the run asks about nothing a later step left.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §5, **A user-review round typed in a terminal**: the opening, a new bullet **The documentation phase.** between the gates and what follows them, and **What follows the gates.**, which becomes what follows the documentation phase and lists what the session does from its own instructions.
- [ ] The same section, **What you are asked.** and **What ends the round with no question.**: the questions above, and what STOP, PAUSE, the kill switch and an overload do during the phase.
- [ ] A new bullet **Your own changes while the documents are written.**, with the cases in which the run cannot tell the user's change from its own. Take them from the docstring of `devscene-flow-host/src/devscene_flow_host/host/docs_phase_changes.py` and from Task 10's suite, in the reader's words. Say that at the end of the phase the run leaves every other changed document as it is.
- [ ] The passages on a newer review file and on typing the command again, by the facts above.
- [ ] The other places of the file that say how far the flow host takes a round: the rows on `flow-walker.sh` in §5, and in §6, `### The sandbox block and the permission mode`, the sentence that says the flow host's part ends once the round's fixes are made, which was already out of date.

**Verification:**

- `git grep -nE "until its gates have passed|after the gates|everything after the gates|fixes are made, so" -- docs/cli.md`: no hit that still ends the flow host's part at the gates or before.
- Every question the phase can raise in Task 8's suite has its line in **What you are asked.**, and every case of Task 10's that cannot be told apart has its line in the new bullet.
- Each command a user is told to type is in its own fenced block, one per line. `docs/config.md` §5 stays true: a round typed in a terminal gets no end-of-run checks.
