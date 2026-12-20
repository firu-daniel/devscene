# Code Review: feat_end_of_run_checks

## Context

**Branch:** `feat_end_of_run_checks`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`, 40 files: the end-of-run step in `devscene-flow-host/` and its call in the run driver; the watcher, commit-wrapper and run-library templates under `cli/templates/scripts/` with their self-adopted copies under `scripts/`; the comments in `cli/src/`; the schema description, the documents and the tests. 20 run-artifact files excluded from the reviewed diff.

The step runs after the drive-end commits and only on a `done` hand-off. It takes the check list, the scripts and the commit wrapper from the main checkout, and it commits by its record. A finished ledger with a check configured relaunches the driver and is not reported as completed after a stop. Two Must Fix findings concern parks that an answer cannot clear: a file under a git filter driver, shown by a probe, and the remedy text a GitHub job's owner receives, confirmed by reading only. Every accompanying test the touched layers require is present. This review ran no suite; the Run gates phase does. The Pass 0 sweep reported no hits, and every new exported symbol has a caller. `phases.parity` is `false`. The planning rounds recorded no incidental finding, and there were no per-unit review files to reconcile.

Layers with no finding:

- `cli`: checked the no-literal rule for remote-execution names and its mirror declaration, the configuration contract (schema, model, check and `docs/config.md`), the shell-asset rules, the artifact kind in both copies of the commit library, and the four script templates against their copies under `scripts/`. All clean.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — List the unreadable check list among the parks in `docs/config.md` _(layer: general)_
2. [x] **Finding 2** — Give a GitHub job's owner a repair that works in the could-not-be-run park _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Correct what the not-committed park says happens to the fixed files _(layer: devscene-flow-host)_
4. [ ] **Finding 1** — Stop counting a filtered file as owed once its owner has committed it _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A hand-committed file under a git filter driver parks the run on every answer
→ [finding_1.md](feat_end_of_run_checks_code_review/finding_1.md)

### 2. The could-not-be-run park gives a GitHub job's owner a repair that has no effect
→ [finding_2.md](feat_end_of_run_checks_code_review/finding_2.md)

---

## Should Fix

### 3. The not-committed park misstates what happens to the fixed files
→ [finding_3.md](feat_end_of_run_checks_code_review/finding_3.md)

### 4. `docs/config.md` leaves the unreadable check list out of the parks it lists
→ [finding_4.md](feat_end_of_run_checks_code_review/finding_4.md)
