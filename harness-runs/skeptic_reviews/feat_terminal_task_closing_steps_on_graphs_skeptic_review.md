# Skeptic Review: feat_terminal_task_closing_steps_on_graphs

## Context

**Branch:** `feat_terminal_task_closing_steps_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the branch diff against `origin/dev`, adversarially: the flow host's source changes, the plugin's instruction and flow documents, the shipped texts and the documentation. 45 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (three findings) and architecture review (one finding), all fixed on the branch; `phases.parity` is `false`, so there is no parity review and the parity leg did not run. The new test suites were not read in full and none was run; whether they pass is for the Run gates phase.

There is one net-new finding, a Must Fix: a typed run takes over the observations an abandoned run of the same branch name left in the main checkout, a case the headless route removes and tests. It was confirmed with a probe. No other defect was proven. The closing rows are reached from both typed verbs, each closing function that writes or commits a file is behind the guard, the end-of-run checks run only after a hand-off with no entry open, and the paths the closing steps build match between their writer and their reader. No per-unit file records an `**Assumption:**` line. Of the plan review's four incidental leads, two were fixed as code review findings; the code review settled the other two, and nothing found here reopens them.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Remove an abandoned run's observations record when a new branch is cut, and document the branch cut by hand _(layer: cli, devscene-flow-host, general)_

---

## Must Fix

### 1. A typed run on a newly cut branch commits an abandoned run's observations as its own
→ [finding_1.md](feat_terminal_task_closing_steps_on_graphs_skeptic_review/finding_1.md)
