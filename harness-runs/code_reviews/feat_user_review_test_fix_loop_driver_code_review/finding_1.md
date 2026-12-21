### 1. `ROUND_FIX_STOP_NODES` is a second list of the task run's `LOOP_STOP_NODES`

**File:** `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py` (`ROUND_FIX_STOP_NODES`) — "ROUND_FIX_STOP_NODES: Final = (IMPLEMENT_NODE, REVIEW_NODE, LIMIT_NODE, ADVANCE_NODE, COMMIT_NODE)"

**Problem.** The round's Run gates exit sends a `Stop` bound `ESCALATE_BINDING` at a fix-loop node to `loop_exits.act_on_loop_exit`. It tests that `Stop` before the round-cap test and the `GATES_PARK_REASONS` test, because those share `blocker`, `error` and `cap` with it. The task run's Run gates exit makes the same test against `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `LOOP_STOP_NODES` — "LOOP_STOP_NODES: Final = (IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE)". The round's set is exactly that set plus the reviewed loop's two nodes, `REVIEW_NODE` and `LIMIT_NODE`. This branch spells it out again node by node instead of building it from the owner.

`.claude/context/devscene-flow-host.md` → `## Shared code and constants` says a table is built from the owning constants, *"never from a second list"*. `.claude/context/conventions.md` → `### Where a new responsibility goes` says *"A responsibility that already has a home does not get a second one"*. The same branch already follows that rule for the node set the round's walk uses: `host/fix_loop.py` → "REVIEWED_FIX_LOOP_NODES: Final = FIX_LOOP_NODES | {LIMIT_NODE, REVIEW_NODE}". `review_gates_exits.py` already imports from `host/run_gates_run.py` (`ESCALATE_BINDING`, `GATES_PARK_REASONS`, `RUN_GATES_PAUSE_PHASE`, …), so the owner is one name away.

Today the two lists agree, so no exit is misrouted yet: this is a Should Fix, not a Must Fix. Suppose a later change adds a stop node to the task run's loop, such as a new escalating function node, and edits `LOOP_STOP_NODES` only. Then a round's `Stop` at that node falls through to the `GATES_PARK_REASONS` test. It is parked as a gates failure, not as the fix's own park, and no fix name is quoted.

**Fix.** Build the round's set from the task run's:

1. In `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py`, add `LOOP_STOP_NODES` to the existing `from devscene_flow_host.host.run_gates_run import (` list.
2. Replace the definition with:

   ```python
   ROUND_FIX_STOP_NODES: Final = (*LOOP_STOP_NODES, REVIEW_NODE, LIMIT_NODE)
   ```

   The constant is only tested for membership (`if exit_.node in ROUND_FIX_STOP_NODES:`), so the new order changes nothing.
3. Remove `ADVANCE_NODE`, `COMMIT_NODE` and `IMPLEMENT_NODE` from the `from devscene_flow_host.host.fix_loop import (` list, since nothing else in the module uses them. Keep `review_gate_fix_row` there. Keep `LIMIT_NODE` and `REVIEW_NODE` in the `entry_loop` import.
4. In the module docstring's bullet "A `Stop` bound `ESCALATE_BINDING` at a node of `ROUND_FIX_STOP_NODES`", add after `ROUND_FIX_STOP_NODES` the words ", `run_gates_run.LOOP_STOP_NODES` with `REVIEW_NODE` and `LIMIT_NODE`,". The bullet then names where the set comes from.

No test file names `ROUND_FIX_STOP_NODES` or `LOOP_STOP_NODES`, and this fix edits no test file, so it runs no test. The full suite runs later, in the Run gates phase.

- **Deviations from plan:** The tree guard `test/no-container-home-paths.test.mjs` (`covers` `**/*.md`) was selected only by the untracked run artifact `harness-runs/improvement_observations/feat_user_review_test_fix_loop_driver.md`, which this unit did not write. It was not run: neither `.claude/context/devscene-flow-host.md` nor `.claude/context/conventions.md` states a single-file command for a `cli` test. That guard's evidence rests on the Run gates phase's whole-suite run. The selected guards `tests/test_boundary.py` (9 passed) and `tests/test_layers.py` (7 passed) were run, and so was `bash scripts/typecheck.sh` (`PASS: typecheck`).
