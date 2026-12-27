### Task 2 — Guard the user's files in a round's gates

**Goal:** What `host/terminal_gates.py` does for a typed task run's gates also works for a user-review round's: one call's state, the check before a walk starts afresh, and the guard before each function. The failed reviews of an interrupted test fix stay and count.

**Depends on:** Task 1: `GateScope` with `TASK_GATES` and `round_gates(number)`; `gate_units`, `plan_unit`, `plan_round` and `plan_paths` take a scope; `TaskFiles` takes the round's number for its input files and a test of which recorded unit is the scope's own.

**What is there.** `TerminalGates`, `prepare_gates` and `GuardedGatesFunctions` use `TASK_GATE_KEY`, `gate_fix_row` and `require_screened_prompt` throughout. `prepare_gates` puts an interrupted fix back whole, which is right for a task run, whose fixes have no reviews. `host/terminal_loop.py` → `GuardedLoopFunctions._before_pick` keeps an open fix's findings folder when it is given a `row` that has one.

**Where this task stops.** `host/review_gates_run.py` is Task 4's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_gates.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py`
- `devscene-flow-host/tests/test_terminal_gates.py`
- `devscene-flow-host/tests/test_fix_loop.py`

**Work:**

- [ ] `TerminalGates`, `prepare_gates` and `GuardedGatesFunctions` take a `GateScope`, `TASK_GATES` by default. Every round they resolve, plan path, unit name and row comes from it. `TerminalGates._unit_at` names the scope's first open fix at `implement` and at `review` (`entry_loop.REVIEW_NODE`), where a round's layer reviewer goes out, and the plan only at the plan's own nodes, `write`, `revise` and `arch`. Under the plan's name, `TaskFiles.hand_out` would open a new unit at the reviewer's hand-out and count the implementer's files as the user's.
- [ ] `TerminalGates.screened`: with a round's scope no prompt is built over an input that `require_screened_fixes` refuses for that round's number. A task run keeps `require_screened_prompt`. A return that is owed is taken before either check, as today.
- [ ] An interrupted fix of a round: `prepare_gates` puts back and copies aside everything the fix changed except the files in its own findings folder. Those stay on disk as the run's, so that `LayerReviews` counts them and the fix's commit takes them. One that holds changes of both stays shared and is asked about before that commit. Take this out of `_before_pick` into one function both callers use.
- [ ] `GuardedGatesFunctions` gives its per-round `GuardedLoopFunctions` the scope's `row(j)` where the row has a findings folder, so that `pick_entry` follows the same rule. For the task run it passes none, as now.
- [ ] `fix_loop.py`: `GateFixLoop.restored` keeps the `reviews` factory. The docstring says today that `state` serves a task run alone: say why it serves a round too. Each call reads the reviews from their files, and a fix prompt whose findings file the call does not remember takes `LayerReviews.latest`'s.

**Verification:**

- `test_terminal_gates.py`, with a round's scope: the three ends of a call; a state that does not decode; a user's change in the plan's own files before the round and after it failed; the plan's commit leaving the user's files out; an interrupted plan and an interrupted fix put back.
- `test_terminal_gates.py`, with a round's scope: an implementer changes a source file and returns, then the layer reviewer is handed out through `screened` and `hold`, writes its review file and returns. The open unit is that fix throughout, and `for_commit` lists the source file and the review file as the run's. The plan's writer, reviser and reviewer are each recorded under the plan's name.
- An interrupted fix with two failed reviews: its source files are put back with a copy, both review files stay, `LayerReviews.spent` counts both, and the next commit's file list holds them.
- `test_fix_loop.py`: a loop with `reviews`, saved after an implementer went out again over a failed review and restored in a new object, builds the same next prompt as one that was never saved.
- The cases for a task run pass unchanged in both suites.
