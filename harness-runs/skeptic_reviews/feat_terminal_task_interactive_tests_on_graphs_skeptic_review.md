# Skeptic Review: feat_terminal_task_interactive_tests_on_graphs

## Context

**Branch:** `feat_terminal_task_interactive_tests_on_graphs`. **Date:** 2026-12-29. **Reviewed:** the branch diff against `origin/dev`: the flow host's new source modules, the interactive-tests graph, the engine, terminal-call and commit changes and the plugin's instructions in full; the shipped texts, `docs/` and the suites at the places a check needed. 54 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (4 findings) and architecture review (2 findings); there is no parity review, since `phases.parity` is `false`. No planning round left an incidental finding and no task file records an assumption. Every new row, function and script checked is reached. **Conclusion:** the walk, the commits, the round count and the hand-over held up. Two net-new findings, both confirmed by a probe: a mark of `E` set while a tester is out leaves the dev server running after the run has ended, and the question about a dev server that did not start hides where the server's output is.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Stop the dev server when a mark of `E` ends the tests while a tester is out _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Show the server's own output in the question about a failed start _(layer: devscene-flow-host)_

## Must Fix

### 1. A mark of `E` set while a tester is out leaves the dev server running after the run ends
→ [finding_1.md](feat_terminal_task_interactive_tests_on_graphs_skeptic_review/finding_1.md)

## Should Fix

### 2. With the shipped wrapper, the question about a failed dev server shows no output and hides the log's place
→ [finding_2.md](feat_terminal_task_interactive_tests_on_graphs_skeptic_review/finding_2.md)
