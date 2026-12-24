# Skeptic Review: chore_python_service_real_git_and_five_workers

## Context

**Branch:** `chore_python_service_real_git_and_five_workers`. **Date:** 2026-12-24. **Reviewed:** the whole branch diff against `origin/dev` at `cd0e8a52c`: `scripts/lib/gate-git-lib.sh`, `scripts/python-service.sh`, `scripts/run-gates.sh`, three suites under `cli/test/`, `devscene-flow-host/README.md` and `docs/development.md`. 20 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings, all fixed) and the architecture review (no findings); the parity phase is off. One net-new finding, a Should Fix: the gates' documentation undercounts the test cases that still reach Apple's shim. No defect was found in the scripts. A probe run through `scripts/python-service.sh --package graphscene probe` on this Mac saw `git` resolve to the wrapper's link and on to Xcode's binary, and the link, the shim and the real binary gave the same version and the same `--exec-path`. The new library functions are called from `scripts/python-service.sh`, and gate 13j passes `--workers 5`. The rounds and the gate 13c and 13g readings that the documentation cites match the committed run analytics. The scripts that launch a round, `scripts/launch-sandboxed-gates.sh` and `scripts/run-test-suite.sh`, did change between the two commits the documentation compares, but only in comments, so its claim that what runs the suite did not change holds. No suite was run.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Name the two new test cases that still reach the shim _(layer: general)_

## Should Fix

### 1. Gate documentation says two test cases still reach the shim on a Mac, and this branch adds two more
→ [finding_1.md](chore_python_service_real_git_and_five_workers_skeptic_review/finding_1.md)
