# Test Fix Plan: feat_macos_run_gates_sandbox — task round 1

## Context

- **Branch:** `feat_macos_run_gates_sandbox`
- **Log:** `harness-runs/test_run_logs/feat_macos_run_gates_sandbox/task_round_1.log`
- **Park answer:** `harness-runs/clarifications/feat_macos_run_gates_sandbox/answer_2.md`, answering `harness-runs/clarifications/feat_macos_run_gates_sandbox/question_2.md` Q1.
- **Summary:** The typecheck gate passed. The test gate failed only because run-gates gate 4 (`npm test`) failed two new Seatbelt tests, `(sb6)` and `(sb7)` in `cli/test/launch-sandboxed-gates.test.mjs`. Both ran inside the session's macOS sandbox, which refuses to exec the setuid `/bin/ps`, so the supervisor's marker sweep read no process table.

The first write of this plan marked both failures not fixable on the branch and parked. The answer chose Q1's option 3, a branch change for `(sb6)` and `(sb7)` with no sandbox opt-out. It also records the owner's hand probe from a terminal outside the session sandbox, which showed that Seatbelt refuses to exec a setuid binary in any sandboxed process, even under `(allow default)`. So these two tests cannot pass inside any Run gates round on macOS, while the production supervisor, which runs outside the sandbox, is unaffected. Both failures now sit in the readiness list under `**Authorised by:**` lines and in the scope the answer spells out: the tests skip, with a stated reason, where `ps` is refused, and otherwise run in full and unchanged; the sweep reports a failed `ps` on stderr instead of hiding it; and the finding is recorded in `docs/sandbox-record.md` residual 13 and `docs/sandbox-verification.md` §11 `SG7`.

## Superseded

Superseded 2026-12-10 by owner decision, not implemented. Hand runs outside the session sandbox showed that sb6 and sb7 fail there too: macOS `ps -E` hides the environment of Apple system binaries (the escapee is `/usr/bin/perl`), so the marker sweep cannot find it, and Seatbelt also refuses the setuid `/bin/ps` inside the sandbox. The owner decided that ending a gate round is best effort, with no detection and no failure when a process is not ended. Commit 6baa0795 removed the sweep, sb6, sb7 and SG7, and residual 13 records the decision. `answer_2.md` is superseded by it. Both entries below are closed by that commit, not by the fixes their finding files describe.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. `[ ]` markers anywhere else in this plan or its per-finding files are informational only.

1. [x] **Finding 1** — `(sb6)` skips where `ps` is refused; the sweep reports a failed `ps`; residual 13 and `SG7` record it. _(layer: cli, general)_
2. [x] **Finding 2** — `(sb7)` skips where `ps` is refused, through Finding 1's probe. _(layer: cli)_

## Must Fix

### 1. `(sb6)` cannot pass inside a sandbox that refuses the setuid `ps`

→ [finding_1.md](feat_macos_run_gates_sandbox_task_round_1/finding_1.md)

### 2. `(sb7)` cannot pass inside a sandbox that refuses the setuid `ps`

→ [finding_2.md](feat_macos_run_gates_sandbox_task_round_1/finding_2.md)

## Not fixable on this branch

None remaining. `(sb6)` and `(sb7)`, which the first write placed here, are now Findings 1 and 2, as `answer_2.md` authorises.

Park answer consumed: harness-runs/clarifications/feat_macos_run_gates_sandbox/answer_2.md

## Source failures

- **Gate `typecheck` (`commands.typecheck`)** — exited 0; no failure.
- **Gate `test` (`commands.test`)** — exited 1, from `run-gates: 1 failed, 30 passed` → `4 npm test` (`FAIL  4 npm test (exit 1, 4173 s)`, `# fail 2`). The gate failure is these two tests and nothing else:
  - `not ok 740 - (sb6) Seatbelt: a gate process that left the supervisor's group is ended when the round ends` (`cli/test/launch-sandboxed-gates.test.mjs`) → Finding 1. Class: new this round (no earlier-round log; first gate round).
  - `not ok 741 - (sb7) Seatbelt: a TERM to the supervisor's group also ends a gate process that left it` (`cli/test/launch-sandboxed-gates.test.mjs`) → Finding 2. Class: new this round (no earlier-round log; first gate round).

The `SKIPPED` lines `13d` (container tests, not opted in) and `14d` (zizmor not available), and the list `gates this script cannot run`, are neither failures nor passes and yield no entry.
