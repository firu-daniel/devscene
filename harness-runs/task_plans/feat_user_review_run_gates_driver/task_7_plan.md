### Task 7 — Run one drive of a round's Run gates

**Goal:** Run one drive of `user_review_run_gates` for the active round, from wherever an earlier drive left it to its hand-off, a park or a pause, and return the stop kind and the answers it consumed.

**Depends on:**

- Task 1: the graph, entry `resolve`.
- Task 2: `review_gate_key(number)` and `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`).
- Task 3: `read_round_pairs` and `read_open_round_parks` in `records/round_parks.py`, with `RUN_GATES_PARK_LINE`.
- Task 4: `RunGatesFunctions(…, gate_key=, entry=, fix_line=SESSION_FIX_LINE, fix_loop=None)`, and `GatesPromptBuilder` and `GatesExecutor` with `gate_key=`.
- Task 6: `act_on_review_gates_exit(…) -> tuple[StopKind, str | None]` in `host/review_gates_exits.py`.

**Where this task stops.** Whether the row runs, and whether any row ran before it in the drive, are the engine's (Task 10), which calls `run_review_gates_row(request, *, worked_in_this_drive)` and reads `RowOutcome.kind`, `.consumed` and `.next_entry`. A task run's `host/run_gates_run.py` is not changed.

**Rules the drive keeps.** A park is left only by its answer. An answered park is consumed only once the step it rules on has landed. A pair the engine session raised, or another round's or the task run's, is neither delivered nor consumed. The gates are exempt from the time check, as the task run's are; every other step stops cleanly when it does not fit the job's remaining time.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_gates_run.py` (new)
- `devscene-flow-host/tests/test_review_gates_run.py` (new)

The drive takes `host/single_row.py` → `RowRequest` and returns its `RowOutcome`, whose `next_entry` already names the entry a `handed_off` row leaves open; that module is not edited.

**Work:**

- [ ] The entry. The round is `active_review_round`, none being `RecordError(NO_REVIEW…)`; the gate key is `review_gate_key` of it. An open park of this round (`read_open_round_parks` with this flow and the round's line) is `park`, narrating `STILL_PARKED_LINE` over the nodes that raised them, with nothing run or written. A saved `Interrupt` at a function node resuming at itself continues with its `resume_outcome` when `call_failures.answered_function_interrupt` holds over this round's pairs, and is `park` otherwise. A saved `Call` continues with `outcome=None`. Anything else, an unreadable walk included, is `start_run` from `resolve`, which derives the round again, so a finished verdict is reused by the launcher and a committed plan is never written again.
- [ ] The run, as `host/run_gates_run.py` → `run_gates_row` composes it, less the fix loop and the drive-start publish and restore: `KillSwitchSignals` over `FileRunSignals` with `TimeBudget(read_deadline(environ))`, boundary `EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT)` and `first_exempt=not worked_in_this_drive`; the counter created when absent and never reset; `planning_limits()`; `NodeSessions` closed in a `finally`; the executor built at the first dispatch; `RunGatesFunctions` given `session_env(environ, venv=…)` and a `read_process_table` keyword of the runner, defaulting to the real one, for the suites.
- [ ] The answers. `ReviewAnswers(gate_round.pairs, GATES_ANSWER_LABEL)` over the drive-start round feeds the writer's `Park answer:` clause and is consumed by `on_plan_committed`. `consumed`, ascending and without duplicates, is the top-level pairs of `read_round_pairs` for this round that a node of the graph raised and that are not among `gate_round.pairs`, since no agent reads their answer, then `ReviewAnswers.consumed()`. It is `()` when no walk ran.
- [ ] The exit is Task 6's `act_on_review_gates_exit`; its second value becomes `RowOutcome.next_entry`. The module docstring states the rule under *"The rule:"* and what it leaves out.
- [ ] `test_review_gates_run.py`, with planted records and a fake launcher (`tests/fake_launcher.py`): an open park of this round runs nothing; an earlier round's open park and a task run's do not hold this round; an unanswered function park stays parked and an answered one continues at its node; a saved `Call` at `flip` continues there; the answer arm's writer prompt carries this round's pair and not another round's; `consumed` holds a this-round round-cap answer, leaves an engine-session pair and a task-run pair, and holds the answer-mode pair only after the plan's commit landed; with `worked_in_this_drive` true and a deadline already passed, the drive halts on budget before `resolve`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_run.py` passes.
- `PD_GATE_POLL_SECS` and `PD_BACKOFF_SECS` are `0` in every case, so no case waits out a real poll or backoff.
