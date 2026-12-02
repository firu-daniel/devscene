### 1. An unanswered function-node park saved after `P3` is re-run as if answered

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` (`decide_planning_entry`) — "if _resolved(marks.p1) and _resolved(marks.p2) and _resolved(marks.p3):"
**Class:** Wrong behaviour
**Failure:** If the planning driver drives a branch whose saved walk is an unanswered `landed_wrong` `Interrupt` at `commit_task_plan` with `P1`–`P3` resolved, then `decide_planning_entry` returns `ContinueWalk("answered", ())`, `continue_run` re-runs `commit_task_plan`, the wrapper exits `3` (nothing to commit), `landed_wrong_reason` returns `None` for that exit, the node reads `committed`, and the walk goes on through `push_task_plan` to `convergence` with the park still unanswered.

**Problem.** Round 1 (`harness-runs/user_reviews/feat_commit_push_tick_fix_plan/finding_1.md`) made the all-resolved branch of `decide_planning_entry` continue a saved `Interrupt` at a `FunctionNode` resuming at itself "answered or not". The unanswered half is wrong. A park is left only by its answer. A drive that starts while such a park is still open (a manual resume, a restart, anything other than the watcher resuming on an answer) re-runs the parked call as if it were answered:

- `push_held` at `push_task_plan`: harmless. The push is held again and parks again.
- `landed_wrong` at `commit_task_plan`: not harmless. The re-run finds nothing to commit (exit `3`). `commit_points.landed_wrong_reason` returns `None` at once for a result whose `committed` is `False`, so `planning_functions._commit_outcome` gives `Completed(COMMITTED_OUTCOME)`. The walk moves on and skips the human look at `commit_sha:` that the park exists to force.

It is also inconsistent with the rule before `P3`. There, the not-all-resolved branch continues a function-node park only when `answered_function_interrupt(graph, action, answered)` holds. `test_an_unanswered_interrupt_at_a_function_node_lets_the_ledger_decide` pins that.

The driver has no "still parked" outcome today. `PlanningEntry` is `PlanningDone | ContinueWalk | StartWalk`, and `PlanningKind` (`host/planning_run.py`) is `done`, `kill_switch`, `stop_file` and `run`. The command's `park` stop (`commands/planning_driver.py` → `STOP_WORDS`, `stopped: park`, exit `3`) is what the watcher reads as "classify from the park on disk". `docs/watcher.md` states that the watcher classifies a run as `parked` from an open `question_<n>.md` alone, so a drive that writes no new park and answers `park` leaves the existing open park as the run's state.

**Fix.** After `P3`, an answered function-node park resumes at its node, as round 1 made it. An unanswered one is neither re-run nor dropped as planning done: the drive runs no node and stops as parked. Nothing changes before `P3`.

1. **`host/planning_entry.py`.** Add an entry variant and use it in the all-resolved branch:

   ```python
   @dataclass(frozen=True)
   class StillParked:
       """An unanswered park at a function node, saved with `P1`–`P3` resolved: no node is run
       and the open park stands."""

       node: str


   PlanningEntry: TypeAlias = PlanningDone | StillParked | ContinueWalk | StartWalk
   ```

   ```python
   if _resolved(marks.p1) and _resolved(marks.p2) and _resolved(marks.p3):
       parked = saved.action
       if (
           isinstance(parked, Interrupt)
           and isinstance(graph.nodes.get(parked.node), FunctionNode)
           and parked.resume == parked.node
       ):
           answered = read_answered_pairs(repo_root, state_dir, branch)
           if answered_function_interrupt(graph, parked, answered):
               return ContinueWalk(parked.resume_outcome, ())
           return StillParked(parked.node)
       return PlanningDone()
   ```

   Reuse `answered_function_interrupt` as it stands, the same check the not-all-resolved branch uses. Leave its "any answered pair naming the node counts" scope (`host/call_failures.py`, *"Deliberately not covered"*) unchanged. `discard_walk` stays irrelevant here: an answered park is continued whatever it says, as round 1 made it, and an unanswered one runs nothing. Rewrite the docstring's first rule bullet. In place of "answered or not and whatever `discard_walk` says … re-running the call is safe", it states: continued with its `resume_outcome` and no pairs only when `answered_function_interrupt` holds, whatever `discard_walk` says; unanswered, it is `StillParked` naming the node, and nothing is re-run.

2. **`host/planning_run.py`.** Add `"parked"` to `PlanningKind`. Right after the `PlanningDone` check in `run_planning`, add `if isinstance(entry, StillParked): return PlanningOutcome("parked", pending_nodes=(entry.node,))`. It runs no executor and builds no sessions. Add the clause to the module docstring's `decide_planning_entry` bullet: "`StillParked` is `kind="parked"` with the node as `pending_nodes`".

3. **`host/run_exits.py`.** In `_Actor.act` (the method opening `if outcome.kind == "done":`), handle `"parked"` before reading `outcome.exit`. Narrate one line and return `"park"`. Write no question file and no observation, because the open park from the drive that took it is the run's state. Add the constant beside `PARKED_LINE`:

   ```python
   STILL_PARKED_LINE: Final = "PARKED: {branch} — the park at {nodes} is still unanswered; no node ran"
   ```

   `nodes` is `", ".join(outcome.pending_nodes)`. Add a rule bullet to the module docstring: "`parked` is `park`: it narrates `STILL_PARKED_LINE` and writes no park, since the unanswered one still stands."

4. **`devscene-flow-host/README.md`.** Make these edits:
   - In `## Where a planning walk enters`, rewrite item 1 to match step 1: an answered park is `ContinueWalk`, and an unanswered one is `StillParked`. Drop "answered or not". Keep the explanation of why the `P3` tick makes such a park possible.
   - In the paragraph after the list ("`run_planning` … runs `start_run` for a `StartWalk` and `continue_run` for a `ContinueWalk`"), add that a `StillParked` runs neither and is `kind="parked"`, which `act_on_exit` answers as `park`.
   - In the `host` row of the layers table, add `StillParked` to the `host/planning_entry.py` list beside `PlanningDone`.

