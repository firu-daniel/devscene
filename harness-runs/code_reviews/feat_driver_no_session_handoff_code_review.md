# Code Review: feat_driver_no_session_handoff

## Context

**Branch:** `feat_driver_no_session_handoff`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`, 99 files: the four shipped flow graphs and their copies under `scripts/flows/`, the flow host's gate round, docs-phase and ledger-skip changes, the engine's hand-off removal, the flow-host suites, and the operator and maintainer documents. 34 run-artifact files excluded from the reviewed diff.

The branch does what the task prompt asks. The driver runs unsandboxed gate rounds itself, only after the main checkout's launcher answers `in-session`, and asks that launcher again on every start. An open `E` or `R4` is skipped when the run starts, an unreadable target list closes its entry, an unowned open entry fails the run by name, and `next: done` is the only hand-off left. One defect is left in the docs-phase park: an answer to a generic failure at its node is taken as the decision to finish without documents (Finding 1). The other two findings are inaccurate prose.

**Tests:** this review ran no suite; whether the suites pass is the Run gates phase's to establish. The changed suites were read. Each removed hand-off case has a replacement asserting the new ending, except the graph-agreement cases for the deleted `in_session` edge, which have nothing left to hold. Findings 1 and 2 were confirmed with a probe; Finding 3 was confirmed by reading `run_gates.py` and `run_gates_run.py`.

**Mechanical sweep:** `review-sweep.sh` reported no hit. Every new exported symbol of the flow host has a caller outside its defining file, except the title and template constants used only in their own modules. No `**Assumption:**` line opens a line of a task file; the two written as list items in `task_10_plan.md` match the diff. The planning rounds' one incidental finding is confirmed as Finding 1.

`scripts/launch-sandboxed-gates.sh` and `scripts/run-test-suite.sh` now differ from their templates in comments only. Task 16 leaves them to the re-render that follows a merge, so this is not a finding.

Layers the diff touched that have no finding:

- `cli`: the graphs and their `scripts/flows/` copies are identical, the two shell scripts change in comments only, the template READMEs match the driver's behaviour, and no table, generator or configuration key is affected.
- `plugin`: the one changed file is a flow document; its `**Who reads this:**` statement, citations and literals are intact, and no agent, command or instruction file gained text.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** Only the committing role flips a marker. Each entry resolves to `harness-runs/code_reviews/feat_driver_no_session_handoff_code_review/finding_<K>.md`.

1. [x] **Finding 3** — Correct the `run_gates.py` docstring on who reads `G`'s mark _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Say in the watcher guide what the run summary reports for an unreadable target list _(layer: general)_
3. [ ] **Finding 1** — Skip the docs entry only on an answer to the docs-phase question _(layer: devscene-flow-host)_

---

## Must Fix

### 1. An answer to a generic failure park at `switched_off` skips the documents without the docs-phase question ever being asked
→ [finding_1.md](feat_driver_no_session_handoff_code_review/finding_1.md)

---

## Should Fix

### 2. The watcher guide says the run summary reports an unreadable target list, which it does only when this run's own section is the broken part
→ [finding_2.md](feat_driver_no_session_handoff_code_review/finding_2.md)

### 3. `run_gates.py`'s docstring still says the row runner reads `G`'s mark to choose a hand-off target
→ [finding_3.md](feat_driver_no_session_handoff_code_review/finding_3.md)
