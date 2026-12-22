### Task 19 — Say in the watcher, remote-execution and instruction-file documents that the driver finishes a round

**Goal:** Make the three operator and maintainer documents describe the round's completion step and end-of-run checks on the driver, and when an engine session still takes over.

**Depends on:**

- Task 1: `flows/user_review_run_complete.graph.json`, nodes `check`, `write`, `commit`, `tick` and the terminal `complete_end`.
- Task 2: a driver stop other than `park` over a finished round, with a check configured, is `paused` / `unfinished`, and the next resume launches the driver again.
- Task 11: the row is the `user_review` engine's eighth, owns `R5` and narrates `[roundcomplete-drive] `.
- Task 12: the end-of-run checks run after it, narrated under `[checks-drive] `.

**The facts to state.** No agent session runs. The completion check wants every entry but `R5` resolved and the ledger's recorded phase settings equal to the live ones; a failed check parks, names what is unresolved, writes no section, and runs again once answered. `run-summary.sh write-round` adds `## User-review round <n>` unless the file already has it, and earlier sections are left as they are. The file is committed with `R5` ticked as `chore: Add run summary for <branch>`; when the write or the commit failed, which is logged, `R5` is ticked alone as `chore: Flow progress R5 for <branch>`. Then the main checkout's `endOfRunChecks` run, their fixes are committed as `chore: Apply end-of-run fixes for <branch>`, and a check that cannot be made to pass or be run parks the round. The driver answers `next: done`, no engine session starts, and the run is `completed`. After an interrupted end-of-run step the next launch parks on no modified file, so an uncommitted edit of your own at that point is committed with the fixes. An engine session takes over only at `R4` or `R5d` while that is open, and at `RG` when the launcher answered `in-session`; it finishes the round, which then gets no end-of-run checks.

This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] **`docs/watcher.md`, the round sequence.** Step 1's list of what the check leaves out gains, last, every file while an end-of-run step is unfinished. Step 8 goes on to the round's completion instead of handing off at `R5`. A new step 9, **The driver finishes the round.**, states the facts above. The engine-session step becomes 10 and starts only at the three entries above; the `next: done` step becomes 11, says that this is how a round the driver finished ends, and drops *"The driver applies no `endOfRunChecks` to a round."* The paragraph after the list names `test_user_review_complete_drive.py`, `test_user_review_complete_interruptions.py` and `test_user_review_end_of_run_drive.py`, and the section `### A user-review round's completion`. Any reference in the file to a renumbered step is corrected.
- [ ] **`docs/watcher.md`, the tables.** Directly after the `flows/user_review_clarification_digest.graph.json` row, a row for the new graph in the same form, naming it the eighth phase row, owning `R5`. In the `run-summary.sh` row, `write-round` is also called by the run driver's completion step for a round, from the main checkout.
- [ ] **`docs/watcher.md`, the classification.** In step 7 of the opening list, in the `paused` row and in the driver's exit-`3` row, *"on a task run"* becomes a task run or a user-review round. The `completed` row stays.
- [ ] **`docs/remote-execution.md` → The walker state.** The list of a user-review round's walks gains the completion walk, under `user_review_run_complete/`; the text also names, under `end_of_run_checks/`, the record of an end-of-run fix that is not committed yet.
- [ ] **`docs/instruction-files.md` → the bullet opening *"With `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1, its observations step and its digest step."*** Its lead names the completion step too. The driver then runs the completion check, writes the round's section and resolves `R5`, so no engine session starts; *"and the engine session runs the round's closing steps from `R5`"* goes. A change to `### 1.8`'s predicate or remedy is also an edit to `devscene-flow-host/src/devscene_flow_host/host/completion_check.py` or `host/run_complete_templates/incomplete_park.md`, and a change to Override M's commit call to `host/run_complete_step.py`. Override M serves a round a session finishes.

**Verification:**

- `git grep -n -F "hands off at \`R5\`" -- docs/watcher.md docs/instruction-files.md` prints nothing.
- `git grep -n "applies no .endOfRunChecks. to a round" -- docs/watcher.md` prints nothing.
- `git grep -l "user_review_run_complete" -- docs/watcher.md docs/remote-execution.md` prints both files.

**Deviations from plan:**

- Two summary sentences the Work bullets do not name also ended the driver's part of a round at the Run gates, so both were corrected: `docs/watcher.md` → **Where it runs, by execution mode.** and `docs/remote-execution.md` → the paragraph opening *"A job takes script-driven planning on the same terms as a local run"*.
- Step 9 and the graph's row also state two things the facts paragraph leaves out, read from the graph and the shared end-of-run step: `R5` is ticked alone when there is nothing to commit, and an end-of-run fix that cannot be committed parks the round.
- `docs/watcher.md` names `### A user-review round's completion` in `docs/flow-graph-walker.md`, a section Task 20 adds.
