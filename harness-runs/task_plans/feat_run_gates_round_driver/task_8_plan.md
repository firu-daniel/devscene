### Task 8 — Exempt a registered function from the boundary time check

**Goal:** Let a row's boundary rule leave chosen function calls out of a set's time estimate (decided 2026-12-06: *a gate round is exempt from the boundary time check*). A round's length cannot be estimated: 10, then 20, then over 40 minutes in this repository, and seconds in another adopter. A set made only of exempt calls therefore budgets 0 seconds, and the check budgets the nodes after it. The decision leaves it to this branch whether the mark sits on the node or on its registration. This task makes it a property of the **registration** — a host-side set of function names. GraphScene, its schema and the graph format stay unchanged, and the graph hash moves only by the new graph.

**Where this layer stops.** This task adds the mechanism and holds the default unchanged. **Task 10** declares the Run gates row's exempt set, `RUN_GATES_EXEMPT: Final = frozenset({"run_gate_round"})`. **Task 12** builds the row's rule as `EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT)`. An exempt set is still a stopping point: PAUSE is still asked of it, so a PAUSE before the round starts is honoured. A job that runs out of time mid-round is left to the hosted self-pause backstop, or to the job's end as a kill.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/time_budget.py`
- `devscene-flow-host/tests/test_time_budget.py`

**Work:**

- [ ] **The exemption.** `set_seconds(pending, max_concurrent, exempt: frozenset[str] = frozenset())` counts dispatches as today. It adds `CALL_SECONDS` only when some member is a `Call` whose `function` is not in `exempt`. `EverySet.__init__(self, max_concurrent, *, exempt: frozenset[str] = frozenset())` passes its set through. Every existing caller is unchanged.
- [ ] **The docstring.** Extend the rule with the exempt clause, and with why it is a registration and not a node property: the estimate is the host's, and GraphScene learns only the pending set (`docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop`, *"GraphScene learns the pending set and nothing else."*). Add to *"Deliberately not covered"*: a time stop in the middle of an exempt call, which is left to the hosted self-pause backstop.
- [ ] **`tests/test_time_budget.py`.** Each expected value is a literal:
  - a set of one exempt `Call` → `0.0`;
  - one exempt and one non-exempt `Call` → `60.0`;
  - one exempt `Call` with two `Dispatch` members at `max_concurrent` 5 → `960.0`;
  - the default `exempt` → today's values unchanged;
  - `EverySet(5, exempt=frozenset({"f"})).seconds(...)` for a set of one `Call` to `f` → `0.0`, and `TimeBudget(deadline=100, clock=lambda: 100.0).fits(0.0)` → `True`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_time_budget.py` passes.
- `git grep -n "set_seconds\|EverySet(" -- devscene-flow-host/src` shows every existing call site unchanged in its arguments.
