# Skeptic Review: feat_user_review_observations_driver

## Context

**Branch:** `feat_user_review_observations_driver`
**Date:** 2026-12-21
**Reviewed:** the whole-branch diff against `origin/dev`, 60 files. 33 run-artifact files excluded from the reviewed diff. It covers the new `user_review_improvement_observations` graph; `round_closing_observations.py`; `review_observations_run.py` with `uncommitted_call`; `Observations.add_closing` and its drop of uncommitted round blocks; the `R5o` phase-table row and its resolved check; and the plugin's `R5o` skip and Done-summary counting, reviewed against the task prompt and story plan as claims.

**De-duplicated against:** `harness-runs/code_reviews/feat_user_review_observations_driver_code_review.md` (two Should Fix prose findings in `docs/watcher.md` and `devscene-flow-host/README.md`) and `harness-runs/architecture_branch_reviews/feat_user_review_observations_driver_arch_review.md` (no findings). `phases.parity` is `false`, so there is no parity review and check 2's parity leg did not run. No task file records an `**Assumption:** ` line, and no planning round wrote an `## Incidental findings (not gating)` section. `harness-runs/lessons.md` has no entry on this defect.

**Verified, no finding:**
- Every new name has a caller: `run_review_observations_row` in `_ROW_RUNNERS`, `REVIEW_OBSERVATIONS_PHASE` in `PHASE_TABLES`, `uncommitted_call` in both round row runners, and `round_review_path` and `commits_from` in `_Round._split`.
- Round scoping: the watcher's `chore: add user review for <branch>` commit opens each round. The fix-plan index and the gate keys are bound to the round's number, and the fixes' shared item folders count only files first added in the round.
- The tick and drive-end paths never commit a held round block.
- Every citation in the `docs/flow-graph-walker.md` decision record resolves.

**Headline:** one net-new Must Fix. The user-review command's new `R5o` skip runs before the fix-plan fork re-seeds the ledger. A later round started without the run driver therefore reads the previous round's `[x]` `R5o` and retains no observations for the whole round.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Test the ledger's `R5o` before step 1 only on a round the run driver started _(layer: plugin)_

## Must Fix

### 1. A later round started without the run driver reads the previous round's ledger, finds `R5o` `[x]`, and retains no observations for the whole round
→ [finding_1.md](feat_user_review_observations_driver_skeptic_review/finding_1.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`: there is no reference implementation, so there is no divergence to call out.
