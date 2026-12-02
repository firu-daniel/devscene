### 1. A `branch_gone` escalation at a push node is raised by `plan_round`, so its answer restarts the plan writer after `P1` converged

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` (`_escalate`) — "stop.agent or PLAN_ROUND_RAISER,"
**Class:** Broken contract
**Failure:** If a push node (`push_round_pass`, `push_ui_test_plan` or `push_p2_no_ui`) returns `branch_gone` and the operator answers the escalation park, then the next drive's `decide_planning_entry` keeps that answer as a writer pair and starts the walk at `plan_writer` with it as a revision, even though `P1` is `[x]`.

This branch adds the first `<escalate>` edges on function nodes: each `push_*` node routes `branch_gone` to `<escalate>` with reason `branch_gone` (`cli/templates/scripts/flows/task_plan_writing.graph.json`). GraphScene builds that `Stop` with the node's `agent`, which is `None` for a `FunctionNode` (`graphscene/src/graphscene/engine/transitions.py`, the `Stop(` built from `agent=agent`). `_escalate` then parks it as `stop.agent or PLAN_ROUND_RAISER`, so the clarification reads `Raised by: plan_round (script-driven planning)`.

On the next drive:

1. `host/planning_entry.py` → `_writer_pairs` drops an answered pair only when its origin is `Phase G`, the screen, or a `FunctionNode` (`host/call_failures.py` → `function_origin`, which takes the text before the first space). `plan_round` is a `RoundNode`, so the pair is kept as a writer pair.
2. The saved step is the `Stop`, so nothing is continued. `_start_entry` returns `PLAN_WRITER_ENTRY` whenever `pairs` is non-empty, before it ever looks at `P1`.

The plan writer is dispatched with a push failure as its ruling, and the converged plan goes back through review rounds. This breaks the lessons-ledger rule *"A failed deterministic step … parks so that answering it re-runs that step alone, with the park raised by that step and never fed to an agent as a ruling"* (`harness-runs/lessons.md` → `## Unattended control loops`). No test covers this path: `branch_gone` appears only in `devscene-flow-host/tests/test_planning_functions.py` and `devscene-flow-host/tests/test_core_agreement.py`, and neither runs `act_on_exit` or the entry decision on it.

_Confirmed by reading `run_exits.py` → `_escalate`, `transitions.py` → the `Stop(` construction, `call_failures.py` → `function_origin` and `planning_entry.py` → `_writer_pairs` / `_start_entry`. No probe was run._

**Fix:** raise a function node's escalation by the node itself, as `function_failure_park` does for that node's own parks. In `_escalate`, replace the `stop.agent or PLAN_ROUND_RAISER` argument with a raiser computed first:

```python
raiser = stop.agent
if raiser is None:
    raiser = (
        stop.node
        if isinstance(self._graph.nodes.get(stop.node), FunctionNode)
        else PLAN_ROUND_RAISER
    )
...
await self._park(
    raiser,
    ESCALATION_TITLE.format(node=stop.node, reason=stop.reason),
    body,
)
```

`FunctionNode` is already imported from `graphscene` in this module. `function_origin` then names the push node, `_writer_pairs` drops the pair, and the entry is rebuilt from the ledger. Add one sentence to the module docstring's rule list: "A `Stop` at a `FunctionNode` is raised by that node, so its answered pair is never a writer pair."

Then add a case to `devscene-flow-host/tests/test_run_exits.py`: a `Stop` with `node="push_round_pass"`, `agent=None` and `reason="branch_gone"` writes a park whose `Raised by:` line opens with `push_round_pass`. Add one to `devscene-flow-host/tests/test_planning_entry.py` too: with `P1` `[x]` and `P2` `[ ]`, an answered pair raised by `push_round_pass (script-driven planning)` gives `StartWalk` at `ui_writer` with no pairs, not `plan_writer`. Run each of those two files on its own: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_exits.py`, then the same command with `tests/test_planning_entry.py`.
