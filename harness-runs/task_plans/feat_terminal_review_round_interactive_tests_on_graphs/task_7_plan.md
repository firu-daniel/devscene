### Task 7 — Walk a round's interactive tests

**Goal:** `run_interactive_tests_row` drives the graph `user_review_interactive_tests` for one call of a round typed in a terminal, by the rules it already has for a task run.

**Depends on:**

- Task 1: the graph, with the nodes and functions of `task_interactive_tests`.
- Task 3: `QaScope` with `entry`, `reentry_command`, `test_round(…)`, `require_screened(…)`, `open_nodes(graph, …)`, `answered_pairs(graph, …)`, each over `(repo_root, state_dir, branch)`; `RoundResultsStore(…, review_round)`.
- Task 5: `TestRoundFunctions(…, scope=)`. Task 6: the park builders with `scope=`, `scoped_body(scope, body)`, `tester_heartbeat(test, scope)`.
- Task 2: `TestRound.last_failed`.

**Where this task stops.** Task 9 has the engine call the row for a round.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/interactive_tests_run.py`
- `devscene-flow-host/tests/test_interactive_tests_row.py`

**Work:**

- [ ] `run_interactive_tests_row(request, *, call_ends, scope: QaScope = TASK_QA)`. A graph whose `flow` is not `scope.flow` is a `ValueError`.
- [ ] The row takes from the scope: its open questions and answered pairs, the results store, the test round, the check of the input files given to `ScreenedExecutor`, the heartbeat, the pause phase and the command a stop names. So an edited review file of this round stops the next tester, and a newer review file does not.
- [ ] Where it built a path from `failed` it uses `last_failed`: the ticks it reopens in the last merged index, and the index the round-cap question names. The count in that question stays `failed`.
- [ ] Every question goes through `scoped_body`, the ones `function_failure_park` words included. The already-parked line opens with `scope.entry`.
- [ ] The cases, over the round's real graph with the suite's fake server and tester: from `resolve` to `R4` ticked, with the tester's prompt naming the round's own folder; a failed test, whose end is `handed_off` with the list committed and no server alive; an answered question of round 1 that round 2 neither uses nor counts as open; a tester held back by an edited review file of the round, and let out beside a newer one; the STOP line naming the user-review command. The other edges are the task cases', which run the same code.

**Verification:**

- The existing cases pass unchanged.
- The module's docstring says which scope each rule follows and no longer speaks of a task run alone.

**Deviations from plan:**

- The suite has more round cases than the plan lists, because the row hands the scope over separately in each: every question's own line and title (round cap, server, both tester stops, one failed call), the pause phase, and the refusal of another flow's graph. The failed-test case also takes back an uncommitted tick, which fails if `failed` is used for `last_failed`.
