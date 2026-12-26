# Code Review: feat_terminal_task_closing_steps_on_graphs

## Context

**Branch:** `feat_terminal_task_closing_steps_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the branch diff against `origin/dev`: the flow host's typed closing steps and their observations, the run summary's heading, the shipped texts, the plugin's instruction and flow documents, and the documentation. 40 run-artifact files excluded from the reviewed diff.

A task run typed in a terminal now walks the four closing graphs and applies the end-of-run checks through the headless run's own functions, and no graph file changed. The source modules were read in full from the diff, and no wrong behaviour was found in them. The three findings are about text the change left or made inaccurate. This review ran no test, type check or probe: the new suites were read only in part, for their rule headers, one end-to-end case and the assertions the diff removed, so whether they pass is for the Run gates phase to establish. `phases.parity` is `false`, so there was no parity check.

The Pass 0 sweep gave one hit and no finding: `devscene-flow-host/tests/test_terminal_observations_agreement.py`, *Machine path*, is a made-up path in a stale-document report that the test feeds through the path scrubber. Every new exported symbol of the flow host has a caller outside its module, except `closing_files_path`, the path function its own module's record uses. No per-unit review files exist for this branch, so nothing was carried over. Of the plan review's four incidental leads, two are Findings 2 and 3; the *already finished* note is settled by a recorded assumption and documented in `docs/cli.md`; the missing `**Depends on:**` entry has no effect on the landed code. The implementers' recorded assumptions match the diff.

- `devscene-flow-host`: import direction, record and constant ownership, templates as package data, lock order of the new record, docstring rules and test-file headers came back clean.
- `general`: the self-adopted script copies match their templates, the superseded decisions are listed in `docs/flow-graph-walker.md`, and the citer lists of `docs/instruction-files.md` match the plugin. Its one finding is the self-adopted copy in Finding 2.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Name the flow host as the caller and committer of a typed task run's summary in two docstrings _(layer: devscene-run-report)_
2. [ ] **Finding 2** — Name the session's notes file in both copies of the scratch README _(layer: cli, general)_
3. [ ] **Finding 1** — Cut the task-run description from two instruction modules only a user-review round's session activates _(layer: plugin)_

---

## Must Fix

### 1. Two instruction modules tell a user-review round's session who closes a task run, and name the wrong actor
→ [finding_1.md](feat_terminal_task_closing_steps_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. The scratch directory's README does not name the session's notes, and calls the directory's steady state empty
→ [finding_2.md](feat_terminal_task_closing_steps_on_graphs_code_review/finding_2.md)

### 3. Two docstrings of `devscene-run-report` still give a typed task run's summary to its session
→ [finding_3.md](feat_terminal_task_closing_steps_on_graphs_code_review/finding_3.md)
