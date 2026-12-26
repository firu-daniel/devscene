"""`run_review_observations_row`: one drive of a user-review round's
`user_review_improvement_observations` row through `host/single_row.py` → `run_single_row`.

The rule:
- The round is `records/review_rounds.py` → `active_review_round`; with none active the row is a
  `RecordError` worded `NO_ROUND`, and nothing runs.
- Before the run, the re-entry rule: while `uncommitted_call(request, COMMIT_NODE,
  REVIEW_OBSERVATIONS_ENTRY)` holds, this flow's walk alone is discarded and `REWRITE_LINE`
  narrated, so the walk starts again at `write`. A closing block lives only in the drive that
  wrote it, so a saved walk at `commit` would commit the file without it. With the entry resolved
  in `HEAD` the saved walk continues at `commit`, which finds nothing to commit, and nothing is
  written again.
- The run is `run_single_row`'s, with `ObservationsFunctions` over `REVIEW_OBSERVATIONS_ENTRY`
  and the round, the executor `RefusingExecutor("observations")`, the phase
  `OBSERVATIONS_PAUSE_PHASE`, the text `ALREADY_PARKED_NARRATION`, the STOP line's
  `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and `worked_in_this_drive`, so `write` goes out whatever
  the time left only when no row ran before it in this drive.
- A `RecordError` reading `HEAD`'s ledger propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: `host/engine_run.py`.
- The closing block, its commit and the tick: `host/observations_step.py`.
"""

import asyncio
from typing import Final

from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.observations_run import (
    ALREADY_PARKED_NARRATION,
    OBSERVATIONS_PAUSE_PHASE,
)
from devscene_flow_host.host.observations_step import ObservationsFunctions
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.review_observations_flow import REVIEW_OBSERVATIONS_FLOW
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    run_single_row,
    uncommitted_call,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import REVIEW_OBSERVATIONS_ENTRY, USER_REVIEW_ENGINE
from devscene_flow_host.records.review_rounds import active_review_round

COMMIT_NODE: Final = "commit"
NO_ROUND: Final = "no user-review round is active on '{branch}'"
REWRITE_LINE: Final = (
    "D: the closing observations written before the drive stopped were not committed; "
    "writing them again"
)


async def run_review_observations_row(
    request: RowRequest, *, worked_in_this_drive: bool
) -> RowOutcome:
    review_round = await asyncio.to_thread(
        active_review_round, request.worktree, request.state_dir, request.branch
    )
    if review_round is None:
        raise RecordError(NO_ROUND.format(branch=request.branch))
    if await asyncio.to_thread(uncommitted_call, request, COMMIT_NODE, REVIEW_OBSERVATIONS_ENTRY):
        await asyncio.to_thread(
            discard_walk,
            request.worktree,
            request.state_dir,
            request.branch,
            [REVIEW_OBSERVATIONS_FLOW],
        )
        request.narrate(REWRITE_LINE)
    latch = HeldPushLatch()
    return await run_single_row(
        request,
        latch=latch,
        functions=ObservationsFunctions(
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            branch=request.branch,
            narrate=request.narrate,
            observations=request.observations,
            latch=latch,
            entry=REVIEW_OBSERVATIONS_ENTRY,
            review_round=review_round,
        ),
        executor=lambda _sessions: RefusingExecutor("observations"),
        pause_phase=OBSERVATIONS_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
    )
