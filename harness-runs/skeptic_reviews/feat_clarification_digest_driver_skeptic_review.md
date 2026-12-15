# Skeptic Review: feat_clarification_digest_driver

## Context

**Branch:** `feat_clarification_digest_driver`
**Date:** 2026-12-14
**Reviewed:** the whole branch diff against `origin/dev`, 55 changed files in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 30 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (2 findings, both fixed) and architecture review (no finding); `phases.parity` is `false`, so there is no parity review.

The new row is wired end to end, and one net-new defect remains: when the digest commit stays ref-locked, the driver restores the file but leaves the refused version staged (Finding 1).

**Checked, with no finding:**

- **Reachability:** the phase table, the row runner, the resolved check, the flippable entries, the shipped-scripts row and the watcher's entry list all carry the new row.
- **Reading keys:** on every digest committed under `harness-runs/clarification_digests/`, the driver's key reader finds the same question numbers as a plain search for the headings (probe).
- **Path rewriting:** the rewrite stays fast on lines of 8,000 repeated glob or emphasis marks (probe). Paths after characters such as `+`, `#` or `→` are kept, which the module's docstring already records as not covered.
- **Recorded assumptions:** the four in the task plans match the code.

No test suite was run in this review.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Re-stage the restored digest after a lasting ref lock _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A digest commit that stays ref-locked leaves the refused digest staged
→ [finding_1.md](feat_clarification_digest_driver_skeptic_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

- **The same gap is older than this branch in the observations file.** `devscene-flow-host/src/devscene_flow_host/host/observations.py` → `Observations._put_back_committed` also restores only the working file. This branch did not introduce it, so it is not in the fix list.
- **The driver quotes text that holds an END marker instead of passing its path.** `plugin/instructions/untrusted_input.md` → `## The markers` tells an orchestrator never to inline such text. The driver inlines it under a numbered source, because the question files do not outlive the run copy and the task prompt requires the whole answer in the digest.
