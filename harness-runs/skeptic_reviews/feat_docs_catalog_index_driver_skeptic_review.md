# Skeptic Review: feat_docs_catalog_index_driver

## Context

**Branch:** `feat_docs_catalog_index_driver`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`, adversarially: the watcher's classification of a docs run, the flow host's `INDEX` recognition, prompts, commit and ending, the end-of-run step on the `docs` engine, the plugin's index blocks, and the documents and schema. 36 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings) and architecture review (1 finding); no parity review exists, since `phases.parity` is `false`. The per-task files carry no `**Assumption:**` line and the planning rounds recorded no incidental finding.

One net-new Must Fix: a launch that finds STOP or the kill switch answers before it opens an uncommitted tick again, so with no end-of-run check configured the watcher can report a run as `completed` although no commit holds its `INDEX`. The driver half and the fix were run as probes; the watcher half was confirmed by reading and by an existing test. The fix keeps both signals' answers when the repair cannot be made. Every new function was found to have a caller on the path that needs it.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Open uncommitted docs ticks again before a launch answers STOP or the kill switch _(layer: devscene-flow-host)_

---

## Must Fix

### 1. Open uncommitted docs ticks again before a launch answers STOP or the kill switch
→ [finding_1.md](feat_docs_catalog_index_driver_skeptic_review/finding_1.md)
