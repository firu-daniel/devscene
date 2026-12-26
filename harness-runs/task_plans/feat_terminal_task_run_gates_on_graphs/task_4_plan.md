### Task 4 — Tell the user's files from a gate round's

**Goal:** `TaskFiles` can judge whose an uncommitted file is during a gate round, for the round's test fix plan and for each of its fixes, with the same record and the same rules it has for tasks and reviews.

**Where this task stops.** It decides whose a file is. Task 5 asks the user, puts files back and keeps them out of commits.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/task_files.py`
- `devscene-flow-host/src/devscene_flow_host/host/gate_units.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/tests/test_task_files.py`
- `devscene-flow-host/tests/test_gate_units.py` (new)
- `devscene-flow-host/tests/test_terminal_loop.py`, only where it builds a `TaskFiles`

**Work:**

- [ ] `TaskFiles` takes, in place of its `LoopRow`, a callable that names the unit open at a saved walk's node, given the node and the unit a record of the same flow holds. The loop rows' rule moves into such a callable unchanged, and `terminal_loop.py` passes it. The record's file, version and fields do not change.
- [ ] `gate_units.py` holds the gates' units over the round `resolve_gate_round(…, TASK_GATE_KEY)` gives. A plan unit is `the test fix plan of gate round <j>`. A fix unit is named by `park_unit` over `gate_fix_row(j)`, `Finding <K> of gate round <j>`, because the row's `unit_label` repeats in every round.
- [ ] The same module's callable for `TaskFiles`: at `write`, `revise`, `arch` and `commit_plan` the plan unit of the current round is open, unless `HEAD` holds that plan complete; at `implement`, `advance` and `commit` the first entry open in `HEAD`'s copy of the round's index; at any other node none.
- [ ] `plan_paths(j)` in the same module: the round's index, its findings folder and its review folder, from `records/test_fix_plans.py`. The plan's agents write nowhere else, so `to_undo` takes an optional `within`, as `for_commit` has, and names only paths at or under it. A change outside is then the user's, never the interrupted plan's.
- [ ] Both docstrings, and in `task_files.py`'s *"What cannot be told apart"* the same cases for a test fix and, inside the plan's own files, for its writer and reviewer.

**Verification:**

- `test_gate_units.py`: each node of `task_run_gates` against its unit, for a fresh plan, a plan in answer mode, a plan with an open and with no open entry, and a second round whose first finding has the same number as the first round's.
- `test_task_files.py`: a record of the skeptic review's flow with no saved gates walk leaves no unit open; a saved gates walk no record matches opens the unit its node names; `to_undo(within=…)` leaves a source file changed while the writer was out alone.
- Every existing case of `test_task_files.py` and `test_terminal_loop.py` keeps its expected values.

**Deviations from plan:**

- `plan_paths` is a module function, `plan_paths(state_dir, branch, j)`, since the paths need the first two.
- **Assumption:** at `commit_plan`, where the current round has no plan on disk, the plan before it is judged. A landed plan with no open entry moves `resolve_gate_round` on before the walk leaves the node, and the next round's plan, which nobody has started, would be named as open. Reversible: one condition in `gate_units.py`, with its own test cases.
- **Assumption:** at the fix nodes the round is read as it is on disk, so a tick of the last fix that no commit holds must be taken back before `TaskFiles` is built, which Task 8 does. Reversible: stated under *"Deliberately not covered"* in `gate_units.py`.
