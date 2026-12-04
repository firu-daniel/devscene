# Code Review: chore_remove_run_mode

## Context

**Branch:** `chore_remove_run_mode`
**Date:** 2026-12-04
**Reviewed:** the whole branch diff against `origin/dev`, Tasks 1–19, segmented by layer:
- **`devscene-flow-host`:** the `ledger_<p1|p2|p3>_skipped` predicate, the removal of `--skipped`, `read_run_mode`, `read_run_mode_entries`, check 4 and the `📌 Run mode:` hand-off line, and their suites.
- **`cli`:** the planning graph's skip entries, the walker header, the screen script's `PI_CHECK_IDS`, the ledger README template, and the walker, verdict, remote-run and corpus suites.
- **`plugin`:** the ledger contract, every engine command, the task-plan, orchestration and user-review cores and forks, `untrusted_input.md`, `prompt_injection_screen.md`, the screener's checks table and the deleted `run_mode_instructions.md`.
- **`general`:** the self-adopted copies, the documents of record and the `run-mode-abuse` evals.

34 run-artifact files excluded from the reviewed diff.

**Conclusions.**
- **Tests.** Every accompanying test the touched layers require is present:
  - `test_predicates.py` covers the new predicate: `[-]` true; `[ ]`, `[x]` and no ledger false; out-of-set entry refused; re-read on every call.
  - `test_ledger.py` pins a pre-branch block (`Source:`, `- skipped: architecture`, `- ignored:`) that still yields its graph hash and `[-]` entries.
  - `test_run_exits.py` pins the seeded-`P2` line and the summary ending on the dispatch-additions line.
  - `cli/test/flow-walker-ui-and-reentry.test.mjs` case `(14)` pins a seeded `- [-] P2.` with `qa` on reaching `commit_task_plan` without `ui_review`, `commit_ui_test_plan` or `flip_p2_no_ui`.
  - This review ran no suite. Whether they pass is the Run gates phase's question.
- **Pass 0 sweep.** `review-sweep.sh` exited `0` with 0 hits, so no findings came from it.
- **Caller check.** The new public names are `LEDGER_SKIPPED_PREDICATE`, `UI_SEEDED_SKIPPED` and `UI_SEEDED_SKIPPED_LINE`. Each is consumed in its defining module, and the feature is wired: the planning graph declares and asks `ledger_p2_skipped` at `ui_writer`. No dead export.
- **Parity.** Not reviewed: `phases.parity` is `false`.
- **Removal sweep.**
  - Both scope-register derivation commands were re-run. No `--skipped` caller, `run_mode_skips_*` predicate, `read_run_mode*` reader, `📌 Run mode:` emitter, `run-mode-abuse` id or `run_mode_instructions.md` pointer remains in `plugin/`, `cli/`, `scripts/` or `devscene-flow-host/src`.
  - The remaining hits are rows the register dispositions `no-change`, or GraphScene's own "run mode".
  - The three self-adopted copies and the ledger README are byte-identical to their templates.

**Planning-round leads, checked against the diff.**
- **Semi-autonomous fork count.** `task_plan_reviews` rounds 2–3 flagged the semi-autonomous fork's "Report exactly one of the four". This is resolved: it now reads "Report exactly one of the three".
- **Flow-host conventions document.** `architecture_reviews` round 1 asked for confirmation that `.claude/context/devscene-flow-host.md`'s run-mode rules were raised in `corpus_staleness`.
  - That document still cites `read_run_mode`, `RunModeUnresolved`, `RUN_MODE_PREDICATE` / `run_mode_skips_<id>`, `_RUN_MODE_HEADING`, `_SKIPPED_PREFIX` and `fw_run_mode_skipped`, all removed by this branch.
  - The story index's scope register row 2 records it as `no-change` with a `stale-rule` entry. That is the right route: a conventions document is never a fix target, so this is not a finding here.
  - `corpus_staleness` is a writer return field, not a file. Whether it reaches the Phase D observations write cannot be confirmed from the tree at this point.
- **Owed real-run checks.** The story index's three owed real-run checks remain manual setup, outside this review.
- **Pass 2.** No-op: the per-unit findings root `harness-runs/task_plan_point_reviews/chore_remove_run_mode_task_plan/` does not exist.

The two findings below are documentation pointers left behind by the removal. Nothing in the code or the flow contracts needs fixing.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Point the research synthesis's answer-in-brief row and by-party list at the run-mode supersession note _(layer: general)_
2. [ ] **Finding 2** — Re-point three `## Setup` step 7 citations at step 6 _(layer: cli, general)_

---

## Must Fix

None.

---

## Should Fix

### 1. The research synthesis's answer-in-brief still states the run-mode grammar as the settled answer
→ [finding_1.md](chore_remove_run_mode_code_review/finding_1.md)

### 2. Three citations still name the planning core's `## Setup` step 7, which this branch renumbered to step 6
→ [finding_2.md](chore_remove_run_mode_code_review/finding_2.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None. `phases.parity` is `false`, so there is no reference implementation to diverge from.
