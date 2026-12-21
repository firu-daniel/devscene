### Task 3 — Name the round's statistics graph in the CLI's descriptions

**Goal:** Make every place in the `cli` layer that lists what script-driven planning drives for a user-review round, or lists the round's shipped graphs, include the round's branch statistics.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/user_review_branch_statistics.graph.json`. Its `write` node dispatches `statistics-plan-writer` once. Its `commit` node commits the updated `<stateDir>/branch_statistics/<branch>/statistics.md` with the round's ledger entry `R5s` ticked. Its `tick` node ticks `R5s` alone when there is nothing to commit. Only the run driver reads it.

**Where this task stops.** The schema's description of the same key and its `docs/config.md` row are Task 17's. The engine session still takes over at the round's closing steps, except the statistics: at the docs entry `R5d` while it is open, otherwise at the improvement-observations entry `R5o`.

### Targets

- `cli/src/config/model.ts`
- `cli/README.md`
- `cli/templates/scripts/README.md`

**Work:**

- [ ] **The model comment.** In `ExecutionConfig.scriptDrivenPlanning`'s doc comment, the round's part gains its branch statistics after its Run gates and test fixes: the statistics file updated and committed with the round's `R5s` ticked, or `R5s` ticked alone with the cause logged. *"The engine session takes over at the round's closing steps"* becomes: the engine session takes over at the round's docs entry when that is open, and at its improvement observations otherwise. Change no code.
- [ ] **`cli/README.md`.** The sentence listing the round's graphs gains `user_review_branch_statistics.graph.json`, which updates the round's branch statistics and commits them, after `user_review_run_gates.graph.json`.
- [ ] **`cli/templates/scripts/README.md`.** The same sentence there gains `flows/user_review_branch_statistics.graph.json` in the same place, and its count (*"all six read by the run driver only"*) becomes the number of graphs the sentence then lists.

**Verification:**

- `git grep -n "user_review_branch_statistics" -- cli/README.md cli/templates/scripts/README.md cli/src/config/model.ts` shows one line in each file.
- The count word in `cli/templates/scripts/README.md` equals the number of graph files that sentence names.
- `git diff cli/src/config/model.ts` shows only comment lines changed.
