# Skeptic Review: feat_docs_target_list

## Context

**Branch:** `feat_docs_target_list`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`, with the task prompt and the story index treated as claims to check. 29 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (5 findings, all fixed) and architecture review (no finding). Parity is off, so no parity review exists and the parity leg of check 2 was skipped. Headline conclusion: the list, its reader and the resume path are wired up and agree, but two endings of the docs phase leave something behind: a refused document update stays in the working tree, and an earlier run's open targets are passed over when a round has no product change. This review ran no test suite. Both defects were confirmed by reading, and each finding says so; finding 1's fix sequence was executed in throwaway repositories.

Checked and found sound: the `docs-targets` kind is identical in both copies of `unit-commit-lib.sh`; `DOCS_TARGETS` in `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` is the same path as `<list>` in `docs_phase_instructions.md` and the `docs-targets` row of `ucl_artifact`, and `devscene-run-report` imports it instead of restating it; `read_docs_targets` is reached from the run summary and accepts every line form the instruction file writes; the watcher's own artifact commit names one placed path, so it cannot commit a tick without its document; and `git merge-base --is-ancestor`, which the profile's allow list does not name, ran without a prompt in this `dontAsk` session. The plan's three recorded assumptions are implemented as stated.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Carry an earlier run's open targets over when there is nothing to survey _(layer: plugin)_
2. [ ] **Finding 1** — Put a skipped document update back to its committed content _(layer: plugin)_

## Must Fix

### 1. A refused document update stays in the working tree after its target is closed, so a PAUSE is ignored and a later commit picks the update up
→ [finding_1.md](feat_docs_target_list_skeptic_review/finding_1.md)

## Should Fix

### 2. A round with no product change leaves an earlier run's open targets unwritten
→ [finding_2.md](feat_docs_target_list_skeptic_review/finding_2.md)
