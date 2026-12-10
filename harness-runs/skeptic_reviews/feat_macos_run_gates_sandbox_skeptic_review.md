# Skeptic Review: feat_macos_run_gates_sandbox

## Context

**Branch:** `feat_macos_run_gates_sandbox`
**Date:** 2026-12-10
**Reviewed:** the whole branch diff against `origin/dev`, 15 files, read from its hunks. The run library's `hr_gate_sandbox_probe_var`. The gate launcher's reordered checks and its Seatbelt arm: `lsg_seatbelt_profile_var`, `lsg_deny_write_var`, `lsg_credential_paths_var` with the `dscl` fallback, `lsg_seatbelt_env_args_var`, `lsg_tmpdir_var`, the `sandbox-exec` preflight and supervisor, and the no-`setsid` `set -m` launch. Also the launcher suite, the `doctor` consequence string, the permission-profile template, `plugin/docs/AUTONOMOUS_FLOW.md`, `plan_orchestration_instructions_core.md`, and the documents of record. I read callers first-hand: `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` (`_launch`, `_end_round`, `PROCESS_TABLE_ARGV`) and `cli/templates/scripts/run-test-suite.sh`'s no-detach worker (`run_gate`, `on_signal`, `finish_signalled`). 25 run-artifact files excluded from the reviewed diff.

**De-duplicated against** `harness-runs/code_reviews/feat_macos_run_gates_sandbox_code_review.md` and its four findings (the bwrap-only prose in `doctor`'s consequence, the credential paragraphs, G.1's no-stdout case and the `OUTER_LOOP_SCRIPTS` comment). No parity review exists (`phases.parity` is `false`), and no architecture branch review exists for this branch. The planning rounds' one incidental lead (`task_plan_reviews/…/review_2.md`, the carried scope-register gaps) is the code review's Finding 2, so it is not re-raised. No task file carries an `**Assumption:**` line.

**What was verified, and holds.** Check 1: every new helper is called. `hr_gate_sandbox_probe_var` is called from check 5. The Seatbelt profile, environment and temp-directory helpers are called from both the launch form and the supervisor. `lsg_deny_write_var` and `lsg_credential_paths_var` are called from both arms. The driver's `_launch` reaches the new `pending` answer with no host gate in front of it, and its `ps -A -ww -o pid=,pgid=,args=` is valid BSD `ps`. Check 3: `docs/sandbox-verification.md` §11 `SG1`–`SG6` and §5 `F8` exist and say what the code cites. Check 5: a probe in this review confirmed the branch's `set -m` claim (stock `/bin/bash` 3.2, no tty: the background job's PGID equals its PID), so the driver's leader match holds on macOS. Check 2's runtime-address leg composes nothing here. Its parity leg is off.

**Headline.** One net-new finding, and one question beside it. The Seatbelt arm has no PID namespace. So a gate process that leaves the supervisor's process group, or that is left running past the worker, outlives a halt or the round's end. The `bwrap` arm's namespace ends both. The arm's records do not say so. Finding 1 records it. Whether to add a mechanism is put to the user as a question, since it is a design decision. The user's answer chose a per-round environment-marker sweep in the supervisor, with the `env -i` case recorded as a residual and a new §11 row. Finding 2 implements it as a Must Fix and rewrites the two passages Finding 1 records.
Park answer consumed: harness-runs/clarifications/feat_macos_run_gates_sandbox/answer_1.md

---

**Superseded (Finding 2):** the marker sweep was reverted in commit 6baa0795 on 2026-12-10 by owner decision: ending a gate round on macOS is best effort. See `finding_2.md` → **Superseded**.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Record in `docs/sandbox-record.md` residual 13 and the launcher's START, SUPERVISE, WAIT header that a gate process outside the supervisor's group, or left running, outlives the macOS round _(layer: cli, general)_
2. [x] **Finding 2** — Add the Seatbelt supervisor's per-round marker sweep (`lsg_round_sweep`), its Darwin tests, §11 row `SG7` and the residual 13 rewording _(layer: cli, general)_

---

## Must Fix

### 2. The Seatbelt supervisor ends nothing a gate leaves running or moves out of its group: add the per-round marker sweep the user chose
→ [finding_2.md](feat_macos_run_gates_sandbox_skeptic_review/finding_2.md)

---

## Should Fix

### 1. The macOS arm's records say the round ends through the group's `TERM`, and omit that a gate process outside that group, or left running, outlives it
→ [finding_1.md](feat_macos_run_gates_sandbox_skeptic_review/finding_1.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation. Check 4's two-leg test therefore has no marked-intentional divergence to re-grade, and this section carries no call-out. Seatbelt's open loopback, where `bwrap` has a private one, is a divergence the branch declares and records as a residual (`docs/sandbox-record.md` residual 13, citing §5 `F8`). I did not re-grade it: it is a stated residual, not a claim that it matches the `bwrap` arm.
