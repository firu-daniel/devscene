# Skeptic Review: feat_user_review_fix_loop_driver

## Context

Branch `feat_user_review_fix_loop_driver`, reviewed 2026-12-20 against `origin/dev`. The review covered the fix row and its graph, the review limit, the answers, the start after an interrupted fix, the engine's order of rows, the state bundle, the watcher's hand-off and job mode, and the plugin text. 44 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (2 findings) and architecture review (1 finding), all three already fixed; there is no parity review, since `phases.parity` is `false`. The `plugin` layer passes with no finding: its ten changed files were read against the rules of `.claude/context/plugin.md` on minimal prose, wire literals carried byte for byte (the `**Commit type:**` line and the `user_review_fixes` origin match their readers in `devscene-flow-host`), fork and core ownership, citation form, and the `### Must Fix triggers` row a new trigger needs. Locally the loop does what the task prompt asks. In a GitHub job it misses two of the prompt's stated outcomes, and a probe reproduced both: a fix interrupted by an API overload can have its half-made edits committed, and the first fix after fix planning starts even when the job has no time for it.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Stop before the first fix after fix planning when it does not fit the job's remaining time _(layer: devscene-flow-host, general)_
2. [ ] **Finding 1** — Undo an interrupted fix's source edits in a GitHub job's checkout _(layer: cli, devscene-flow-host, general)_

## Must Fix

### 1. In a GitHub job, an interrupted fix's leftover edits are committed with the fix

→ [finding_1.md](feat_user_review_fix_loop_driver_skeptic_review/finding_1.md)

### 2. The first fix after fix planning starts even when it does not fit the job's remaining time

→ [finding_2.md](feat_user_review_fix_loop_driver_skeptic_review/finding_2.md)
