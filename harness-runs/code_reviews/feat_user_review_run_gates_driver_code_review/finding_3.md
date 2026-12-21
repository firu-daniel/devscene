### 3. `launch_failure` was made public, but nothing outside `run_gates_run.py` calls it

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` (`launch_failure`) — "def launch_failure(sessions: NodeSessions, node: str) -> str | None:"

The architecture-review fix (commit `bc80db4d`) renamed the private helper `_failure` to the public `launch_failure` and added it to the module docstring: *"`round_cap_exit_park`, `gates_exit_park` and `launch_failure` are the one place a Run gates park's round, logs, index and failure text are assembled, for any gate key and ledger entry"*. A `git grep -w launch_failure` over `devscene-flow-host`, `devscene-run-report` and `cli/src` finds it only in `run_gates_run.py`: its definition, that docstring sentence, and its one call inside `gates_exit_park`. `host/review_gates_exits.py` reaches it only through `gates_exit_park`, and no test imports it. So the branch adds a public name that has no caller outside its defining file (the Pass 0 new-export check). The helper is not dead, because `gates_exit_park` calls it, so no failure sentence can be completed: Should Fix. It also takes no gate key or entry, so listing it as one of the per-gate-key assembly points describes it wrongly.

**Fix:** in `run_gates_run.py`, make the helper private again and drop it from the docstring sentence:

- Rename `def launch_failure(` to `def _launch_failure(`, and rename its one call in `gates_exit_park`, `failure=launch_failure(sessions, exit_.node) if exit_.reason == ERROR_REASON else None,`, to `failure=_launch_failure(sessions, exit_.node) if exit_.reason == ERROR_REASON else None,`.
- In the module docstring, replace
  ```
  - `round_cap_exit_park`, `gates_exit_park` and `launch_failure` are the one place a Run gates
    park's round, logs, index and failure text are assembled, for any gate key and ledger entry;
    they write nothing. This row passes `TASK_GATE_KEY` and `RUN_GATES_ENTRY`;
  ```
  with
  ```
  - `round_cap_exit_park` and `gates_exit_park` are the one place a Run gates park's round, logs,
    index and failure text are assembled, for any gate key and ledger entry; they write nothing.
    This row passes `TASK_GATE_KEY` and `RUN_GATES_ENTRY`;
  ```

This fix edits no test file; the tree guards its change selects still run. The package's lint, typecheck and suite run later, in the Run gates phase.
