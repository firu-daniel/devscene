# Skeptic Review: feat_end_of_run_checks

## Context

**Branch:** `feat_end_of_run_checks`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`, 40 files: the end-of-run step in `devscene-flow-host/` and its call in the run driver, the watcher, commit-wrapper and run-library templates with their copies under `scripts/`, the schema description, the documents and the tests. 28 run-artifact files excluded from the reviewed diff.

De-duplicated against the code review (findings 1 to 4) and the architecture review (findings 1 and 2). No parity review exists: `phases.parity` is `false`. The planning rounds recorded no incidental finding.

There is one net-new finding, a Must Fix. The step compares raw bytes on disk with the blob at `HEAD`, so a file git stores with other line endings still counts as owed after a person has committed it. The step then adds a commit that rewrites the file's line endings and leaves the working copy modified. Code review finding 1 settled this only for files under a filter driver. A probe with the shipped commit wrapper reproduced the fault.

The rest of the diff raised nothing new. The step is reached from `_drive`, and the new library function is called from both the launch test and the exit classification. No suite was run.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Stop committing a line-ending-converted file a person has already committed _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A hand-committed file with converted line endings is committed again with the wrong line endings
→ [finding_1.md](feat_end_of_run_checks_skeptic_review/finding_1.md)
