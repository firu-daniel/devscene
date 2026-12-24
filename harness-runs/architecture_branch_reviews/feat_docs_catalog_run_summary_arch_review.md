# Architecture review — feat_docs_catalog_run_summary

## Context

Branch `feat_docs_catalog_run_summary`, reviewed 2026-12-24 as the diff `origin/dev...HEAD` (57 files) against the conventions documents of every configured layer. 30 run-artifact files excluded from the reviewed diff. Headline: every new file sits in the layer that owns it, and dependencies point the allowed way. The readers, the renderer and the `write-docs` verb are in `devscene-run-report`, which imports only `devscene_flow_host.records`; the graph's two functions are in the flow host's `host` layer, which reaches the summary only through `run-summary.sh`; the shared heading has one Python owner and one declared shell mirror. No layer boundary is crossed and no required accompanying item is missing. Two findings remain, both a second copy of something that already has a home. The conventions documents this work makes out of date are already recorded as `stale-rule` entries for a supervised follow-up, so they are not findings here.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Use `holds_section` for the summary's own section test _(layer: devscene-run-report)_
2. [ ] **Finding 1** — Give the two run scopes one reader of a file's text at a commit _(layer: devscene-run-report)_

## Should Fix

### 1. Give the two run scopes one reader of a file's text at a commit

→ [finding_1.md](feat_docs_catalog_run_summary_arch_review/finding_1.md)

## Nice to Have

### 2. Use `holds_section` for the summary's own section test

→ [finding_2.md](feat_docs_catalog_run_summary_arch_review/finding_2.md)
