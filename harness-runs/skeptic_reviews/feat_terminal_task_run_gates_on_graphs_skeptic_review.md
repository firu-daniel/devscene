# Skeptic Review: feat_terminal_task_run_gates_on_graphs

## Context

Branch `feat_terminal_task_run_gates_on_graphs`, reviewed 2026-12-26 against `origin/dev`: the flow host's Run gates row in a task run typed in a terminal, the shipped script texts, the plugin's instructions and the documentation. 39 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (3 findings) and architecture review (3 findings); `phases.parity` is `false`, so there is no parity review and the parity leg of the spec check did not run. The planning rounds left no incidental findings. By reading the source, these were traced end to end and hold: every new function has a caller; a round left running is collected by the next call, joined after a closed session, and relaunched once if it died; STOP, PAUSE and the kill switch reach a waiting round before they halt the walk; a verdict is kept over uncommitted files only while the recorded tree is unchanged; the user's files are judged at the plan, at each fix and after an interruption; both routes take back an uncommitted test-fix tick; and the recorded `**Assumption:** ` lines match the code. No test was run for this review. One net-new finding is left, a rule stated twice in the orchestration fork's reading path.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Delete the second statement of the `G` resume rule from the orchestration fork _(layer: plugin)_

## Must Fix

### 1. The orchestration fork restates the `G` resume rule that the ledger document it applies already gives
→ [finding_1.md](feat_terminal_task_run_gates_on_graphs_skeptic_review/finding_1.md)
