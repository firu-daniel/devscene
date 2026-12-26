### Task 25 — Document how a typed task run ends

**Goal:** `docs/cli.md` and `docs/config.md` say how the closing steps and the end-of-run checks of a task run typed in a terminal run, what they ask, which changes of the user's they cannot tell from their own, and that the interactive tests are the one part that still follows the session's instructions.

**Depends on:** Tasks 4 to 8, 18 and 19. **What to describe:** once the documentation phase is over, or the gates have passed with that phase off, the flow host goes straight on. An agent writes the branch statistics. The flow host then writes the improvement observations, the clarification digest and, once its completion check passes, the run summary, each with its commit and its ledger entry, `Ds`, `Do`, `Dc` and `D`. Last it applies the main checkout's `endOfRunChecks` and commits their fixes. The session shows the summary and the optional next step.

### Targets

- `docs/cli.md`
- `docs/config.md`

**Work:**

- [ ] `docs/cli.md` §5, **A task run typed in a terminal.**: an item on the closing steps and one on the checks, in place of **After the documentation phase.**, and what does not stop the run: a writer that wrote nothing, a file that could not be written or committed, a push that failed, each told as a note. Every sentence that ends the flow host's part at the documentation phase, the line that explains *Both* and the two-families paragraph among them, says how far it now goes.
- [ ] The same item, **What you are asked.**: a completion check that failed, with what an answer does; a step that failed outright; a ledger commit that failed; a held push; your own change in one of the four files; and the questions of the checks, by reference to `docs/config.md`.
- [ ] **Your own changes.**, **When the run cannot tell your edit from its own.** and **Changing routes.**: the four files and for how long each is asked about; every case the docstrings of `host/closing_files.py` and `host/end_of_run_step.py` list, with what happens to the edit; a tick set by hand at `Ds` to `D`, which counts as that step being done; a headless run that takes over, which asks about none of these files; and that observations recorded on one machine do not follow the branch to another before they are committed.
- [ ] After a stop, and a finished run typed again: what the command then does and says.
- [ ] `docs/config.md`: the `endOfRunChecks` row and the paragraphs on it. A typed task run gets the checks and a typed user-review round still none; what is said of a docs catalog run typed in a terminal, on fixes kept apart from the user's changes, holds for a typed task run too, with the run's own uncommitted leftovers left out of the question.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- The cases listed as not to be told apart are those of the two docstrings, with the hand-set ticks and the headless takeover added.
- `git grep -nE "are not applied|none when typed|from its own instructions" -- docs/cli.md docs/config.md` finds only sentences on user-review rounds or on the interactive tests.

**Deviations from plan:**

- The list of edits that cannot be told apart also holds cases from outside the two docstrings: an edit made after a pause or a prompt edit just before the statistics writer starts (`host/statistics_run.py`), one made while a function runs (`host/terminal_closing.py`), and an uncommitted workflow-file edit put back while a fix is unfinished (`host/end_of_run_step.py` → `_put_workflows_back`).
- **Assumption:** the reader also needs what a headless run does with uncommitted files when it takes over during the end-of-run checks, so `docs/cli.md` states it from the rule of `host/end_of_run_step.py`. It is reversible: one item under **Changing routes.**
