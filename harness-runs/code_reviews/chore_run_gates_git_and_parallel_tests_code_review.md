# Code Review: chore_run_gates_git_and_parallel_tests

## Context

**Branch:** `chore_run_gates_git_and_parallel_tests`
**Date:** 2026-12-23
**Reviewed:** the whole branch diff against `origin/dev`, 10 files: the round's `git` lookup and gate 13j's 4 workers (`scripts/`), the three `cli` suites that pin them, the `pytest-xdist` dependency with its lock, and the documentation. 17 run-artifact files excluded from the reviewed diff.

One defect fails a round: on a Mac like the maintainer's, the new `git` link directory breaks a gate 13c case (Finding 1), shown by a probe. The other three findings are Should Fix. The parallel path works in this sandbox: `bash scripts/python-service.sh --package devscene-flow-host test --workers 4 tests/test_boundary.py` started 4 workers and passed 9 tests. The maintainer's three parallel runs and one serial run of the whole suite each passed the same 5,246 tests (`harness-runs/clarifications/chore_run_gates_git_and_parallel_tests/answer_1.md`). This review ran no whole suite and no round. The mechanical sweep had 0 hits. The one new shell function, `gg_use_real_git`, has its caller in `scripts/run-gates.sh`. There were no per-unit review files, so nothing was carried over. Both assumptions recorded in Task 3's plan are implemented as stated.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — Say in the flow host README which provisioning command refuses a stale lock _(layer: devscene-flow-host)_
2. [x] **Finding 3** — Stop the new library suite from calling Apple's shim _(layer: cli)_
3. [x] **Finding 1** — Put the directory of `dirname` on the launcher test's `PATH` _(layer: docs-retrieval)_
4. [ ] **Finding 2** — End a failure section only at a title `pytest` prints _(layer: cli, general)_

---

## Must Fix

### 1. The round's `git` link directory makes gate 13c fail where `jq` is not beside `dirname`
→ [finding_1.md](chore_run_gates_git_and_parallel_tests_code_review/finding_1.md)

---

## Should Fix

### 2. A captured `=== … ===` line stops the per-test failure output, so later failing tests are left out
→ [finding_2.md](chore_run_gates_git_and_parallel_tests_code_review/finding_2.md)

### 3. The new library suite calls Apple's shim itself in five cases
→ [finding_3.md](chore_run_gates_git_and_parallel_tests_code_review/finding_3.md)

### 4. The README says provisioning refuses a stale lock, but this repository's `provision` does not check it
→ [finding_4.md](chore_run_gates_git_and_parallel_tests_code_review/finding_4.md)
