# Architecture review — feat_terminal_review_round_statistics_and_observations_on_graphs

## Context

Branch `feat_terminal_review_round_statistics_and_observations_on_graphs`, reviewed 2026-12-28 as the diff `origin/dev...HEAD`: 66 files across `devscene-flow-host`, `cli`, `plugin` and `general`. The review covers the statistics and observations rows of a user-review round typed in a terminal, the removal of the `flow-walker.sh observations` verb, and the instruction and documentation changes that follow. 38 run-artifact files excluded from the reviewed diff. Layering holds: inside the flow host, imports still point down only (`commands` over `host` over `records`), the notes file's path and reader stay in `records`, the typed rows reuse the headless rows' functions through `drive_statistics` and `closing_functions`, no second list or second owner was added, each changed source module has test changes, and the self-adopted `scripts/flow-walker.sh` matches its template. No Must Fix. Two citations still name `plugin/instructions/improvement_observations_instructions.md` for a responsibility this branch took out of it.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Name the current writer of observation lines in the round reader's docstring _(layer: devscene-run-report)_
2. [ ] **Finding 2** — Point the revert rule in `docs/cli.md` at the module that now states it _(layer: general)_

## Should Fix

### 1. Name the current writer of observation lines in the round reader's docstring

→ [finding_1.md](feat_terminal_review_round_statistics_and_observations_on_graphs_arch_review/finding_1.md)

### 2. Point the revert rule in `docs/cli.md` at the module that now states it

→ [finding_2.md](feat_terminal_review_round_statistics_and_observations_on_graphs_arch_review/finding_2.md)
