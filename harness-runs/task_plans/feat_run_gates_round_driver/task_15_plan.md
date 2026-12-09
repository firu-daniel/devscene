### Task 15 — Bring `devscene-flow-host/README.md` up to the Run gates row

**Goal:** The flow host's README states the package as it now stands. That covers:
- the seventh row of the task engine's table, `task_run_gates`, owning `G`, narrating `[gates-drive] `;
- its modules: `records/gate_lane.py`, `records/test_fix_plans.py`, `host/gate_rounds.py`, `host/gate_round.py`, `host/run_gates.py` and `host/run_gates_run.py`;
- the own-entry hand-off and the unowned-open-entry rule in the engine loop;
- the exempt registration in the time check;
- the graph's entries under checks 11 and 15.

**Depends on:** Task 14, which adds `RUN_GATES_PHASE = Phase("task_run_gates", ("G",), "[gates-drive] ")` to `PHASE_TABLES["task"]` after the skeptic review row. Task 14 also gives the engine two rules:
- a row's hand-off at its own open entry returns at once, with `next: G`;
- no row runs while an earlier open entry no row owns — `E` before `G` — precedes it, and the drive hands off there instead.

The other modules' contracts, which this task describes and does not change:
- `read_gate_lane(…) -> GateLane(kind ∈ pass/fail/pending/no_run, line)`, read as `run-test-suite.sh --wait` reads the lane;
- `records/test_fix_plans.py` → `test_fix_plan_path`, `list_fix_plan_indices(…) -> tuple[FixPlanIndex(number, rel), …]`, `read_index_text`, and `has_open_entry` / `has_any_entry` / `has_park_answer_consumed`, the test fix plan index reader;
- `host/gate_rounds.py` → `resolve_gate_round(…) -> GateRound(number, arm ∈ run/answer/fix)`, G.0's port, which applies the rule to those readers' values and reads no record itself;
- `run_gate_round(GateRoundRequest)`, which launches through the main checkout's `launch-sandboxed-gates.sh`, waits on the lane, stops the process group on PAUSE through `--stop`, and relaunches once after `no_run`;
- `RUN_GATES_FUNCTIONS` and `RUN_GATES_EXEMPT = frozenset({"run_gate_round"})`;
- `EverySet(max_concurrent, *, exempt)`.

**Where this layer stops.** `docs/` is Tasks 16 and 17's. This task edits the README only, and only the sections listed below.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **`## The layers` and the phase table.**
  - In the `## The layers` `host` row and the `host` layer bullet, add the Run gates modules beside the existing per-row modules.
  - In `records`, add `gate_lane.py` and `test_fix_plans.py`.
  - In **The phase table.**, add the seventh row, its entry and its narration. State the two new engine rules and the hand-off now being `D` after a `pass`, or `G` on every other route.
- [ ] **The checks.** In **Check 15.**, add the Run gates row. In **Check 11.**, add `cli/templates/scripts/flows/task_run_gates.graph.json` and its table `host/run_gates.py` → `RUN_GATES_FUNCTIONS`. Say that the graph has no dispatch node, so checks 6, 7 and 10 compare nothing for it.
- [ ] **The log.** In the log-file bullet naming each row's narration, and in `## The command line`'s `--log` row, add `[gates-drive] `, with the gate round's `[G · gates · round <j>]` lines, G.1's own heartbeat, among them.
- [ ] **The time check.** In the paragraph on the boundary time check, wherever the README states `BoundaryRule`, `EverySet` and `UnitBoundary`, add the exempt registration. A set of exempt calls budgets 0 seconds and is still a PAUSE point. A round's length cannot be estimated (decided 2026-12-06). A stop mid-round is left to the hosted self-pause backstop.

**Verification:**

- `git grep -n -e "task_run_gates" -e "\[gates-drive\]" -e "RUN_GATES_EXEMPT" -- devscene-flow-host/README.md` lists each section above.
- Every symbol the README names exists under that name in the package: grep each new name in `devscene-flow-host/src` and find its definition.
