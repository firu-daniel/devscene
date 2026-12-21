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

- [ ] Beside `RUN_GATES_FLOW`, add `REVIEW_RUN_GATES_FLOW: Final = "user_review_run_gates"`. `CORE_FOR_FLOW`: the flow's core is `plugin/instructions/plan_orchestration_instructions_core.md`, whose Phase G the user-review core runs verbatim. `_FUNCTION_TABLES`: its table is `RUN_GATES_FUNCTIONS`. The row alone does not give check 7 a cap: `_cap_violations` sends only `task_run_gates` to `_heading_cap_violations`, and any other flow falls to `_ANCHORS`, whose `<N>-revision caps` phrase this core's safety line does not carry, so the real round graph would get a `cap-matches-core: … yields no value` finding. Change that branch to `if graph.flow in (RUN_GATES_FLOW, REVIEW_RUN_GATES_FLOW):`, so check 7 reads the cap from `ARCH_NODE`'s `### G.2.1` heading for the round graph too. Check 10 needs no new branch: the round graph has no `IMPLEMENT_NODE`, and the `else` branch reads every dispatch node's `promptSource`.
- [ ] Check 18 `gate-stops` runs for this flow too. One new check for this flow only, `round-hand-off`, under the next free number: `resolve`'s `fix` edge and `gates`'s `in_session` edge each route to the graph's terminal node, reported at `nodes.<id>.outcomes.<outcome>`, at `nodes.<id>.outcomes` when the edge is missing and at `nodes` when the node is; and the graph has no node named in `host/fix_loop.py` → `FIX_LOOP_NODES`, reported at `nodes.<id>`. A route anywhere else is a finding, not only a route to a wrong terminal.
- [ ] The module's docstring: the flow in its opening list, in checks 11 and 18, and the new check. Check 7's sentence *"For `task_run_gates` the cap equals …"* names `user_review_run_gates` as well.
- [ ] `test_review_gates_agreement.py`, opening on the rule it enforces: the real graph, loaded from `cli/templates/scripts/flows/`, has no finding; one planted copy per clause of the new check — `fix` sent to `write`, `in_session` missing, a `pick` node added — each asserting the exact finding; `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2 table's `<gate_key>` value cell, `review_<n>` with `<n>` substituted, is `review_gate_key` for the same value; and the round graph's `write`, `revise` and `arch` nodes equal the task graph's.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_agreement.py` passes.
- With the round graph's `resolve` → `fix` edge pointed at `write` in a planted copy, the new check reports it.
  - **Deviations from plan:**
    - **Assumption:** check 22 holds each hand-off edge to *a* `TerminalNode` of the graph instead of naming one terminal id. The graph has one terminal node, `gates_end`, and no host constant names it. A binding (a stop included) or a route to any non-terminal node is a finding. To name a single terminal later, change one comparison in `_hand_off_violations`.
    - Added one case the plan did not list, `test_a_gate_key_the_host_does_not_derive_is_reported`. It plants the core with the `<gate_key>` cell changed, so the cell check cannot pass vacuously. This follows the pattern of the sibling file `test_run_gates_agreement.py`.
