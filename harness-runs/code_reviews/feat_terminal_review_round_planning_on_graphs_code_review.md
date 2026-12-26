# Code Review: feat_terminal_review_round_planning_on_graphs

## Context

**Branch:** `feat_terminal_review_round_planning_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the branch diff against `origin/dev`, 86 files: the flow host's drive of a typed user-review round up to its committed fix plan (Tasks 1 to 16 and 21), the run report's heading (Task 17), the shipped scripts and the corpus suites (Tasks 18 to 20), the plugin's instructions and flow documents (Tasks 22 to 27), and the self-adopted copies and developer documents (Tasks 28 to 31). 45 run-artifact files excluded from the reviewed diff.

No fault was found in the behaviour of the flow host's code, by reading its source diff in full. The new flow-host suites were checked by their size and case names, not read line by line. Each new module comes with its suite, and separate suites cover agreement with a headless round, new starts, interruptions, the user's changes and the observations. This review ran no test: whether the suites pass is the Run gates phase's to establish. The review sweep exited 0 with no hits, so none became a finding. No new exported symbol without a caller was found. No per-unit findings folder exists for this branch, so nothing was carried over. No plan file holds an `**Assumption:**` line, and no planning review holds an incidental finding.

- `devscene-flow-host`: clean on import direction and the GraphScene boundary, module docstrings with their rule and what they leave out, `Final` constants with one owner, records written under `RefusalStore`'s lock, commits through `commit_points.py`, the park text as a packaged template, exit statuses kept in `commands`, and a suite per new module.
- `devscene-run-report`: clean on its import boundary (`devscene_flow_host.records` only) and on the single owner of the round's heading.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — State the resume rule and the skip rule of the fixes fork once _(layer: plugin)_
2. [ ] **Finding 3** — Stop counting the screen's script among those a session runs _(layer: cli, general)_
3. [ ] **Finding 2** — Make the four loosened corpus checks strict again _(layer: cli, general)_

---

## Must Fix

### 1. The fixes fork restates two rules that the files it sends its reader to already own
→ [finding_1.md](feat_terminal_review_round_planning_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. Four corpus suites keep the allowances that were only needed while the plugin tasks were in progress
→ [finding_2.md](feat_terminal_review_round_planning_on_graphs_code_review/finding_2.md)

### 3. Two shipped texts still count the screen's script among those a session runs
→ [finding_3.md](feat_terminal_review_round_planning_on_graphs_code_review/finding_3.md)
