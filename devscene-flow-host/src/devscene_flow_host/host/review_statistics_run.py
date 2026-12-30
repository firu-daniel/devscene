"""`run_review_statistics_row`: one drive of a user-review round's `user_review_branch_statistics`
row through `host/statistics_run.py` → `drive_statistics`; and `unfinished_statistics_paths`, the
file a stopped drive of that row may leave modified.

The rule:
- The run is `drive_statistics`' over `REVIEW_STATISTICS_ENTRY` and `STATISTICS_UPDATE_ARTIFACT`
  with `require_change` true, the STOP line's `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and
  `worked_in_this_drive`, so `write` goes out whatever the time left only when no row ran before it
  in this drive.
- With a `terminal`, the round is `round_number`, also beside a newer review file, its input check
  is `require_screened_fixes` over that number, and `None` is a `ValueError` worded
  `NO_ROUND_NUMBER`, with nothing run. Without one, `round_number` is not read.
- Before the run, the re-entry rule, tested by `host/single_row.py` → `uncommitted_call` over
  `COMMIT_NODE` and `REVIEW_STATISTICS_ENTRY`: a saved walk that is a `Call` at `commit`, while
  that entry is open or has no line in the ledger `HEAD` holds, is discarded for this flow alone
  and `REWRITE_LINE` narrated, so the walk starts again at `write`; the file such a walk would
  commit may be one the next checkout does not hold. Every other saved walk keeps
  `run_single_row`'s entry: a `Call` at `commit` with the entry resolved in `HEAD` finds its
  commit landed; a `Call` at `tick` and a park are continued.
- With a `terminal`, `drive_statistics` discards that walk only once it found no change of the
  user's in the file; a refusal asks at `write`, and the next call checks again.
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
from functools import partial
from pathlib import Path
from typing import Final

from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.review_statistics_flow import REVIEW_STATISTICS_FLOW
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.screened_prompt import require_screened_fixes, require_screened_prompt
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, uncommitted_call
from devscene_flow_host.host.statistics_run import drive_statistics
from devscene_flow_host.host.statistics_step import STATISTICS_UPDATE_ARTIFACT, statistics_path
from devscene_flow_host.host.terminal_docs_phase import RequireScreened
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
NO_ROUND_NUMBER: Final = "the statistics row of a round in a terminal needs the round's number"


async def run_review_statistics_row(
    request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None = None
) -> RowOutcome:
    review_round: int | None = None
    require_screened: RequireScreened = require_screened_prompt
    if request.terminal is not None:
        if round_number is None:
            raise ValueError(NO_ROUND_NUMBER)
        review_round = round_number
        require_screened = partial(require_screened_fixes, number=round_number)
    writes_again = await asyncio.to_thread(
        uncommitted_call, request, COMMIT_NODE, REVIEW_STATISTICS_ENTRY
    )
    return await drive_statistics(
        request,
        entry=REVIEW_STATISTICS_ENTRY,
        artifact=STATISTICS_UPDATE_ARTIFACT,
        require_change=True,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
        review_round=review_round,
        require_screened=require_screened,
        discard_walk=partial(_discard_saved_walk, request) if writes_again else None,
    )


async def _discard_saved_walk(request: RowRequest) -> None:
    await asyncio.to_thread(
        discard_walk,
        request.worktree,
        request.state_dir,
        request.branch,
        [REVIEW_STATISTICS_FLOW],
    )
    request.narrate(REWRITE_LINE)


def unfinished_statistics_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    marks = {e.id: e.mark for e in read_committed_ledger_entries(repo_root, state_dir, branch)}
    if (
        marks.get(USER_REVIEW_RUN_GATES_ENTRY) in RESOLVED_VALUES
        and marks.get(REVIEW_STATISTICS_ENTRY) == OPEN_VALUE
    ):
        return (statistics_path(state_dir, branch),)
    return ()
