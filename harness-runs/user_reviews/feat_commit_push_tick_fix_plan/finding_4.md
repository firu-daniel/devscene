### 4. A refused push parks behind an `<ask>` that cannot be resumed as its text says

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` (`PlanningFunctions._push_branch`) — "return Failed(\"agent\", pushed.line)" (the last line of `_push_branch`, after `if pushed.kind == "gone":`)

**Best effort.** Per the user's instruction, apply this fix only if it regresses nothing else. If every fix you find breaks another behaviour or an existing test you cannot reconcile, leave the code as it is and say why in your return, naming the behaviour or test that broke.

**Problem.** A push the guard refuses because of the commits to send (`push_points.push_branch` → kind `refused`, e.g. `push-branch.sh: refusing to push: could not scan the commits to send for a credential`) becomes `Failed("agent", <line>)`. The planning graph routes that, as the failure outcome `error`, to an `<ask>` park at the push node. The park's body is `call_failures.FAILURE_BODY`, which says "Answering re-runs `{node}` once its cause is fixed".

That cannot happen as written. On the next drive, `prepare_drive` (`host/drive_start.py`) raises `PushPointError("publish: refused: …")` on `refused` before the kept walk is reached. The commit also stays in the send set, so a re-run would refuse again. The guard's refusal record already makes the watcher fail the run, so the park only misleads.

The task prompt's lead (`harness-runs/task_prompts/feat_commit_push_tick_task_prompt.md`, the **The push node** bullet) has this result failing the run: "`refusing to push` / `— nothing to push` → `Failed("agent")` → the run fails as today". Its **The credential scan is not pre-checked and never parks** bullet says the same.

**Fix.** End the run on a push node's `refused` instead of parking. Do it the way the drive start's publish already does, so the two cannot disagree:

1. In `_push_branch`, replace the final `return Failed("agent", pushed.line)` with `raise PushPointError(f"push: refused: {pushed.line}")`, importing `PushPointError` from `devscene_flow_host.host.push_points`. This uses the module's existing "any other exception … propagates" route. `PushPointError` is a `CommitPointError`, which `commands/planning_driver.py` turns into its fault exit `2`. The watcher's `planning_driver_run` maps any non-zero status other than `3` to a failed run. No park is written, so there is no "Answering re-runs" text for this case. Leave `pushed`, `failed`, `held` and `gone` exactly as they are. The graph needs no change: the push node's `error` edge stays `<ask>` at itself for every other `Failed` result, as check 12 requires.

2. Update the module docstring's `push_branch` bullet ("`refused` is `Failed("agent", <line>)`") and the "A `Failed` result routes the node to `<ask>`" bullet. Update the `push_branch` row of the table in `devscene-flow-host/README.md` → `## The planning functions` ("`refused` is `Failed("agent", <line>)`") to say that `refused` raises `PushPointError`, a driver fault that fails the run, as the drive start's publish does.

3. In `devscene-flow-host/tests/test_planning_functions.py`, change `test_a_refused_push_fails_as_the_agent_with_the_line` to assert that the call raises `PushPointError` with the message `push: refused: push-branch.sh: refusing to push: could not scan the commits to send for a credential`, and rename it to match (e.g. `test_a_refused_push_raises_and_fails_the_run`). Run only this edited test file, through the layer's single-file command.

Before settling on step 1, confirm from GraphScene's run mode or an existing test in this package that an exception raised by a `FunctionHost` call propagates out of `start_run` / `continue_run` unchanged, as the module docstring states. If it does not, use the fallback route instead:
   - add a dedicated outcome, `push_refused`, to `vocabulary.outcomes`;
   - return `Completed("push_refused", pushed.line)`;
   - route `push_refused` on all five push nodes to `{"binding": "<escalate>", "reason": "error"}` in both `cli/templates/scripts/flows/task_plan_writing.graph.json` and its byte-identical copy `scripts/flows/task_plan_writing.graph.json`.

   That is a stop that ends the walk, and its escalation park says the walk "routes nowhere past it" rather than offering a re-run.

**Deviations from plan:** Step 1 as written left the call failing: `PlanningFunctions.run` catches `(CommitPointError, RecordError)` and returns `Failed("agent", …)`, and `PushPointError` subclasses `CommitPointError`, so the raise was turned back into the park (`tests/test_planning_functions.py` failed with `DID NOT RAISE PushPointError`). Added `except PushPointError: raise` ahead of that clause in `run`, plus one docstring line saying a `PushPointError` is never turned into a `Failed`. `push_points.py` raises no `PushPointError` of its own, so only the refused push takes this route. Before step 1 was chosen, propagation out of `start_run` / `continue_run` was confirmed from `graphscene/src/graphscene/engine/run_loop.py` ("an exception out of `Executor.run` or `FunctionHost.run` propagate unchanged") and `set_execution.py` (`except BaseException: … raise`). The fallback route was not needed.
