# Test Fix Plan: fix_manual_entry_run_gates_in_session — task round 1

## Context

- **Branch:** `fix_manual_entry_run_gates_in_session`
- **Log:** `harness-runs/test_run_logs/fix_manual_entry_run_gates_in_session/task_round_1.log`
- **Summary:** The typecheck gate passed; the test gate failed on gate 4 (`npm test`) with six cases in `cli/test/launch-sandboxed-gates.test.mjs`, each of them a bwrap-vector comparison. On this macOS host the launcher masks the credential paths under the account's passwd home as well as under the case's `HOME`, but the test's `expectedVector` does not.

This branch does not touch `cli/test/launch-sandboxed-gates.test.mjs` or `cli/templates/scripts/launch-sandboxed-gates.sh`. The failure comes from the base commit `59ad4d12` (#576, macOS run gates sandbox). That commit made `lsg_credential_paths_var` fall back to `dscl` when `getent` gives no answer, and it updated `expectedSeatbeltProfile` to match. It left `expectedVector` calling `passwdHome(f)` without `dscl`. On a Linux host, where `getent` answers, the two still agree, so the gap only shows on macOS. The failure is still fixable on this branch, because the fix is a single test-helper edit in the `cli` layer.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. The `[ ]` markers anywhere else in this plan or its per-finding files are informational only.

1. [x] **Finding 1** — `expectedVector` omits the passwd-home credential masks on macOS; case (g)(h) fails. _(layer: cli)_
2. [x] **Finding 2** — Case (k) fails on the same bwrap-vector mismatch. _(layer: cli)_
3. [x] **Finding 3** — Case (r) fails on the same bwrap-vector mismatch. _(layer: cli)_
4. [x] **Finding 4** — Case (q) fails on the same bwrap-vector mismatch. _(layer: cli)_
5. [x] **Finding 5** — Case (t) fails on the same bwrap-vector mismatch. _(layer: cli)_
6. [ ] **Finding 6** — Case (n) fails on the same bwrap-vector mismatch. _(layer: cli)_

## Must Fix

### 1. `expectedVector` omits the passwd-home credential masks on macOS — case (g)(h)
→ [finding_1.md](fix_manual_entry_run_gates_in_session_task_round_1/finding_1.md)

### 2. Case (k): bwrap-vector mismatch on the passwd-home credential masks
→ [finding_2.md](fix_manual_entry_run_gates_in_session_task_round_1/finding_2.md)

### 3. Case (r): bwrap-vector mismatch on the passwd-home credential masks
→ [finding_3.md](fix_manual_entry_run_gates_in_session_task_round_1/finding_3.md)

### 4. Case (q): bwrap-vector mismatch on the passwd-home credential masks
→ [finding_4.md](fix_manual_entry_run_gates_in_session_task_round_1/finding_4.md)

### 5. Case (t): bwrap-vector mismatch on the passwd-home credential masks
→ [finding_5.md](fix_manual_entry_run_gates_in_session_task_round_1/finding_5.md)

### 6. Case (n): bwrap-vector mismatch on the passwd-home credential masks
→ [finding_6.md](fix_manual_entry_run_gates_in_session_task_round_1/finding_6.md)

## Not fixable on this branch

None.

## Source failures

There are no earlier logs, so every failure below is *new this round*.

- **Gate `typecheck`** (`commands.typecheck`): exited 0, so there are no failures.
- **Gate `test`** (`commands.test`): exited 1. Its one failing sub-gate is `4 npm test` (`run-gates: 1 failed, 31 passed`). Gate 13d is reported `SKIPPED` and is not a failure. The failing tests in `cli/test/launch-sandboxed-gates.test.mjs` are:
  - `not ok 724 - (g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept`: **Finding 1** (new this round)
  - `not ok 727 - (k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`: **Finding 2** (new this round)
  - `not ok 728 - (r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it`: **Finding 3** (new this round)
  - `not ok 730 - (q) job mode: the registry run_job leaves accepts the main checkout, a finished record elsewhere notwithstanding`: **Finding 4** (new this round)
  - `not ok 732 - (t) F15: job mode with <main>/scripts/.git protected and absent reaches its verdict past the placeholder`: **Finding 5** (new this round)
  - `not ok 733 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`: **Finding 6** (new this round)
