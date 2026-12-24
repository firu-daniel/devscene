"""`run_review_docs_row`: one drive of a user-review round's `user_review_docs_survey` row through
`host/docs_survey_run.py` → `run_docs_row`.

The rule:
- The round is `records/review_rounds.py` → `active_review_round`; with none active the row is a
  `RecordError` worded `NO_ROUND`, and nothing runs.
- Before the run, the re-entry rule: while `uncommitted_call` holds with `REVIEW_DOCS_ENTRY` over
  any function node of the graph but `CHECK_NODE`, this flow's walk alone is discarded and
  `RECHECK_LINE` narrated, so the walk starts again at `check`. Only `check` sees a docs phase
  switched off or a committed list that cannot be read; a walk continued past it would close every
  target, where the round must ask about the phase or tick the entry with its list unchanged. No
  work is repeated: `next` goes on from the target's progress record.
- `switched_off` is one of those nodes. With the phase off, `check` reaches it again and it reads
  its answer from disk; with the phase on, `check` goes on to the documents without the answer.
- With the entry resolved in `HEAD` the saved walk continues where it is. A saved dispatch starts
  from `check` without this rule. A park is no saved `Call`, so an answered one re-runs its own node
  alone.
- The run is `run_docs_row`'s, over the round's section and `REVIEW_DOCS_ENTRY`, with
  `leave_clean` true, the STOP line's `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and
  `worked_in_this_drive`, so the first call goes out whatever the time left only when no row ran
  before it in this drive.
- A `RecordError` reading `HEAD`'s ledger propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: `host/engine_run.py`.
- The work of each node: `host/docs_survey_step.py` and the two dispatch modules.
"""

import asyncio
from typing import Final

from graphscene import FunctionNode

from devscene_flow_host.host.docs_survey_run import run_docs_row
from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.review_docs_flow import REVIEW_DOCS_FLOW
from devscene_flow_host.host.review_observations_run import NO_ROUND
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, uncommitted_call
from devscene_flow_host.records.docs_targets import review_round_run
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import REVIEW_DOCS_ENTRY, USER_REVIEW_ENGINE
from devscene_flow_host.records.review_rounds import active_review_round

CHECK_NODE: Final = "check"
RECHECK_LINE: Final = "D: the docs phase was stopped before its end; checking its target list again"


async def run_review_docs_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome:
    review_round = await asyncio.to_thread(
        active_review_round, request.worktree, request.state_dir, request.branch
    )
    if review_round is None:
        raise RecordError(NO_ROUND.format(branch=request.branch))
    if await asyncio.to_thread(_stopped_after_check, request):
        await asyncio.to_thread(
            discard_walk,
            request.worktree,
            request.state_dir,
            request.branch,
            [REVIEW_DOCS_FLOW],
        )
        request.narrate(RECHECK_LINE)
    return await run_docs_row(
        request,
        run=review_round_run(review_round),
        entry=REVIEW_DOCS_ENTRY,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
        leave_clean=True,
    )


def _stopped_after_check(request: RowRequest) -> bool:
    return any(
        uncommitted_call(request, name, REVIEW_DOCS_ENTRY)
        for name, node in request.graph.nodes.items()
        if isinstance(node, FunctionNode) and name != CHECK_NODE
    )
