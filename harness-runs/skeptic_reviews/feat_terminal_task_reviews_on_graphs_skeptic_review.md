# Skeptic Review: feat_terminal_task_reviews_on_graphs

## Context

Branch `feat_terminal_task_reviews_on_graphs`, reviewed 2026-12-25 against `origin/dev`: the commit wrapper's wider `--leave-out`, the flow host's typed review rows with their callers, and the plugin and documentation changes. 37 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (three findings) and architecture review (two findings), all fixed on the branch. No parity review exists, because that phase is off. The planning rounds left no incidental findings.

There is no Must Fix. The new code is wired up: the typed task table holds the four review rows, `run_entry_loop` calls `TerminalLoop.prepare_review` in place of `clear_stale_review`, the leave-out list reaches both commits of a review, the `users_files` outcome is parked, and the ticks no commit holds are taken back before the graph gate on both routes. Kill, stop, refusal and change-of-route paths were traced through the code, and none was found that loses a file of the user's, repeats a committed review or gives an answer to the wrong unit. That was done by reading: no probe and no suite was run.

Two Should Fix findings remain, both in the plugin's instructions. The autonomous fork's `<ask>` binding lost a route that a shared module still sends its session to, and the orchestration core keeps a resume route that no session can take since this branch.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Give `<ask>` a route in the autonomous fork again _(layer: plugin)_
2. [ ] **Finding 2** — Remove the core's resume route for a parked review question, which no session can take any more _(layer: plugin, cli, devscene-flow-host, general)_

## Should Fix

### 1. Give `<ask>` a route in the autonomous fork again

→ [finding_1.md](feat_terminal_task_reviews_on_graphs_skeptic_review/finding_1.md)

### 2. Remove the core's resume route for a parked review question, which no session can take any more

→ [finding_2.md](feat_terminal_task_reviews_on_graphs_skeptic_review/finding_2.md)
