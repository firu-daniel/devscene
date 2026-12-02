### 3. Check 14 `function-park-resumes` stays silent when a park outcome is rebound to a stop

**File:** `devscene-flow-host/tests/core_agreement.py` (`_function_park_violations`) — "if not isinstance(graph.vocabulary.bindings.get(edge.binding), InterruptBinding):" (the `continue` that skips every non-interrupt edge); and `devscene-flow-host/tests/test_core_agreement.py` (`test_a_function_outcome_bound_to_a_stop_is_no_park`)

**Problem.** Check 14 only inspects outcomes that are already bound to an interrupt. It skips any outcome that routes to a node or binds to a non-interrupt binding, and it never notices one that is missing. `test_a_function_outcome_bound_to_a_stop_is_no_park` asserts that rebinding `push_task_plan`'s `push_held` to `<escalate>` passes with no violation.

The decided rule in the task prompt (`harness-runs/task_prompts/feat_commit_push_tick_task_prompt.md`, the **#508's failed-call resume is kept** bullet) is that a commit node's `landed_wrong` and a push node's `push_held` each "park at their own node and resume there … never through a stop that ends the walk". Moving `push_held` or `landed_wrong` to `<escalate>`, to another stop, or to a plain node is exactly the regression that rule guards, and the check lets it through.

A commit node's **failure** (`error`) rebound to a stop is already caught by check 12. `test_a_failure_bound_to_a_stop_is_found` pins it ("binds 'error' to '<escalate>', which is not an interrupt binding"), so that part of the observation needs no change.

**Fix.**

1. In `core_agreement.py`, make check 14 also require the park outcome a planning commit or push node owes. Key it on the node's `function`, importing the names from `devscene_flow_host.host.planning_functions` rather than retyping them (`COMMIT_PLAN_ROUND`, `FLIP_LEDGER`, `COMMIT_UI_TEST_PLAN`, `COMMIT_TASK_PLAN`, `PUSH_BRANCH`, `LANDED_WRONG_OUTCOME`, `PUSH_HELD_OUTCOME`):
   - a function node whose `function` is one of the four commit functions owes `landed_wrong`;
   - a function node whose `function` is `push_branch` owes `push_held`.

   For each owed outcome, mirror check 12's three-way report, with the same wording shape. Report at `nodes.<id>.outcomes` when the outcome is missing, otherwise at `nodes.<id>.outcomes.<outcome>`:
   - missing: `function-park-resumes: function node '<id>' declares no '<outcome>' outcome`;
   - a `to` edge: `function-park-resumes: node '<id>' routes '<outcome>' to a node, not to an interrupt binding`;
   - a binding that is not an interrupt: `function-park-resumes: node '<id>' binds '<outcome>' to '<binding>', which is not an interrupt binding`;
   - an interrupt resuming elsewhere: the existing message, unchanged.

   Keep the existing rule as well: any other outcome bound to an interrupt resumes at the node itself. `FAILURE_OUTCOME` stays check 12's alone. Leave `branch_gone` → `<escalate>` alone: it is not a park outcome, and the task prompt routes it to a stop on purpose.

2. Update check 14's entry in the module docstring (`- 14 \`function-park-resumes\`: …`) and the `**Check 14.**` paragraph in `devscene-flow-host/README.md` → `## The planning functions` to state the owed outcomes.

3. In `devscene-flow-host/tests/test_core_agreement.py`:
   - Replace `test_a_function_outcome_bound_to_a_stop_is_no_park` with a case asserting that rebinding `push_task_plan`'s `push_held` to `{"binding": "<escalate>", "reason": "branch_gone"}` gives exactly the `binds 'push_held' to '<escalate>'` violation at `nodes.push_task_plan.outcomes.push_held`.
   - Add one case each for `landed_wrong` on a commit node bound to `<escalate>`, `landed_wrong` routed `{"to": "convergence"}`, and `push_held` deleted from a push node. Each asserts its one literal violation.
   - Keep the real-graph case passing with no violation. The shipped graph already routes every one of these outcomes to `<ask>` at the node itself.
   - Update the file's header docstring where it describes check 14.

   Run only this edited test file, through the layer's single-file command.
