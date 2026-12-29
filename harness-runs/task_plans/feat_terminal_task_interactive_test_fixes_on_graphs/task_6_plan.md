### Task 6 — Hold the fixes' graph to its documents

**Goal:** Have the agreement checks cover `task_interactive_test_fixes` as they cover the other graphs of the unit loop, before the engine runs it.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/task_interactive_test_fixes.graph.json`; Task 3, which defines `TEST_ROUND_FIXES_FLOW` in `host/test_round_fixes.py`.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `core_agreement.py`: add the flow to `CORE_FOR_FLOW` with `plugin/instructions/unit_loop_core.md`, to `LOOP_FLOWS`, and to `_FUNCTION_TABLES` with `host/entry_loop.py` → `FUNCTIONS`, each through `TEST_ROUND_FIXES_FLOW`. Name the graph in the module docstring's list.
- [ ] `test_core_agreement.py`: load the shipped graph with the others and hold it to no violation. Add one case of its own: no edge of the graph carries a `ledger` and it declares no `flip_row_entry`, since `E` belongs to the tests' graph. Add no planted case for a check that another loop graph's cases already prove.

**Verification:**

- `test_core_agreement.py` passes with the shipped graph loaded from `cli/templates/scripts/flows/`.
