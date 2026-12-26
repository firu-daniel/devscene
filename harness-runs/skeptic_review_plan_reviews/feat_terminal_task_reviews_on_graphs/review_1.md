# Review plan meta-review — iteration 1

## Must Fix
1. **Finding 2's layer order runs an edited test before the text it checks is changed** — refers to review finding #2. File: the index, `harness-runs/skeptic_reviews/feat_terminal_task_reviews_on_graphs_skeptic_review.md`.
   The readiness entry is tagged `_(layer: cli, plugin, devscene-flow-host, general)_`. The unit loop runs a tag's layers "in the order listed, never re-sorted" (`plugin/instructions/unit_loop_core.md` → `## Layer routing table`), so the `cli` implementer goes first. It shortens the bullet that case (f) of `cli/test/run-gates-park-answer.test.mjs` expects, and must then run that file (`## The test-run rule` point 3). The core's bullet is shortened only by the `plugin` implementer, who comes next. `finding_2.md` itself lists the `plugin` steps first.
   The `cli` implementer may not edit `plugin/`, and "a failing test file this unit wrote" keeps its ordinary stop (`plugin/agents/layer-implementer.md` → **Standing-prohibition disposition.**). With `plugin` first the problem is gone: no `treeGuards` entry names either edited test, so the `plugin` implementer does not run them.
   Checked with `bash scripts/scratch-run.sh harness-runs/scratch/meta_order_probe.mjs`, which applies the edits in memory: the edited test does not hold the core's bullet as it is now, and does hold it once the core is edited. The suite itself was not run, and that the implementer would stop was read from its definition.
   **Class:** Wrong build
   **Failure:** If the `cli` implementer, dispatched first, does "Delete " and in a review answer re-dispatch's (`## Review questions — every one parks`)" from the expected string" and runs the file, then case (f) fails with "the "- Do NOT open a park" bullet drifted", on a `plugin/` file it may not edit.
   **Fix:** In the index, change the tag of the **Finding 2** entry to `_(layer: plugin, cli, devscene-flow-host, general)_`. `finding_2.md` needs no change for this: its steps are already in that order.

## Should Fix
1. **Finding 2 leaves two descriptions of the removed lookup** — refers to review finding #2. File: `harness-runs/skeptic_reviews/feat_terminal_task_reviews_on_graphs_skeptic_review/finding_2.md`.
   The fix corrects two docstrings in the `devscene-flow-host` layer, but these also describe the core's lookup, which the fix removes:
   - `devscene-flow-host/README.md`, the `records` bullet: `pending_review_answers` reads the pairs "as the lookup under `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` reads them".
   - `devscene-flow-host/tests/test_review_literals.py`, module docstring, item 2: "the string its lookup is run for".

   **Fix:** In `finding_2.md`, add two sub-steps to the `devscene-flow-host` layer. In the README, delete ", as the lookup under … reads them". In the docstring, replace "the string its lookup is run for" with "the string `records/review_park.py` looks for". An edit to that test file makes it one the unit runs, so name it in **Verification** too.
