### Task 26 — Document how a typed round ends

**Goal:** `docs/cli.md` tells a user how a user-review round typed in a terminal ends, what it asks, whose changes it leaves alone and which round goes on beside a newer review file. It says that the interactive tests are the one part that still follows the session's instructions.

**Depends on:**

- Tasks 2 to 5: the call that commits the observations goes straight on to `R5c` and `R5`, starts no agent, and shows the round's section. The questions are those of the two graphs.
- Task 12: the docstring of `devscene-flow-host/tests/test_terminal_review_end_users_changes.py` lists each edit the run cannot tell from its own.
- Task 18: what the session shows at the end, its report of the interactive tests included.

### Targets

- `docs/cli.md`

**Work:**

- [ ] The opening of **A user-review round typed in a terminal.** and its steps: the digest and the summary follow the observations with nothing typed, each committed with its entry. What does not stop them: a digest or a summary not written, not committed or not pushed, each told in a note. **What follows the observations.** becomes what the user sees at the end. The round gets no end-of-run checks.
- [ ] **What you are asked.** gains the two steps: a failed completion check with what to correct and commit before answering, a step that failed outright, a ledger commit that failed or landed wrong, a held push, and the user's own change. **What ends the round with no question.**: STOP, PAUSE and the kill switch hold to the round's end.
- [ ] **A newer review file.**: from the UI-test plan update on, the older round goes on until it is finished, also when a question is answered or the command is typed again. Its section is shown, a note names the waiting file, and the command typed after that starts it. A headless run still starts the newer round at once; the older round's open questions are then in the newer round's digest, and its section is not written.
- [ ] **Your own changes …** for the digest and the summary, and the cases the run cannot tell apart, from Task 12's list. Correct what the present text says happens after `R5o`.
- [ ] **Changing routes.** and **Starting again.**: the two steps, and that the session's report stays on the machine and in the checkout the interactive tests ran in. A finished round typed again says so and shows its section.

**Verification:**

- `git grep -nE "R5o|R5c|from its own instructions" -- docs/cli.md`: each hit is true of a round that ends in the flow host.
- Each command a reader is to run stands in a fenced block, one per line.
- Every question listed exists as a park of the two graphs or of the guard, and none of theirs is missing.

**Deviations from plan:**

- **Assumption:** the command that clears a reused branch name's leftovers now also removes `<stateDir>/scratch/session_report/<branch>/`, because the session adds to a report it finds there and shows it at the round's end. It is one line of documentation, so it is reversible.
- **Assumption:** the bullets on the statistics and the observations became **The closing steps.**, **What does not stop the closing steps.** and **Your own changes during the closing steps.**, the task run's names, so that all four steps stand together. No other document cites the old names as headings of `docs/cli.md`, so it is reversible.