5. **Tests**, each with literal expectations written from this rule:
   - `devscene-flow-host/tests/test_planning_entry.py`:
     - Rename `test_an_unanswered_push_park_after_p3_is_continued_not_planning_done` to `test_an_unanswered_push_park_after_p3_stays_parked`, asserting `_decide(walker, tmp_path) == StillParked("push_task_plan")`.
     - In `test_a_landed_wrong_park_carrying_p3_resumes_at_commit_task_plan`, plant `_pair(tmp_path, 1, "commit_task_plan (script-driven planning)")` before deciding. It then asserts the answered case as it does now.
     - Add `test_an_unanswered_landed_wrong_park_after_p3_stays_parked`: the same walk, with no pair, gives `StillParked("commit_task_plan")`.
     - In `test_discard_walk_keeps_a_push_park_after_p3`, plant `_pair(tmp_path, 1, "push_task_plan (script-driven planning)")` so it keeps asserting `ContinueWalk("answered", ())` for an answered park.
     - Add `test_discard_walk_leaves_an_unanswered_push_park_after_p3_parked`, asserting `StillParked("push_task_plan")` with `discard_walk=True`.
     - Rewrite the header docstring's "answered or not and with or without `discard_walk`" clause to: continued when answered, with or without `discard_walk`, and still parked when not.
     - Leave `test_an_unanswered_interrupt_at_a_function_node_lets_the_ledger_decide` unchanged.
   - `devscene-flow-host/tests/test_planning_run.py`: add `test_an_unanswered_held_push_after_p3_stays_parked_and_runs_no_node`, modelled on `test_a_held_push_parks_at_its_node_and_the_answer_resumes_there_with_no_restore`:
     - Set up with `_plant_repo(root, qa=True)` and `_plant_wrapper(root, hold_after="task-plan")`.
     - The first `_run` exits on an `Interrupt` at `push_task_plan` resuming there, and `_act(first, request, root) == "park"`.
     - Run a second `_run` with no answer written. Assert that its outcome is `PlanningOutcome("parked", pending_nodes=("push_task_plan",))` and that `_wrapper_calls(root)` and `_agent_calls(tmp_path)` are unchanged from after the first drive.
     - Assert that `_act(second, request, root) == "park"` and that no `question_2.md` exists.
   - `devscene-flow-host/tests/test_run_exits.py`: add `test_parked_narrates_the_open_park_and_writes_none`. It asserts `run.act(None, kind="parked", pending_nodes=("push_task_plan",)) == "park"`, `run.narrated == ["PARKED: feat_x — the park at push_task_plan is still unanswered; no node ran"]`, `run.calls() == []`, and that no `question_1.md` exists under `state/clarifications/feat_x/`.

   Run only these three edited test files, each through the layer's single-file command.
