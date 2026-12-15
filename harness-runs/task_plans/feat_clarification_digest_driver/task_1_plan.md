### Task 1 — Ship the `task_clarification_digest` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver the graph of one new row: write the branch's clarification digest, commit it together with the ledger entry's tick, and tick the entry alone when there is nothing to commit or the commit did not land.

**Where this task stops.** It ships data and its registration. Task 10 writes the three functions the graph names, Task 11 holds the graph to the agreement checks, and Task 12 puts the row in the phase table. Nothing walks the graph until then. The copy under `scripts/flows/` is rendered after the merge, not here.

### Targets

- `cli/templates/scripts/flows/task_clarification_digest.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph's head.** Copy the shape of `cli/templates/scripts/flows/task_improvement_observations.graph.json`: `formatVersion` 6, `flow` `task_clarification_digest`, `start` and the one `entries` item `write`, and empty `counters`, `paths`, `reports` and `vocabulary.predicates`. Bindings: `<ask>`, an `interrupt` with `resumeOutcome` `answered`, and `<digest_end>`, an `end`. Functions: `write_clarification_digest`, `commit_clarification_digest`, `tick_clarification_digest`. Outcomes: `written`, `nothing`, `not_written`, `committed`, `not_committed`, `landed_wrong`, and `error` with `held` `true`. The `description` says what each node does, that the graph dispatches no agent, that a failed write or a refused commit is logged and ticked and never parked, and that only `devscene-run-driver` walks it.
- [ ] **The nodes.** All three are function nodes, and each routes `error` to `<ask>` resuming at itself.
  - `write`: `write_clarification_digest`. `written` goes to `commit`; `nothing` and `not_written` go to `tick`.
  - `commit`: `commit_clarification_digest`, with `"atomicWithPredecessor": true`, so no PAUSE or time stop falls between the write and the commit. `committed` goes to `digest_end`, `not_committed` to `tick`.
  - `tick`: `tick_clarification_digest`. `committed` goes to `digest_end`; `landed_wrong` binds `<ask>` resuming at `tick`.
  - `digest_end`: the terminal, bound `<digest_end>`.
- [ ] **The shipped row.** `OUTER_LOOP_SCRIPTS` gains `task_clarification_digest.graph.json`, `subdir` `flows`, `mode` `0o644`, `agentInvocable` `false`, directly after the `task_improvement_observations.graph.json` row, with the comment form that row carries.
- [ ] **The test row.** `WALKER_FILES` in `cli/test/outer-loop-scripts.test.mjs` gains `['flows/task_clarification_digest.graph.json', 0o644]` after the improvement-observations row.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes: the file lands byte for byte under `scriptsDir`, and a second `init` keeps it.
- `jq empty cli/templates/scripts/flows/task_clarification_digest.graph.json` exits zero.
- Read off the graph: it holds no `dispatch` node, and no `not_written` or `not_committed` edge reaches `<ask>`.
