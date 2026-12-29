### 1. Expect the interactive-test fix flow in the `already_passing` route table

**Site:** `devscene-flow-host/tests/test_run_gates_agreement.py` → `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow`, the literal compared by `assert routes == {`.

**Failing test:** `devscene-flow-host/tests/test_run_gates_agreement.py` — `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow`

**Class:** Wrong behaviour

**Failure:** If the `test` gate runs `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow`, then it fails with `Left contains 1 more item: {'task_interactive_test_fixes': {'binding': '<escalate>', 'reason': 'already_passing'}}`.

**Log:**

```
E       AssertionError: assert {'task_skepti...assing'}, ...} == {'task_implem...assing'}, ...}
E         Omitting 6 identical items, use -vv to show
E         Left contains 1 more item:
E         {'task_interactive_test_fixes': {'binding': '<escalate>',
E                                          'reason': 'already_passing'}}
tests/test_run_gates_agreement.py:448: AssertionError
```

**Diagnosis:** New this round. `devscene-flow-host/tests/core_agreement.py` → `LOOP_FLOWS` now holds `TEST_ROUND_FIXES_FLOW` (`task_interactive_test_fixes`). The test builds `routes` from `LOOP_FLOWS`, but its expected literal still lists the six earlier flows. The new graph, `cli/templates/scripts/flows/task_interactive_test_fixes.graph.json`, routes `already_passing` to `<escalate>` with the reason `already_passing`, which is the rule the module docstring's item 10 states for every loop flow. The graph is right and the literal is out of date.

**Fix:** In that test's expected dictionary, add `"task_interactive_test_fixes": escalates,`. Keep it a literal entry; do not derive the expected table from `LOOP_FLOWS`.
