# Architecture review — feat_terminal_review_round_end_on_graphs

## Context

Branch `feat_terminal_review_round_end_on_graphs`, reviewed 2026-12-28 as the diff `origin/dev...HEAD`: 92 files over the `cli`, `plugin`, `devscene-flow-host`, `devscene-run-report` and `general` layers. 39 run-artifact files excluded from the reviewed diff. The story plan was read for context only. The architecture holds. The two last rows of a typed round run through the existing row runners and the existing guard. The new module `host/round_at_work.py` is in the right layer and has its suite. Imports point down only, and the flow host still reaches the run summary only through `run-summary.sh`. The removed digest module, ledger section and `put-back` verb left no live citation in the plugin, the scripts or the package READMEs. The conventions documents that still name them were left alone on purpose: `plugin/agents/task-plan-writer.md` forbids planning an edit of one, and the run's observations record each stale rule. There is no Must Fix. Three Should Fix findings remain: a test dependency the README does not record, one test copied into two modules, and one harness rule placed in `commands`.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Record in the README that the flow host's tests run the run-report package in a child process _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Give the "file is as HEAD has it" test one owner in records/git_tracked.py _(layer: devscene-flow-host)_
3. [x] **Finding 3** — Move the rule for a waiting review file from commands to host/round_at_work.py _(layer: devscene-flow-host)_

## Should Fix

### 1. Record in the README that the flow host's tests run the run-report package in a child process

→ [finding_1.md](feat_terminal_review_round_end_on_graphs_arch_review/finding_1.md)

### 2. Give the "file is as `HEAD` has it" test one owner in `records/git_tracked.py`

→ [finding_2.md](feat_terminal_review_round_end_on_graphs_arch_review/finding_2.md)

### 3. Move the rule for a waiting review file from `commands` to `host/round_at_work.py`

→ [finding_3.md](feat_terminal_review_round_end_on_graphs_arch_review/finding_3.md)
