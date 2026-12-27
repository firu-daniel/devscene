# Code Review: feat_terminal_review_round_run_gates_on_graphs

## Context

**Branch:** `feat_terminal_review_round_run_gates_on_graphs`
**Date:** 2026-12-27
**Reviewed:** the branch diff against `origin/dev`: 64 files that move the gates of a user-review round typed in a terminal onto the `user_review_run_gates` graph, in the `devscene-flow-host`, `cli`, `plugin` and `general` layers. 36 run-artifact files excluded from the reviewed diff.

The source, instruction and documentation changes were read against the task prompt and the story plan. Of the new test suites, the headers, the case lists and selected cases were read, not every case. No suite was run: whether the tests pass is for the Run gates phase. The round's gates share the task run's modules through `GateScope`, the round at work comes from the ledger's first line, and an open `R4` is handed to the session before any gate starts. The one finding is a pair of docstrings that cite a lookup this branch removed. It confirms a lead that the second plan review carried over.

The Pass 0 sweep had one hit, `Machine path` in `devscene-flow-host/tests/test_review_gates_exits.py`. It is the fictional path `/home/someone`, so it is no finding. The new exported names were followed to their callers while reading the diff, and none was found without one. There were no per-unit reviews to reconcile. Parity is off.

- `cli`: no finding. The changed scripts and state-directory READMEs match this repository's own copies byte for byte, no graph file changed, and the edited `cli` test keeps its accepting and refusing cases.
- `plugin`: no finding. The bindings the core declares are still bound, the citations read resolve, and the session's parts at `R4` and after `RG` are each stated.
- `general`: no finding. The new decision section is dated and names what it supersedes, and no conventions document was edited.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Say in two docstrings what the answer lookup now follows _(layer: devscene-flow-host)_

## Should Fix

### 1. Two record readers say they read as a fork row that this branch set to `none`

→ [finding_1.md](feat_terminal_review_round_run_gates_on_graphs_code_review/finding_1.md)
