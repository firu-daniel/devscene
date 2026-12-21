### Task 18 — Name each closing entry of a round in the watcher, remote-execution and instruction-file documents

**Goal:** Make the developer documents name a round's five closing entries, say that the run driver runs only the statistics step among them, and say where the engine session takes over.

**Depends on:**

- Task 4, the entries: `R5d` docs phase, `R5s` post-user-review statistics, `R5o` improvement observations, `R5c` clarification digest, then `R5`, the completion check, its flip and the Done summary. A ticked one is resolved: written, nothing to write, or failed with the cause logged. Only `R5d` may carry `[-]`, seeded by `phases.docs` `false`.
- Task 13, the row: `flows/user_review_branch_statistics.graph.json`, narrated `[roundstats-drive] `, owning `R5s`, run after a passing gate round once `R5d` is resolved. It sends the fenced block under `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.1 Update the branch-statistics file (post-user-review)` as the writer's prompt. It commits the file with `R5s` ticked under `chore: Update branch statistics for <branch>`, and otherwise ticks `R5s` alone in `chore: Flow progress R5s for <branch>`. It hands off at `R5o`, or at `R5d` while that is open. Its walk directory is `<state_dir>/.flow_walker_state/user_review_branch_statistics/`.
- Tasks 14 and 15, the suites `devscene-flow-host/tests/test_user_review_statistics_drive.py` and `devscene-flow-host/tests/test_user_review_statistics_interruptions.py`.

**Where this task stops.** The dated decision record is Task 19's. Statements about the Run gates rows stay as they are.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] **`docs/watcher.md`, the flows table.** Add a row for `flows/user_review_branch_statistics.graph.json` directly after the round Run gates graph's row, in that table's form: what `write`, `commit` and `tick` do, and that only the driver reads it.
- [ ] **`docs/watcher.md`, the round sequence.**
  - After step 5, add a step: the driver updates the round's branch statistics, narrated under `[roundstats-drive] `, unless `R5d` is open.
  - Step 6: the engine session continues at the ledger's first open entry. That is `R5d` on a new round after a pass while the docs entry is open, `R5o` after the driver's statistics, and `RG` when the launcher answered `in-session`. It runs every later closing step, ticking each one's entry.
  - The paragraph opening *"The launch and its prompts are held by"* names the two new suites.
- [ ] **`docs/remote-execution.md`.** In **The walker state.**, the list of a round's walk directories gains `user_review_branch_statistics/`.
- [ ] **`docs/instruction-files.md`, the ledger.** In `### The third marker, `[-]``:
  - the list of entries that may carry it gains `R5d`;
  - the list of steps no switch can turn off gains `R5s`, `R5o` and `R5c` before `R5`;
  - the bullet saying the round's docs phase has no ledger entry becomes: `phases.docs` reaches `R5d` in a round as it reaches `Dd` in a task run.
- [ ] **`docs/instruction-files.md`, the fixes loop.**
  - **Deviations from plan:** The bullet names `scripts/flows/user_review_branch_statistics.graph.json` as the plan asks, but that self-adopted copy is absent from this checkout (`ls scripts/flows/` lists every other `user_review_*` graph and not this one; `git ls-files | grep -i "statistics.graph"` lists only `cli/templates/scripts/flows/user_review_branch_statistics.graph.json` and the two `task_branch_statistics` copies). It is a sibling of the four other user-review graphs whose self-adopted copies exist, so the doc states the intended pair; the missing copy is outside this docs task and is flagged for the orchestrator.
  - **Deviations from plan:** In `docs/watcher.md`, inserting the statistics step as step 6 renumbers the old steps 6 and 7 to 7 and 8. `git grep` over `docs`, `plugin`, `cli/src`, `cli/templates` and `devscene-flow-host` found no citation of those step numbers (`docs/development.md`'s *"round step 6"* is Gate 12's own round list). After the bullet on the round's Phase G, add one: with `execution.scriptDrivenPlanning` on, the run driver runs the round's D.1 alone. It sends the D.1 fenced block as the writer's prompt and commits as stated above. The engine session runs every other closing step from the first open entry. A change to that block or its heading is therefore also an edit to both copies of the graph, `cli/templates/scripts/flows/user_review_branch_statistics.graph.json` and `scripts/flows/user_review_branch_statistics.graph.json`, whose `promptSource` names it.

**Verification:**

- `git grep -n -e "R5\` on a new round" -e "docs phase has no ledger entry" -- docs/watcher.md docs/instruction-files.md` prints nothing.
- Each of the five closing ids appears in `docs/instruction-files.md`'s `[-]` section exactly where its rule puts it.
- Every graph path, prefix, commit subject and suite name the three documents give matches the one the code or Tasks 1, 13, 14 and 15 define.
