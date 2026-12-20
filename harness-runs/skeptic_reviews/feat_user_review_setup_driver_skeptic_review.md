# Skeptic Review: feat_user_review_setup_driver

## Context

**Branch:** `feat_user_review_setup_driver`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`, adversarially: the `user_review_setup` graph and the run driver's `user_review` engine, the round ledger and its carry-over, the restart, gate and held-answer rules, the watcher's launch, hand-off and classification, the split `RU` / `R4` entries in the plugin, and the documentation. 37 run-artifact files excluded from the reviewed diff.

De-duplicated against the committed code review (`harness-runs/code_reviews/feat_user_review_setup_driver_code_review.md`, 6 findings) and architecture review (`harness-runs/architecture_branch_reviews/feat_user_review_setup_driver_arch_review.md`, 3 findings). No parity review exists, because `phases.parity` is `false`, so the parity leg of check 2 did not run. The task plans record no `**Assumption:**` line, and the planning rounds hold no incidental findings.

One net-new finding, a Must Fix: a round that parks after the screen, at the working tree check for example, resumes past the screen, so the person's answer and any review edited meanwhile reach the engine session unscreened. Two probes confirmed the defect and the behaviour of the fix. The new functions, constants and graph nodes are all reached from the watcher's launch. No test suite, lint or type check was run for this review.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Screen again when a round resumes after the screen _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A round resumed after the screen hands off without screening the new answer or an edited review
→ [finding_1.md](feat_user_review_setup_driver_skeptic_review/finding_1.md)
