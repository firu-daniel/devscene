### Task 1 — Ship the `user_review_run_complete` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver a graph for a user-review round's completion step, shipped by `init` beside the other flow graphs.

**Where this task stops.** Nothing walks the graph yet: its functions over a round are Task 8's, its runner Task 9's and its phase-table row Task 11's. Its schema gate in `package.json` is Task 18's. The self-adopted copy under `scripts/flows/` is re-rendered after the merge and is not edited here.

### Targets

- `cli/templates/scripts/flows/user_review_run_complete.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph.** Copy `cli/templates/scripts/flows/task_run_complete.graph.json` and change only two keys. `flow` is `user_review_run_complete`. `description` reads: *"A user-review round's completion step. check runs the completion check over the round's ledger and the live phase settings; write adds the round's section to the branch's run summary with the main checkout's run-summary.sh; commit commits that summary together with the round's last ledger entry ticked; tick ticks that entry alone when there is nothing to commit, the write failed or that commit did not land. The graph dispatches no agent. A failed write or a refused summary commit is logged and the entry is still ticked, never parked: only a failed check, a function that failed outright or a tick that did not land reaches <ask>. commit is atomic with write, so no pause leaves the summary uncommitted between the two. No session walks this graph; its only reader is the run driver devscene-run-driver."* Nodes, outcomes, bindings and the four functions `check_run_complete`, `write_run_summary`, `commit_run_summary` and `tick_run_complete` stay as they are, `commit` keeping `atomicWithPredecessor`.
- [ ] **The row.** In `OUTER_LOOP_SCRIPTS`, directly after the `user_review_clarification_digest.graph.json` row, add `Object.freeze({ file: 'user_review_run_complete.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })`, with a comment in the form of the row above it, naming the user-review run-complete graph.
- [ ] **The test list.** `WALKER_FILES` gains `['flows/user_review_run_complete.graph.json', 0o644]` directly after the `user_review_clarification_digest` entry.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- `diff cli/templates/scripts/flows/task_run_complete.graph.json cli/templates/scripts/flows/user_review_run_complete.graph.json` shows the `flow` and `description` lines and no other.
