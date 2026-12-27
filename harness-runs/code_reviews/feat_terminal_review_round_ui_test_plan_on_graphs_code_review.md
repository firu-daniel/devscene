# Code Review: feat_terminal_review_round_ui_test_plan_on_graphs

## Context

**Branch:** `feat_terminal_review_round_ui_test_plan_on_graphs`
**Date:** 2026-12-27
**Reviewed:** the whole branch diff against `origin/dev`, 44 files: the flow host's UI-test plan row, its executor, the started-update record and the engine's hand-over; the suites that ship with them; the shipped script header and READMEs with this repository's own copies; the plugin's autonomous instructions, command and flow documents; and the documentation. 36 run-artifact files excluded from the reviewed diff.

A user-review round typed in a terminal now walks `user_review_ui_test_plan` up to the tick of `RU`, with the headless round's prompt, functions and commits. The code was read against the task prompt's list of what must hold: whose a plan file is, an interrupted writer, a newer review file, an edited input, the stops and a change of route. No defect was found in that behaviour, and no graph file changed. The two findings are about text: one sentence in an instruction file, and three question templates that a terminal now shows.

The new behaviour has tests at the row, the executor, the record and the engine, and suites that compare both routes, cut the update at each step and hold the user's changes. The three largest new suites were read in part: their headers, literals and helpers, and the first cases. This review ran no test, type check or lint, so whether they pass is the Run gates phase's to establish.

The Pass 0 sweep ended with exit 0 and no hit. The new exported symbols all have a caller outside their defining file. No task file records an assumption, and both leads of the plan review's incidental findings are settled in the diff. No per-unit review folder exists for this branch, so nothing was carried over. A plan file under a git filter is not handled by the typed update; the plan leaves that out on purpose, and `commit-on-branch.sh` refuses such a file on every route.

- **cli** — clean: the shipped script and its READMEs name the hand-over after `RU` alike, no graph or generator changed, and no script name or table is restated.
- **general** — clean: the self-adopted copies carry the same changes as their templates, `docs/flow-graph-walker.md` adds a dated section and lists what it supersedes, and `docs/instruction-files.md` names both routes for QA.0.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Delete the `<ask>` row's sentence that nothing raises the binding _(layer: plugin)_
2. [ ] **Finding 2** — State both routes in the three question templates that speak of an uncommitted plan edit _(layer: devscene-flow-host)_

## Must Fix

### 1. The fixes fork's `<ask>` row tells the session that nothing raises the binding
→ [finding_1.md](feat_terminal_review_round_ui_test_plan_on_graphs_code_review/finding_1.md)

## Should Fix

### 2. Three questions of the update tell a terminal user that an uncommitted plan edit is removed or dropped, but a typed round asks about it
→ [finding_2.md](feat_terminal_review_round_ui_test_plan_on_graphs_code_review/finding_2.md)
