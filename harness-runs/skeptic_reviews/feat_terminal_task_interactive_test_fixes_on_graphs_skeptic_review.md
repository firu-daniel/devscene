# Skeptic Review: feat_terminal_task_interactive_test_fixes_on_graphs

## Context

**Branch:** `feat_terminal_task_interactive_test_fixes_on_graphs`. **Date:** 2026-12-29. **Reviewed:** the whole branch diff against `origin/dev`, 82 files, for reachability, for citations that do not hold and for behaviour at run time. 39 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (Findings 1 to 4, all fixed) and the architecture review (no finding); `phases.parity` is `false`, so there is no parity review and the reference checks did not run. The new row is wired: it has its place in `PHASE_TABLES`, its runner, its resolved check and its shipped graph, and one series of calls goes from a failed round through its fixes to the next round. Two states of an interrupted or disturbed fix do not do what the task prompt asks, and both were reproduced with a probe: a round's list that is gone from disk ends every call with a fault instead of a question (Finding 1), and a call killed as the walk starts again after an interrupted fix makes the run take the agent's half-made work for the user's (Finding 2). Each proposed fix was tried in a probe, applied in memory only; no suite was run.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Ask about a round's list that is gone from disk _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Keep an interrupted fix open when the next call is killed at `pick` _(layer: devscene-flow-host)_

## Must Fix

### 1. A round's list that is gone from disk ends every call with exit 2 instead of a question
→ [finding_1.md](feat_terminal_task_interactive_test_fixes_on_graphs_skeptic_review/finding_1.md)

### 2. After a call killed at `pick`, an interrupted fix's half-made work is taken for the user's
→ [finding_2.md](feat_terminal_task_interactive_test_fixes_on_graphs_skeptic_review/finding_2.md)
