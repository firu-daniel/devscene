### Task 11 — Add the digest row's runner and hold its graph to the agreement checks

**Goal:** Make one call run the digest row, and put its graph under the checks every shipped graph passes.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/task_clarification_digest.graph.json`, three function nodes `write`, `commit` and `tick`.
- Task 3, `plugin/instructions/clarification_digest_instructions.md`, the plugin document that states this step.
- Task 10, `host/clarification_digest_step.py` → `ClarificationDigestFunctions`, `CLARIFICATION_DIGEST_FUNCTIONS` and `TICK_CLARIFICATION_DIGEST`, the constant for `tick_clarification_digest`. The functions take `repo_root`, `main_repo`, `state_dir`, `branch`, `home`, `narrate` and `observations`.

**What is shared.** `host/observations_run.py` holds an executor that refuses to dispatch, for a graph with no agent. Both rows need it, so it moves to `host/single_row.py` rather than being copied.

**Where this task stops.** The phase table and its check gain the row in Task 12, which also updates the cases that count rows.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations_run.py`
- `devscene-flow-host/tests/test_clarification_digest_run.py` (new)
- `devscene-flow-host/tests/core_agreement.py`, `test_core_agreement.py`

**Work:**

- [ ] **The shared executor.** `single_row.py` gains the refusing executor, with the row's name as its one parameter. The message for the observations row stays `the observations row dispatches no agent, and node '<node>' asked for one`, word for word.
- [ ] **The runner.** `run_clarification_digest_row(request: RowRequest) -> RowOutcome` calls `run_single_row` with the functions, the pause phase `D` and its already-parked text, as `run_observations_row` does. The home directory is `request.environ`'s `HOME`.
- [ ] **The runner's tests**, over the real graph: a run that writes, commits and ends; a branch with no question, which only ticks; a refused commit that goes to the tick and asks nothing; a refused tick that parks once at `tick`, and its answer that re-runs the tick alone; a saved `Call` at `commit` that is continued, nothing being written again.
- [ ] **The agreement tables.** `CORE_FOR_FLOW` gives the flow the digest module, and `_FUNCTION_TABLES` gives it `CLARIFICATION_DIGEST_FUNCTIONS`. `_OWED_PARK` gains `TICK_CLARIFICATION_DIGEST` with `landed_wrong`. The docstring names the graph, and says `commit_clarification_digest` owes no park for the reason `commit_observations` owes none.
- [ ] **The agreement cases.** The real graph gives no finding. A copy whose `tick` sends `landed_wrong` to a node gives exactly that finding.

**Verification:**

- `tests/test_clarification_digest_run.py` and `tests/test_core_agreement.py` pass.
