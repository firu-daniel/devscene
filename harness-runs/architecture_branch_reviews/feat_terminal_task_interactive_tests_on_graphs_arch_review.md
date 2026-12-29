## Context

**Branch:** `feat_terminal_task_interactive_tests_on_graphs`. **Date:** 2026-12-29. Reviewed: the branch diff against `origin/dev` in five segments: the flow host's source and suites, the shipped graph and `cli` templates, the plugin's instructions, the run report's two readers, and the catch-all layer's documents and self-adopted copies. 45 run-artifact files excluded from the reviewed diff. The architecture holds: every new module sits in the layer its work belongs to, imports point down only, `graphscene` is reached through its public surface, and the new graph, its function table, its engine row, its script row and its schema validation all landed together. Two findings remain, both on values that are spelled a second time beside an existing owner. The dev server's start through `bash -c` from the run copy's configuration departs from two sentences of `.claude/context/devscene-flow-host.md`. It is not raised: the run copy and the missing sandbox follow from the task prompt's decisions, `commands.devServer` is a command line and needs a shell, and the run reports record already carries both sentences as `stale-rule` entries.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Take the tests' shared names from one owner each _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Write the leave-out list in one place _(layer: devscene-flow-host)_

## Should Fix

### 1. Take the tests' shared names from one owner each

→ [finding_1.md](feat_terminal_task_interactive_tests_on_graphs_arch_review/finding_1.md)

### 2. Write the leave-out list in one place

→ [finding_2.md](feat_terminal_task_interactive_tests_on_graphs_arch_review/finding_2.md)
