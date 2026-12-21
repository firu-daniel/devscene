### Task 1 — Ship the `user_review_branch_statistics` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver the graph of a user-review round's statistics row. The row dispatches the statistics writer once with the user-review core's update prompt, commits the file together with the round's statistics entry ticked, and ticks that entry alone when there is nothing to commit.

**Where this task stops.** It ships data and its registration, and nothing walks the graph yet. Task 5 leaves the core heading the graph's `promptSource` names with exactly one fenced block. Tasks 9 and 10 write the functions and the row runner. Task 11 holds the graph to the core, and Task 13 puts the row in the phase table. The flow host's README, the docs and the schema gate are Tasks 16 to 18. The self-adopted copy under `scripts/flows/` is re-rendered after the merge and is never edited here.

### Targets

- `cli/templates/scripts/flows/user_review_branch_statistics.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph's head**, in the shape of `cli/templates/scripts/flows/task_branch_statistics.graph.json`: `formatVersion` 6, `flow` `user_review_branch_statistics`, `start` and the one `entries` item `write`, and empty `counters`, `paths`, `reports` and `vocabulary.predicates`. The vocabulary is the task graph's: the outcomes `written`, `not_written`, `committed`, `not_committed`, `landed_wrong`, and `error` with `held` `true`; the bindings `<ask>`, an `interrupt` with `resumeOutcome` `answered`, and `<statistics_end>`, an `end`; and the functions `commit_statistics` and `tick_statistics`. The `description` says that this is a user-review round's post-user-review statistics step, and says what each node does. It also says that only `devscene-run-driver` walks the graph, that a failed writer or a refused commit is logged and ticked and never parked, and that `commit` is atomic with `write`.
- [ ] **The nodes**, with the task graph's node ids, edges and function names byte for byte. Task 9's `StatisticsFunctions` and its table `STATISTICS_FUNCTIONS` serve both graphs.
  - `write`: a dispatch of `statistics-plan-writer`, heartbeat `[D · statistics · iter {iteration}] → statistics-plan-writer` (the flow-graph schema requires `{iteration}` in a dispatch heartbeat), and `promptSource` `instructions/user_review_fixes_instructions_core.md → ## Phase D — Done → ### D.1 Update the branch-statistics file (post-user-review)`. `written` goes to `commit`; `not_written` and `error` go to `tick`.
  - `commit`: the function `commit_statistics`, with `"atomicWithPredecessor": true`. `committed` goes to `statistics_end`, `not_committed` goes to `tick`, and `error` binds `<ask>`, resuming at `commit`.
  - `tick`: the function `tick_statistics`. `committed` goes to `statistics_end`; `landed_wrong` and `error` bind `<ask>`, resuming at `tick`.
  - `statistics_end`: the terminal, bound `<statistics_end>`.
- [ ] **The shipped row.** `OUTER_LOOP_SCRIPTS` gains `user_review_branch_statistics.graph.json`, `subdir` `flows`, `mode` `0o644`, `agentInvocable` `false`, directly after the `user_review_run_gates.graph.json` row, with the comment form the neighbouring graph rows carry.
- [ ] **The test row.** `WALKER_FILES` in `cli/test/outer-loop-scripts.test.mjs` gains `['flows/user_review_branch_statistics.graph.json', 0o644]` directly after the round Run gates graph's row.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes: the file lands byte for byte under `scriptsDir`, and a second `init` keeps it.
- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/user_review_branch_statistics.graph.json` exits zero.
- `diff cli/templates/scripts/flows/task_branch_statistics.graph.json cli/templates/scripts/flows/user_review_branch_statistics.graph.json` shows only the `flow`, `description` and `promptSource` lines.
- `commit` is the only node flagged `atomicWithPredecessor`. Apart from itself, its one predecessor is `write`, which is unflagged, as GraphScene's static check `atomic-one-predecessor` requires.
- No edge out of `write`, and no `not_committed` edge, reaches a park or a stop.
  - **Deviations from plan:** `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` reported 87 pass, 0 fail, 2 skipped. The suite skipped two subtests itself because the run's sandbox refused them: `probe.dart under dart` (`/Users/daniel/flutter/bin/cache/engine.stamp: Operation not permitted`) and `the sweep releases its output pipe on a bounded fetch when a terminal is attached` (`script: openpty: Operation not permitted`). Neither one reads `WALKER_FILES` or the new graph. The case that does, `the flow walker and its graph land verbatim under scriptsDir, and a re-run keeps them`, passed for both of its `scriptsDir` variants.
