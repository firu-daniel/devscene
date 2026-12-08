# Code Review: fix_branch_status_remote_artifacts

## Context

**Branch:** `fix_branch_status_remote_artifacts`
**Date:** 2026-12-08
**Reviewed:** the whole branch diff against `origin/dev`, covering three files:

- `plugin/commands/branch-status.md` (Task 1): the step-3 artifact source, the ref probe, the ledger phase line, the run-analytics read from one source, and step 5's unavailable-source outcome, gate and remote reads;
- `plugin/instructions/autonomous_pause_and_ledger.md` (Task 2): the §1.3 reader sentence and §1.7's consumer paragraph;
- `docs/remote-execution.md` (Task 3): the `/devscene:branch-status` row and the fetch paragraph.

18 run-artifact files excluded from the reviewed diff.

**Tests.** The branch touches only Markdown and adds no test. `.claude/context/plugin.md` → `## Not determined` records that no plugin change is required to carry an automated assertion. This review ran no suite.

**Ref probe.** The probe's exit behaviour was checked read-only against the main checkout: an absent ref exits 128 with `fatal: bad revision`, and a present ref prints `%h %cI %s` and exits 0.

**Pass 0 sweep.** `review-sweep.sh` exited 0 with 0 hits, so 0 became findings. Half (b), the new-exported-symbol caller check, had nothing to check because the diff adds no exported symbol.

**Parity.** `phases.parity` is `false`, so there was no parity check.

**Other inputs.** The planning rounds' `## Incidental findings (not gating)` sections carried no entries. No task file records an `**Assumption:** ` line. The per-unit findings root does not exist, so Pass 2 had nothing to reconcile.

**Findings.** Two remain:

- a Must Fix: step 4's ledger phase read is worded over records, so it leaves out the no-local-record arm the branch set out to cover;
- a Should Fix: the command now reads task data from the branch on GitHub without the untrusted-input rule pointer.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Scope step 4's ledger phase read to every run, the No local record arm included _(layer: plugin)_
2. [ ] **Finding 2** — Add the untrusted-input rule pointer to branch-status and register it _(layer: cli, plugin)_

---

## Must Fix

### 1. Step 4's ledger phase read is scoped to "every record", so a run on GitHub with no local record gets no `Phase (ledger):` line
→ [finding_1.md](fix_branch_status_remote_artifacts_code_review/finding_1.md)

---

## Should Fix

### 2. branch-status now reads task data from the branch on GitHub but carries no untrusted-input rule pointer
→ [finding_2.md](fix_branch_status_remote_artifacts_code_review/finding_2.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

Empty: `phases.parity` is `false`, so there is no reference implementation to diverge from.
