### 2. A writer that returns `written` but writes no file leaves no observation

**File:** `devscene-flow-host/src/devscene_flow_host/host/statistics_step.py` (`StatisticsFunctions._commit`) — "self._narrate(NOT_COMMITTED_LINE.format(cause=NO_FILE_CAUSE.format(path=path)))"

Every other way the step loses the statistics is recorded as a `silent-failure` observation: `not_written` (`StatisticsExecutor._not_written`), a refused or wrong commit (`_not_committed`), and a failed session (`host/node_sessions.py` → `_observe`). The missing-file arm only narrates a line to the run log and returns `not_committed`. `NodeSessions._observe` records nothing either, because the session completed: it returns early when the result is not a `Failed`.

So the one case where the agent reported success and did not do the work is the only one absent from the committed observations file. That is the `silent-failure` category's own definition (`plugin/instructions/improvement_observations_instructions.md` → **The seven categories**: *"a phase that skipped or lied"*). The run itself behaves correctly: `Ds` is ticked and the drive goes on.

Confirmed by reading `_commit` and `NodeSessions._observe`. `devscene-flow-host/tests/test_statistics_step.py` → `test_a_missing_file_is_not_committed_before_any_effect` asserts the log line and says nothing about observations.

**Fix:**

1. In `_commit`, record the observation beside the log line:

```python
        if not (self._repo_root / path).is_file():
            cause = NO_FILE_CAUSE.format(path=path)
            self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
            self._observations.add(
                "silent-failure",
                "The statistics writer reported a file it did not write",
                cause,
                "the run closes without branch statistics",
            )
            return Completed(NOT_COMMITTED_OUTCOME)
```

2. In the module docstring, change "With no `statistics_path` file it is `Completed(NOT_COMMITTED_OUTCOME)` before any effect." to "With no `statistics_path` file it is `Completed(NOT_COMMITTED_OUTCOME)` with one `silent-failure` observation, and the wrapper is not called."

3. In `test_a_missing_file_is_not_committed_before_any_effect`, add:

```python
    assert run.observations.added == [
        (
            "silent-failure",
            "The statistics writer reported a file it did not write",
            "the writer returned written and wrote no "
            "harness-runs/branch_statistics/feat_x/statistics.md",
            "the run closes without branch statistics",
        )
    ]
```
