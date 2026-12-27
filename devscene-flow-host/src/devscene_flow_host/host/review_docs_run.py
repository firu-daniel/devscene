"""`run_review_docs_row`: one drive of a user-review round's `user_review_docs_survey` row through
`host/docs_survey_run.py` → `run_docs_row`.

The rule:
- Without a `terminal`, the round is `records/review_rounds.py` → `active_review_round`, and
  `round_number` is not read; with none active the row is a `RecordError` worded `NO_ROUND`, and
  nothing runs. With one, the round is `round_number`, also beside a newer review file, and `None`
  is a `ValueError` worded `NO_ROUND_NUMBER`.
- With a `terminal`, an answered pair raised at `switched_off` counts only when this round asked:
  the row's saved walk stood there, as an interrupt or a call, when the row was entered, read before
  the walk may be discarded. Otherwise every such pair is given to `run_docs_row` as used, so a
  phase that is off asks again and the pairs are reported as consumed. Without a `terminal` no pair
  is given as used.
- Before the run, the re-entry rule: while `uncommitted_call` holds with `REVIEW_DOCS_ENTRY` over
  any function node of the graph but `CHECK_NODE`, this flow's walk alone is discarded and
  `RECHECK_LINE` narrated, so the walk starts again at `check`. Only `check` ticks the entry
  over a committed list that cannot be read, and it asks about a docs phase switched off before any
  later node runs. No work is repeated: `next` goes on from the target's progress record.
- `switched_off` is one of those nodes. With the phase off, `check` reaches it again and it reads
  its answer from disk; with the phase on, `check` goes on to the documents without the answer.
- With the entry resolved in `HEAD` the saved walk continues where it is. A saved dispatch starts
  from `check` without this rule, unless a `terminal` resumes it. A park is no saved `Call`, so an
  answered one re-runs its own node alone.
- The run is `run_docs_row`'s, over the round's section and `REVIEW_DOCS_ENTRY`, with
  `leave_clean` true, `require_screened_fixes` over the round's number, the STOP line's
  `REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and `worked_in_this_drive`, so the first call goes out
  whatever the time left only when no row ran before it in this drive.
- A `RecordError` reading `HEAD`'s ledger propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: `host/engine_run.py`.
- The work of each node: `host/docs_survey_step.py` and the two dispatch modules.
- A typed round killed after its walk reached `switched_off` and before it asked: the walk stands
  there, so an older round's pair still on disk counts.
"""

import asyncio
from functools import partial
from typing import Final

from graphscene import Call, FunctionNode, Interrupt

from devscene_flow_host.host.docs_phase_off import SWITCHED_OFF_NODE, raised_at_switched_off
from devscene_flow_host.host.docs_survey_run import run_docs_row
from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.review_docs_flow import REVIEW_DOCS_FLOW
from devscene_flow_host.host.review_observations_run import NO_ROUND
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.screened_prompt import require_screened_fixes
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, uncommitted_call
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.docs_targets import review_round_run
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import REVIEW_DOCS_ENTRY, USER_REVIEW_ENGINE
from devscene_flow_host.records.review_rounds import active_review_round

CHECK_NODE: Final = "check"
RECHECK_LINE: Final = "D: the docs phase was stopped before its end; checking its target list again"
NO_ROUND_NUMBER: Final = "the docs row of a round in a terminal needs the round's number"


async def run_review_docs_row(
    request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None = None
) -> RowOutcome:
    used_phase_off_answers: tuple[int, ...] = ()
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
        used_phase_off_answers = await asyncio.to_thread(_older_phase_off_answers, request)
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
        require_screened=partial(require_screened_fixes, number=review_round),
        used_phase_off_answers=used_phase_off_answers,
    )


def _older_phase_off_answers(request: RowRequest) -> tuple[int, ...]:
    """The answered pairs raised at `switched_off`, `()` where this round asked there."""
    try:
        saved = open_walker(request.worktree, request.branch, request.graph).current()
    except ValueError:
        saved = None
    if isinstance(saved, (Call, Interrupt)) and saved.node == SWITCHED_OFF_NODE:
        return ()
    pairs = read_answered_pairs(request.worktree, request.state_dir, request.branch)
    return tuple(pair.index for pair in pairs if raised_at_switched_off(pair, request.graph.flow))


def _stopped_after_check(request: RowRequest) -> bool:
    return any(
        uncommitted_call(request, name, REVIEW_DOCS_ENTRY)
        for name, node in request.graph.nodes.items()
        if isinstance(node, FunctionNode) and name != CHECK_NODE
    )
