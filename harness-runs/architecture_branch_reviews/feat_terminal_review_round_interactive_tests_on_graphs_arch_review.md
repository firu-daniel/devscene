## Context

**Branch:** `feat_terminal_review_round_interactive_tests_on_graphs`. **Date:** 2026-12-30. Reviewed: the branch diff against `origin/dev` in five segments: the flow host's records and commands, its `host` modules with their suites, the shipped graph and `cli` templates, the plugin's instructions, and the catch-all layer's documents, manifest and self-adopted copies. 42 run-artifact files excluded from the reviewed diff. The layering holds: every new module sits in the layer its work belongs to, imports point down only, `graphscene` is reached through its public surface, and one loop serves the task run and the round through `host/qa_scope.py`. The new graph has its engine row, function table, core row, script row and byte-equal self-adopted copy. Its entry in the schema validation is broken, which stops that validation for every graph. One further finding is on a reading of the UI-test plan that is written a second time beside its owner. Not raised: `.claude/context/plugin.md` still says that a round's session commits the interactive tests and ticks `R4`. The story keeps conventions documents out of its edits and routes such sentences to `corpus_staleness`.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Repair the new graph's entry in the schema validation _(layer: general)_
2. [x] **Finding 2** — Read the open UI tests in one place _(layer: devscene-flow-host)_

## Must Fix

### 1. Repair the new graph's entry in the schema validation

→ [finding_1.md](feat_terminal_review_round_interactive_tests_on_graphs_arch_review/finding_1.md)

## Should Fix

### 2. Read the open UI tests in one place

→ [finding_2.md](feat_terminal_review_round_interactive_tests_on_graphs_arch_review/finding_2.md)
