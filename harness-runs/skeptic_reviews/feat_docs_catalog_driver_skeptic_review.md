# Skeptic Review: feat_docs_catalog_driver

## Context

**Branch:** `feat_docs_catalog_driver`
**Date:** 2026-12-23
**Reviewed:** the whole branch diff against `origin/dev`, 61 changed files, read adversarially: whether each new function is reached, whether each cited reason holds, and what a killed, paused, refused or resumed run leaves behind. 41 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (1 finding) and architecture review (2 findings); no parity review exists, because `phases.parity` is off.

One net-new defect was found, in the tick undo this branch adds to the prompt-injection screen for an engine session the driver did not start: it opens committed ticks as well as uncommitted ones when a slug or path holds a character its listing pattern does not admit. The driver's own path held up on reading: the row is reached from `PHASE_TABLES` through `_ROW_RUNNERS`, an uncommitted tick is opened before the start can commit it, `next` and `save` accept the same records so they cannot loop, a refused commit opens the box and keeps the document, and the watcher reads `stopped: unfinished` as an unfinished run. No test suite was run here; that is the Run gates phase's. The implementers recorded no `**Assumption:**` line, and the planning rounds left no incidental finding.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Keep committed ticks the screen's listing pattern does not match _(layer: plugin)_

---

## Must Fix

### 1. The engine session's undo opens committed ticks whose box line its listing pattern does not match
→ [finding_1.md](feat_docs_catalog_driver_skeptic_review/finding_1.md)
