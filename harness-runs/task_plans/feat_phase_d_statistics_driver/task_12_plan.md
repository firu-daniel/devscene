### Task 12 — Hold the statistics graph to the core

**Goal:** Put the new graph under the agreement checks every shipped graph passes, and hold the driver's copies of the core's literals to the core.

**Depends on:**

- Task 1, the graph `task_branch_statistics`, its `write` node citing the core's `### D.1 Write the first branch-statistics file (pre-user-review)`.
- Task 4, which leaves that heading with one fenced block and the inline heartbeat `[D · statistics] → statistics-plan-writer  (#<total_dispatches>)`.
- Task 10, `host/statistics_step.py` → `STATISTICS_FUNCTIONS`, binding `commit_statistics` and `tick_statistics`.

**Where this task stops.** The phase-table check runs over `PHASE_TABLES`, which gains the row in Task 13; that task updates the row-count cases in `test_core_agreement.py`.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_statistics_agreement.py` (new)

**Work:**

- [ ] **The tables.** `CORE_FOR_FLOW` gives `task_branch_statistics` the core `plugin/instructions/plan_orchestration_instructions_core.md`, and `_FUNCTION_TABLES` gives it `STATISTICS_FUNCTIONS`. The module docstring names the graph in its opening rule and in check 11.
- [ ] **Check 14.** `tick_statistics` joins `_OWED_PARK` with `landed_wrong`. `commit_statistics` does not, and the docstring says why: its refused or wrong commit is the outcome `not_committed`, which goes to the tick, because this step never blocks the run.
- [ ] **`test_core_agreement.py`.** One case runs `core_agreement_violations` over the real statistics graph and finds nothing. One case plants a copy whose `tick` sends `landed_wrong` to a node and finds exactly that violation.
- [ ] **`test_statistics_agreement.py`**, a source guard with the header rule `test_run_gates_agreement.py` uses. Each check also runs once on a copy under `tmp_path` with one literal changed, so none can pass vacuously:
  - the graph's `write` heartbeat is D.1's inline one, less its counter suffix;
  - `write` sends `not_written` and `error`, and `commit` sends `not_committed`, to `tick`, and none of the three is a binding edge;
  - the statistics path in `statistics_step.py` is the `Output:` path of D.1's prompt with its placeholders filled;
  - the `cause` field the executor reads is declared by the `not_written` variant of `plugin/schemas/statistics-plan-writer.return.json`.

**Verification:**

- `tests/test_core_agreement.py` and `tests/test_statistics_agreement.py` pass.
- Each planted case fails its check for the stated literal only.

**Deviations from plan:**

- Plan compared the graph's `write` heartbeat with D.1's inline one less its counter suffix alone. Task 1 shipped the heartbeat with ` · iter {iteration}`, which the flow-graph schema requires, so the check also drops that tag from the graph's side, as Task 1's deviation note asks.
