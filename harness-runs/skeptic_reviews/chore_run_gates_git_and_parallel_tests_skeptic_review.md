# Skeptic Review: chore_run_gates_git_and_parallel_tests

## Context

**Branch:** `chore_run_gates_git_and_parallel_tests`
**Date:** 2026-12-23
**Reviewed:** the whole branch diff against `origin/dev`, 11 files: the round's `git` lookup, gate 13j's 4 workers and its failure output (`scripts/`), the three `cli` suites that pin them, the launcher test, the `pytest-xdist` dependency with its lock, and the documentation. 23 run-artifact files excluded from the reviewed diff.

De-duplicated against the code review (4 findings, all fixed) and the architecture review (no findings). The parity phase is off, so there is no parity review.

One net-new finding, a Should Fix: the gate documentation says one test case still reaches Apple's shim on a Mac, and there are two (Finding 1). No Must Fix was found. A probe on this Mac ran the real `git` through the round's link directory: it reports the same exec path, templates and configuration files as the shim, and its HTTPS helper starts. `gg_use_real_git` and `test --workers` each have their caller in `scripts/run-gates.sh`. Both assumptions in Task 3's plan are implemented as stated. This review ran no suite and no round, and did not test `xcrun` inside a live round's own sandbox.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Name the second test case that still reaches Apple's shim in the gate documentation _(layer: general)_

---

## Should Fix

### 1. The gate documentation says one test case still reaches Apple's shim, but two do
→ [finding_1.md](chore_run_gates_git_and_parallel_tests_skeptic_review/finding_1.md)
