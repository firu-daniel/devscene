### 2. The exit-`0` row of the driver's exit table, in both `devscene-flow-host/README.md` and `docs/watcher.md`, still defines a hand-off's `consumed:` indices as the pairs appended to a writer, not the pairs delivered to one

**Files:**
- `devscene-flow-host/README.md` → `## The command line`, the exit table's `0` row — "each answered-pair index appended to a writer's prompt, in `CorePromptBuilder.consumed` order"
- `docs/watcher.md` → the table under **The driver's exit, mapped onto `classify_run_exit`**, its `0` row — "`consumed:`, then ` <i>` per answered pair it appended to a writer's prompt"

Task 3 changed what both stdout lines report. `devscene-flow-host/src/devscene_flow_host/host/planning_run.py` → `run_planning` now returns `consumed=builder.consumed if executor.delivered else ()`, so a hand-off's `consumed:` line holds only pairs whose writer dispatch returned a `Completed` result. That module's own docstring says so: *"`consumed` is the entry's pairs only when the dispatch `CorePromptBuilder` appended them to returned a `Completed` result"*. In the README, the `3` row defines the line that way (*"the pairs appended to a writer dispatch whose result the walk took"*), and in `docs/watcher.md` the `3` row says *"per delivered pair index"*. Both `0` rows still describe the pre-branch rule, so in each table the same `consumed:` line is defined two ways. The branch edited both tables, so both copies are in scope.

A contributor checking the hand-off from either table alone would expect an appended-but-undelivered pair to appear on the `0` line, and `run_planning` would not print it. No run gives a wrong result: a walk reaches its hand-off only after the writer completes.

**Fix:** two one-row replacements; no other line changes, and no test applies.

1. In `devscene-flow-host/README.md`, in that `0` row, replace

   > Exactly one line: `consumed:`, then ` <i>` for each answered-pair index appended to a writer's prompt, in `CorePromptBuilder.consumed` order

   with

   > Exactly one line: `consumed:`, then ` <i>` for each answered-pair index appended to a writer dispatch whose result the walk took, in `CorePromptBuilder.consumed` order

2. In `docs/watcher.md`, in that table's `0` row, replace the first cell after `` `0` ``

   > `consumed:`, then ` <i>` per answered pair it appended to a writer's prompt

   with

   > `consumed:`, then ` <i>` per delivered pair index — each answered pair appended to a writer dispatch whose result the walk took

   Leave the row's other cells (`planning handed off`, `the engine session's own exit, after the hand-off`) as they are.
