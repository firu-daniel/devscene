### Task 1 — Ship the `user_review_clarification_digest` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give the run driver a graph for a user-review round's clarification-digest step, shipped by `init` beside the other flow graphs.

**Where this task stops.** Nothing walks the graph yet: its functions over a round's entry are Task 7's, its runner Task 8's and its phase-table row Task 11's. Its schema gate in `package.json` is Task 15's. The self-adopted copy under `scripts/flows/` is re-rendered after the merge and is not edited here.

### Targets

- `cli/templates/scripts/flows/user_review_clarification_digest.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph.** Copy `cli/templates/scripts/flows/task_clarification_digest.graph.json` and change only two keys. `flow` is `user_review_clarification_digest`. `description` reads: *"A user-review round's clarification-digest step. write adds a block to the branch's digest file for each question file of the branch that has none; commit commits that file together with the round's digest entry ticked; tick ticks that entry alone when there is nothing to commit, the write failed or that commit did not land. The graph dispatches no agent. A failed write or a refused digest commit is logged and ticked, never parked: the step is best-effort, so only a function that failed outright or a tick that did not land reaches <ask>. commit is atomic with write, so no pause leaves the file uncommitted between the two. No session walks this graph; its only reader is the run driver devscene-run-driver."* Nodes, outcomes, bindings and the three functions `write_clarification_digest`, `commit_clarification_digest` and `tick_clarification_digest` stay as they are, `commit` keeping `atomicWithPredecessor`.
- [ ] **The row.** In `OUTER_LOOP_SCRIPTS`, directly after the `user_review_improvement_observations.graph.json` row, add `Object.freeze({ file: 'user_review_clarification_digest.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })`, with a comment in the form of the row above it, naming the user-review clarification-digest graph.
- [ ] **The test list.** `WALKER_FILES` gains `['flows/user_review_clarification_digest.graph.json', 0o644]` directly after the `user_review_improvement_observations` entry.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- `diff cli/templates/scripts/flows/task_clarification_digest.graph.json cli/templates/scripts/flows/user_review_clarification_digest.graph.json` shows the `flow` and `description` lines and no other.
