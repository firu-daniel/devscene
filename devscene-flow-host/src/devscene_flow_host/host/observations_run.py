"""`run_observations_row`: one drive of the `task_improvement_observations` row's walk, through
`host/single_row.py` → `run_single_row`. The graph writes the closing observations at `write`, then
commits the file at `commit` or ticks the ledger entry alone at `tick`.

The rule:
- The entry, the run and the exits are `run_single_row`'s, with `ObservationsFunctions`, the phase
  `OBSERVATIONS_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`.
- With a `terminal`, `host/terminal_closing.py` → `closing_functions` puts a guard before the
  functions, so a change of the user's in the observations file is asked about before it is
  overwritten or committed.
- The graph dispatches no agent, so its executor, `RefusingExecutor`, is never built.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The observations, their commit and the tick: `host/observations_step.py`.
"""

from typing import Final

from devscene_flow_host.host.observations_step import ObservationsFunctions
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    run_single_row,
)
from devscene_flow_host.host.terminal_closing import closing_functions

OBSERVATIONS_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not written again"
)


async def run_observations_row(request: RowRequest) -> RowOutcome:
    latch = HeldPushLatch()
    return await run_single_row(
        request,
        latch=latch,
        functions=closing_functions(
            request,
            ObservationsFunctions(
                repo_root=request.worktree,
                main_repo=request.main_repo,
                state_dir=request.state_dir,
                branch=request.branch,
                narrate=request.narrate,
                observations=request.observations,
                latch=latch,
            ),
        ),
        executor=lambda _sessions: RefusingExecutor("observations"),
        pause_phase=OBSERVATIONS_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
    )
