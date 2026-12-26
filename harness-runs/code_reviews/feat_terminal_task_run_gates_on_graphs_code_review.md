# Code Review: feat_terminal_task_run_gates_on_graphs

## Context

**Branch:** `feat_terminal_task_run_gates_on_graphs`
**Date:** 2026-12-26
**Reviewed:** the whole branch diff against `origin/dev`: the flow host's Run gates row in a run typed in a terminal, its tests, the shipped script texts, the plugin's instructions, and the documentation. 34 run-artifact files excluded from the reviewed diff.

No wrong behaviour was found in the flow host's code. A round that outlasts its call, a verdict kept over uncommitted files, a stop between two calls, the user's files at each step, the hand-over at `E` and the test-fix tick taken back on both routes were each traced by reading the source. The three findings are about text and one duplicate helper.

**Tests:** four test files were run and passed: `test_terminal_gates.py` (25), `test_gate_round.py` (67) and `test_terminal_gates_row.py` (33) of the flow host, and `run-gates-park-answer.test.mjs` (22) of the CLI. The flow host's lint and type check passed too. The agreement, interruption and user's-changes suites were not run here: only their case names were read, and the Run gates phase runs them. No real session has driven the gates this way yet, as `docs/flow-graph-walker.md` says.

**Sweep:** `review-sweep.sh` gave no hits. No new feature is left without a caller: the new entry points of `started_round.py`, `gate_units.py` and `terminal_gates.py` are called from the Run gates row or the gate round. A few public names, such as `StartedRoundStore` and `call_seconds`, are used in the source only inside their own module, by code that is itself reached. The sweep document was read from `origin/dev`, since this checkout has no local `dev`.

**Per-unit findings:** the folder does not exist, so there was nothing to carry over.

Layers with no finding:

- `general`: this repository's copies of `flow-walker.sh` and `run-test-suite.sh` are identical to the templates; the new section of `docs/flow-graph-walker.md` is dated and names what it supersedes; no conventions document was edited.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Point two reader docstrings at the fork that still states the answer lookup _(layer: devscene-flow-host)_
2. [x] **Finding 3** — Decode the picked entry with the shared `state_unit` _(layer: devscene-flow-host)_
3. [x] **Finding 1** — Delete the Phase G pair paragraph from the task fork and pin the rule that replaces it _(layer: cli, plugin)_

---

## Must Fix

### 1. The orchestration fork teaches its session to classify Phase G pairs that it must leave unread anyway
→ [finding_1.md](feat_terminal_task_run_gates_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. Two reader docstrings cite the task fork for a lookup that this branch removed from it
→ [finding_2.md](feat_terminal_task_run_gates_on_graphs_code_review/finding_2.md)

---

## Nice to Have

### 3. `terminal_loop.py` keeps its own copy of the unit decoder this branch made shared
→ [finding_3.md](feat_terminal_task_run_gates_on_graphs_code_review/finding_3.md)
