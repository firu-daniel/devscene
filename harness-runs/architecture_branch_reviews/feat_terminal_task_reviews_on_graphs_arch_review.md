# Architecture review — feat_terminal_task_reviews_on_graphs

## Context

Branch `feat_terminal_task_reviews_on_graphs`, reviewed 2026-12-25 against `origin/dev`: 63 changed files in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 29 run-artifact files excluded from the reviewed diff. Layering holds. The shipped scripts changed in `cli/templates/` and their self-adopted copies match them, the flow host's changes sit in the internal layer that owns each of them, imports point down only, commits still go through the commit wrapper, the new park text is a template beside its module, and each changed behaviour has tests. There is no Must Fix. Two Should Fix findings remain: an edit in the shared orchestration core joined two routing bullets into one line in two places, and the flow host now holds second copies of the review-node set and of the meta-review folder rule.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Give the blocker routes of Phases B and C2 their own bullets again _(layer: plugin)_
2. [ ] **Finding 2** — Keep the review-node sets and the meta-review folder in one module _(layer: devscene-flow-host)_

## Should Fix

### 1. Give the blocker routes of Phases B and C2 their own bullets again

→ [finding_1.md](feat_terminal_task_reviews_on_graphs_arch_review/finding_1.md)

### 2. Keep the review-node sets and the meta-review folder in one module

→ [finding_2.md](feat_terminal_task_reviews_on_graphs_arch_review/finding_2.md)
