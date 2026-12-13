### Task 9 — Hold an unfinished finding's answer on a park in `run_engine`

**Goal:** When a drive parks, name on `held` every answered finding park whose finding has not committed, so the watcher leaves the answer where the finding's next implementer reads it.

**Depends on:** Task 4 — `fix_answers(pairs, graph, *, repo_root) -> UnitAnswers`, `open_fix_units(repo_root, state_dir, branch, gate_round) -> frozenset[str]`, the names of the round's open findings, empty off the `fix` arm, and `UnitAnswers.kept(units=…)` — and Task 8, whose row reports such a pair on `consumed` only once its finding's commit lands.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] **`_held`.** In the Run gates branch, beside the `resolve_gate_round(…).pairs` update, add `fix_answers(pairs, graph, …).kept(units=open_fix_units(…, gate_round))`, less `consumed`, over the same `gate_round` and the pairs already read. A park at one finding then holds only the open findings' answers: a closed finding's pair was consumed or is unread.
- [ ] **The docstrings.** In `held`'s paragraph, in the module docstring and in `EngineOutcome`, add the Run gates row's answered finding parks. In step 6, the Run gates row now ends with `G` open only on an `in-session` gate round; drop G.0's `fix` arm and the round cap.
- [ ] **`tests/test_engine_run.py`.** Add, beside `test_a_gates_park_on_an_answer_tree_holds_the_pending_pair_and_consumes_nothing`, with the real row and the fake agents: an answered `task_run_gates implement` park naming the open finding, and an implementer that returns `blocker` again, is `park` with `held` the pair's index and `consumed` empty. Plant what the row now needs on a fix drive: the index with its readiness section, a `layers` entry, and the push and restore stubs. Extend the header rule.

**Verification:**

- `tests/test_engine_run.py` passes. `test_a_gates_park_on_a_run_tree_holds_nothing_for_the_row` still asserts what it did.
- `git grep -n "round cap\|fix. arm" -- devscene-flow-host/src/devscene_flow_host/host/engine_run.py` prints nothing.
