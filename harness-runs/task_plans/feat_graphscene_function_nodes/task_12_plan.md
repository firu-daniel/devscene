### Task 12 — Check the shipped graph's functions are bound and document them

**Goal:** Add the dev-time check that every function the shipped planning graph names is in the flow host's function table. GraphScene's own command line loads graphs with no host and cannot check this. Rewrite `devscene-flow-host/README.md` for the planning functions, the step-mode pass-through and format 6.

**Depends on:**

- **Task 8.** `devscene_flow_host.host.planning_functions.FUNCTIONS: Mapping[str, str]` holds the four function names and their step-mode outcome `done`. `PlanningFunctions` is the `FunctionHost` over them, and `commit_round` makes a round's `plan-round` commit.
- **Task 9.** The driver passes `PlanningFunctions` and `NodeSessions` (as the `CallSink`) to GraphScene's run mode, and `planning_hooks.py` is gone.
- **Task 10.** The escalate act commits a capped round through `commit_round`, and a saved `Call` is continued at entry.
- **Task 11.** Step mode passes a pending call through with its `FUNCTIONS` outcome and carries its passages.

**Where this task stops.** The self-adopted graph copy and the repository-wide documents (`docs/`, `ROADMAP.md`, `schemas/README.md`) are Task 13's. The check reads the one shipped graph file, `cli/templates/scripts/flows/task_plan_writing.graph.json`, as `test_core_agreement.py` → `_GRAPH` already does. It is a fixed file, not a tree, so it owes no `treeGuards` entry.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `core_agreement.py`. Add check 11, `function-bound`, after check 10, and list it in the module docstring. Every `vocabulary.functions` name, and every function node's `function`, must be a key of `planning_functions.FUNCTIONS`. The violation for a node is at `nodes.<id>.function`: `function-bound: node '<id>' names function '<name>', which the flow host's function table does not hold`. The violation for a declared name no node uses is at `vocabulary.functions.<name>`: `function-bound: function '<name>' is declared and bound by no node`. Nodes come in key order. The checker imports `FUNCTIONS` from its defining module.
- [ ] `test_core_agreement.py`:
  - The real graph still yields no violation, through the existing case.
  - A planted copy whose function node names `commit_everything` gives exactly the `nodes.<id>.function` violation.
  - A planted copy declaring an unused function gives the `vocabulary.functions.<name>` violation.

  Both texts are hand-written literals.
- [ ] `devscene-flow-host/README.md` → `## The layers`, the `host` row: replace `PlanningHooks` with `PlanningFunctions` (`host/planning_functions.py`), and name `host/calls.py`.
- [ ] `devscene-flow-host/README.md` → `## The planning hooks` becomes `## The planning functions`, written from Tasks 8–11. It carries:
  - a table of function, override, `args` and commits, in the order the graph runs them;
  - that the wrapper's exit `0` and exit `3` are `done`, and that a `CommitPointError` or `RecordError` is `Failed("agent")`, routed to `<escalate>`;
  - that `NodeSessions` records `CallRun` rows and prints nothing for them;
  - the capped round's commit in the escalate act through `commit_round`, the residual;
  - that a saved call is continued at entry;
  - that step mode passes a call through with its `FUNCTIONS` outcome, carrying its passages into the next block and its kept record, so the output is unchanged;
  - check 11.

  `## Differences from flow-walker.sh` → the graph bullet says format 6 where it says format 5.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- `git grep -n 'PlanningHooks\|planning_hooks\|format 5' -- devscene-flow-host/README.md` lists nothing.
