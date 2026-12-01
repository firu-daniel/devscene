### Task 8 — Add the planning function table and `PlanningFunctions`

**Goal:** Give the flow host GraphScene's `FunctionHost` for the planning graph, in a new module `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py`. It holds the function table `FUNCTIONS` and `PlanningFunctions`, whose four functions make exactly the wrapper calls today's `PlanningHooks` makes. It also holds `commit_round`, the one callable that makes a round's `plan-round` commit, so Task 10's escalate act reuses it rather than restating it.

**Depends on:**

- **Task 6.** GraphScene's public surface exports:
  - `FunctionHost` (`provides(function: str) -> bool`, `async run(call: Call) -> NodeResult`);
  - `Call(node, function, args: Mapping[str, str], counters, closed_round, passed)`, where `args` is `{}` when the node declares none;
  - `Completed(outcome, detail=None)` and `Failed(failure, reason)`.

  The contract a callable keeps is one effect, check before act, repeatable, and cancellable (re-raise `CancelledError`). `agent` means the step's own reported failure and is never retried. `undelivered` is never returned.
- **Task 7.** The shipped graph names these functions:
  - `commit_plan_round` at `commit_round_pass` and `commit_round_fail`, whose `Call.passed` carries the round's `RoundPassage`;
  - `flip_ledger` at `flip_p1`, `flip_p2`, `flip_p2_no_ui` and `flip_p3`, with `args.entry` `P1`, `P2` or `P3`;
  - `commit_ui_test_plan` and `commit_task_plan`.

  Each node declares the outcomes `done` and `error`.

**Where this layer stops.** This task builds the host and the table and wires nothing. These come after it:

- **Task 9:** passing `PlanningFunctions` to `start_run` / `continue_run`, recording `CallRun` rows and retiring `planning_hooks.py`.
- **Task 10:** the escalate act's capped-round commit, through `commit_round`.
- **Task 11:** step mode's use of `FUNCTIONS`.
- **Task 12:** the binding check over the shipped graph.

`planning_hooks.py` stays in place and untouched until Task 9.

**Interface this task produces:**

