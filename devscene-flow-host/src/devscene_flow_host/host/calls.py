"""Step mode's pass-through of a pending `Call`: the session-driven walk records each function's
step-mode outcome without running it.

The rule:
- `step_mode_outcome` is the call's function's outcome in `FUNCTIONS`; a function the table
  lacks raises `LookupError` naming the function and the node.
- `pass_calls` records that outcome at every `Call` the walk reaches, in order, until the walk
  returns any other step, and returns that step with every passed call's `passed`, in order. A
  `Refused` from `Walker.next` is returned as it is, with the passages carried so far.
- The caller holds the locks; this module takes none, and imports neither `round_gates` nor
  `re_entry`.

Deliberately not covered:
- Running a function: the run-mode driver's, through `PlanningFunctions`; step mode never runs
  one, so the session makes those commits itself or not at all.
- Writing the carried passages anywhere, and rendering them: the callers' and the `commands`
  layer's.
"""

from graphscene import Call, Passage, Step, Walker

from devscene_flow_host.host.planning_functions import FUNCTIONS


def step_mode_outcome(call: Call) -> str:
    outcome = FUNCTIONS.get(call.function)
    if outcome is None:
        raise LookupError(
            f"the walk is at function '{call.function}' at node '{call.node}', which the flow "
            "host's function table does not hold"
        )
    return outcome


def pass_calls(walker: Walker, step: Step) -> tuple[Step, tuple[Passage, ...]]:
    carried: tuple[Passage, ...] = ()
    while isinstance(step, Call):
        carried += step.passed
        step = walker.next(step_mode_outcome(step))
    return step, carried
