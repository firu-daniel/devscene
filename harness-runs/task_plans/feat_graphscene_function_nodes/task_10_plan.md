### Task 10 — Commit a capped round before its park and continue a saved call

**Goal:** Close the two run-mode gaps the function nodes open in the planning driver's exit and entry acts:

- When the plan loop hits its cap, the round that hit it is still committed as `plan-round` before the escalation park. The `plan_round` after-hook did this until Task 9. This is the maintainer's chosen residual, recorded in the story index's `## Context`.
- A walk saved at a pending `Call` is continued at the next drive instead of rebuilt. The convergence entry starts at the commit chain, not at the terminal.

**Depends on:**

- **Task 8.** `devscene_flow_host.host.planning_functions.commit_round(wrapper: Path, repo_root: Path, state_dir: str, branch: str, round_number: int) -> None` makes one `plan-round` commit and clears the kept revision findings. A `CommitPointError` propagates.
- **Task 9.** The driver runs the format-6 graph through `PlanningFunctions`, and `planning_hooks.py` is gone.
- **Task 7's graph.**
  - `plan_round` `FAIL` keeps `increment: iteration` and its `onCap` → `<escalate>`, reason `cap`. That `Stop` is taken at `plan_round`, whose `passed` carries the round's `RoundPassage`.
  - `commit_ui_test_plan` is an entry, the head of the chain `commit_ui_test_plan` → `commit_task_plan` → `flip_p3` → `convergence`.

**Where this task stops.** Step mode is Task 11's. A walk saved at walk-state version 2 is still refused on read: that residual is stated in the story index and is not handled here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`
- `devscene-flow-host/tests/test_run_exits.py`, `devscene-flow-host/tests/test_planning_entry.py`

**Work:**

- [ ] `run_exits.py` → `_escalate`. For a `Stop` whose `reason` is `cap` and whose `passed` carries a `RoundPassage`, call `commit_round(self._wrapper, self._repo_root, self._state_dir, self._branch, <the last RoundPassage's number>)` before writing the park. This is the commit, not the partial one. A `Stop` holding gates keeps its partial commit as today. Update the module docstring:
  - in *"The rule:"*, the capped round's commit and that it is the named residual for the commit-node branch;
  - in *"Deliberately not covered"*, that the convergence commits and the `P3` flip are the graph's function nodes, run by `PlanningFunctions`, no longer the `commit_convergence` hook.
- [ ] `planning_entry.py` → `decide_planning_entry`. A saved `Call` is continued with `ContinueWalk(None, ())`, unconditionally: a call checks before it acts, so continuing it is always safe, and it takes no answered pairs. `_start_entry`'s `P1` `x` / `P2` resolved case returns a new `CONVERGENCE_COMMITS_ENTRY: Final = "commit_ui_test_plan"` instead of `CONVERGENCE_ENTRY`. Keep `CONVERGENCE_ENTRY` where the module or its importers still name it. Update the docstring's rule list.
- [ ] `test_run_exits.py`. The cap is planted with a `Stop(binding="<escalate>", node="plan_round", reason="cap", …)` carrying `RoundPassage("plan_round", 4, "fail")`.
  - The fake wrapper sees `--artifact plan-round --round 4` before the park file is written: assert the order through the wrapper log and the park file's presence at the call.
  - An `error` escalation at a function node (`agent=None`) writes a park whose session section names the node and the call's `Failed` reason from `NodeSessions.launch_result`.
- [ ] `test_planning_entry.py`, against the shipped graph:
  - a saved `Call` at `commit_round_fail` is `ContinueWalk(None, ())`;
  - `P1` `x` with `P2` `[-]` and `P3` `[ ]` starts at `commit_ui_test_plan`;
  - all three resolved is still `PlanningDone`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_exits.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_entry.py` each pass.
- The capped round's commit comes from the same `commit_round` the `commit_plan_round` function uses: `run_exits.py` spells no `"plan-round"` literal of its own.