```python
DONE_OUTCOME: Final = "done"
COMMIT_PLAN_ROUND: Final = "commit_plan_round"
FLIP_LEDGER: Final = "flip_ledger"
COMMIT_UI_TEST_PLAN: Final = "commit_ui_test_plan"
COMMIT_TASK_PLAN: Final = "commit_task_plan"
ENTRY_ARG: Final = "entry"
FUNCTIONS: Final[Mapping[str, str]]   # function name -> its step-mode outcome; every value DONE_OUTCOME
UI_TEST_SLOT: Final = "ui_test"; UI_TEST_INDEX_PATH: Final = "ui_test_index"   # moved here from planning_hooks.py

async def commit_round(wrapper: Path, repo_root: Path, state_dir: str, branch: str, round_number: int) -> None
class PlanningFunctions:
    def __init__(self, graph: FlowGraph, *, repo_root: Path, state_dir: str, branch: str, commit_wrapper: Path) -> None
    last_round: int | None
    def provides(self, function: str) -> bool
    async def run(self, call: Call) -> NodeResult
```

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` (new)
- `devscene-flow-host/tests/test_planning_functions.py` (new)

**Work:**

- [ ] Module and table. Write the module docstring with *"The rule:"* and *"Deliberately not covered"*.
  - It names the overrides each function reproduces, as `planning_hooks.py`'s docstring does: Override 6 is `commit_plan_round`; Override 5's flips are `flip_ledger`; Overrides 3 and 4 are `commit_ui_test_plan` and `commit_task_plan`; the `P3` flip is `flip_ledger` with `P3`.
  - The constants are as in the interface. `FUNCTIONS` is a `MappingProxyType` mapping each of the four names to `DONE_OUTCOME`.
  - `provides(function)` is `function in FUNCTIONS`.
  - The wrapper is the one the caller passes, `commit_wrapper_path(main_repo)`'s main-checkout path, and the module resolves no script or path from the run copy's configuration.
- [ ] `commit_round(...)`: one `commit_artifact(wrapper, repo_root, "plan-round", round_number=round_number)`, then `clear_revision_findings(repo_root, state_dir, branch)` in a worker thread. This is what `planning_run._DrivenHooks` does after `commit_plan_round` today. A `CommitPointError` propagates.
- [ ] `PlanningFunctions.run(call)`, by `call.function`:
  - `commit_plan_round`: the last `RoundPassage` in `call.passed` gives the number. It calls `commit_round` and sets `last_round` to that number. A call with no `RoundPassage` is `Failed("agent", "commit_plan_round at '<node>' carries no closed round")`.
  - `flip_ledger`: `call.args[ENTRY_ARG]` must be in `PLANNING_ENTRIES`, else `Failed("agent", "flip_ledger at '<node>' names no planning entry")`. It runs `flip_ledger_entry` in a worker thread, then `commit_artifact(…, "ledger-flip", entry=entry)` even when the flip changed nothing, as the hook does.
  - `commit_ui_test_plan`: when the ledger's `P2` is `x` (`read_planning_marks`) and the rendered `UI_TEST_INDEX_PATH` exists under `repo_root`, it makes `commit_artifact(…, "ui-test-plan")`; otherwise it does nothing.
  - `commit_task_plan`: `commit_artifact(…, "task-plan")`.
  - An unknown function raises `LookupError`.
- [ ] Results. A function that completed, committed or not (wrapper exit `0` or `3`), returns `Completed(DONE_OUTCOME)`. A `CommitPointError` or a `RecordError` is caught and returned as `Failed("agent", str(error))`, so it routes to `<escalate>`, as the story index's `## Context` explains. Any other exception propagates as a defect, `OSError` included. `CancelledError` re-raises after `commit_artifact` kills its child, as it already does.
- [ ] `test_planning_functions.py`, with the docstring *"The rule this file exists to enforce"*. A fake wrapper script is planted under `tmp_path`, recording its argv and exiting as the case sets, and a ledger is planted. The suite drives `run` with `asyncio.run`. One case each:
  - `commit_plan_round` commits `plan-round --round <n>` from the passage, sets `last_round` and clears the kept revision findings;
  - a call with no passage is `Failed("agent", …)` with its exact text;
  - `flip_ledger` `P1` flips the line, then commits `ledger-flip --entry P1`;
  - a second flip commits again and the wrapper's exit `3` is `Completed("done")`;
  - `commit_ui_test_plan` commits only with `P2` `x` and the index on disk;
  - `commit_task_plan` commits `task-plan`;
  - a wrapper exit `1` is `Failed("agent", "commit-on-branch.sh --artifact <kind> exited 1: <cause>")`;
  - a missing ledger is `Failed("agent", <RecordError message>)`;
  - `provides` answers the four names and refuses another.

  Every argv is asserted as the literal `bash <wrapper> --repo <worktree> --artifact <kind> [--round <n>] [--entry <id>] --push`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_functions.py` passes.
- `planning_functions.py` imports GraphScene only as `from graphscene import …`. It spells no wrapper argv itself: every commit goes through `commit_points.commit_artifact`.

**Deviations from plan:**

- `UI_TEST_SLOT` and `UI_TEST_INDEX_PATH` are defined in `planning_functions.py` but not yet removed from `planning_hooks.py`. The plan says they "moved here", but it also says `planning_hooks.py` "stays in place and untouched until Task 9". `host/run_exits.py` and `host/planning_entry.py` still import both names from `planning_hooks.py`, so Task 9 repoints those imports when it retires that module.
- Added one case the plan did not list: `flip_ledger` whose `entry` is not a planning entry, which pins the exact `Failed("agent", "flip_ledger at '<node>' names no planning entry")` text the Work section specifies.
