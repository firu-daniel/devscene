# Architecture review — feat_user_review_run_summary

## Context

Branch `feat_user_review_run_summary`, reviewed 2026-12-22 as the diff `origin/dev...HEAD`: 64 files across the `devscene-flow-host`, `devscene-run-report`, `cli`, `plugin` and `general` layers. 29 run-artifact files excluded from the reviewed diff. The layering holds. The round's readers, renderer and verbs sit in `records`, `render` and `commands` of the reporting package. That package reaches the flow host only through `devscene_flow_host.records`, and every import points down. The shell copy of the round's heading is declared as a mirror. There is no Must Fix. The three Should Fix findings are all about where a moved name is taken from: one retyped directory constant, and two sets of importers still using the module a name was moved out of. The rules of `.claude/context/devscene-run-report.md` that this branch makes out of date are already recorded as `stale-rule` entries, so they are not findings here.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Build `REVIEW_FIX_PLAN` from `REVIEWS_DIRECTORY` _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Import the moved digest names from `records/digest_keys.py` _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Import the shared fact forms from `records/phase_ledger.py` _(layer: devscene-run-report)_

## Should Fix

### 1. `REVIEW_FIX_PLAN` retypes the reviews directory name that `review_rounds.py` owns

→ [finding_1.md](feat_user_review_run_summary_arch_review/finding_1.md)

### 2. Flow-host modules import the moved digest names from modules that no longer define them

→ [finding_2.md](feat_user_review_run_summary_arch_review/finding_2.md)

### 3. The run report's shared fact forms are imported through `task_run_phases.py` instead of `phase_ledger.py`

→ [finding_3.md](feat_user_review_run_summary_arch_review/finding_3.md)
