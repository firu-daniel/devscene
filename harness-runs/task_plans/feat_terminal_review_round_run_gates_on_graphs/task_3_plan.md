### Task 3 — Word a typed round's gate questions

**Goal:** `host/review_gates_exits.py` can write the questions a typed round needs beside a headless one's: the one about the user's files, and those that say how to have a gate round run again, which name the right file.

**What is there.** `act_on_review_gates_exit` writes every park of a round's gates with the round's line, `Run gates: user-review round <number>` (`RUN_GATES_PARK_LINE`). `round_cap_exit_park` and `gates_exit_park` in `host/run_gates_run.py` take a `rerun_file`. A typed task run passes the round's `.verdict` file there (`gate_verdict_path`), because a typed run keeps a verdict over uncommitted files without reading `.commit`. `host/gates_parks.py` → `users_files_park(refusal)` is the text of the question raised when `prepare_gates` refuses.

**Where this task stops.** Task 4 calls both. Nothing here decides when a question is raised.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py`
- `devscene-flow-host/tests/test_review_gates_exits.py`

**Work:**

- [ ] `act_on_review_gates_exit` takes a keyword `typed`, false by default. With it, the round-cap question and a writer's questions name `gate_verdict_path` of the round the tree is on, under `review_gate_key(review_round)`. Without it they name `.commit`, as now.
- [ ] Add `park_users_files`, which writes `users_files_park`'s title and text as a question of the round: raised by `user_review_run_gates resolve`, opened by the round's line, cleaned of machine paths and narrated as every other park of this module is. It is raised by a function node, so its answer reaches no agent.
- [ ] Update the docstrings of both modules. `gates_parks.py` says today that a user-review round names `.commit`: that holds for a headless one.

**Verification:**

- `test_review_gates_exits.py`: the fifth failed round and a writer's questions, each typed and not, with the whole path as a literal; the question about the user's files, its first line and its raiser as literals.
- `records/round_parks.py` → `read_open_round_parks` finds that question for its own round and not for another one.
- Every existing case passes unchanged.
