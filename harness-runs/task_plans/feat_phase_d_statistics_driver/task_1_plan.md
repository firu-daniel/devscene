### Task 1 — Ship the `task_branch_statistics` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver the graph of one new row: dispatch the statistics writer once, commit its file together with the ledger entry's tick, and tick the entry alone when there is nothing to commit.

**Where this task stops.** It ships data and its registration. Task 4 makes the core heading the graph's `promptSource` names carry exactly one fenced block. Task 10 writes the two functions the graph names, Task 12 holds the graph to the plugin documents, and Task 13 puts the row in the phase table. Nothing walks the graph until then.

### Targets

- `cli/templates/scripts/flows/task_branch_statistics.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph's head.** `formatVersion` 6, `flow` `task_branch_statistics`, `start` and the one `entries` item `write`, and empty `counters`, `paths`, `reports` and `vocabulary.predicates`, in the shape of `cli/templates/scripts/flows/task_run_gates.graph.json`. The `description` says what each node does, that only `devscene-run-driver` walks it, and that a failed writer or a refused statistics commit is logged and ticked, never parked. Bindings: `<ask>`, an `interrupt` with `resumeOutcome` `answered`, and `<statistics_end>`, an `end`. Functions: `commit_statistics` and `tick_statistics`. Outcomes: `written`, `not_written`, `committed`, `not_committed`, `landed_wrong`, and `error` with `held` `true`.
- [ ] **The nodes.**
  - `write`: a dispatch of `statistics-plan-writer`, heartbeat `[D · statistics] → statistics-plan-writer`, `promptSource` `instructions/plan_orchestration_instructions_core.md → ## Phase D — Done → ### D.1 Write the first branch-statistics file (pre-user-review)`. `written` goes to `commit`; `not_written` and `error` go to `tick`.
  - `commit`: the function `commit_statistics`, with `"atomicWithPredecessor": true`, so neither PAUSE nor the time budget can stop the drive between `write` and the commit. A stop there would leave `statistics.md` uncommitted, and a GitHub job's next checkout would not have it. `committed` goes to `statistics_end`, `not_committed` to `tick`, and `error` binds `<ask>` resuming at `commit`.
  - `tick`: the function `tick_statistics`. `committed` goes to `statistics_end`; `landed_wrong` and `error` bind `<ask>` resuming at `tick`.
  - `statistics_end`: the terminal, bound `<statistics_end>`.
- [ ] **The shipped row.** `OUTER_LOOP_SCRIPTS` gains `task_branch_statistics.graph.json`, `subdir` `flows`, `mode` `0o644`, `agentInvocable` `false`, directly after the `task_run_gates.graph.json` row, with the same two-line comment those rows carry, naming the branch-statistics graph.
- [ ] **The test row.** `WALKER_FILES` in `cli/test/outer-loop-scripts.test.mjs` gains `['flows/task_branch_statistics.graph.json', 0o644]` after the Run gates row.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes: the file lands byte for byte under `scriptsDir`, and a second `init` keeps it.
- The graph validates against `graphscene/src/graphscene/schemas/flow-graph.schema.json` with `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_branch_statistics.graph.json`.
- `commit` is the only node flagged `atomicWithPredecessor`. Its one predecessor other than itself is `write`, which is unflagged, as GraphScene's static check `atomic-one-predecessor` requires.
- No edge out of `write`, and no `not_committed` edge, reaches a park or a stop.

**Deviations from plan:**

- Plan gave the `write` heartbeat as `[D · statistics] → statistics-plan-writer`. `graphscene/src/graphscene/schemas/flow-graph.schema.json` → `dispatchNode.heartbeat` requires `{iteration}` in every dispatch heartbeat, so that literal fails the validation this task asks for. Implemented as `[D · statistics · iter {iteration}] → statistics-plan-writer`, the form `task_setup.graph.json` → `screen_review` uses with the same empty `counters`. Two later tasks are affected: Task 10's executor must resolve `{iteration}` (0 when the counter is absent, as `host/gates_dispatch.py` → `GatesExecutor` does), and Task 12's comparison of this heartbeat with D.1's inline one must drop ` · iter {iteration}` as well as the counter suffix.
- Evidence downgrade: the `atomic-one-predecessor` bullet was not executed. `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_branch_statistics.graph.json` was refused by the permission mode (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*). The claim rests on reading the graph against `graphscene/src/graphscene/engine/static_check.py` → `_atomic_one_predecessor`: only `write` routes to `commit` apart from `commit`'s own resume, and `write` is unflagged.
