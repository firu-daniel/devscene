# Skeptic Review: feat_phase_a_implementation

## Context

**Branch:** `feat_phase_a_implementation`
**Date:** 2026-12-07
**Reviewed:** the whole-branch diff against `origin/dev`, 50 files. 28 run-artifact files excluded from the reviewed diff. It was reviewed in four segments:
- `cli`: the shipped `task_implementation.graph.json`, its `OUTER_LOOP_SCRIPTS` row, and the watcher's `planning_driver_ready` widening to Phase A.
- `plugin`: `layer-implementer`'s **Ask or assume.** and the reviewers' `**Assumption:**` read.
- `devscene-flow-host`: `flip_row_entry`, the ledger-aware `LoopDone`, `LOOP_ROWS`, `_run_loop_row`, `_resolved`, `UnitAnswers` and its wiring through `LoopPromptBuilder` and `run_entry_loop`, and `IMPLEMENTATION_PHASE`.
- `general`: the docs and schema edits.

**De-duplicated against** the committed code review `harness-runs/code_reviews/feat_phase_a_implementation_code_review.md` and its two findings. Its Finding 1 made a retried build return the same notes, and its Finding 2 was a header line. No branch-level architecture review and no parity review exist for this branch, and `phases.parity` is `false`. The planning rounds left no `## Incidental findings (not gating)` section. No per-task file carries an `**Assumption:** ` line.

**Checks run first-hand:**
- **Wiring (check 1).** Every new name is reached from a caller. `LOOP_ROWS` feeds `_ROW_RUNNERS` and `_resolved`. `IMPLEMENTATION_PHASE` is in `PHASE_TABLES`. `FLIP_ROW_ENTRY` is in `FUNCTIONS` and bound by the graph's `close` node. `UnitAnswers.notes_for` is passed to `LoopPromptBuilder` in `run_entry_loop`, and `LoopOutcome.consumed` flows through `_run_loop_row` into `EngineOutcome.consumed`.
- **Ledger read (check 5).** The watcher's `$4` is `hr_ledger_phases`' `A` set.
- **Node ids.** The loop graph's node ids do not collide with the planning or setup graphs', so `decide_loop_entry`'s open-question check cannot claim another row's park.

**Headline.** One net-new Must Fix. A loop drive counts an answered escalation as consumed when it builds the implementer prompt, not when the unit lands. An undelivered halt inside the unit therefore archives a ruling that the unit's whole re-run on the next drive never receives. This is Finding 1, and a probe confirmed it in part. A park exit loses the pair through the watcher's own `launch_answered_set` archive whatever the driver reports. That is a decision, not a fix, and it is raised as a question in this review's return. One Should Fix corrects `docs/watcher.md`.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Name the implementer-delivered escalations in `docs/watcher.md`'s account of the driver's `consumed:` line _(layer: general)_
2. [ ] **Finding 1** — Count a loop row's answered escalation as consumed only once its unit commits _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A loop drive reports an answered escalation as consumed when it builds the prompt, so an undelivered halt inside the unit archives a ruling the unit's re-run never gets
→ [finding_1.md](feat_phase_a_implementation_skeptic_review/finding_1.md)

---

## Should Fix

### 2. `docs/watcher.md` still says the driver's `consumed:` line names only pairs delivered to a writer
→ [finding_2.md](feat_phase_a_implementation_skeptic_review/finding_2.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from.

- **Verified-OK: the row's `A` flip survives a resume.** If an index is all `[x]` and `A` is still `[ ]`, `decide_loop_entry` answers `StartLoop(pick)`. `pick` then answers `done`, which routes to `close`. `flip_row_entry` commits `ledger-flip --entry A` even when the tick changed nothing, so `run_engine` never picks the row twice unresolved.
