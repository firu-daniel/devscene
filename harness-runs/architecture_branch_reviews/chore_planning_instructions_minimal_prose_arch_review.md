# Architecture review — chore_planning_instructions_minimal_prose

## Context

Branch `chore_planning_instructions_minimal_prose`, reviewed 2026-12-18 against `origin/dev...HEAD`. The review covered 50 changed files in four groups: (1) `plugin/` — the orchestration and planning cores, their forks, the shared instruction modules, the commands and `plugin/docs/AUTONOMOUS_FLOW.md`; (2) `devscene-flow-host/tests/`, where `cap-matches-core` now reads the halt message alone; (3) `cli/test/run-gates-park-answer.test.mjs`, whose pinned sentence is shorter; (4) `general` — `docs/flow-graph-walker.md` and one file at the root of `harness-runs/`. 30 run-artifact files excluded from the reviewed diff.

Headline: the layering holds. No heading in `plugin/` changed. The tokens dropped from the `## Resolved values` tables that were checked have no use left in their files. The cores gained no mode-specific literal, and the fork-to-fork citations checked fall under the classes `plugin/instructions/mode_contract.md` → `### Sanctioned cross-fork anchors` lists. The run driver's behaviour moved out of the cores into `docs/flow-graph-walker.md`, where `.claude/context/conventions.md` → `### Where a new responsibility goes` puts a decision of record. Two non-blocking findings remain: a scratch file committed outside any owned location, and test comments that quote a core paragraph this branch deleted.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Remove the scratch file committed at the root of `harness-runs/` _(layer: general)_
2. [ ] **Finding 2** — Re-point the test comments that quote the deleted driver paragraph _(layer: devscene-flow-host)_

## Should Fix

### 1. Remove the scratch file committed at the root of `harness-runs/`

→ [finding_1.md](chore_planning_instructions_minimal_prose_arch_review/finding_1.md)

### 2. Re-point the test comments that quote the deleted driver paragraph

→ [finding_2.md](chore_planning_instructions_minimal_prose_arch_review/finding_2.md)
