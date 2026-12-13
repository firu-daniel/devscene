### 1. The statistics row copies the Run gates row's STOP / PAUSE handling, and imports its constants from that sibling runner

**File:** `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py` (`_act`) — "if isinstance(exit_, Halt) and exit_.reason == \"stop\":" down to "return \"budget\" if budget else \"pause\"", and its "from devscene_flow_host.host.run_gates_run import (" block.

This branch extracted `host/row_walk.py` as the home of what the runners of single-walk engine rows share. The halt handling was left out of it. `statistics_run.py` → `_act` repeats the two `Halt` arms of `run_gates_run.py` → `_act` step for step:

- `stop` picks `kill_switch` or `stop_file` through `kill_switch_present`, then calls `act_on_exit` with the same ten arguments (`run_gates_run.py` → `_act_on_exit`).
- `pause` / `undelivered` reads `pending_node`, tests `signals.halted_by == "budget"`, formats the next step, calls `write_pause`, narrates `PAUSED_LINE` and returns the kind.

Only the phase literal differs (`"G"` against `"D"`). The copy also makes one row runner import four constants (`ASK_BINDING`, `BUDGET_NEXT_STEP`, `PAUSE_NEXT_STEP`, `UNBOUND_EXIT`) from another row's runner, although none of them belongs to the Run gates row. A later change to how a halt is recorded in one runner will miss the other (`.claude/context/conventions.md` → `### Where a new responsibility goes`, *"Before adding a copy of anything, grep for it."*).

Confirmed by reading both functions; behaviour is correct today.

**Fix:**

1. In `devscene-flow-host/src/devscene_flow_host/host/row_walk.py`, beside `NO_NODE`, add the four constants with their current values, moved out of `run_gates_run.py`:

```python
ASK_BINDING: Final = "<ask>"
PAUSE_NEXT_STEP: Final = "call {node}"
BUDGET_NEXT_STEP: Final = "call {node}; {detail}"
UNBOUND_EXIT: Final = "the walk of '{flow}' ended in {exit}, which this row does not act on"
```

2. In the same module add the shared halt action:

```python
async def act_on_halt(
    halt: Halt,
    *,
    graph: FlowGraph,
    walker: Walker,
    signals: KillSwitchSignals,
    phase: str,
    repo_root: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    observations: Observations,
    narrate: Callable[[str], None],
) -> StopKind:
    if halt.reason == "stop":
        killed = kill_switch_present(main_repo)
        return await act_on_exit(
            PlanningOutcome("kill_switch" if killed else "stop_file"),
            graph=graph,
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            wrapper=commit_wrapper_path(main_repo),
            observations=observations,
            narrate=narrate,
            now=datetime.now(UTC),
        )
    pending = await pending_node(walker)
    budget = halt.reason == "pause" and signals.halted_by == "budget"
    if budget:
        next_step = BUDGET_NEXT_STEP.format(node=pending, detail=signals.time_stop)
    else:
        next_step = PAUSE_NEXT_STEP.format(node=pending)
    await asyncio.to_thread(
        write_pause,
        repo_root,
        state_dir,
        branch,
        phase=phase,
        next_step=next_step,
        now=datetime.now(UTC),
    )
    narrate(PAUSED_LINE.format(branch=branch, phase=phase))
    if halt.reason == "undelivered":
        return "undelivered"
    return "budget" if budget else "pause"
```

   Import what it needs from the defining modules: `Halt` from `graphscene`; `UTC` and `datetime`; `commit_wrapper_path` from `host/commit_points.py`; `Observations` from `host/observations.py`; `PlanningOutcome` from `host/planning_run.py`; `PAUSED_LINE`, `StopKind` and `act_on_exit` from `host/run_exits.py`; `write_pause` from `host/run_records.py`. None of those modules imports `row_walk.py`, so no cycle arises.

3. In both `statistics_run.py` → `_act` and `run_gates_run.py` → `_act`, replace the two `Halt` arms with one, guarded so a `cap` halt still reaches the `UNBOUND_EXIT` fault. In `statistics_run.py`:

```python
    if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
        return await act_on_halt(
            exit_,
            graph=graph,
            walker=walker,
            signals=signals,
            phase=STATISTICS_PAUSE_PHASE,
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            observations=request.observations,
            narrate=request.narrate,
        )
```

   In `run_gates_run.py` pass `phase=RUN_GATES_PAUSE_PHASE` and wrap the result: `RunGatesOutcome(kind, consumed)`. Keep `run_gates_run.py` → `_act_on_exit`, which the `Stop` arm still uses.

4. Import the four constants from `row_walk.py` in both runners, delete them from `run_gates_run.py`, and remove each runner's imports that are no longer used. Leave `setup_run.py` alone: its halt handling and its `UNBOUND_EXIT` text differ.

5. In the `row_walk.py` docstring's *"The rule:"* list, add a bullet for `act_on_halt`; in the two runners' docstrings, point their `Halt` bullets at `host/row_walk.py` → `act_on_halt`. In `devscene-flow-host/README.md` → `## The layers`, add `act_on_halt` to the `host/row_walk.py` names in the `host` row.

6. In `devscene-flow-host/tests/test_row_walk.py` add one case: a standing `PAUSE` halt writes a `PAUSE_PROGRESS.md` naming the given phase and the pending node, and returns `pause`.
