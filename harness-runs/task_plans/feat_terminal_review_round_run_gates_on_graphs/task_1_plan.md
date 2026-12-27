### Task 1 — Tell a round's gate files from the user's

**Goal:** In the gates of a user-review round, `TaskFiles` can say which uncommitted file is the user's and which an agent of that round's gates changed, and no unit of another round or of the task run is taken for this round's.

**What is there.** `host/gate_units.py` names the units of a task run's gates, a test fix plan and each of its fixes, for `TASK_GATE_KEY` alone. `host/task_files.py` → `TaskFiles` takes such an `OpenUnit`. With `fix_round` it also counts the branch's review files as the user's inputs, and closes a recorded unit that is not a fix of that round. `loop_units` shows how a row with reviewed fixes opens a unit at `limit`, `review` and `pick`.

**Where this task stops.** It names units and files. Task 2 puts files back and leaves them out of commits, and Task 4 builds `TaskFiles` for the row.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_units.py`
- `devscene-flow-host/src/devscene_flow_host/host/task_files.py`
- `devscene-flow-host/tests/test_gate_units.py`
- `devscene-flow-host/tests/test_task_files.py`

**Work:**

- [ ] `gate_units.py`: add a frozen value, `GateScope`, that says whose gates are meant: `gate_key`, `row` (a `Callable[[int], LoopRow]`) and `review_round` (`int | None`). `TASK_GATES` is the task run's (`TASK_GATE_KEY`, `gate_fix_row`, `None`). `round_gates(number)` is a round's (`review_gate_key(number)`, `review_gate_fix_row(number, j)`, `number`). `gate_units`, `plan_unit`, `plan_round` and `plan_paths` take a scope that defaults to `TASK_GATES`, so today's callers do not change.
- [ ] A round's plan is named `the test fix plan of gate round <j> of user-review round <number>`, and its fixes by the row's `park_label`, `Finding <K> of gate round <j> of user-review round <number>`. The scope also answers whether a unit name is one of its own; no name of the task run or of another round is.
- [ ] A round's scope opens units at more nodes, because its fixes are reviewed:
  - `limit` and `review`: the first entry open in `HEAD`'s copy of the round's index, as at `implement`;
  - `pick`: that same entry, when a record of this flow or `OpenFixStore` names it, or that store cannot be decoded, as `loop_units` does;
  - `resolve`: the recorded unit, while it is still the round's plan not yet committed or the first open entry. A call can be killed right after it started the walk again.
- [ ] `TaskFiles`: let the caller give its own test of which recorded unit counts beside `fix_round`, which today asks for a fix of the `user_review_fixes` flow alone. The rules on the review files as inputs stay as they are.
- [ ] Update both module docstrings: what a scope is, a round's nodes, and in **What cannot be told apart** that the gate-round cases hold for a round and its reviewer too.

**Verification:**

- `test_gate_units.py`: each node of `user_review_run_gates` with the unit it opens, for a plan on disk only, a plan pending an answer, a committed plan with open fixes, and one with every fix ticked. The task run's cases pass unchanged.
- A record that names a unit of the task run, of round 1 while round 2 is at work, or of the `user_review_fixes` flow opens nothing, and its `users` still count.
- `test_task_files.py`: with a round's scope, a changed review file and a changed task prompt are the user's while a fix is open; a file changed while the implementer or the reviewer was out is the run's.
