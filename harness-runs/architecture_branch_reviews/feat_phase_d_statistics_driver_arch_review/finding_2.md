### 2. The ref-lock retry of an artifact commit is copied from `graph_change.py` instead of shared

**Site:** `devscene-flow-host/src/devscene_flow_host/host/statistics_step.py` → `StatisticsFunctions._commit_file`, the `while True:` loop over `except CommitRefLockError:`.

**Layer:** devscene-flow-host

**Rule:** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it."*

**Problem.** `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` → `_record` already holds this policy: call `commit_artifact`, retry a `CommitRefLockError` alone, stop after `MAX_ATTEMPTS`, and sleep `backoff_seconds()` between attempts. `_commit_file` writes the same loop again, and the module docstring says so: *"as `host/graph_change.py` → `_record` does"*. These are the only two such loops in the package; every other function node leaves a ref lock to GraphScene's attempt rules. A later change to the policy in one place would leave the other behind with no failing test. Both copies behave correctly today, so this is not a Must Fix.

**Fix.** Give the policy one home, in `host/commit_points.py`, which owns `commit_artifact` and `CommitRefLockError`:

- Add `commit_artifact_retrying(wrapper, worktree, kind, *, flip=None, push=True) -> CommitResult`. It calls `commit_artifact`, retries `CommitRefLockError` alone up to `MAX_ATTEMPTS` attempts with `await asyncio.sleep(backoff_seconds())` between them, and re-raises the last one. Any other error propagates at once.
- Import `MAX_ATTEMPTS` and `backoff_seconds` from `host/run_control.py`. This adds no cycle: `run_control.py` imports only `host/time_budget.py` and `records`.
- State the function in the `commit_points.py` docstring under *"The rule:"*.
- In `statistics_step.py`, replace the loop in `_commit_file` with one call passing `STATISTICS_ARTIFACT`, `flip=STATISTICS_ENTRY` and `push=True`. Drop the imports this leaves unused, and point the docstring at the new function instead of `graph_change.py`.
- In `graph_change.py` → `_record`, replace the loop with one call passing `GRAPH_HASH_ARTIFACT` and `push=False`. Catch `CommitPointError`, which covers the final `CommitRefLockError`, and return `str(error)` as today. Drop the imports this leaves unused.
- Add cases to `tests/test_commit_points.py`, with `PD_BACKOFF_SECS` set to `0`: a lock that clears on the second call returns the result; a lock that never clears raises `CommitRefLockError` after three calls; another refusal raises after one call.

**Deviations from plan:** The fix names no README change; `devscene-flow-host/README.md` describes `commit_artifact` and its errors, so one sentence on `commit_artifact_retrying` was added beside it.
