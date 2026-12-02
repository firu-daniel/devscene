### 1. A function-node park saved after `P3` is ticked is dropped as planning done

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` (`decide_planning_entry`) — "if _resolved(marks.p1) and _resolved(marks.p2) and _resolved(marks.p3):"
**Class:** Wrong behaviour
**Failure:** If the planning driver drives a branch whose saved walk is an `Interrupt` at `push_task_plan` (a `push_held` or `error` park taken after `commit_task_plan --flip P3` landed), then `decide_planning_entry` returns `PlanningDone()`, `run_planning` returns `kind="done"`, and the run hands off with the task-plan commit unpushed and no park left.

**Problem.** `decide_planning_entry` returns `PlanningDone()` as its very first step, as soon as `P1`, `P2` and `P3` are all resolved, before it reads the saved walk. On this branch the `P3` tick rides the `commit_task_plan` commit (`--flip P3`), so by the time `push_task_plan` runs, the ledger already says planning is done. Two parks saved from then on are lost:

- a `push_held` (or `error`) park at `push_task_plan`. The next drive's `prepare_drive` (`host/drive_start.py`) only narrates `publish: push held — …` and continues, since "the walk's own push node parks on it". `decide_planning_entry` then answers `PlanningDone`, so that push node never runs again. The commits stay local and no park is left.
- a `landed_wrong` park at `commit_task_plan` whose commit still carried the `P3` tick. It is lost the same way.

Planning commits never touch `.github/workflows/` today, so the `push_held` case is latent in planning. The unit loop's commit and push nodes will reuse this shape, though. The task prompt's decided rule (`harness-runs/task_prompts/feat_commit_push_tick_task_prompt.md`, the **#508's failed-call resume is kept** bullet) says every park this branch adds "park[s] at their own node and resume[s] there". The ledger's "all resolved" check must not overrule that.

**Fix.**

1. In `decide_planning_entry`, read the saved step **before** the `P1`–`P3` check. When all three are resolved and the saved action is an `Interrupt` whose node is a `FunctionNode` of the graph and whose `resume` is that same node, return `ContinueWalk(action.resume_outcome, ())`. This continues the walk at the parked node, so `continue_run` re-runs that call. It applies whether or not the park is answered, and whatever `discard_walk` says: the work is already committed, only that node's own effect is outstanding, and every planning function checks before it acts (`host/planning_functions.py`, "safe to run again"). A held push that is still held re-parks. A hand-pushed commit finds nothing to send and continues to `convergence`. In every other case with all three resolved, the answer stays `PlanningDone()`, including a saved `Call`, which `test_a_saved_call_with_p1_p2_and_p3_resolved_is_planning_done` pins and which this finding does not change. With `P1`–`P3` not all resolved, the existing order is unchanged, including the unanswered-park fall-through that `test_an_unanswered_interrupt_at_a_function_node_lets_the_ledger_decide` pins.

   A sketch of the shape. The helper name is the implementer's to choose:

   ```python
   marks = read_planning_marks(repo_root, state_dir, branch)
   saved = current_step(walker, repo_root, branch)
   if _resolved(marks.p1) and _resolved(marks.p2) and _resolved(marks.p3):
       parked = saved.action
       if (
           isinstance(parked, Interrupt)
           and isinstance(graph.nodes.get(parked.node), FunctionNode)
           and parked.resume == parked.node
       ):
           return ContinueWalk(parked.resume_outcome, ())
       return PlanningDone()
   ```

   Keep the later `saved = current_step(...)` read single. Move it up rather than reading the walk twice.

2. Update the module docstring's first rule bullet ("`P1`, `P2` and `P3` all resolved (`x` or `-`) is `PlanningDone`") to state the new exception. Update the same item 1 in `devscene-flow-host/README.md` → `## Where a planning walk enters`.

3. Add cases to `devscene-flow-host/tests/test_planning_entry.py`, each driving the real `Walker` as the file's other cases do, with literal expectations:
   - **The park the user asked for:** `_plant(tmp_path, p1="x", p2="x", p3="x")`, `walker.start("commit_task_plan")`, `walker.next("committed", "commit_task_plan")` (a `Call` at `push_task_plan`), `walker.next("push_held", "push_task_plan")` (an `Interrupt` resuming at `push_task_plan`), then plant the answered pair raised by `push_task_plan (script-driven planning)`. Assert that `_decide(...) == ContinueWalk("answered", ())`, and that `walker.next("answered")` is a `Call` whose `node` is `push_task_plan`. That shows the next drive resumes there.
   - The same park with no answered pair also gives `ContinueWalk("answered", ())`, not `PlanningDone()`.
   - A `landed_wrong` park at `commit_task_plan` with `P3` `x` gives `ContinueWalk("answered", ())`, and the resumed step is a `Call` at `commit_task_plan`.
   - The same push park with `discard_walk=True` still gives `ContinueWalk("answered", ())`.

   Extend the file's header docstring ("planning done when `P1`–`P3` are resolved; …") to state the exception. Run only this edited test file, through the layer's single-file command.
