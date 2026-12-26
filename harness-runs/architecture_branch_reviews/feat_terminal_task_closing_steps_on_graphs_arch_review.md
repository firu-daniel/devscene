# Architecture review — feat_terminal_task_closing_steps_on_graphs

## Context

Branch `feat_terminal_task_closing_steps_on_graphs`, reviewed 2026-12-26 against `origin/dev`: the 82 changed files that move the closing steps of a task run typed in a terminal onto the flow host's graphs, across the `devscene-flow-host`, `devscene-run-report`, `cli`, `plugin` and `general` layers. 38 run-artifact files excluded from the reviewed diff. The layering holds. In the flow host, imports point down from `commands` through `host` to `records`, and the new modules sit in the layer their work belongs to. The new digest record is kept under `.flow_walker_state/` and written under `RefusalStore`'s lock. The run summary's heading moved into `devscene_flow_host.records`, the one surface `devscene-run-report` may import. The shipped `flow-walker.sh` and `run-summary.sh` match this repository's own copies. Each new flow-host module has a test suite. There is one Should Fix, on where two constants live, and no Must Fix.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Two names that one module alone uses are in the shared `branch_artifacts.py` _(layer: devscene-flow-host, general)_

## Should Fix

### 1. Two names that one module alone uses are in the shared `branch_artifacts.py`

→ [finding_1.md](feat_terminal_task_closing_steps_on_graphs_arch_review/finding_1.md)
