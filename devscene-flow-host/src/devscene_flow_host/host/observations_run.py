"""`run_observations_row`: one drive of the `task_improvement_observations` row's walk, through
`host/single_row.py` → `run_single_row`. The graph writes the closing observations at `write`, then
commits the file at `commit` or ticks the ledger entry alone at `tick`.

The rule:
- The entry, the run and the exits are `run_single_row`'s, with `ObservationsFunctions`, the phase
  `OBSERVATIONS_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`.
- The graph dispatches no agent, so its executor is never built. A graph that does dispatch is a
  `ValueError` worded `NO_EXECUTOR`, naming the node.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The observations, their commit and the tick: `host/observations_step.py`.
"""

from typing import Final

from graphscene import Dispatch, Executor, NodeResult

from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations_step import ObservationsFunctions
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, run_single_row

OBSERVATIONS_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not written again"
)
NO_EXECUTOR: Final = "the observations row dispatches no agent, and node '{node}' asked for one"


class _NoExecutor:
    async def run(self, dispatch: Dispatch) -> NodeResult:
        raise ValueError(NO_EXECUTOR.format(node=dispatch.node))


def _executor(sessions: NodeSessions) -> Executor:
    return _NoExecutor()


async def run_observations_row(request: RowRequest) -> RowOutcome:
    return await run_single_row(
        request,
        functions=ObservationsFunctions(
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            branch=request.branch,
            narrate=request.narrate,
            observations=request.observations,
        ),
        executor=_executor,
        pause_phase=OBSERVATIONS_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
    )
