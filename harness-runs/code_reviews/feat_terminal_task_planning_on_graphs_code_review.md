# Code Review: feat_terminal_task_planning_on_graphs

## Context

**Branch:** `feat_terminal_task_planning_on_graphs`
**Date:** 2026-12-25
**Reviewed:** the whole branch diff against `origin/dev`: the flow host's terminal drive of the `task` engine's setup and planning rows (`devscene-flow-host/`), the shipped scripts' comments, graphs and corpus tests (`cli/`), the cut command and planning instructions (`plugin/`), and this repository's own copies and documentation (`general`). The source under `devscene-flow-host/src/`, the plugin text and the documentation were read hunk by hunk. The new test suites were read in part: `test_planning_files.py` and `test_terminal_task_users_changes.py` for the two findings, the others by their case lists or the diff's file list only. No suite was run, since that is the Run gates phase's work.

39 run-artifact files excluded from the reviewed diff.

The deterministic sweep (`review-sweep.sh`) exited 0 with no hit. Its rows were read from `origin/dev`, because this checkout has no local `dev`. Every new public name in the flow host has a use on the run's path or inside its own module. The planning rounds left no incidental finding to follow up. The recorded assumptions in Tasks 3, 4, 5 and 10 match the code. `harness-runs/task_plan_point_reviews/feat_terminal_task_planning_on_graphs_task_plan/` does not exist, because per-unit review was off, so nothing was carried over.

Two findings remain. Both concern a plan or review file the user changed. The text the run prints gives a remedy that cannot work once the file is committed, and the documentation promises more than the run can do when a session and a headless run take over from each other. Both behaviours were confirmed by a probe over `host/planning_files.py`; the parts confirmed only by reading are named in each finding.

- `cli` came back clean: the shipped scripts change in comments only, the graphs in their `description` only, and each self-adopted copy equals its template.
- `plugin` came back clean: no citation of a removed heading is left, every token a changed file declares is used, and the rules the command lost still stand in the implementation fork or core.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Give a remedy for a changed plan file that also works once the file is committed _(layer: devscene-flow-host, general)_
2. [ ] **Finding 2** — Say what happens to the user's edits when a session and a headless run take over from each other _(layer: devscene-flow-host, general)_

---

## Must Fix

### 1. "Move them away" cannot work for a plan file a commit already holds, so the run asks the same question again
→ [finding_1.md](feat_terminal_task_planning_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. The documentation says the run never commits or puts back a file the user changed, which is false across a change of route
→ [finding_2.md](feat_terminal_task_planning_on_graphs_code_review/finding_2.md)
