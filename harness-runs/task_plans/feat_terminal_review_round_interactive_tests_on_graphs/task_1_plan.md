### Task 1 — Ship the graph of a round's interactive tests

**Goal:** `cli/templates/scripts/flows/user_review_interactive_tests.graph.json` declares the loop over the interactive tests of a user-review round, and `init` ships it beside the other graphs.

**Where this task stops.** The flow host gets the row that walks the graph in Tasks 7 to 9, and Task 8 holds the graph to the plugin's text. This repository's own copy under `scripts/flows/` and the schema check in `package.json` are Task 25's.

### Targets

- `cli/templates/scripts/flows/user_review_interactive_tests.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`
- `cli/templates/scripts/README.md`

**Work:**

- [ ] The graph is a copy of `task_interactive_tests.graph.json` in the same folder, with the same nodes, edges, functions, vocabulary, paths and `promptSource`. Three things differ:
  - `flow` is `user_review_interactive_tests`;
  - the `test` node's `heartbeat` is `[QA · qa · test · iter {iteration}] → qa-tester`;
  - the `description`.
- [ ] The `description` says what the graph is for: the interactive tests of a user-review round typed in a terminal, between its UI-test plan update and its gates; the rounds it counts are this user-review round's own; `fix` ends the walk at `fixes`, after which the session has that list fixed and starts the flow host again; `round_cap` asks before a further list is fixed; `tick` ticks `R4`; a headless run skips `R4` and never walks it. Do not edit the task graph: that would change the digest of every task run.
- [ ] `outerLoopScripts.ts` and its suite: one row for the file, beside `user_review_ui_test_plan.graph.json` and with the settings of the other graphs, `agentInvocable: false` among them. The comment above the row says that only a user-review round typed in a terminal walks it, through `flow-walker.sh run`.
- [ ] `cli/templates/scripts/README.md`: the file joins the list of graphs.

**Verification:**

- The graph is valid against `graphscene/src/graphscene/schemas/flow-graph.schema.json`, as the other graphs are.
- A comparison of the two graphs shows no difference but the three named above.
- A second `init` changes nothing the first one wrote, by the suite's existing assertion over every row.

**Deviations from plan:**

- In `cli/templates/scripts/README.md` the sentence saying the run driver reads "all the `user_review_*` graphs" on a headless run now excepts the new graph, which it would otherwise have misdescribed.
- **Assumption:** the same README's later sentences still describe the round as it runs today: the `--engine user_review` graph order omits the new graph, and `R4` is "the one entry of a round that is the session's to flip". They were left alone because this task adds the file to the list only and the flow host changes in Tasks 7 to 10. No task names this README after this one, so they need an owner; Task 20 fits. Reversible: prose only.
