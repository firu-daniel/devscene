### 1. The `already_passing` agreement test omits the `user_review_fixes` flow

**File:** `devscene-flow-host/tests/test_run_gates_agreement.py` (`test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow`) — `"task_skeptic_review": escalates,`

**Failing test:** `devscene-flow-host/tests/test_run_gates_agreement.py` — `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow`

**Class:** Wrong behaviour
**Failure:** If the test gate runs `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow`, then its `assert routes == {…}` fails because `routes` holds a sixth item, `user_review_fixes`, and leg 13j reports `2 failed, 4053 passed`.

**Failure in the log:** the log keeps only the end of the leg's output, so this test is counted but not named:

```
  FAIL  13j devscene-flow-host tests (exit 1, 1523 s)
================= 2 failed, 4053 passed in 1521.97s (0:25:21) ==================
```

**Diagnosis:** New this round (no earlier log). This branch added `FIX_ITEMS_FLOW` (`"user_review_fixes"`) to `devscene-flow-host/tests/core_agreement.py` → `LOOP_FLOWS`. The test builds `routes` from every flow in `LOOP_FLOWS`, now six, and compares it with a literal naming five, so the comparison cannot hold.

The graph is right and the literal is out of date. `cli/templates/scripts/flows/user_review_fixes.graph.json` routes `implement`'s `already_passing` to `{"binding": "<escalate>", "reason": "already_passing"}`, as `plugin/instructions/unit_loop_core.md` requires of every row but `G.4`.

**Suspected shared cause:** likely the same cause as Finding 2 — both literals predate the sixth flow in `LOOP_FLOWS`.

**Fix:** in this test's expected `routes` literal, add one line after `"task_skeptic_review": escalates,`:

```python
        "user_review_fixes": escalates,
```

Keep the flow name a written literal; do not build the expected value from `LOOP_FLOWS`. Change neither the graph nor `LOOP_FLOWS`.

`test_a_landed_park_point_advances_in_every_loop_flow_and_here`, in the same file, is Finding 2's and keeps failing until that finding lands. Leave it to Finding 2.
