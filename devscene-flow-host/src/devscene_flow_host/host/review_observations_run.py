"""`run_review_observations_row`: one drive of a user-review round's
`user_review_improvement_observations` row through `host/single_row.py` → `run_single_row`.

The rule:
- Without a `terminal`, the round is `records/review_rounds.py` → `active_review_round`, and
  `round_number` is not read; with none active the row is a `RecordError` worded `NO_ROUND`, and
  nothing runs. With one, the round is `round_number`, also beside a newer review file, and `None`
  is a `ValueError` worded `NO_ROUND_NUMBER`.
- Before the run, the re-entry rule: while `uncommitted_call(request, COMMIT_NODE,
  REVIEW_OBSERVATIONS_ENTRY)` holds, this flow's walk alone is discarded and `REWRITE_LINE`
  narrated, so the walk starts again at `write`. A closing block lives only in the drive that
  wrote it, so a saved walk at `commit` would commit the file without it. With the entry resolved
  in `HEAD` the saved walk continues at `commit`, which finds nothing to commit, and nothing is
  written again.
- With a `terminal`, the same goes for a walk saved as an answered question at `commit`, while no
  question of the row stands open: the answer is read by a new process, which has no closing block.
  The run still reports the answer as consumed. Without one, such a walk continues at `commit`.
- The run is `run_single_row`'s, with `ObservationsFunctions` over `REVIEW_OBSERVATIONS_ENTRY`
  and the round, the executor `RefusingExecutor("observations")`, the phase
  `OBSERVATIONS_PAUSE_PHASE`, the text `ALREADY_PARKED_NARRATION`, the STOP line's
  `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and `worked_in_this_drive`, so `write` goes out whatever
  the time left only when no row ran before it in this drive.
- With a `terminal`, `closing_functions` puts the guard before the functions, with the round.
- A `RecordError` reading `HEAD`'s ledger propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: `host/engine_run.py`.
- The closing block, its commit and the tick: `host/observations_step.py`.
"""

import asyncio
from typing import Final

from graphscene import Interrupt

from devscene_flow_host.host.call_failures import answered_function_interrupt
from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.observations_run import (
    ALREADY_PARKED_NARRATION,
    OBSERVATIONS_PAUSE_PHASE,
)
from devscene_flow_host.host.observations_step import ObservationsFunctions
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.review_observations_flow import REVIEW_OBSERVATIONS_FLOW
from devscene_flow_host.host.row_walk import open_park_nodes
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    own_answered_pairs,
    run_single_row,
    uncommitted_call,
)
from devscene_flow_host.host.terminal_closing import closing_functions
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    REVIEW_OBSERVATIONS_ENTRY,
    USER_REVIEW_ENGINE,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.review_rounds import active_review_round

COMMIT_NODE: Final = "commit"
NO_ROUND: Final = "no user-review round is active on '{branch}'"
NO_ROUND_NUMBER: Final = "the observations row of a round in a terminal needs the round's number"
REWRITE_LINE: Final = (
    "D: the closing observations written before the drive stopped were not committed; "
    "writing them again"
)


async def run_review_observations_row(
    request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None = None
) -> RowOutcome:
    if request.terminal is None:
        review_round = await asyncio.to_thread(
            active_review_round, request.worktree, request.state_dir, request.branch
        )
        if review_round is None:
            raise RecordError(NO_ROUND.format(branch=request.branch))
    else:
        if round_number is None:
            raise ValueError(NO_ROUND_NUMBER)
        review_round = round_number
    if await asyncio.to_thread(_writes_again, request):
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
                entry=REVIEW_OBSERVATIONS_ENTRY,
                review_round=review_round,
            ),
            review_round=review_round,
        ),
        executor=lambda _sessions: RefusingExecutor("observations"),
        pause_phase=OBSERVATIONS_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
    )


def _writes_again(request: RowRequest) -> bool:
    if uncommitted_call(request, COMMIT_NODE, REVIEW_OBSERVATIONS_ENTRY):
        return True
    return request.terminal is not None and _answered_before_the_commit(request)


def _answered_before_the_commit(request: RowRequest) -> bool:
    worktree, state_dir, branch, graph = (
        request.worktree,
        request.state_dir,
        request.branch,
        request.graph,
    )
    try:
        saved = open_walker(worktree, branch, graph).current()
    except ValueError:
        return False
    if not (isinstance(saved, Interrupt) and saved.node == COMMIT_NODE):
        return False
    if open_park_nodes(graph, worktree, state_dir, branch):
        return False
    pairs = own_answered_pairs(graph, worktree, state_dir, branch)
    if not answered_function_interrupt(graph, saved, pairs):
        return False
    entries = read_committed_ledger_entries(worktree, state_dir, branch)
    return not any(
        entry.id == REVIEW_OBSERVATIONS_ENTRY and entry.mark in RESOLVED_VALUES for entry in entries
    )
