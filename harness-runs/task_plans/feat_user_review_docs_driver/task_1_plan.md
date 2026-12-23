### Task 1 — Ship the `user_review_docs_survey` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Give a user-review round a docs graph of its own, copied into an adopter's scripts directory with the other flow graphs.

**Where this layer stops.** Nothing walks the graph yet: Task 9 writes its runner, Task 11 adds its phase row, Task 10 holds it to the plugin documents, and Task 20 adds it to the repository's schema validation script.

### Targets

- `cli/templates/scripts/flows/user_review_docs_survey.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts` — its row.
- `cli/test/outer-loop-scripts.test.mjs` — its `WALKER_FILES` entry.
- `cli/README.md`, `cli/templates/scripts/README.md` — the graph in the two lists of graphs only the run driver walks.

**Work:**

- [ ] `user_review_docs_survey.graph.json`: the content of `cli/templates/scripts/flows/task_docs_survey.graph.json` with two fields changed. `flow` is `user_review_docs_survey`. `description` says what the task graph's says, for a round: it is a user-review round's docs phase, its entry is `R5d` in place of `Dd`, and `next_docs_target` still holds the limit of three revisions. Every other key is identical: `vocabulary`, `start`, `entries`, and every node with its function, agent, `heartbeat`, `promptSource`, outcomes and `atomicWithPredecessor`. The prompts come from the same headings of `plugin/instructions/docs_phase_instructions.md`, because both runs dispatch the same agents with the same blocks. A graph of its own keeps a change to it from changing the digest a task run recorded, and gives the round's walk its own state file.
- [ ] `outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`: a row `{ file: 'user_review_docs_survey.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false }` directly before `user_review_branch_statistics.graph.json`'s, with a comment in the form of its neighbours.
- [ ] `outer-loop-scripts.test.mjs` → `WALKER_FILES`: `['flows/user_review_docs_survey.graph.json', 0o644]` at the same place.
- [ ] `cli/README.md` and `cli/templates/scripts/README.md`: name the graph before `user_review_branch_statistics.graph.json`, as the one that surveys what a round changed and has each affected document written, reviewed and committed. The counts *"ten graphs only the run driver walks"* and *"all ten read by the run driver only"* become eleven.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes, the new file landing with mode `0o644` and a second `init` changing nothing.
- A structural comparison of the two docs graphs shows a difference in `flow` and `description` only.
- `scripts/flows/` is unchanged: the self-adopted copy is re-rendered after the merge.
