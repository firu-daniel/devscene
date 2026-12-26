"""`run_run_complete_row`: one drive of the `task_run_complete` row's walk, through
`host/single_row.py` → `run_single_row`. The graph checks the run complete at `check`, writes the
branch's run summary at `write`, then commits it with `D` ticked at `commit` or ticks `D` alone at
`tick`.

The rule:
- The entry, the run and the exits are `run_single_row`'s, with `RunCompleteFunctions`, the phase
  `RUN_COMPLETE_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`.
- The environment the summary script runs in, its home directory included, is the request's
  `environ`, never this process's.
- With a `terminal`, `host/terminal_closing.py` → `closing_functions` puts a guard before the
  functions, so a change of the user's in the run summary is asked about before it is overwritten
  or committed.
- The graph dispatches no agent, so its executor, `RefusingExecutor`, is never built.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The check, the summary, its commit and the tick: `host/run_complete_step.py`.
- The check park's wording: `host/run_complete_park.py`.
"""

from typing import Final

from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.run_complete_step import RunCompleteFunctions
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    run_single_row,
)
from devscene_flow_host.host.terminal_closing import closing_functions

RUN_COMPLETE_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = "D: the park raised by {node} is still unanswered; not run again"


async def run_run_complete_row(request: RowRequest) -> RowOutcome:
    latch = HeldPushLatch()
    return await run_single_row(
        request,
        latch=latch,
        functions=closing_functions(
            request,
            RunCompleteFunctions(
                repo_root=request.worktree,
                main_repo=request.main_repo,
                state_dir=request.state_dir,
                branch=request.branch,
                environ=request.environ,
                narrate=request.narrate,
                observations=request.observations,
                latch=latch,
            ),
        ),
        executor=lambda _sessions: RefusingExecutor("run complete"),
        pause_phase=RUN_COMPLETE_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
    )
