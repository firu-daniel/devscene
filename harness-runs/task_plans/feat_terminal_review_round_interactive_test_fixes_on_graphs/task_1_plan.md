### Task 1 — Ship the graph of a round's test fixes

**Goal:** Ship `flows/user_review_interactive_test_fixes.graph.json`, the graph by which a user-review round typed in a terminal has the findings of a failed test round fixed one by one, each reviewed in every layer it names, and say in the tests' own graph that this graph makes the fixes.

**Where this task stops.** No code walks the graph yet. Task 2 names its flow in the flow host, Task 4 checks it against the plugin's documents and Task 5 runs it. Task 22 copies it to this repository's own `scripts/flows/` and adds it to `package.json`'s validation.

### Targets

- `cli/templates/scripts/flows/user_review_interactive_test_fixes.graph.json` (new)
- `cli/templates/scripts/flows/user_review_interactive_tests.graph.json` — the `description` only
- `cli/src/generators/outerLoopScripts.ts`
- `cli/templates/scripts/README.md`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] The new graph is `cli/templates/scripts/flows/user_review_fixes.graph.json` with these changes and no other:
  - `flow` is `user_review_interactive_test_fixes`;
  - `pick`'s `done` routes to `loop_end`;
  - the nodes `close` and `close_push` and the function `flip_row_entry` are gone, because these fixes own no ledger entry: the tests' graph ticks `R4`;
  - the `description` says that it is the loop over the merged list of one failed test round of a user-review round, with an implementer and a review per layer, that the next test round follows its end, that no ledger entry is ticked here, and that only a round typed in a terminal walks it.

  The counters `layer`, `iteration` and `redo` keep their caps, so a layer gets as many reviews as in the round's other fixes. Every other node, `limit` included, keeps its edges, bindings and reasons.
- [ ] In `user_review_interactive_tests.graph.json`, replace the clause of `description` that says the session has the list fixed and starts the flow host again. It now says that `fix` ends the walk at `fixes`, that `user_review_interactive_test_fixes` then has the last failed test round's findings fixed, and that this graph is walked again for the next test round. Change no node, edge or name.
- [ ] Add the file's row to `OUTER_LOOP_SCRIPTS` right after `user_review_interactive_tests.graph.json`, with the same `subdir`, `mode` and `agentInvocable: false`.
- [ ] Name the graph in the `cli/templates/scripts/README.md` paragraph that lists the graphs, right after `flows/user_review_interactive_tests.graph.json`, in the form its neighbours use. Task 17 rewrites the other passages of that file.
- [ ] Add `['flows/user_review_interactive_test_fixes.graph.json', 0o644]` to the list of shipped files in `outer-loop-scripts.test.mjs`, right after the entry for `user_review_interactive_tests`.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes.
- A comparison of the new graph with `user_review_fixes.graph.json` shows only the differences listed above.

**Deviations from plan:**

- `cli/templates/scripts/README.md`: besides naming the graph, the same paragraph's clause "all the `user_review_*` graphs but the interactive-tests one named below", which lists what the run driver reads on a headless run, now excepts the new graph too. Naming the graph alone would have made that clause false.
