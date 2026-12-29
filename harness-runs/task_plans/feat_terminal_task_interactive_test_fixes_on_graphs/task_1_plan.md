### Task 1 — Ship the graph of the fixes

**Goal:** Ship `flows/task_interactive_test_fixes.graph.json`, the graph by which a task run typed in a terminal has the findings of a failed round of interactive tests fixed one by one, and say in the tests' own graph that this graph makes the fixes.

**Where this task stops.** No code walks the graph yet. Task 3 names its flow in the flow host, Task 6 checks it against the plugin's documents and Task 7 runs it. Task 18 copies it to this repository's own `scripts/flows/` and adds it to `package.json`'s validation.

### Targets

- `cli/templates/scripts/flows/task_interactive_test_fixes.graph.json` (new)
- `cli/templates/scripts/flows/task_interactive_tests.graph.json` — the `description` only
- `cli/src/generators/outerLoopScripts.ts`
- `cli/templates/scripts/README.md`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] The new graph is `cli/templates/scripts/flows/task_implementation.graph.json` with these changes and no other:
  - `flow` is `task_interactive_test_fixes`;
  - `pick`'s `done` routes to `loop_end`;
  - the nodes `close` and `close_push` and the function `flip_row_entry` are gone, because these fixes own no ledger entry: `E` is ticked by the tests' graph;
  - the `description` says that it is the loop over one failed round's merged list of findings, without a review per finding, that a new round of tests follows its end, and that only a run typed in a terminal walks it.

  The counters `layer`, `iteration` and `redo` keep their caps, and every other node keeps its edges, bindings and reasons.
- [ ] In `task_interactive_tests.graph.json`, replace the clause of `description` that says `fix` ends the walk so that the session makes the fixes. It now says that `fix` ends the walk at `fixes`, that `task_interactive_test_fixes` then has the last failed round's findings fixed, and that this graph is walked again for the next round. Change no node, edge or name.
- [ ] Add the file's row to `OUTER_LOOP_SCRIPTS` right after `task_interactive_tests.graph.json`, with the same `subdir`, `mode` and `agentInvocable: false`.
- [ ] Name the graph in the `cli/templates/scripts/README.md` paragraph that lists the graphs, right after `flows/task_interactive_tests.graph.json`, in the form its neighbours use. Task 14 rewrites the other passages of that file.
- [ ] Add `['flows/task_interactive_test_fixes.graph.json', 0o644]` to the list of shipped files in `outer-loop-scripts.test.mjs`, right after the entry for `task_interactive_tests`.

**Verification:**

- `cli/test/outer-loop-scripts.test.mjs` passes.
- A comparison of the new graph with `task_implementation.graph.json` shows only the differences listed above.
