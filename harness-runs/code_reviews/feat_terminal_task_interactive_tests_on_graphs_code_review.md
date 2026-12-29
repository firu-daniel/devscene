# Code Review: feat_terminal_task_interactive_tests_on_graphs

## Context

**Branch:** `feat_terminal_task_interactive_tests_on_graphs`. **Date:** 2026-12-29. **Reviewed:** the branch diff against `origin/dev`: the interactive-tests graph and its copy, the flow host's new row with its dev server, round records, dispatch, findings, observations and questions, the engine and terminal-call changes, the shipped texts, the plugin's instructions, the documentation and the new suites. 48 run-artifact files excluded from the reviewed diff. This review runs no suite; whether the tests pass is the Run gates phase's to establish. The new source modules, the graph and the plugin, `docs/` and shipped-text changes were read in full; of the new suites, some were read whole and the others by their case names. The Pass 0 sweep exited 0 with no hit, so none became a finding. Every new exported symbol checked has a caller; one new record field has no reader (Finding 4). The per-unit findings folder does not exist, so nothing was carried over. No planning round left an incidental finding, and no task file records an assumption. `phases.parity` is `false`. The walk, the commits, whose a server process is and the hand-over agree with the task prompt, except that a blocked result outlives its phase (Finding 1), which a probe confirmed.

- `cli`: clean on the shipped-script table row with `agentInvocable: false`, the graph's place in `WALKER_FILES`, and template text beside the behaviour it describes.
- `devscene-run-report`: clean on the import boundary and on taking a shared artifact name from `records/branch_artifacts.py`.
- `general`: clean on the graph's entry in `validate:graphscene-schema`, on `scripts/` copies identical to their templates, and on `docs/` stating what is not yet run.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — Remove the `has_plan` field no code reads _(layer: devscene-flow-host)_
2. [ ] **Finding 3** — Name where the agreement suite's source text is found _(layer: devscene-flow-host)_
3. [ ] **Finding 2** — Keep the dispatch count when a failed round's fixes start _(layer: plugin)_
4. [ ] **Finding 1** — Clear the round's results once `E` is ticked _(layer: devscene-flow-host)_

## Must Fix

### 1. A blocked result outlives the tick of `E`, so a reopened `E` passes without running the test
→ [finding_1.md](feat_terminal_task_interactive_tests_on_graphs_code_review/finding_1.md)

### 2. Each failed round's fixes reset the dispatch count, so a later round's dispatch-additions block is skipped
→ [finding_2.md](feat_terminal_task_interactive_tests_on_graphs_code_review/finding_2.md)

## Should Fix

### 3. The agreement suite cites `## Override G` for text this branch removed from it
→ [finding_3.md](feat_terminal_task_interactive_tests_on_graphs_code_review/finding_3.md)

## Nice to Have

### 4. `TestRound.has_plan` has no reader
→ [finding_4.md](feat_terminal_task_interactive_tests_on_graphs_code_review/finding_4.md)
