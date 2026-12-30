# Review plan meta-review — iteration 0

## Should Fix

1. **Two instruction-file counts the branch made false are not reported** — refers to "Missed checks". File: the index, `harness-runs/skeptic_reviews/feat_terminal_review_round_interactive_test_fixes_on_graphs_skeptic_review.md`.
   `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` still says "thirty-five instruction files" and "thirty-six in `instructions/`". The branch deleted two of them: `git ls-files plugin/instructions/*.md` now lists 34 files, the README included, so the counts are thirty-three and thirty-four. The note in `task_21_plan.md` asked the commit that deletes the files to change both counts, and it did not. A stale count is never a Must Fix on its own.
   **Fix:** add a Should Fix finding file with its index pointer and readiness entry, anchored on "thirty-five instruction files", "thirty-six in `instructions/`" and "not one of the thirty-five" in that document.

2. **A sentence still names the ledger module as the pause protocol** — refers to review finding #1. File: `finding_1.md`.
   `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` says "The protocol behind the first four is `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md`", and the first four are the park and the three pauses. The branch already removed that protocol from the module, and the finding's fix removes the last pause text. The module's own title, "Autonomous pause/resume + flow-progress ledger", is left wrong in the same way.
   **Fix:** extend the fix in `finding_1.md` to that sentence and to the title. `docs/watcher.md` → `## 4. Pausing, parking and the usage gate` and `plugin/docs/AUTONOMOUS_FLOW.md` hold what the sentence should name instead.

3. **The index states no clean pass for the `cli` layer** — refers to "Missed checks". File: the index.
   The diff touches `cli/src`, `cli/templates` and `cli/test`, and the index names no check drawn from `.claude/context/cli.md`. Nothing was missed there: the new graph has its `OUTER_LOOP_SCRIPTS` row, `cli/test/outer-loop-scripts.test.mjs` names it, and `git diff --no-index` shows no difference between `cli/templates/scripts/flows` and `scripts/flows`.
   **Fix:** add one line to the Context naming what was checked in `cli`.

## Nice to Have

1. **The citer table leaves out one section `branch-status` reads** — refers to review finding #1. File: `finding_1.md`.
   `plugin/commands/branch-status.md` also uses the module's `### 1.7`, beside the `### 1.3` the table gives. The fix leaves `## 1` alone, so nothing breaks.
   **Fix:** write "`### 1.3` and `### 1.7`" in that row.
