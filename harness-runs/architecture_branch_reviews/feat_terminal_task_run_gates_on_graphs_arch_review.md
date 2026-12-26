# Architecture review — feat_terminal_task_run_gates_on_graphs

## Context

Branch `feat_terminal_task_run_gates_on_graphs`, reviewed 2026-12-26 against `origin/dev`: 65 changed files in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 30 run-artifact files excluded from the reviewed diff. Layering holds: the new modules sit in the internal layer that owns their work, imports point down only, commits still go through the commit wrapper, the new park text is a template beside its module, each new module has its suite, and the changed shipped scripts match their self-adopted copies. A typed run's gate round starts the run copy's `run-test-suite.sh` without asking the launcher, which `.claude/context/devscene-flow-host.md` → `## Errors` does not yet allow. The task prompt's decision of 2026-12-09 licenses it, and the branch's observations file already records the rule as stale, so it is no finding. There is no Must Fix. Three Should Fix findings remain, all in the flow host.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — State that the started-round record has no bash reader _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Make the started-round record's mapping read-only _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Keep the seconds override and the never-ending default in one place each _(layer: devscene-flow-host)_

## Should Fix

### 1. State that the started-round record has no bash reader

→ [finding_1.md](feat_terminal_task_run_gates_on_graphs_arch_review/finding_1.md)

### 2. Make the started-round record's mapping read-only

→ [finding_2.md](feat_terminal_task_run_gates_on_graphs_arch_review/finding_2.md)

### 3. Keep the seconds override and the never-ending default in one place each

→ [finding_3.md](feat_terminal_task_run_gates_on_graphs_arch_review/finding_3.md)
