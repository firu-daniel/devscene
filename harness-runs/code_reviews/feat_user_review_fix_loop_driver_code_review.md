# Code Review: feat_user_review_fix_loop_driver

## Context

**Branch:** `feat_user_review_fix_loop_driver`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`: the fix graph and its row, the review limit, the answers, the start after an interrupted fix, the engine's hand-off, the watcher and state bundle, the plugin text, the tests and the documentation.

40 run-artifact files excluded from the reviewed diff. The Pass 0 sweep exited 0 with no hits, so none became a finding. Every new exported symbol that carries behaviour has a caller outside its own file or is reached through one that does. `phases.parity` is `false`, so nothing was compared with a reference implementation. There were no per-unit reviews to reconcile.

Four test files were run, each passing: `test_user_review_fixes_interruptions.py` (18), `test_loop_run.py` (44), `test_core_agreement.py` (155) and `cli/test/assumption-line-corpus.test.mjs` (7). The full suite is the Run gates phase's. A probe over the branch's own drive fixture reproduced both findings. The main one: a fix whose change is already on the branch is never closed by the driver, and answering its question does not close it either.

- **`cli`:** clean on the shipped-script table row, the byte-identical self-adopted copies of the watcher, library and graph, the config model's agreement with the schema, the bundle's never-overwrite rule, and the tests that accompany each.
- **`plugin`:** clean on `${CLAUDE_PLUGIN_ROOT}` citations, single ownership of the commit type, the Must Fix trigger row for recorded assumptions, quoted wire literals shared with the watcher, and minimal prose.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Stop telling the implementer that a layer's last review failed when a later one passed _(layer: devscene-flow-host)_
2. [x] **Finding 1** — Close a reviewed fix whose change is already on the branch _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. A fix whose change is already on the branch is redone, then parks, and no answer closes it
→ [finding_1.md](feat_user_review_fix_loop_driver_code_review/finding_1.md)

---

## Should Fix

### 2. The implementer is told the layer's last review failed when a later review passed
→ [finding_2.md](feat_user_review_fix_loop_driver_code_review/finding_2.md)
