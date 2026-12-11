# Code Review: fix_manual_entry_run_gates_in_session

## Context

**Branch:** `fix_manual_entry_run_gates_in_session`
**Date:** 2026-12-11
**Reviewed:** the whole branch diff against `origin/dev`, in four files:

- Task 1: the `<gate_launcher>` row of `plugin/instructions/plan_orchestration_instructions_autonomous.md` and of `plugin/instructions/user_review_fixes_instructions_autonomous.md`, each under `## Mode contract — bindings`.
- Task 2: the new source guard `cli/test/gate-launcher-entry-points.test.mjs`.
- Task 3: the **What a host needs.** paragraph of `docs/cli.md` §6.

8 run-artifact files excluded from the reviewed diff.

**The decision works as built.**

- Both autonomous rows now split by entry point, and the two rows are byte-identical. The headless arm keeps the launcher command exactly as before.
- The manual arm binds `none` in the semi-autonomous forks' own words.
- The core's `### G.1 Run the gates` step 2 already issues the run form on `none`.
- `cli/templates/scripts/run-test-suite.sh` has no registry or per-run-profile check, so the run form works in a hand-started run copy, which is where the incident happened.
- The launcher, its refusal lines and `cli/test/launch-sandboxed-gates.test.mjs` case `(k)` are unchanged, as the story index decided.
- The unchanged citers keep their unattended or launcher-call scope. These are `plugin/docs/AUTONOMOUS_FLOW.md`, `docs/watcher.md`, `docs/cli.md` §6 **Four scripts run outside the sandbox** and `mode_contract.md`'s binding row.

**Tests.** Task 2's suite carries the header `## The testing bar` requires and argues why it is a source guard. Its case (d) proves the checker fires on four violating rows held as data, which satisfies the lessons ledger's "must route to X" rule. This review ran no suite: whether the suite passes is the Run gates phase's to establish. The suite reads five fixed, named files and walks no tree. Task 2's plan argues it owes no `treeGuards` entry under `unit_loop_core.md` → `## The test-run rule` point 8's boundary. `cli/test/run-gates-park-answer.test.mjs` is an unregistered fixed-file suite that reads the same way, so this is not graded as a missing registration.

**Pass 0.** The sweep (`review-sweep.sh`) exited 0 with no hits, so no findings came from it. The diff adds no exported symbol, so the caller check had nothing to search. **Pass 2:** the per-task findings root does not exist because per-unit review is `off` in this fork, so nothing was carried over. The planning rounds' incidental-findings sections gave no leads, and no task file records an `**Assumption:**`. **Parity:** `phases.parity` is `false`, so it was not checked.

The two findings below are both Should Fix, and both are about prose accuracy. Finding 1 was confirmed by reading the launcher's source, not by running it.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Drop the manual arm's false per-run-profile reason from both autonomous `<gate_launcher>` rows and scope the test header's claim to a run copy _(layer: cli, plugin)_
2. [x] **Finding 2** — Name the semi-autonomous flows, not a supervised flow, as the ones binding `<gate_launcher>` to `none` in docs/cli.md §6 _(layer: general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The manual arm's reason for never issuing the launcher is false in the main checkout
→ [finding_1.md](fix_manual_entry_run_gates_in_session_code_review/finding_1.md)

### 2. docs/cli.md says a supervised flow binds `<gate_launcher>` to `none`, and leaves out the semi-autonomous flows that do
→ [finding_2.md](fix_manual_entry_run_gates_in_session_code_review/finding_2.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
