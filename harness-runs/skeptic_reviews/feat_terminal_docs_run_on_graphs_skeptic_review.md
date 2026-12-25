# Skeptic Review: feat_terminal_docs_run_on_graphs

## Context

**Branch:** `feat_terminal_docs_run_on_graphs`
**Date:** 2026-12-25
**Reviewed:** the branch diff against `origin/dev`, adversarially. Read closely: the terminal drive, its record, the replayed agent returns, the user-change guard, the setup and documents rows, the end-of-run step and the drive's end in `devscene-flow-host/`; the script hand-off in `cli/`; and the cut docs flow with its two new instruction modules in `plugin/`. The documentation changes were searched, not read in full. Of the test suites, the user-change, interruption and end-of-run ones were read, and most others were checked by case name only. 45 run-artifact files excluded from the reviewed diff.

De-duplicated against the committed code review (4 findings) and architecture review (3 findings). `phases.parity` is `false`, so there is no parity review and check 2's parity leg was skipped. No planning round left an incidental finding, and no task file records a line that opens with the assumption marker.

**Conclusion:** the new code is wired up and reached, and the headless order of steps is kept. Two net-new defects remain, both where a terminal run meets state an earlier step left behind. A session that takes over a headless end-of-run park commits the user's edits, or puts them back (Finding 1). A changed run summary stops the run although the run would not touch it (Finding 2). Both were reproduced with a probe; one of Finding 2's two situations was confirmed by reading only. No test suite was run.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Leave the run summary out of the user-change check once `HEAD` holds its section _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Drop a headless park's end-of-run record in the user's checkout _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A terminal run that takes over a headless end-of-run park commits or discards the user's own edits
→ [finding_1.md](feat_terminal_docs_run_on_graphs_skeptic_review/finding_1.md)

---

## Should Fix

### 2. Once `HEAD` holds the run's summary section, a changed run summary still stops the run with a false question
→ [finding_2.md](feat_terminal_docs_run_on_graphs_skeptic_review/finding_2.md)
