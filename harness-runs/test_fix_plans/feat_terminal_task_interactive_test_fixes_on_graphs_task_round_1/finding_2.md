### 2. Expect the interactive-test fix flow in the `park_point_landed` route table

**Site:** `devscene-flow-host/tests/test_run_gates_agreement.py` → `test_a_landed_park_point_advances_in_every_loop_flow_and_here`, the literal compared by `assert routes == {`.

**Failing test:** `devscene-flow-host/tests/test_run_gates_agreement.py` — `test_a_landed_park_point_advances_in_every_loop_flow_and_here`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs `test_a_landed_park_point_advances_in_every_loop_flow_and_here`, then it fails with `Left contains 1 more item: {'task_interactive_test_fixes': {'reset': 'iteration', 'to': 'advance'}}`.

**Log:**

```
E       AssertionError: assert {'task_skepti...ration'}, ...} == {'task_implem...ration'}, ...}
E         Omitting 6 identical items, use -vv to show
E         Left contains 1 more item:
E         {'task_interactive_test_fixes': {'reset': 'iteration', 'to': 'advance'}}
tests/test_run_gates_agreement.py:471: AssertionError
```

**Diagnosis:** New this round. `devscene-flow-host/tests/core_agreement.py` → `LOOP_FLOWS` now holds `TEST_ROUND_FIXES_FLOW` (`task_interactive_test_fixes`), and this test's expected literal still lists the six earlier flows. The new graph routes `park_point_landed` to `{"to": "advance", "reset": "iteration"}`, as the module docstring's item 10 requires of every loop flow. The literal is out of date.

**Fix:** In that test's expected dictionary, add `"task_interactive_test_fixes": advances,`. Keep it a literal entry; do not derive the expected table from `LOOP_FLOWS`.
