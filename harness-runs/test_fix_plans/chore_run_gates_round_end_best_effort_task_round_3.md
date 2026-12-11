# Test Fix Plan: chore_run_gates_round_end_best_effort — task round 3

## Context

- **Branch:** `chore_run_gates_round_end_best_effort`
- **Log:** `harness-runs/test_run_logs/chore_run_gates_round_end_best_effort/task_round_3.log`
- **Earlier logs:** `harness-runs/test_run_logs/chore_run_gates_round_end_best_effort/task_round_1.log`, `harness-runs/test_run_logs/chore_run_gates_round_end_best_effort/task_round_2.log`
- **What ran:** the typecheck gate passed (`gate typecheck exited 0`). The test gate ran only gate 4, focused on `test/launch-sandboxed-gates.test.mjs` (the file that failed in task round 2), and stopped early; every other gate and test file did not run this round.

**Summary:** Six bubblewrap-arm cases in `cli/test/launch-sandboxed-gates.test.mjs` fail with `EPERM: operation not permitted, stat '<home>/.ssh'`. The error is thrown by the test's own oracle `expectedVector` → `mask`, not by the launcher. The dev merge `b64fec87` switched `expectedVector` to `passwdHome(f, { dscl: true })`, so on macOS the real account home now joins the credential homes. The Run gates round's Seatbelt profile denies reads of that home's credential paths, and `mask`'s `statSync` throws on the refusal. The launcher's `[ -d ]` / `[ -f ]` would read the same refusal as "absent". Round 2's two failures, `(sb1)` and `(sb5)`, ran again in this round's focused run and are not among the failures.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. Any `[ ]` markers elsewhere, in the per-finding files or anywhere else, are informational only.

1. [x] **Finding 1** — Make `expectedVector`'s `mask` read a refused stat as absent, as the launcher does (case (g)(h)). _(layer: cli)_
2. [x] **Finding 2** — Case (k) fails on the same refused stat in `expectedVector`. _(layer: cli)_
3. [x] **Finding 3** — Case (r) fails on the same refused stat in `expectedVector`. _(layer: cli)_
4. [ ] **Finding 4** — Case (q) fails on the same refused stat in `expectedVector`. _(layer: cli)_
5. [ ] **Finding 5** — Case (t) fails on the same refused stat in `expectedVector`. _(layer: cli)_
6. [ ] **Finding 6** — Case (n) fails on the same refused stat in `expectedVector`. _(layer: cli)_

## Must Fix

### 1. Make `expectedVector`'s `mask` read a refused stat as absent, as the launcher does (case (g)(h))
→ [finding_1.md](chore_run_gates_round_end_best_effort_task_round_3/finding_1.md)

### 2. Case (k) fails on the same refused stat in `expectedVector`
→ [finding_2.md](chore_run_gates_round_end_best_effort_task_round_3/finding_2.md)

### 3. Case (r) fails on the same refused stat in `expectedVector`
→ [finding_3.md](chore_run_gates_round_end_best_effort_task_round_3/finding_3.md)

### 4. Case (q) fails on the same refused stat in `expectedVector`
→ [finding_4.md](chore_run_gates_round_end_best_effort_task_round_3/finding_4.md)

### 5. Case (t) fails on the same refused stat in `expectedVector`
→ [finding_5.md](chore_run_gates_round_end_best_effort_task_round_3/finding_5.md)

### 6. Case (n) fails on the same refused stat in `expectedVector`
→ [finding_6.md](chore_run_gates_round_end_best_effort_task_round_3/finding_6.md)

## Not fixable on this branch

None.

## Source failures

**Gate `typecheck`:** passed (`exited 0`). No failures.

**Gate `test`:** `exited 1`, from run-gates gate `4 npm test, focused on 1 file(s)`, `test/launch-sandboxed-gates.test.mjs`. This round ran only that file, so the classes below cover only its cases.

| Failing test (as the log reports it) | Maps to | Class |
|---|---|---|
| `not ok 9 - (g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept` | Finding 1 | new this round (passed in task_round_2's focused run of the same file) |
| `not ok 12 - (k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one` | Finding 2 | new this round |
| `not ok 13 - (r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it` | Finding 3 | new this round |
| `not ok 15 - (q) job mode: the registry run_job leaves accepts the main checkout, a finished record elsewhere notwithstanding` | Finding 4 | new this round |
| `not ok 17 - (t) F15: job mode with <main>/scripts/.git protected and absent reaches its verdict past the placeholder` | Finding 5 | new this round |
| `not ok 18 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` | Finding 6 | new this round |
| gate `4 npm test, focused on 1 file(s)` (exit 1) | Findings 1–6 (the gate fails only through the six cases above) | persisting (failed in task_round_1 and task_round_2) |
