### Task 4 — Add the graph the run driver walks to implement a round's fixes

**Goal:** Ship `user_review_fixes.graph.json`, the per-entry loop with a review of each layer and a review limit step.

It is `cli/templates/scripts/flows/task_implementation.graph.json` with two additions: a `review` node after `implement`, and a `limit` node in front of every `implement`. The `limit` node runs a function that counts the failed reviews already on disk, so the limit holds after a stop.

**Where this task stops.** The function `check_review_limit` and the code generator that must reproduce this file exactly are Task 5's. This repository's own copy under `scripts/flows/` and the schema validation are Task 22's.

### Targets

- `cli/templates/scripts/flows/user_review_fixes.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] Copy `task_implementation.graph.json` and set `"flow": "user_review_fixes"` and this description: `R3: the per-entry loop over the fix plan's first [ ] entry — per layer one implementer dispatch and one review, a failed review going back to the implementer — then one commit and a push per fix and, once no fix is open, the R3 ledger flip and its push.`
- [ ] Vocabulary: after `blocker`, add the outcomes `"PASS": {"verdict": "pass"}`, `"FAIL": {"verdict": "fail"}`, `"within": {}` and `"spent": {}`, in that order. After `flip_row_entry`, add the function `check_review_limit`. Entries, start, counters and bindings stay.
- [ ] Nodes, in this order: `pick`, `limit`, `implement`, `review`, `advance`, `commit`, `push`, `close`, `close_push`, `loop_end`. Every node and edge not named here stays as in the task graph.
  - `pick`: `next` goes to `limit`, still resetting `layer`.
  - `limit`: a function node running `check_review_limit`. `within` goes to `implement`. `spent` is `<escalate>`, reason `cap`, summary `the layer's review limit is spent`. `error` is `<ask>` resuming at `limit`.
  - `implement`: `implemented` goes to `review`, with no reset.
  - `review`: a dispatch of `layer-reviewer`, heartbeat `[entry-loop · iter {iteration}] → layer-reviewer`. `PASS` goes to `advance` and resets `iteration`. `FAIL` goes to `limit` and increments `iteration`, its `onCap` being `<escalate>`, reason `cap`, summary `{cap} layer-review iterations did not converge`. `blocker` and `error` are `<escalate>` with their own name as the reason.
  - `advance`: `more_layers` goes to `limit`, still incrementing `layer` with the same `onCap`.
- [ ] `outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`: add the file's row after `user_review_fix_planning.graph.json`, with `subdir: 'flows'`, `mode: 0o644` and `agentInvocable: false`, and the same kind of comment as its neighbours.
- [ ] `outer-loop-scripts.test.mjs`: add the file to the expected list of shipped graphs.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- `implement` is reached only from `limit`: `pick`, `advance` and `review` all route there.
- `git diff` shows no change to any existing graph file, so no task run's recorded graph digest moves.
