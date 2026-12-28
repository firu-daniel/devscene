"""`run_review_complete_row`: one drive of a user-review round's `user_review_run_complete` row
through `host/single_row.py` → `run_single_row`.

The rule:
- Before the run, this flow's walk alone is discarded, so the walk starts again at `check`, in
  three cases:
  - `uncommitted_call` holds over a node of `UNCOMMITTED_NODES` with `ROUND_COMPLETE_ENTRY`,
    narrated `RERUN_LINE`. The next checkout may hold the saved walk without the uncommitted
    section, so a walk continued at `commit` would tick the entry with no section, and one continued
    at `write` or `tick` would rest on a check made before the stop. With the entry resolved in
    `HEAD` the saved walk continues where it is;
  - with a `terminal`, `answered_before_commit(request, COMMIT_NODE, ROUND_COMPLETE_ENTRY)` holds,
    narrated `RERUN_LINE`: a user who answered the guard's question by putting the file back took
    the round's section with it. The run still reports the answer as consumed. Without one it goes
    only while the summary on disk is as `HEAD` has it, both absent included, which only a question
    a session left can bring about;
  - the saved step is an `Interrupt` at a function node, `open_park_nodes` names no node, and no
    top-level answered pair is raised by exactly `<flow> <node>` + `RAISED_BY_SUFFIX`, narrated
    `RECHECK_LINE`. The watcher archives the pair of an answered launch stopped before the row ran,
    and `run_single_row` would answer `park` to that walk for ever.
- Any other answered park whose pair is still at the top level re-runs its own node alone.
- The run is `run_single_row`'s, with `RunCompleteFunctions` for `USER_REVIEW_ENGINE` over the
  request's `environ`, the executor `RefusingExecutor("run complete")`, the phase
  `RUN_COMPLETE_PAUSE_PHASE`, the text `ALREADY_PARKED_NARRATION`, the STOP line's
  `REENTRY_COMMANDS[USER_REVIEW_ENGINE]`, `ROUND_COMPLETE_ENTRY` as the entry a failed check's park
  names, and `worked_in_this_drive`, so the step's first call goes out whatever the time left only
  when no row ran before it in this drive.
- With a `terminal`, `closing_functions` puts the guard before the functions, with `round_number`,
  and `None` is a `ValueError` worded `NO_ROUND_NUMBER`, raised before anything runs. Without one
  `round_number` is not read.
- A `RecordError` reading `HEAD` or a question propagates.

Deliberately not covered:
- Whether the row runs, where the drive hands off, and the working-tree check: `host/engine_run.py`.
- The check, the section, its commit and the tick: `host/run_complete_step.py`.
- The check park's wording: `host/run_complete_park.py`.
"""

import asyncio
from typing import Final

from graphscene import FunctionNode, Interrupt

from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.review_complete_flow import REVIEW_COMPLETE_FLOW
from devscene_flow_host.host.row_walk import open_park_nodes
from devscene_flow_host.host.run_complete_run import (
    ALREADY_PARKED_NARRATION,
    RUN_COMPLETE_PAUSE_PHASE,
)
from devscene_flow_host.host.run_complete_step import RunCompleteFunctions
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX
from devscene_flow_host.host.single_row import (
    RefusingExecutor,
    RowOutcome,
    RowRequest,
    answered_before_commit,
    run_single_row,
    uncommitted_call,
)
from devscene_flow_host.host.terminal_closing import closing_functions
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.git_tracked import stored_as_committed, uncommitted_changes
from devscene_flow_host.records.ledger import ROUND_COMPLETE_ENTRY, USER_REVIEW_ENGINE
from devscene_flow_host.records.run_reports import run_summary_path

COMMIT_NODE: Final = "commit"
UNCOMMITTED_NODES: Final = ("write", COMMIT_NODE, "tick")
NO_ROUND_NUMBER: Final = "the completion row of a round in a terminal needs the round's number"
RERUN_LINE: Final = (
    "D: the drive stopped before the round's section was committed; running the step again"
)
RECHECK_LINE: Final = "D: the parked question is no longer open; running the step again"


async def run_review_complete_row(
    request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None = None
) -> RowOutcome:
    if request.terminal is not None and round_number is None:
        raise ValueError(NO_ROUND_NUMBER)
    line = await asyncio.to_thread(_restart_line, request)
    if line is not None:
        await asyncio.to_thread(
            discard_walk,
            request.worktree,
            request.state_dir,
            request.branch,
            [REVIEW_COMPLETE_FLOW],
        )
        request.narrate(line)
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
                engine=USER_REVIEW_ENGINE,
            ),
            review_round=round_number,
        ),
        executor=lambda _sessions: RefusingExecutor("run complete"),
        pause_phase=RUN_COMPLETE_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        worked_in_this_drive=worked_in_this_drive,
        terminal_entry=ROUND_COMPLETE_ENTRY,
    )


def _restart_line(request: RowRequest) -> str | None:
    if any(uncommitted_call(request, node, ROUND_COMPLETE_ENTRY) for node in UNCOMMITTED_NODES):
        return RERUN_LINE
    if answered_before_commit(request, COMMIT_NODE, ROUND_COMPLETE_ENTRY) and (
        request.terminal is not None or _summary_as_in_head(request)
    ):
        return RERUN_LINE
    if _parked_with_no_question(request):
        return RECHECK_LINE
    return None


def _summary_as_in_head(request: RowRequest) -> bool:
    path = run_summary_path(request.worktree, request.state_dir, request.branch)
    rel = path.relative_to(request.worktree).as_posix()
    return rel not in uncommitted_changes(request.worktree) or bool(
        stored_as_committed(request.worktree, [rel])
    )


def _parked_with_no_question(request: RowRequest) -> bool:
    graph = request.graph
    try:
        saved = open_walker(request.worktree, request.branch, graph).current()
    except ValueError:
        return False
    if not (isinstance(saved, Interrupt) and isinstance(graph.nodes.get(saved.node), FunctionNode)):
        return False
    if open_park_nodes(graph, request.worktree, request.state_dir, request.branch):
        return False
    raiser = f"{graph.flow} {saved.node}{RAISED_BY_SUFFIX}"
    pairs = read_answered_pairs(request.worktree, request.state_dir, request.branch)
    return not any(pair.raised_by == raiser for pair in pairs)
