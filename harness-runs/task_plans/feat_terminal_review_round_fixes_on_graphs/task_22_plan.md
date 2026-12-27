### Task 22 — Document how a typed round makes its fixes

**Goal:** `docs/cli.md` tells an operator how the fixes of a user-review round typed in a terminal run, what is asked, what happens to their own changes, and which part of the round still follows the session's instructions.

**Depends on:** every earlier task. **What to describe:** after the committed plan the flow host goes straight on. It has each finding implemented and reviewed, layer by layer, commits and pushes each fix with its tick, and ticks `R3`. The session starts the agents. Then it goes on from its own instructions with the UI-test plan update, the interactive tests, the gates, the documentation phase and the closing steps, their fixes included, and the round gets no end-of-run checks.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §5, **A user-review round typed in a terminal.**, the opening paragraphs and **What follows**: where the flow host's part ends now, and what the session still does itself.
- [ ] **What you are asked** and **What ends the round with no question**: an agent's blocker, the fifth failed review of a fix and what the answer does, a workflow file to change and push by hand, a failed commit, a refused or held push. An answer about one fix reaches that fix alone. PAUSE waits for the fix's commit; after STOP, the kill switch or an overload the fix is done again. The changed-files question at the start is asked only until the plan is committed.
- [ ] **Your own changes**: during the fixes your files are left out of each commit, a file you and a fix both changed is asked about once, and an interrupted fix is put back with a copy under `<stateDir>/scratch/`. An edited review file or task prompt is screened first and the open fix starts over. A newer review file waits until you type the command again. Replace the advice to commit your files before the plan is finished.
- [ ] **When the run cannot tell your edit from its own**: add the cases Task 12's suite lists for the fixes, and say of each what happens to the edit and whether a copy is kept.
- [ ] **Changing routes** and **Starting again**; the sentence on what *All* means under the `reason:` table and the paragraph on STOP and PAUSE there; the paragraph on the two families of scripts; and §6, where it says that the flow host's part of a round ends at the committed plan.

**Verification:**

- Every case Task 12's suite asserts as not told apart is in the list, and no other.
- Every command an operator types stands in a fenced block, one command per line.
- `docs/config.md` needs no change: it already says that a round typed in a terminal gets no end-of-run checks.

**Deviations from plan:**

- The plan says that a newer review file waits until the command is typed again. The document adds that answering a question starts the newer round too, and that the older round's open fixes are then not made. After an answer the session issues the `run` command (`commands/terminal_run.py`, `action: ask`), and a `run` goes by the newest review file (`host/engine_run.py` → `_ledger_is_this_drives`). This rests on reading the code: no case of Task 12's suite answers a question with a newer review file on disk.
- The advice to commit your files before the plan is finished became advice to do so before the last fix is committed, because the session's own fix commits after `R3` pass no `--leave-out` list.
