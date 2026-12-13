# Architecture review — fix_run_analytics_driver_time

## Context

Branch `fix_run_analytics_driver_time`, reviewed 2026-12-13 against `origin/dev`: 16 changed files in three layers, `cli` (the watcher, `run-analytics.sh`, its two `jq` programs, two state-directory READMEs and eight test suites), `plugin` (`branch-status.md`) and `general` (`docs/watcher.md`). 15 run-artifact files excluded from the reviewed diff. The layering holds. The watcher only records launch events, `lib/run-analytics.jq` pairs them, `run-analytics.sh` locates and merges, and `lib/run-analytics-report.jq` computes the figures, so each decision sits with the file whose header owns it. `plugin/` reads the committed record and neither shipped half executes the other. One Should Fix: the producer's header list of the fields `/devscene:branch-status` reads omits the field this branch makes it read.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Add no_session_ms to the fixed names branch-status reads _(layer: cli)_

## Should Fix

### 1. Add no_session_ms to the fixed names branch-status reads

→ [finding_1.md](fix_run_analytics_driver_time_arch_review/finding_1.md)
