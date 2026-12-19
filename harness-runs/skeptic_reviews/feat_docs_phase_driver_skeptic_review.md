# Skeptic Review: feat_docs_phase_driver

## Context

**Branch:** `feat_docs_phase_driver`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`, 66 files, read adversarially: whether each new node, function and commit route is reached, whether the stopped and reset runs end as the task prompt says, and whether the cited decisions and recorded assumptions hold. 44 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (7 findings) and architecture review (3 findings); the parity phase is off. The planning round's one incidental finding is the code review's Finding 4, so it is not repeated.

Two net-new defects, both in the flow host, each reproduced with a probe over the branch's code. The stall watchdog's reset takes an updated document back to `HEAD`, and a record at the step `failed` does not notice, so the old text is revised, or committed as written. And a skipped document stays on disk when git cannot unstage it, so a later commit can take it. Every new graph node and function is reached. The decisions the code cites are in the task prompt, and the recorded assumptions match the code. This review ran no suite.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Put a skipped document back even when git cannot unstage it _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Write an update again when a reset took it back after a failed review _(layer: devscene-flow-host)_

## Must Fix

### 1. After a reset, a document whose review failed is revised or committed from its old text

→ [finding_1.md](feat_docs_phase_driver_skeptic_review/finding_1.md)

### 2. A skipped document stays on disk when git cannot unstage it

→ [finding_2.md](feat_docs_phase_driver_skeptic_review/finding_2.md)
