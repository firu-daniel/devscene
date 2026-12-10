# Code Review: feat_macos_run_gates_sandbox

## Context

**Branch:** `feat_macos_run_gates_sandbox`
**Date:** 2026-12-10
**Reviewed:** the whole branch diff against `origin/dev`, 12 files. The run library's new probe `hr_gate_sandbox_probe_var` and its suite `cli/test/gate-sandbox-probe.test.mjs` (Task 1). The gate launcher's Seatbelt arm: the `lsg_seatbelt_profile_var` profile, the `sandbox-exec` preflight and supervisor, the shared `lsg_deny_write_var` and `lsg_credential_paths_var` with the `dscl` fallback, and the `set -m` process-group leadership where there is no `setsid` (Task 2). The launcher suite's new cases (a), (b), (b2), (sb1)–(sb5) and (w) (Task 3). The permission-profile template's `_README` (Task 4), `plugin/docs/AUTONOMOUS_FLOW.md` (Task 5), and the documents of record `docs/sandbox-verification.md` §11, `docs/sandbox-record.md`, `docs/cli.md`, `docs/config.md`, `docs/watcher.md` and `docs/flow-graph-walker.md` (Tasks 6–9). 20 run-artifact files excluded from the reviewed diff.

Every accompanying test is present. The new probe has its own suite. It reads one fixed file, so it is not a tree guard and owes no `treeGuards` entry. The launcher's suite covers every new answer, refusal and the no-`setsid` group leadership on both arms. Whether the suites pass is the Run gates phase's to establish; this review ran no suite.

**Pass 0.** The sweep (`review-sweep.sh`) exited `0` with no hits, so no hit became a finding. The caller check found one new exported library symbol, `hr_gate_sandbox_probe_var`, and it is called from `cli/templates/scripts/launch-sandboxed-gates.sh` (check 5). No task file carries an `**Assumption:**` line.

**Evidence and parity.** The evidence `docs/flow-graph-walker.md` cites for #571's rows B and C2 resolves and says what is claimed. That covers both meta-review files, the skeptic index's `Park answer consumed:` line and its `[x]` entries, and the planning-node session order in `run-analytics.md`. `phases.parity` is `false`, so no parity cross-check runs.

**Pass 2.** It is a no-op: the supplied per-task findings root `harness-runs/task_plan_point_reviews/feat_macos_run_gates_sandbox_task_plan/` does not exist.

**What is left.** The four findings below are all prose that still describes the launcher's bwrap arm alone. Finding 2 is the planning rounds' carried scope-register gap.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — Drop the "on a bubblewrap host" qualifier from the launcher's `OUTER_LOOP_SCRIPTS` row comment and name the run driver _(layer: cli)_
2. [x] **Finding 3** — Delete G.1's now-false "the run form's worker dies with its call" clause _(layer: plugin)_
3. [ ] **Finding 2** — Name both arms in the credential paragraphs of the permission-profile template and `docs/cli.md` §6 _(layer: cli, general)_
4. [ ] **Finding 1** — Name the macOS `sandbox-exec` refusal in `doctor`'s `profile-sandbox` consequence and its `docs/cli.md` §7 mirror _(layer: cli, general)_

---

## Must Fix

None.

---

## Should Fix

### 1. `doctor`'s `profile-sandbox` consequence says only a bubblewrap host's Run gates refuse without the launcher's exclusion
→ [finding_1.md](feat_macos_run_gates_sandbox_code_review/finding_1.md)

### 2. The credential paragraphs still say the gate worker's credentials are masked "inside its own `bwrap` sandbox"
→ [finding_2.md](feat_macos_run_gates_sandbox_code_review/finding_2.md)

### 3. G.1's no-stdout-line case gives a reason that is now false on macOS
→ [finding_3.md](feat_macos_run_gates_sandbox_code_review/finding_3.md)

---

## Nice to Have

### 4. The launcher's `OUTER_LOOP_SCRIPTS` row comment still says it runs "on a bubblewrap host"
→ [finding_4.md](feat_macos_run_gates_sandbox_code_review/finding_4.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section carries no call-out.
