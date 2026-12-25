# Skeptic Review: feat_terminal_task_planning_on_graphs

## Context

**Branch:** `feat_terminal_task_planning_on_graphs`
**Date:** 2026-12-25
**Reviewed:** the whole branch diff against `origin/dev`, adversarially. The flow host's terminal drive of the `task` engine (`planning_run.py`, `planning_files.py`, `engine_run.py`, `terminal_drive.py`, `terminal_run.py`, `setup_run.py`, `run_exits.py`, `planning_entry.py`) was read whole. The cut planning instructions, the ledger and pause rules and the user documentation were read by their hunks. The new test suites were read in part, and no suite was run. 43 run-artifact files excluded from the reviewed diff.

**De-duplicated against:** the code review (2 findings) and the architecture review (3 findings), all fixed on the branch. The parity phase is off, so there is no parity review and the reference check was skipped.

**Conclusion:** one net-new Must Fix. After a killed call, the next one takes the user's edits of the plan files for the run's own and commits them, even a file its record already names as the user's. A probe over the suite's planted run showed it end to end. The other paths traced held up by reading: a task prompt edited while agents are out, answers kept or archived by who raised them, STOP, PAUSE and the kill switch on a resumed call, and what the session finds when it goes on with implementation.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Keep the user's plan-file edits the user's after a killed call _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. After a killed call, the next one commits a plan file the run had already recorded as the user's
→ [finding_1.md](feat_terminal_task_planning_on_graphs_skeptic_review/finding_1.md)
