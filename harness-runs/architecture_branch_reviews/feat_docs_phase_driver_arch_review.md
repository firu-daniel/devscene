# Architecture review — feat_docs_phase_driver

## Context

Branch `feat_docs_phase_driver`, reviewed 2026-12-19 against `origin/dev`: 61 changed files across the `cli`, `plugin`, `devscene-flow-host`, `devscene-run-report` and `general` layers, read for layer placement and dependency direction. 30 run-artifact files excluded from the reviewed diff. Headline: the new docs-phase code lands in the right packages, imports point down only (`host` over `records`), GraphScene is reached through its public surface, the commit wrapper keeps building every subject, and the self-adopted `scripts/` copies match `cli/templates/scripts/`. Three findings remain, all in the flow host: the on-disk read of the target list and the verdict on a section with no entry sit in three `host` modules instead of the `records` reader, two shared run-artifact paths are not owned by `records/branch_artifacts.py`, and one lookup table is copied between the two dispatch modules. Two conventions documents no longer describe `commit_artifact_twice` and the `docs: <new|update> <title>` subject; both are already recorded as `stale-rule` entries in `harness-runs/improvement_observations/feat_docs_phase_driver.md`, so neither is a finding here.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 3** — Import the cause-field table instead of copying it _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Give the docs register and review folder one owner in records _(layer: devscene-flow-host)_
3. [ ] **Finding 1** — Read the on-disk target list in records, with RecordError for no entry _(layer: devscene-flow-host)_

## Must Fix

### 1. The on-disk target list is read and judged in three host modules, around a reader that raises `ValueError`

→ [finding_1.md](feat_docs_phase_driver_arch_review/finding_1.md)

## Should Fix

### 2. `needs_review.md` and the docs reviews folder have no owner in `records/branch_artifacts.py`

→ [finding_2.md](feat_docs_phase_driver_arch_review/finding_2.md)

### 3. `_CAUSE_FIELDS` is a second copy of the survey dispatch's table

→ [finding_3.md](feat_docs_phase_driver_arch_review/finding_3.md)
