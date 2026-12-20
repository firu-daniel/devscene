### 2. The `park_point_landed` agreement test omits the `user_review_fixes` flow

**File:** `devscene-flow-host/tests/test_run_gates_agreement.py` (`test_a_landed_park_point_advances_in_every_loop_flow_and_here`) — `"task_skeptic_review": advances,`

**Failing test:** `devscene-flow-host/tests/test_run_gates_agreement.py` — `test_a_landed_park_point_advances_in_every_loop_flow_and_here`

**Class:** Wrong behaviour
**Failure:** If the test gate runs `test_a_landed_park_point_advances_in_every_loop_flow_and_here`, then it fails with `Left contains 1 more item: {'user_review_fixes': {'reset': 'iteration', 'to': 'advance'}}`.

**Failure in the log:**

```
>       assert routes == {
            "task_implementation": advances,
            "task_parity_review": advances,
            "task_architecture_review": advances,
            "task_branch_review": advances,
            "task_skeptic_review": advances,
        }
E       AssertionError: assert {'task_archit...ration'}, ...} == {'task_implem...ration'}, ...}
E         
E         Omitting 5 identical items, use -vv to show
E         Left contains 1 more item:
E         {'user_review_fixes': {'reset': 'iteration', 'to': 'advance'}}
E         Use -v to get more diff

tests/test_run_gates_agreement.py:448: AssertionError
```

**Diagnosis:** New this round (no earlier log). This branch added `FIX_ITEMS_FLOW` (`"user_review_fixes"`) to `devscene-flow-host/tests/core_agreement.py` → `LOOP_FLOWS`. The test builds `routes` from every flow in `LOOP_FLOWS`, now six, and compares it with a literal naming five.

The graph is right and the literal is out of date. `cli/templates/scripts/flows/user_review_fixes.graph.json` routes `implement`'s `park_point_landed` to `{"to": "advance", "reset": "iteration"}`, the value the test requires of every loop flow, and `plugin/instructions/unit_loop_core.md` closes `park_point_landed` the same way on any row.

**Suspected shared cause:** likely the same cause as Finding 1 — both literals predate the sixth flow in `LOOP_FLOWS`.

**Fix:** in this test's expected `routes` literal, add one line after `"task_skeptic_review": advances,`:

```python
        "user_review_fixes": advances,
```

Keep the flow name a written literal; do not build the expected value from `LOOP_FLOWS`. Change neither the graph nor `LOOP_FLOWS`.
