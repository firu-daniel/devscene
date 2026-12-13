### Task 8 — Drive the fix loop, its parks and its resume in `run_gates_row`

**Goal:** Compose the fix loop into the Run gates row's drive, act on its stops and on the round cap, and make a drive stopped between two findings resume at the first open one.

**Depends on:**

- Task 4 — `GateFixLoop(repo_root=, main_repo=, state_dir=, branch=, observations=, narrate=, answers=)` with `prompt` and `executor(inner, documents)`; `GateFixBoundary(inner, repo_root=, state_dir=, branch=)`; `FIX_LOOP_NODES`; `gate_fix_row(j)`; `fix_answers(pairs, graph, repo_root=)`; `open_fix_units(repo_root, state_dir, branch, gate_round)`.
- Task 5 — `round_cap_park(gate_round=, cap=, logs=, index_path=, commit_path=) -> GatesPark`.
- Task 6 — the keywords `GatesPromptBuilder(fix_prompt=)` and `GatesExecutor(fix=)`. Both default to `None`, which refuses an `implement` dispatch with a `ValueError`, so this task passes both.
- Task 7 — the keyword `RunGatesFunctions(fix_loop=)`, which defaults to `None`, under which the three loop functions fail on the `fix` arm, so this task passes it; and the outcome `round_cap` (`ROUND_CAP_OUTCOME`), which Task 1's graph binds to a stop at `gates` with reason `round_cap`.

**Where this task stops.** Naming the held pairs on a park is Task 9's. The end-to-end drives are Task 11's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/tests/test_run_gates_run.py`

**Work:**

- [ ] **The drive's start.** After the still-parked check, and once the round is resolved:
  - When the arm is `fix`, or the saved step's node is in `FIX_LOOP_NODES`, run `host/drive_start.py` → `prepare_drive` with the main checkout's push and restore scripts, `keep_walk` true exactly when an answered function interrupt is being continued. It publishes a landed commit and removes what an interrupted fix left, as every other loop row does; `<stateDir>/` is never touched, so the round does not change. On any other drive nothing is added.
  - A saved `Call` is continued only when the arm is not `fix` and its node is not in `FIX_LOOP_NODES`. Otherwise the drive starts at `resolve`, so a live fix is never continued across drives and the gates are not run again. An answered function interrupt is continued as today, loop nodes included.
- [ ] **The composition.** Build one `fix_answers(pairs, graph, …)` and one `GateFixLoop` per drive. Wrap the existing `EverySet` rule in `GateFixBoundary`. Pass `fix_prompt`, `fix` (the loop's executor over the same `ClaudeExecutor` and `NodeSessions.return_document`) and `fix_loop` through.
- [ ] **Consumed pairs.** A pair `fix_answers(…).kept(units=open_fix_units(…))` returns at the drive's start has a reader, so leave it out of the pairs reported as unread. It is reported only when its finding's commit lands, through the loop's `consumed()`, added to the existing union. A pair naming a finding already closed, or raised at a node whose park is not an escalation, stays unread and consumed as today.
- [ ] **The stops**, tested before `GATES_PARK_REASONS`, which shares the reasons `blocker`, `error` and `cap`:
  - a `Stop` at `implement`, `advance` or `commit` goes to `host/loop_exits.py` → `act_on_loop_exit` over `LoopOutcome("run", exit=…, sessions=…)` with `gate_fix_row(j)` of the re-resolved round, and is `park`. Its text then names `Finding <K> of gate round <j>` and quotes the blocker or the failure;
  - a `Stop` with reason `round_cap` is one park through `_park`, raised by `task_run_gates gates`, over `round_cap_park`: `logs` each `gate_log_path` of rounds 1 to `j` that is a file, `index_path` the highest-numbered test fix plan index, `commit_path` the resolved `gate_commit_path` of round `j`.
  `HAND_OFF_LINE` is now reached on `in-session` alone. Update the module docstring for this and the three bullets above.
- [ ] **`tests/test_run_gates_run.py`.** Plant `layers` in the fixture's configuration and stub `restore-run-copy.sh`. Extend the header rule and add:
  - an open round 1 and an implementer `blocker`: one question, raised by `task_run_gates implement`, naming `Finding 1 of gate round 1` and quoting the blocker; `consumed` is empty;
  - that park answered: the implementer's prompt carries the answer, and index 1 is consumed once the commit lands;
  - the same answered pair when the next implementer returns `blocker` again: not consumed;
  - an answered pair naming a finding that is already `[x]`: consumed as unread;
  - a saved `Call` at `commit` with the arm `fix`: the drive starts at `resolve`, after the restore;
  - an answered `landed_wrong` park at `commit`: the restore is skipped, and the commit alone is re-run.

**Verification:**

- `tests/test_run_gates_run.py` passes, with its existing cases for `in-session`, the refusal park, the answer mode and the mid-wait halts unchanged in what they assert.
- On a `run` or `answer` drive the narration is byte-identical to before: no `publish:` or `restore:` line.
