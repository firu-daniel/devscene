### Task 11 — Core agreement holds the Run gates graph, and its literals to the core

**Goal:** Put the `task_run_gates` graph under the harness's dev-time agreement checks, and hold the driver's copies of the core's literals to the core with a static check. The literals are G.1's heartbeat and verdict lines, the `<gate_key>` value and the test-fix-plan path shape. If either side changes alone, a suite fails (`harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … ships the static check that holds the two aligned"*, applied by analogy).

**Depends on:**
- **Task 2**: graph `cli/templates/scripts/flows/task_run_gates.graph.json`, flow `task_run_gates`, function nodes only: `resolve`, `gates`, `flip`, `push`.
- **Task 7**: `host/gate_rounds.py` → `TASK_GATE_KEY = "task"`, and `records/test_fix_plans.py` → `test_fix_plan_path(state_dir, branch, gate_key, j)` returning the repo-relative `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>.md`. Each is imported from its defining module.
- **Task 9**: `host/gate_round.py` → `GATES_HEARTBEAT = "[G · gates · round {gate_round}] → run-test-suite.sh"` and `GATES_VERDICT = "[G · gates · round {gate_round}] {verdict}"`.
- **Task 10**: `host/run_gates.py` → `RUN_GATES_FUNCTIONS`, keyed by `resolve_gate_round`, `run_gate_round`, `flip_run_gates` and `push_branch`.

**Where this layer stops.** The row joins `PHASE_TABLES`, and so check 15, in **Task 14**. Task 14 also owns every edit to `tests/test_core_agreement.py`, whose phase-table expectations move with the table. This task writes its graph cases in a suite of its own and changes no host module.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_run_gates_agreement.py` (new)

**Work:**

- [ ] **`tests/core_agreement.py`.**
  - `CORE_FOR_FLOW` gains `"task_run_gates"` → `plugin/instructions/plan_orchestration_instructions_core.md`.
  - `_FUNCTION_TABLES` gains `"task_run_gates"` → `host/run_gates.py` → `RUN_GATES_FUNCTIONS`.
  - The module docstring lists the Run gates graph among the graphs with a `CORE_FOR_FLOW` row, and names its table in check 11's list.
  - The graph has no dispatch node, no `findingsFolder` and no counters, so checks 6, 7 and 10 have nothing to compare. They yield no finding, by their own run conditions.
- [ ] **`tests/test_run_gates_agreement.py` — the graph.** Its header states the rule.
  - Load the shipped graph read-only and assert `core_agreement_violations` reports nothing for it.
  - A planted copy under `tmp_path` with `gates`' `error` edge rerouted to `resolve` yields check 12's finding at `nodes.gates.outcomes.error`.
  - A planted copy whose `flip` node names an unbound function yields check 11's finding at its `nodes.flip.function` path.
  - Each expected finding is written as a literal.
- [ ] **`tests/test_run_gates_agreement.py` — the core's literals.** Read `plugin/instructions/plan_orchestration_instructions_core.md` through one helper that takes the core's path.
  - Under `### G.1 Run the gates`, step 1's backticked line with `<gate_round>` written `{gate_round}` equals `GATES_HEARTBEAT`.
  - Step 4's line with `<gate_round>` written `{gate_round}` and `<the verdict line>` written `{verdict}` equals `GATES_VERDICT`.
  - The `## Setup` step 2 table's `<gate_key>` row's value cell is `` `task` `` and equals `TASK_GATE_KEY`.
  - That table's `<test_fix_plan_path>` row's path cell, with its placeholders substituted, equals `test_fix_plan_path`'s output for the same values.
  - Each assertion message names the core heading and the host constant. One planted case passes a `tmp_path` copy of the core whose step-1 line differs by one character, and asserts the mismatch is reported. The tracked core is never edited.
  - The file reads fixed files only, so no `treeGuards` entry is added.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_agreement.py` passes.
- `grep -n "task_run_gates" devscene-flow-host/tests/core_agreement.py` shows the `CORE_FOR_FLOW` row and the `_FUNCTION_TABLES` entry.
