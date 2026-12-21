### 1. Give the Run gates park assembly one owner instead of a copy per engine

**Site:** `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py` → class `_Parks`, methods `round_cap`, `gates` and `_failure`. The original they copy is `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `_round_cap_park`, `_gates_park` and `_failure`.

**Problem.** `_Parks.round_cap`, `_Parks.gates` and `_Parks._failure` repeat the task run's park assembly line for line:

- `round_cap` repeats `_round_cap_park`: it resolves the round, lists `gate_log_path(…, k)` for `k` in `1..j` and keeps the ones that are files, takes `list_fix_plan_indices(…)[-1].rel`, and builds `commit_path` from `gate_commit_path`.
- `gates` repeats `_gates_park`'s choice of round and clause, `j, under_clause = resolved.number if still_pending else resolved.number - 1, False`, and passes `gates_park` the same keywords.
- `_failure` repeats the module-level `_failure` exactly: the `Failed.reason` or `Completed.detail`, then the `exhausted_attempts` lines.

The copies differ only in the gate key (`review_gate_key(review_round)` against `TASK_GATE_KEY`), in `entry=USER_REVIEW_RUN_GATES_ENTRY`, and in the writer each body is handed to (`write_park` against `park_once`). The new module's docstring admits the copy: *"as `host/run_gates_run.py` → `_act` resolves it"*.

That breaks `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead."* This branch already applied the right fix to every other Run gates collaborator. `RunGatesFunctions`, `GatesPromptBuilder`, `GatesExecutor` and `gates_parks.gates_park` each gained a `gate_key` / `entry` parameter that defaults to the task run's value (Task 4, Task 5). The park assembly is the one piece that was copied instead. As things stand, a later change to how a park picks its round (for example, the `not_fixable` `resolved.number − 1` rule in `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`) has to be made twice, and nothing checks that the two copies still agree.

This is graded Should Fix, not Must Fix: today the two copies behave the same, so no present run gives a wrong result.

**Fix.** Make `host/run_gates_run.py` the one owner, and have `host/review_gates_exits.py` import from it, as it already imports `ESCALATE_BINDING`, `GATES_PARK_REASONS` and `RUN_GATES_PAUSE_PHASE`:

1. In `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`, rename `_failure` to a public `launch_failure(sessions, node)` and leave its body as it is.
2. In the same module, take the park building out of `_round_cap_park` and `_gates_park` and put it in two public functions that return the `Park` (title and body) and write nothing. Each takes the worktree, `state_dir`, `branch` and `gate_key`; `gates_exit_park` also takes `entry`:
   - `round_cap_exit_park(worktree, state_dir, branch, gate_key)`
   - `gates_exit_park(exit_, worktree, state_dir, branch, gate_key, entry, memory, sessions, cap)`
   
   `_round_cap_park` and `_gates_park` then call these with `TASK_GATE_KEY` and `RUN_GATES_ENTRY` and pass the result to `_park` (`park_once`), as they do now.
3. In `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py`:
   - `_Parks.round_cap` calls `round_cap_exit_park(…, self._gate_key)`.
   - `_Parks.gates` calls `gates_exit_park(…, self._gate_key, USER_REVIEW_RUN_GATES_ENTRY, self._memory, self._sessions, self._graph.counters[ITERATION_COUNTER].cap)`.
   - Both pass the result to `self.write`, which keeps the round line, `machine_path_cleaner` and `write_park`.
   - Delete `_Parks._failure`, and the imports only it and the moved code used (`gate_log_path`, `gate_commit_path`, `list_fix_plan_indices`, `round_cap_park`, `gates_park`, `MAX_GATE_ROUNDS`, `ANSWER_ARM`, `NOT_FIXABLE_OUTCOME`, `ERROR_REASON`, `Failed`, `Completed`) wherever none remains.
4. Update both modules' *"The rule:"* docstrings. In `host/run_gates_run.py`, name the two park builders and `launch_failure` as the one place a Run gates park's round, logs, index and failure text are assembled, for either gate key. In `host/review_gates_exits.py`, replace *"as `host/run_gates_run.py` → `_act` resolves it"* with a pointer to those functions.

The import direction stays `host` → `host` → `records`, so `devscene-flow-host/pyproject.toml` → `[tool.importlinter]` needs no change.
