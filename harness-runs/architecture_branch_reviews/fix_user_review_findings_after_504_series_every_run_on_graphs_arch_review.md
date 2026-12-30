# Architecture review — fix_user_review_findings_after_504_series_every_run_on_graphs

## Context

**Branch:** `fix_user_review_findings_after_504_series_every_run_on_graphs`. **Date:** 2026-12-30. Reviewed the implemented diff `origin/dev...HEAD` (50 files) against the conventions documents of all seven configured layers: the flow host's records and host modules, the run report's records and render modules, the plugin prose, the `cli` corpus test, the docs and `devscene.config.json`. 17 run-artifact files excluded from the reviewed diff. Layer placement and dependency direction hold: new readers sit in `records`, the run report reaches the flow host only through `devscene_flow_host.records`, prose templates ship as package data, and each new module has its tests. Two Should Fix findings remain, both about shared code placed outside its owner.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Move the observation-entry literals to the shared records module _(layer: devscene-run-report)_
2. [ ] **Finding 2** — List a branch's merged test-round indices through their owner _(layer: devscene-flow-host, devscene-run-report)_

## Should Fix

### 1. Move the observation-entry literals to the shared records module
→ [finding_1.md](fix_user_review_findings_after_504_series_every_run_on_graphs_arch_review/finding_1.md)

### 2. List a branch's merged test-round indices through their owner
→ [finding_2.md](fix_user_review_findings_after_504_series_every_run_on_graphs_arch_review/finding_2.md)
