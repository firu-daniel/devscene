# Skeptic Review: feat_driver_no_session_handoff

## Context

**Branch:** `feat_driver_no_session_handoff`
**Date:** 2026-12-24
**Reviewed:** the branch diff against `origin/dev`, 99 files, read adversarially. The flow host's source changes, the shipped graphs and the two gate scripts were read closely. The documents and suites were read where a claim or a finding depended on them. 39 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings) and architecture review (2 findings); `phases.parity` is `false`, so there is no parity review and check 2's parity leg was skipped.

Two net-new Must Fix findings:

- The docs phase is compared with the configuration only at `check`, so a phase turned off once the target list is committed is not found: the run closes its open documents as skipped, ticks the entry without asking, and then cannot pass its completion check while the phase stays off (Finding 1). A probe confirmed it.
- One committed test of `test_docs_survey_step.py` fails on the branch, because the fix of code review finding 1 left its planted question behind (Finding 2). Running the suite confirmed it; the product code is right.

No defect was found in the other endings. By reading: an unsandboxed round starts only after the main checkout's launcher answers `in-session` for that same start; the arguments the driver searches for match the worker's launch line; the interactive-test skip runs on the path every launch's setup walk takes, and the run summary reads the line it writes; every ledger entry but the screen's and the interactive tests' has an owning row, so the new fault cannot meet an ordinary one. In `plugin/docs/AUTONOMOUS_FLOW.md`, the passages on a docs phase found off (the two driver rows of the wiring table, the closing phase and the list of unconditional parks) were compared with the code by reading: they agree with it, and stay true after Finding 1's fix. The only suite run was `test_docs_survey_step.py`.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** Only the committing role flips a marker. Each entry resolves to `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review/finding_<K>.md`.

1. [x] **Finding 2** — Plant the docs-phase question's title in the docs-survey step suite _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Ask about a docs phase found off at `next` too _(layer: cli, devscene-flow-host, general)_

---

## Must Fix

### 1. A docs phase turned off after the survey is never found, so the run closes every open document and then cannot finish without documents
→ [finding_1.md](feat_driver_no_session_handoff_skeptic_review/finding_1.md)

### 2. A committed docs-survey test fails on the branch, because its planted question is not the docs-phase question
→ [finding_2.md](feat_driver_no_session_handoff_skeptic_review/finding_2.md)
