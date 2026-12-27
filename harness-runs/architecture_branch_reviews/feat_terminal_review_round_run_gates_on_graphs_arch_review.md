# Architecture review — feat_terminal_review_round_run_gates_on_graphs

## Context

Branch `feat_terminal_review_round_run_gates_on_graphs`, reviewed 2026-12-27 against `origin/dev`: the 64 changed files that move the gates of a user-review round typed in a terminal onto the `user_review_run_gates` graph, in the `devscene-flow-host`, `cli`, `plugin` and `general` layers. 34 run-artifact files excluded from the reviewed diff. The layering holds: the new code sits in the flow host's `host` layer, imports point down only, GraphScene is reached through its public surface, the walk that both Run gates rows share has one home in `host/run_gates_run.py`, the self-adopted copies match their templates, and no graph file changed. One responsibility has a second home: `gate_units.py` decides again whether a name is a test fix's, which `fix_loop.py` already owns.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Keep the test for a test fix's name in `fix_loop.py` _(layer: devscene-flow-host)_

## Should Fix

### 1. Keep the test for a test fix's name in `fix_loop.py`

→ [finding_1.md](feat_terminal_review_round_run_gates_on_graphs_arch_review/finding_1.md)
