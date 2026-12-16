# Skeptic Review: feat_run_reports_row_commit

## Context

**Branch:** `feat_run_reports_row_commit`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev` (11 files), in three segments:

1. The `devscene-flow-host` source:
   - `host/run_reports.py` → `held_run_reports`, `commit_row_reports`
   - `host/engine_run.py` → `_committing_reports`, bracketing every setup row and table row
   - `commands/run_driver.py`: docstring only
2. The `devscene-flow-host` tests and the support module `observed_run.py`.
3. The STAGE SET comment in `cli/templates/scripts/commit-on-branch.sh` and in its self-adopted copy, `scripts/commit-on-branch.sh`.

18 run-artifact files excluded from the reviewed diff.

**De-duplicated against:**
- `harness-runs/code_reviews/feat_run_reports_row_commit_code_review.md`, whose Finding 1 has been fixed.
- `harness-runs/architecture_branch_reviews/feat_run_reports_row_commit_arch_review.md`, which has no findings.
- No parity review exists, because `phases.parity` is `false`.

No incidental-finding leads were recorded. The one recorded assumption, in Task 5, is test-only and is implemented as stated.

**Adversarial checks:**
- **Check 1 (wired up).** Both new functions are reached from `_committing_reports`. That function wraps the setup rows and every `_ROW_RUNNERS` row, and `run_driver.py` sets `request.run_reports`.
- **Check 2.** Inert: parity is off, and no runtime address is built.
- **Checks 3 and 4.** The diff cites no authorization and claims no divergence.
- **Check 5 (runtime).**
  - The snapshot is taken before each row starts and compared after it returns.
  - Every exception `commit_artifact` raises is caught, so a refused commit is narrated and the drive goes on.
  - A refused commit restores the record to its bytes at `HEAD` before the next row's snapshot is taken.
  - No mid-drive step runs `refresh-branch.sh`.

**Headline:** the behaviour meets the task prompt's *Done when*. One net-new finding remains: the driver's docstring overstates what the drive-end commit recovers after a refused row commit (Finding 1).

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Correct the driver docstring: the drive-end commit recovers only an untracked record a refused row commit left _(layer: devscene-flow-host)_

---

## Should Fix

### 1. The driver's docstring says the drive-end commit picks up a refused row commit's record, which is false once `HEAD` holds the record
→ [finding_1.md](feat_run_reports_row_commit_skeptic_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from, and no divergence call-out applies. Verified, not a fix: a refused row commit of a tracked record discards that row's reports. This is within the task prompt's goal, which accepts losing "at most one row's reports".
