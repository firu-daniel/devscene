"""`run_review_digest_row`: one drive of a user-review round's `user_review_clarification_digest`
row through `host/single_row.py` → `run_single_row`; and `unfinished_digest_paths`, the file a
stopped drive of that row may leave modified.

The rule:
- Before the run, the re-entry rule: while `uncommitted_call` holds over `COMMIT_NODE` or over
  `TICK_NODE` with `REVIEW_DIGEST_ENTRY`, this flow's walk alone is discarded and `REWRITE_LINE`
  narrated, so the walk starts again at `write`, which adds only the blocks the file on disk lacks.
  The next checkout may hold the saved walk without the uncommitted digest, so a walk continued at
  `commit` would tick the entry with no digest, and one continued at `tick` would miss a question
  asked since. With the entry resolved in `HEAD` the saved walk continues where it is and nothing
  is written.
- With a `terminal`, the same goes while `answered_before_commit(request, COMMIT_NODE,
  REVIEW_DIGEST_ENTRY)` holds: a user who answered the guard's question by putting the file back
  took the run's blocks with it. The run still reports the answer as consumed. Without one it goes
  only while the digest on disk is as `HEAD` has it, both absent included, which only a question a
  session left can bring about.
- Any other answered park re-runs its own node alone.
- The run is `run_single_row`'s, with `ClarificationDigestFunctions` over `REVIEW_DIGEST_ENTRY`
  with `leave_clean` true and the request environment's `HOME`, the executor
  `RefusingExecutor("clarification digest")`, the phase `CLARIFICATION_DIGEST_PAUSE_PHASE`, the
  text `ALREADY_PARKED_NARRATION`, the STOP line's `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and
  `worked_in_this_drive`, so `write` goes out whatever the time left only when no row ran before it
  in this drive.
- With a `terminal`, `closing_functions` puts the guard before the functions, with `round_number`,
  and `None` is a `ValueError` worded `NO_ROUND_NUMBER`, raised before anything runs. Without one
  `round_number` is not read.
- The digest is per branch, so the row reads no active round.
- `unfinished_digest_paths` is `(clarification_digest_path(state_dir, branch),)` while the ledger
  `HEAD` holds has `REVIEW_OBSERVATIONS_ENTRY` resolved and `REVIEW_DIGEST_ENTRY` open, and `()`
  otherwise, a `HEAD` with no ledger included.
- A `RecordError` reading `HEAD`'s ledger propagates.

Deliberately not covered:
- Whether the row runs, where the drive hands off, and the setup row's use of the paths:
  `host/engine_run.py`.
- The digest, its commit and the tick: `host/clarification_digest_step.py`.
"""

import asyncio
from pathlib import Path
from typing import Final

from devscene_flow_host.host.clarification_digest_run import (
    ALREADY_PARKED_NARRATION,
    CLARIFICATION_DIGEST_PAUSE_PHASE,
)
from devscene_flow_host.host.clarification_digest_step import (
    ClarificationDigestFunctions,
    clarification_digest_path,
)
from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.review_digest_flow import REVIEW_DIGEST_FLOW
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    answered_before_commit,
    run_single_row,
    uncommitted_call,
)
from devscene_flow_host.host.terminal_closing import closing_functions
from devscene_flow_host.host.users_changes import plain_path
from devscene_flow_host.records.git_tracked import stored_as_committed, uncommitted_changes
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    RESOLVED_VALUES,
    REVIEW_DIGEST_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    USER_REVIEW_ENGINE,
    read_committed_ledger_entries,
)

COMMIT_NODE: Final = "commit"
TICK_NODE: Final = "tick"
NO_ROUND_NUMBER: Final = (
    "the clarification-digest row of a round in a terminal needs the round's number"
)
REWRITE_LINE: Final = (
    "D: the drive stopped before the clarification digest was committed; running the step again"
)


async def run_review_digest_row(
    request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None = None
) -> RowOutcome:
    if request.terminal is not None and round_number is None:
        raise ValueError(NO_ROUND_NUMBER)
    if await asyncio.to_thread(_starts_again, request):
        await asyncio.to_thread(
            discard_walk,
            request.worktree,
            request.state_dir,
            request.branch,
            [REVIEW_DIGEST_FLOW],
        )
        request.narrate(REWRITE_LINE)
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
                entry=REVIEW_DIGEST_ENTRY,
                leave_clean=True,
            ),
            review_round=round_number,
        ),
        executor=lambda _sessions: RefusingExecutor("clarification digest"),
        pause_phase=CLARIFICATION_DIGEST_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
    )


def _starts_again(request: RowRequest) -> bool:
    if any(
        uncommitted_call(request, node, REVIEW_DIGEST_ENTRY) for node in (COMMIT_NODE, TICK_NODE)
    ):
        return True
    if not answered_before_commit(request, COMMIT_NODE, REVIEW_DIGEST_ENTRY):
        return False
    return request.terminal is not None or _digest_as_in_head(request)


def _digest_as_in_head(request: RowRequest) -> bool:
    rel = plain_path(clarification_digest_path(request.state_dir, request.branch))
    return rel not in uncommitted_changes(request.worktree) or bool(
        stored_as_committed(request.worktree, [rel])
    )


def unfinished_digest_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    """The digest while its step is the one left open. In that window a person's uncommitted edit
    of the digest cannot be told from the step's own; that cost is accepted."""
    marks = {e.id: e.mark for e in read_committed_ledger_entries(repo_root, state_dir, branch)}
    if (
        marks.get(REVIEW_OBSERVATIONS_ENTRY) in RESOLVED_VALUES
        and marks.get(REVIEW_DIGEST_ENTRY) == OPEN_VALUE
    ):
        return (clarification_digest_path(state_dir, branch),)
    return ()
