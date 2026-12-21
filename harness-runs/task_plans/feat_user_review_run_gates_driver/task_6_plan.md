### Task 6 — Act on a stopped walk of a round's Run gates

**Goal:** Decide what the run driver does once a walk of `user_review_run_gates` has stopped — the hand-off, the parks, the pauses and the stops — and return the stop kind, with every park belonging to its round.

**Depends on:**

- Task 1: the graph, its nodes `resolve`, `gates`, `write`, `revise`, `arch`, `commit_plan`, `plan_push`, `unfixable_push`, `flip` and `push`, and its terminal `gates_end`.
- Task 2: `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`) and `review_gate_key(number)`.
- Task 3: `records/round_parks.py` → `RUN_GATES_PARK_LINE`, `"Run gates: user-review round {number}"`.
- Task 5: `gates_park(…, entry=…)`.

**Where this task stops.** It runs no walk, reads no saved step and chooses no answer. Looking for a still-open park of the round before a walk, and the `consumed` pairs, are Task 7's. The task run's `host/run_gates_run.py` is not changed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py` (new)
- `devscene-flow-host/tests/test_review_gates_exits.py` (new)

**Work:**

- [ ] `act_on_review_gates_exit(exit_, *, graph, walker, signals, sessions, memory, repo_root, main_repo, state_dir, branch, review_round, observations, narrate) -> tuple[StopKind, str | None]`, the second value the hand-off entry. An `End` with `RG` resolved in `read_ledger_entries` is `("handed_off", None)`; with `RG` open, which only the `fix` arm and an `in-session` answer reach, it narrates `HAND_OFF_LINE`, `"G: the engine session runs this round's Run gates from here"`, and is `("handed_off", "RG")`.
- [ ] The parks, each over the round resolved again from the tree with `review_gate_key(review_round)`, never carried in memory, as `host/run_gates_run.py` → `_act` computes it: `<ask>` at a function node is `call_failures.function_failure_park`'s; a `Stop` with `ROUND_CAP_OUTCOME` is `round_cap_park`'s, naming every round's log that is a file, the round's highest-numbered index and its `.commit` path; a `Stop` whose reason is in `GATES_PARK_REASONS` is `gates_park`'s with `entry` `RG`, its round and clause chosen as `_gates_park` chooses them.
- [ ] Every park is raised as `<flow> <node>`, its body opening with `RUN_GATES_PARK_LINE` for the round, then a blank line, then the text above, passed through `machine_path_cleaner`, and written by `run_records.write_park`, never `park_once`, which goes by the raiser alone. Each narrates `run_exits.PARKED_LINE` and is `park`.
- [ ] A `branch_gone` `Stop` is `run_exits.act_on_exit` over a `run` `PlanningOutcome`, and a `stop`, `pause` or `undelivered` `Halt` is `host/row_walk.py` → `act_on_halt` with phase `G`; both name `REENTRY_COMMANDS[USER_REVIEW_ENGINE]`. Any other exit is a `ValueError` worded `UNBOUND_EXIT`. The docstring states this rule and what it leaves out.
- [ ] `test_review_gates_exits.py`, one case per arm: each park's raiser, its first line, its title and its index; a not-fixable park naming `RG`; a round-cap park listing rounds 1 to 5's logs; an earlier round's open park beside it changes nothing written; a pause names the user-review command; the two `End` cases.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_exits.py` passes.
- Every park case asserts that the body's first line is `RUN_GATES_PARK_LINE` for its own round, so Task 3's readers find it for that round and for no other.
- The names it reuses — `GATES_PARK_REASONS`, `ESCALATE_BINDING`, `ROUND_CAP_OUTCOME` — are imported from `host/run_gates_run.py` and `host/run_gates.py`, never retyped.

**Deviations from plan:** `act_on_review_gates_exit` also takes a required keyword `home: str | None`, after `main_repo`, as `host/ui_test_plan_exits.py` → `act_on_ui_test_plan_exit` does: `machine_path_cleaner` needs it to rewrite the home directory in a park body, and the plan's signature leaves no other source for it. Task 7 passes it as the UI-test plan row passes its own.
