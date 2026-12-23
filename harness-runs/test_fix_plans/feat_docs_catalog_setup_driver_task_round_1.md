# Test Fix Plan: feat_docs_catalog_setup_driver — task round 1

## Context

**Branch:** `feat_docs_catalog_setup_driver`
**Test log:** `harness-runs/test_run_logs/feat_docs_catalog_setup_driver/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate exited 1 on one sub-gate, 6d, which found a bare plugin-command spelling in `cli/test/watcher-planning-driver.test.mjs`.

---

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the fix loop.** `[ ]` markers anywhere else are informational only.

1. [ ] **Finding 1** — Build the docs engine command in `docsPrompt` from `DOCS_COMMAND` instead of a bare-slash literal. _(layer: cli)_

---

## Must Fix

### 1. `docsPrompt` spells the docs engine command with a bare slash
→ [finding_1.md](feat_docs_catalog_setup_driver_task_round_1/finding_1.md)

---

## Not fixable on this branch

None.

---

## Source failures

- Test gate (`commands.test`) → `6d plugin command spellings carry the prefix` → Finding 1. Class: new this round (no earlier round's log exists).
