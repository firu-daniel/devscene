### Task 1 — Ship the `task_improvement_observations` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver the graph of one new row: write the closing observations, commit the file together with the ledger entry's tick, and tick the entry alone when that commit did not land.

**Where this task stops.** It ships data and its registration. Task 17 writes the three functions the graph names, Task 19 holds the graph to the agreement checks, and Task 20 puts the row in the phase table. Nothing walks the graph until then. The copy under `scripts/flows/` is rendered after the merge, not here.

### Targets

- `cli/templates/scripts/flows/task_improvement_observations.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph's head.** Copy the shape of `cli/templates/scripts/flows/task_branch_statistics.graph.json`: `formatVersion` 6, `flow` `task_improvement_observations`, `start` and the one `entries` item `write`, and empty `counters`, `paths`, `reports` and `vocabulary.predicates`. Bindings: `<ask>`, an `interrupt` with `resumeOutcome` `answered`, and `<observations_end>`, an `end`. Functions: `write_closing_observations`, `commit_observations`, `tick_observations`. Outcomes: `written`, `committed`, `not_committed`, `landed_wrong`, and `error` with `held` `true`. The `description` says what each node does, that the graph dispatches no agent, that a failed write or a refused commit is logged and ticked and never parked, and that only `devscene-run-driver` walks it.
- [ ] **The nodes.** All three are function nodes, and each routes `error` to `<ask>` resuming at itself.
  - `write`: `write_closing_observations`. `written` goes to `commit`.
  - `commit`: `commit_observations`, with `"atomicWithPredecessor": true`, so no PAUSE or time stop falls between the write and the commit. `committed` goes to `observations_end`, `not_committed` to `tick`.
  - `tick`: `tick_observations`. `committed` goes to `observations_end`; `landed_wrong` binds `<ask>` resuming at `tick`.
  - `observations_end`: the terminal, bound `<observations_end>`.
- [ ] **The shipped row.** `OUTER_LOOP_SCRIPTS` gains `task_improvement_observations.graph.json`, `subdir` `flows`, `mode` `0o644`, `agentInvocable` `false`, directly after the `task_branch_statistics.graph.json` row, with the comment form that row carries.
- [ ] **The test row.** `WALKER_FILES` in `cli/test/outer-loop-scripts.test.mjs` gains `['flows/task_improvement_observations.graph.json', 0o644]` after the branch-statistics row.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes: the file lands byte for byte under `scriptsDir`, and a second `init` keeps it.
- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_improvement_observations.graph.json` accepts the graph.
- The graph holds no `dispatch` node, and no `not_committed` edge reaches a park.
