### Task 5 — Park a round's stopped test fix with its round's line

**Goal:** When a walk of `user_review_run_gates` stops inside the fix loop, park the round through the loop's own park. The park names the test fix by its gate round and user-review round, quotes the blocker or the failure, carries the review-limit text naming the latest review when a layer's limit is spent, and opens with the round's line.

**Depends on:**

- Task 3: `host/fix_loop.py` → `review_gate_fix_row(number: int, j: int) -> LoopRow`; `host/layer_reviews.py` → `FailedReview` is unchanged.
- Task 4: `host/loop_exits.py` → `act_on_loop_exit(outcome: LoopOutcome, *, row, graph, repo_root, main_repo, state_dir, branch, observations, narrate, now, round_line: str | None = None) -> StopKind`.

**Where this layer stops.** This task acts on an exit; it runs no walk. Task 9 runs the walk and passes `failed_review=GateFixLoop.last_failed`. A failed function call at a loop function node (`pick`, `limit`, `advance`, `commit`, `fix_push`) is already an `<ask>` interrupt, parked today by `_Parks.write` with the round's line, and stays so.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py`
- `devscene-flow-host/tests/test_review_gates_exits.py`

**Work:**

- [ ] `ROUND_FIX_STOP_NODES: Final = (IMPLEMENT_NODE, REVIEW_NODE, LIMIT_NODE, ADVANCE_NODE, COMMIT_NODE)`, taken from `host/fix_loop.py` and `host/entry_loop.py`. `act_on_review_gates_exit` gains `failed_review: FailedReview | None = None`. A `Stop` bound `ESCALATE_BINDING` at a node of `ROUND_FIX_STOP_NODES` is tested before the round-cap and `GATES_PARK_REASONS` tests, because it shares `blocker`, `error` and `cap` with them. It re-resolves the round from the tree, `resolve_gate_round(repo_root, state_dir, branch, review_gate_key(review_round))`, and returns `(await act_on_loop_exit(LoopOutcome("run", exit=exit_, sessions=sessions, failed_review=failed_review), row=review_gate_fix_row(review_round, resolved.number), graph=graph, repo_root=repo_root, main_repo=main_repo, state_dir=state_dir, branch=branch, observations=observations, narrate=narrate, now=datetime.now(UTC), round_line=RUN_GATES_PARK_LINE.format(number=review_round)), None)`.
- [ ] Docstring: add the rule above, and remove "the fix loop's parks, which this graph has no node for" from **Deliberately not covered**.
- [ ] `test_review_gates_exits.py`: cases over `Stop` exits built by hand at the real graph's nodes.
  - A `blocker` at `implement` writes one question raised by `user_review_run_gates implement`. Its body opens with `Run gates: user-review round 2`, names `Finding 1 of gate round 1 of user-review round 2` and quotes the implementer's `blocker`. It is `("park", None)`.
  - A `cap` at `limit` with a `FailedReview` carries the review-limit text naming that review's file.
  - A `no_work` at `commit` parks naming the fix.
  - With an earlier round's open park present, the new park is still written.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gates_exits.py` passes.
- Every written question in the new cases has `Run gates: user-review round <n>` as a line, so `records/round_parks.py` → `read_open_round_parks` returns it for that round alone.

**Deviations from plan:**

- **Assumption:** the shipped `user_review_run_gates.graph.json` has no `implement`, `review`, `limit`, `advance` or `commit` node until Task 8, so the new cases build their `Stop` by hand at those node ids over the real graph as it stands; `act_on_loop_exit` reads only the graph's `flow` for a `Stop`, so nothing changes once Task 8 lands the nodes.
- **Assumption:** `resolve_gate_round` runs through `asyncio.to_thread`, as `_Parks.write` runs `write_park`, since it reads git; the value passed on is the plan's.
