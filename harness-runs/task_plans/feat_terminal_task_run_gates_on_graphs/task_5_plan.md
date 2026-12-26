### Task 5 — Guard the user's files at every step of the gates

**Goal:** In a typed run's gates no change of the user's is overwritten, put back or committed, and what an interrupted plan or fix left goes into no other step's commit.

**Depends on:** Task 4: `TaskFiles` judges a round's units; `host/gate_units.py` names them and gives `plan_paths(j)`; `to_undo(within=…)` names only paths at or under those given.

**Where this task stops.** It builds the guard and its tests. Task 7 puts it into the row and writes the question a refusal of `prepare` becomes.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_gates.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/tests/test_terminal_gates.py` (new)
- `devscene-flow-host/tests/test_run_gates.py`

**Work:**

- [ ] `terminal_gates.py`: `prepare_gates(files, …) -> str | None`, run before a walk starts afresh. With a fix open, what it changed is put back and copied aside through the loop's `_put_back`. With a plan open, the same for `plan_paths(j)`, but the review folder stays, as in a headless run, so the next review takes the next free number. A shared or filtered file is refused once, with the loop's text. `files` is saved after a refusal too.
- [ ] `GuardedGatesFunctions` stands before `RunGatesFunctions`, saves `files` before each call and turns what its checks refuse or raise into `Failed("agent", …)`. At `pick_entry` and `commit_entry` it applies the checks of `GuardedLoopFunctions` over the current round's index, one instance per round, so that a fix that found no work keeps its files.
- [ ] At `resolve_gate_round` answering `run` or `answer`, and at `run_gate_round` answering `failed`, a change of the user's under `plan_paths(j)` refuses every time while it stands, because the writer writes those files again. The text names the files and asks for them to be committed, or moved away when no commit holds them.
- [ ] At `commit_test_fix_plan` the user's files are left out, and only a shared file under `plan_paths(j)` is asked about, once. A commit that landed, right or wrong, closes the unit.
- [ ] `run_gates.py`: `RunGatesFunctions` takes `leave_out: Callable[[], str | None]`, by default one that answers `None`, and passes its answer to `commit_review_file`. With the default the wrapper's arguments stay as they are.

**Verification:**

- `test_terminal_gates.py`, over real git repositories: an interrupted writer, reviewer and fix, each put back with its copy under the scratch folder; the user's source file untouched in each; a leftover finding file of an interrupted plan absent from the next plan's commit; the refusals at `resolve` and after a failed round, repeated until the file is committed or moved; a shared file asked about once at a plan's commit and at a fix's; an index with a change other than a tick refused at `pick`.
- `test_run_gates.py`: the plan's commit call with and without a leave-out list, as literal arguments.

**Deviations from plan:**

- `host/gate_units.py` and `tests/test_gate_units.py` changed too: `plan_round(unit)` reads the round back out of a plan unit's name, so `prepare_gates` undoes the interrupted plan's own round, whatever round the tree is on by then.
- `terminal_loop.py`'s `_put_back`, `_unchecked` and `_listed` lost their underscore, since `terminal_gates.py` imports them. `put_back` takes an optional `within`.
- `GuardedGatesFunctions` takes the `UnitNotes` the fix loop commits with, as `GuardedLoopFunctions` does. `GateFixLoop` keeps its own private one, so the row (Task 7) has to share it.
- **Assumption:** a `landed_wrong` of the plan's commit with `NOT_LANDED_REASON` made no commit, so it leaves the unit open; closed, the plan's files would count as the user's at the retry. Reversible: one condition in `terminal_gates.py`, with its own test case.
- **Assumption:** at `resolve_gate_round` the user's files are checked before the call, over the round's arm, so a refused round is not narrated as running. Reversible: the order of two calls.
