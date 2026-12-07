# Code Review: feat_phase_a_implementation

## Context

**Branch:** `feat_phase_a_implementation`
**Date:** 2026-12-07
**Reviewed:** the whole branch diff against `origin/dev`, 50 files. 24 run-artifact files excluded from the reviewed diff. The diff was reviewed in four segments:
- **`cli`:** the shipped `task_implementation.graph.json` and its `OUTER_LOOP_SCRIPTS` row; the watcher's `planning_driver_ready` taking the driver when planning or Phase A is pending; the `model.ts` doc line; `assumption-line-corpus.test.mjs`.
- **`plugin`:** `layer-implementer`'s **Ask or assume.**; both branch reviewers' `**Assumption:**` read; the Phase A driver-path note in the orchestration core and `AUTONOMOUS_FLOW.md`; the ask-vs-assume policy and `<escalate>` edits.
- **`devscene-flow-host`:**
  - `IMPLEMENTATION_ENTRY`, `flip_row_entry` and the ledger-aware `LoopDone`;
  - `closes_row` on the canonical block;
  - `UnitAnswers` and the `answered_escalation.md` template;
  - `_run_loop_row` and `_resolved` in `run_engine`;
  - the core-agreement loop checks;
  - the `IMPLEMENTATION_PHASE` row and the README.
- **`general`:** the schema, `docs/config.md`, `docs/development.md`, `docs/flow-graph-walker.md`, `docs/watcher.md` and `package.json` → `validate:graphscene-schema`.

**Tests.** Every accompanying test the touched layers' conventions documents require is present:
- the new graph's copy and re-run assertion in `outer-loop-scripts.test.mjs`;
- the watcher's Phase-A-pending case;
- the `**Assumption:**` alignment suite, which reads four fixed files, so it owes no `treeGuards` entry (`unit_loop_core.md` → `## The test-run rule` point 8's boundary);
- `test_entry_loop.py`'s `flip_row_entry` cases;
- the closing variant in `test_entry_loop_graph.py`;
- the loop-flow core-agreement cases;
- the end-to-end `run_engine` loop-row drives in `test_engine_run.py`;
- the new graph in the hashed run set of the run-driver suites.

This review ran no suite. Whether they pass is the Run gates phase's to establish.

**Pass 0 sweep.** `review-sweep.sh` exited `0` with no hits, so 0 hits became findings. The new-exported-symbol caller check covered every `layers[].path` and found a caller outside its defining module for each new name: `IMPLEMENTATION_ENTRY`, `LOOP_ROWS`, `TASK_ROW`, `IMPLEMENTATION_FLOW`, `FLIP_ROW_ENTRY`, `ANSWERED_ESCALATION_TEMPLATE` and `UnitAnswers`. `IMPLEMENTATION_PHASE` and `escalation_unit` are consumed through `PHASE_TABLES` and `UnitAnswers`.

**Other inputs.**
- No per-task file carries an `**Assumption:** ` line, so there was nothing to judge against the diff.
- The planning rounds left no `## Incidental findings (not gating)` section.
- `phases.parity` is `false`, so no parity cross-check ran.
- Pass 2 was a no-op: the supplied `per_task_findings_root` does not exist, because per-unit review is off for row `A`.

**Main finding.** The answered-escalation delivery hands a retried implementer dispatch an empty `context_notes:` while still reporting the pair as consumed (Finding 1). Finding 2 corrects a stale module-header line.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Credit the boundary time check to `run_entry_loop` as well in `engine_run.py`'s header _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Make `UnitAnswers.notes_for` return the same notes for every build of a unit's implementer prompt _(layer: devscene-flow-host)_

---

## Must Fix

### 1. `UnitAnswers.notes_for` gives a retried implementer dispatch no answered escalation, and the pair is still archived
→ [finding_1.md](feat_phase_a_implementation_code_review/finding_1.md)

---

## Should Fix

None.

---

## Nice to Have

### 2. `engine_run.py`'s header still credits the boundary time check to `run_planning` alone
→ [finding_2.md](feat_phase_a_implementation_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from, and this section is empty.
