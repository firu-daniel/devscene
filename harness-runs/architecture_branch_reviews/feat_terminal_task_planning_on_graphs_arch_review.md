# Architecture review — feat_terminal_task_planning_on_graphs

## Context

Branch `feat_terminal_task_planning_on_graphs`, reviewed 2026-12-25 over `git diff origin/dev...HEAD`: 74 files in the flow host (`commands`, `host`, `records` and its suite), the shipped scripts and graphs with their self-adopted copies, the `cli` corpus suites, the plugin's commands and instructions, and `docs/`. 35 run-artifact files excluded from the reviewed diff. No layer boundary is crossed: imports in the flow host point down, the new per-branch record sits beside the other walk records and is written under `RefusalStore`'s lock, `PLANNING_COMMIT_PATHS` is held to `ucl_artifact` by a test, the self-adopted scripts match their templates, and each new test file and module carries its rule. Three ownership and citation rules are bypassed, none with a wrong result at run time, so every finding is a Should Fix. The sentences this branch makes false in `.claude/context/plugin.md` and `.claude/context/devscene-flow-host.md` are not findings: the plan leaves both documents alone, and the run reports record holds them as `corpus_staleness`.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Point the walker suite's citations at rules that still exist _(layer: cli)_
2. [ ] **Finding 2** — Import `KillSwitchSignals` from the module that defines it _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Give the task prompt's path its owner in `records/branch_artifacts.py` _(layer: devscene-flow-host)_

## Should Fix

### 1. Point the walker suite's citations at rules that still exist

→ [finding_1.md](feat_terminal_task_planning_on_graphs_arch_review/finding_1.md)

### 2. Import `KillSwitchSignals` from the module that defines it

→ [finding_2.md](feat_terminal_task_planning_on_graphs_arch_review/finding_2.md)

### 3. Give the task prompt's path its owner in `records/branch_artifacts.py`

→ [finding_3.md](feat_terminal_task_planning_on_graphs_arch_review/finding_3.md)
