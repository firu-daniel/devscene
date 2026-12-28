# Code Review: feat_terminal_review_round_statistics_and_observations_on_graphs

## Context

Branch `feat_terminal_review_round_statistics_and_observations_on_graphs`, reviewed 2026-12-28 as the diff `origin/dev...HEAD`: 67 files across `devscene-flow-host`, `devscene-run-report`, `cli`, `plugin` and `general`. 41 run-artifact files excluded from the reviewed diff. The branch moves the branch statistics and the improvement observations of a user-review round typed in a terminal onto the headless round's graphs, and removes the `flow-walker.sh observations` verb. The main path holds by reading. Two recovery paths do not: Tasks 11 and 12 each recorded a defect as found and not fixed, and both are still on the branch. A probe reproduced both (Findings 1 and 2). Both lose observations of the round, which the task prompt rules out. This review ran no suite and no type check: the Run gates phase does. The Pass 0 sweep exited `0` with no hits, and every new exported symbol has a caller. No review of a single task was saved for this branch, so nothing was carried over.

- `cli`: no finding. Checked clean: the verb is gone from the script, its header and its tests, the self-adopted copies under `scripts/` and `harness-runs/` are identical to their templates, and the tree-reading test the branch changed is already registered.
- `plugin`: no finding. Checked clean: citations of the removed sections of the observations module, direct instructions only, one owner per rule, fork-to-fork citations, and the ledger entries each side ticks.
- `devscene-run-report`: no finding. Checked clean: its one change is a docstring that names the right writer.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Run the user's-changes cases once where the checkout proves nothing new _(layer: devscene-flow-host)_
2. [x] **Finding 1** — Commit a typed round's observations after both refusals at `R5o` _(layer: devscene-flow-host, general)_
3. [ ] **Finding 2** — Reopen a tick a killed session left before a headless run commits it _(layer: devscene-flow-host, general)_

## Must Fix

### 1. Commit a typed round's observations after both refusals at `R5o`

→ [finding_1.md](feat_terminal_review_round_statistics_and_observations_on_graphs_code_review/finding_1.md)

### 2. Reopen a tick a killed session left before a headless run commits it

→ [finding_2.md](feat_terminal_review_round_statistics_and_observations_on_graphs_code_review/finding_2.md)

## Should Fix

### 3. Run the user's-changes cases once where the checkout proves nothing new

→ [finding_3.md](feat_terminal_review_round_statistics_and_observations_on_graphs_code_review/finding_3.md)
