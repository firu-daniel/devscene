"""`run_review_statistics_row`: one drive of a user-review round's `user_review_branch_statistics`
row through `host/single_row.py` → `run_single_row`; and `unfinished_statistics_paths`, the file a
stopped drive of that row may leave modified.

The rule:
- The run is `run_single_row`'s, with `StatisticsFunctions` over `REVIEW_STATISTICS_ENTRY` and
  `STATISTICS_UPDATE_ARTIFACT` with `require_change` true, the executor `statistics_executor`, the
  phase `STATISTICS_PAUSE_PHASE`, the text `ALREADY_PARKED_NARRATION`, the STOP line's
  `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and `worked_in_this_drive`, so `write` goes out whatever
  the time left only when no row ran before it in this drive.
- Before it, the re-entry rule: a saved walk that is a `Call` at `commit`, while
  `REVIEW_STATISTICS_ENTRY` is open or has no line in the ledger `HEAD` holds, is discarded for
  this flow alone and `REWRITE_LINE` narrated, so the walk starts again at `write`; the file such a
  walk would commit may be one the next checkout does not hold. A walk the store cannot read counts
  as none. Every other saved walk keeps `run_single_row`'s entry: a `Call` at `commit` with the
  entry resolved in `HEAD` finds its commit landed; a `Call` at `tick` and a park are continued.
- `unfinished_statistics_paths` is `(statistics_path(state_dir, branch),)` while the ledger `HEAD`
  holds has `USER_REVIEW_RUN_GATES_ENTRY` resolved and `REVIEW_STATISTICS_ENTRY` open, and `()`
  otherwise, a `HEAD` with no ledger included.
- A `RecordError` reading `HEAD`'s ledger propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: `host/engine_run.py`.
- The writer's log lines and the commit: `host/statistics_step.py`.
- The setup row's use of the paths: `host/engine_run.py` → step 3.
"""

import asyncio
from pathlib import Path
from typing import Final

from graphscene import Call

from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.re_entry import current_step
from devscene_flow_host.host.review_statistics_flow import REVIEW_STATISTICS_FLOW
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, run_single_row
from devscene_flow_host.host.statistics_run import (
    ALREADY_PARKED_NARRATION,
    STATISTICS_PAUSE_PHASE,
    statistics_executor,
)
from devscene_flow_host.host.statistics_step import (
    STATISTICS_UPDATE_ARTIFACT,
    StatisticsFunctions,
    statistics_path,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    RESOLVED_VALUES,
    REVIEW_STATISTICS_ENTRY,
    USER_REVIEW_ENGINE,
    USER_REVIEW_RUN_GATES_ENTRY,
    read_committed_ledger_entries,
)

COMMIT_NODE: Final = "commit"
REWRITE_LINE: Final = (
    "D: the branch statistics written before the drive stopped were not committed; "
    "writing them again"
)


async def run_review_statistics_row(
    request: RowRequest, *, worked_in_this_drive: bool
) -> RowOutcome:
    if await asyncio.to_thread(_uncommitted_write, request):
        await asyncio.to_thread(
            discard_walk,
            request.worktree,
            request.state_dir,
            request.branch,
            [REVIEW_STATISTICS_FLOW],
        )
        request.narrate(REWRITE_LINE)
    return await run_single_row(
        request,
        functions=StatisticsFunctions(
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            branch=request.branch,
            narrate=request.narrate,
            observations=request.observations,
            entry=REVIEW_STATISTICS_ENTRY,
            artifact=STATISTICS_UPDATE_ARTIFACT,
            require_change=True,
        ),
        executor=lambda sessions: statistics_executor(request, sessions),
        pause_phase=STATISTICS_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
    )


def unfinished_statistics_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    marks = {e.id: e.mark for e in read_committed_ledger_entries(repo_root, state_dir, branch)}
    if (
        marks.get(USER_REVIEW_RUN_GATES_ENTRY) in RESOLVED_VALUES
        and marks.get(REVIEW_STATISTICS_ENTRY) == OPEN_VALUE
    ):
        return (statistics_path(state_dir, branch),)
    return ()


def _uncommitted_write(request: RowRequest) -> bool:
    walker = open_walker(request.worktree, request.branch, request.graph)
    try:
        saved = current_step(walker, request.worktree, request.branch).action
    except ValueError:
        return False
    if not (isinstance(saved, Call) and saved.node == COMMIT_NODE):
        return False
    entries = read_committed_ledger_entries(request.worktree, request.state_dir, request.branch)
    return not any(e.id == REVIEW_STATISTICS_ENTRY and e.mark in RESOLVED_VALUES for e in entries)
