"""`run_clarification_digest_row`: one drive of the `task_clarification_digest` row's walk, through
`host/single_row.py` → `run_single_row`. The graph writes the branch's digest at `write`, then
commits the file at `commit` or ticks the ledger entry alone at `tick`.

The rule:
- The entry, the run and the exits are `run_single_row`'s, with `ClarificationDigestFunctions`, the
  phase `CLARIFICATION_DIGEST_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`.
- The home directory taken out of the digest is the request environment's `HOME`, never this
  process's.
- With a `terminal`, `host/terminal_closing.py` → `closing_functions` puts a guard before the
  functions, so a change of the user's in the digest is asked about before it is overwritten
  or committed.
- The graph dispatches no agent, so its executor, `RefusingExecutor`, is never built.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The digest, its commit and the tick: `host/clarification_digest_step.py`.
"""

from typing import Final

from devscene_flow_host.host.clarification_digest_step import ClarificationDigestFunctions
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    run_single_row,
)
from devscene_flow_host.host.terminal_closing import closing_functions

CLARIFICATION_DIGEST_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not written again"
)


async def run_clarification_digest_row(request: RowRequest) -> RowOutcome:
    latch = HeldPushLatch()
    return await run_single_row(
        request,
        latch=latch,
        functions=closing_functions(
            request,
            ClarificationDigestFunctions(
                repo_root=request.worktree,
                main_repo=request.main_repo,
                state_dir=request.state_dir,
                branch=request.branch,
                home=request.environ.get("HOME"),
                narrate=request.narrate,
                observations=request.observations,
                latch=latch,
            ),
        ),
        executor=lambda _sessions: RefusingExecutor("clarification digest"),
        pause_phase=CLARIFICATION_DIGEST_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
    )
