### Task 9 — Hold the round's Run gates graph to the documents it duplicates

**Goal:** Run the agreement checks of `tests/core_agreement.py` on `user_review_run_gates`, so the graph cannot drift from the plugin's Phase G sections, from its function table, or into a fix loop the driver does not run for a round.

**Depends on:**

- Task 1: `cli/templates/scripts/flows/user_review_run_gates.graph.json`, whose `write`, `revise` and `arch` `promptSource` name `### G.2`, `### G.2.2` and `### G.2.1` of `plugin/instructions/plan_orchestration_instructions_core.md`.
- Task 2: `records/test_fix_plans.py` → `review_gate_key(number)`.
- Task 4: `host/run_gates.py` → `RUN_GATES_FUNCTIONS`, the functions the graph names.
- Task 5, which owns `tests/test_run_gates_agreement.py`; this task does not edit it.

**Where this task stops.** It adds checks and their cases only. `tests/test_core_agreement.py` is Task 10's: it adds the graph to `_real_graphs` together with the phase-table row whose check 15 needs the flow in `CORE_FOR_FLOW`. The task run's checks stay as they are.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_review_gates_agreement.py` (new)

**Work:**

- [ ] `CORE_FOR_FLOW`: the flow's core is `plugin/instructions/plan_orchestration_instructions_core.md`, whose Phase G the user-review core runs verbatim, so checks 7 and 10 read the same cap and headings as for `task_run_gates`. `_FUNCTION_TABLES`: its table is `RUN_GATES_FUNCTIONS`.
- [ ] Check 18 `gate-stops` runs for this flow too. One new check for this flow only, `round-hand-off`, under the next free number: `resolve`'s `fix` edge and `gates`'s `in_session` edge each route to the graph's terminal node, reported at `nodes.<id>.outcomes.<outcome>`, at `nodes.<id>.outcomes` when the edge is missing and at `nodes` when the node is; and the graph has no node named in `host/fix_loop.py` → `FIX_LOOP_NODES`, reported at `nodes.<id>`. A route anywhere else is a finding, not only a route to a wrong terminal.
- [ ] The module's docstring: the flow in its opening list, in checks 11 and 18, and the new check.
- [ ] `test_review_gates_agreement.py`, opening on the rule it enforces: the real graph, loaded from `cli/templates/scripts/flows/`, has no finding; one planted copy per clause of the new check — `fix` sent to `write`, `in_session` missing, a `pick` node added — each asserting the exact finding; `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2 table's `<gate_key>` value cell, `review_<n>` with `<n>` substituted, is `review_gate_key` for the same value; and the round graph's `write`, `revise` and `arch` nodes equal the task graph's.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_agreement.py` passes.
- With the round graph's `resolve` → `fix` edge pointed at `write` in a planted copy, the new check reports it.
