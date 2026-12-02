### 3. A held push and a commit that landed wrong are both observed as "A failed function call parked script-driven planning"

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` (`_ask`) — "CALL_FAILURE_PROBLEM,"

Every `Interrupt` at a `FunctionNode` goes through `_ask`'s function branch. That branch writes the park from `function_failure_park`, whose title and body this branch made outcome-specific (`PUSH_HELD_TITLE`, `LANDED_WRONG_TITLE`). It then always records the observation `CALL_FAILURE_PROBLEM`, "A failed function call parked script-driven planning". A `push_held` park is a guard working as intended on a `Completed` result, and a `landed_wrong` park is a commit that landed. Neither is a failed call. The improvement-observations intake reads that problem line, so every held workflow push is counted as a function failure.

This was raised in planning round 1 as a Should Fix against Task 11, the `CALL_FAILURE_PROBLEM` label on the new parks (`harness-runs/task_plan_reviews/feat_commit_push_tick/review_2.md` → `## Incidental findings (not gating)`). The shipped code still has it.

**Fix:** in `run_exits.py`, add two constants beside `CALL_FAILURE_PROBLEM`:

```python
PUSH_HELD_PROBLEM: Final = "A held push parked script-driven planning"
LANDED_WRONG_PROBLEM: Final = "A commit that landed wrong parked script-driven planning"
```

Import `LANDED_WRONG_OUTCOME` and `PUSH_HELD_OUTCOME` from `devscene_flow_host.host.planning_functions`, which this module already imports from. In `_ask`'s function branch, choose the problem from `result` before `self._observe`:

```python
problem = CALL_FAILURE_PROBLEM
if isinstance(result, Completed) and result.outcome == PUSH_HELD_OUTCOME:
    problem = PUSH_HELD_PROBLEM
elif isinstance(result, Completed) and result.outcome == LANDED_WRONG_OUTCOME:
    problem = LANDED_WRONG_PROBLEM
self._observe(
    FLOW_EFFICIENCY,
    problem,
    CALL_FAILURE_EVIDENCE.format(node=function.id, function=function.function),
    PARKED_COST,
)
```

Update the module docstring's function-node bullet: "…observed as `PUSH_HELD_PROBLEM` for a `push_held` result, `LANDED_WRONG_PROBLEM` for a `landed_wrong` one, else `CALL_FAILURE_PROBLEM`".

Add two cases to `devscene-flow-host/tests/test_run_exits.py`, one for a `push_held` launch result and one for a `landed_wrong` one, each asserting the observation's problem text as a literal. Run that file on its own: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_exits.py`.
