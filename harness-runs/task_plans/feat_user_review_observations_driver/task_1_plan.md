### Task 1 — Ship the `user_review_improvement_observations` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver the graph of a user-review round's improvement-observations row: `write` adds the round's closing observations to the branch's observations file, `commit` commits that file with the round's observations entry `R5o` ticked, and `tick` ticks `R5o` alone when that commit did not land. The graph dispatches no agent.

**Where this task stops.** It ships data and its registration, and nothing walks the graph yet. The function host that serves it is Task 10's `ObservationsFunctions`, which already serves the task graph's three function names; the row runner is Task 11's; the phase-table row and the agreement checks are Task 13's. The flow host's README is Task 16, and the schema gate (`package.json` → `validate:graphscene-schema`) is Task 17. The self-adopted copy under `scripts/flows/` is re-rendered after the merge and is never edited here.

### Targets

- `cli/templates/scripts/flows/user_review_improvement_observations.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph**, a copy of `cli/templates/scripts/flows/task_improvement_observations.graph.json` with two lines changed. `flow` is `user_review_improvement_observations`. The `description` says that this is a user-review round's improvement-observations step: `write` adds the round's closing observations under the round's label, `commit` commits the file with the round's entry ticked, and `tick` ticks that entry alone when the commit did not land. It also says that the graph dispatches no agent, that a failed write or a refused observations commit is logged and ticked and never parked, that `commit` is atomic with `write`, and that only `devscene-run-driver` walks the graph. Everything else is byte for byte the task graph's: `formatVersion` 6, the vocabulary (outcomes `written`, `committed`, `not_committed`, `landed_wrong`, `error` with `held` `true`; bindings `<ask>`, an `interrupt` with `resumeOutcome` `answered`, and `<observations_end>`, an `end`; functions `write_closing_observations`, `commit_observations` and `tick_observations`), `start` and `entries` `write`, the empty `counters`, `paths` and `reports`, and the nodes `write`, `commit` (with `"atomicWithPredecessor": true`), `tick` and `observations_end` with their edges.
- [ ] **The shipped row.** `OUTER_LOOP_SCRIPTS` in `cli/src/generators/outerLoopScripts.ts` gains `Object.freeze({ file: 'user_review_improvement_observations.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` directly after the `user_review_branch_statistics.graph.json` row, with the comment form the neighbouring graph rows carry.
- [ ] **The test row.** `WALKER_FILES` in `cli/test/outer-loop-scripts.test.mjs` gains `['flows/user_review_improvement_observations.graph.json', 0o644]` directly after the round statistics graph's row.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes: the file lands byte for byte under `scriptsDir`, and a second `init` keeps it.
- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/user_review_improvement_observations.graph.json` exits zero.
- `git diff --no-index cli/templates/scripts/flows/task_improvement_observations.graph.json cli/templates/scripts/flows/user_review_improvement_observations.graph.json` shows only the `flow` and `description` lines.
- No edge out of `write` or `commit`, and no `not_committed` edge, reaches a park; only an `error` outcome and `tick`'s `landed_wrong` bind `<ask>`.
