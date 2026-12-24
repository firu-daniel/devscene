"""`run_ui_test_plan_row`: one drive of a user-review round's UI-test plan update, from wherever an
earlier drive left it to its end, a park or a pause, and `UiTestPlanBoundary`, the row's stopping
points.

The rule: the graph is bound to the active user-review round (`records/review_rounds.py` →
`active_review_round`), none being a `RecordError`. The entry is the first that holds:
1. An open park of this round is `park`: `STILL_PARKED_LINE` is narrated over the nodes that raised
   them, and nothing runs or is written.
2. A saved `Call` at one of `CONTINUED_NODES`, or a saved `Interrupt` at one of them resuming at
   itself, continues there, whether or not its answer is still on disk. `commit_ui_test_update`
   answers `redo` when the files are not what the writer left, so this is always safe. The walk
   keeps its `redo` count.
3. Anything else is `start_run` at the writer, the `redo` count at 0: no walk, one the store cannot
   read (its `ValueError`, narrated as `LOST_WALK_NARRATION`), a saved dispatch, a writer's park, a
   `Stop`, and `commit_questions`, whose questions lived only in the drive that asked them.
- The executor is `ClaudeExecutor` inside `UiTestPlanExecutor`, built at the first dispatch. The
  dispatch counter is created when absent and never reset.
- `UiTestPlanBoundary` answers `None` for a set of calls, so no pause or time stop falls between the
  writer and its commit. The writer needs `set_seconds` plus `FOLLOWING_CALLS` times `CALL_SECONDS`.
  The drive's first writer goes out whatever the time left, unless `worked_in_this_drive`.
- One `HeldPushLatch` is shared by the functions and `HeldPushSignals`, around the row's signals. A
  walk it paused is `HeldPushError`, raised before the exit is acted on. `commit_questions` ends in
  the writer's park, which is written first: its questions live only in this drive, and the next
  drive's start finds the held push.
- The writer gets every pair of this round its own node raised, archived ones included: a stopped
  run's watcher archives an answer the update has not used.
- `consumed` is, ascending, the pairs at the top level when the drive began that a function node
  raised, and once `RU` is resolved in `HEAD` those the writer raised. It is `()` when no walk ran.

Deliberately not covered:
- Whether the row runs, and which drive has worked before it: the engine's, `host/engine_run.py`.
- What each exit writes: `host/ui_test_plan_exits.py`'s.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Sequence
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    Executor,
    FlowGraph,
    Interrupt,
    RunExit,
    Step,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_origin, origin_node
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.fix_plan_run import NO_REVIEW
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_run import LOST_WALK_NARRATION, graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.row_walk import (
    FirstDispatchExecutor,
    HeldPushSignals,
    KillSwitchSignals,
    raise_after_held_push,
)
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    planning_limits,
)
from devscene_flow_host.host.run_exits import STILL_PARKED_LINE
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.time_budget import (
    CALL_SECONDS,
    TimeBudget,
    read_deadline,
    set_seconds,
)
from devscene_flow_host.host.ui_test_plan_dispatch import (
    UI_TESTS_WRITER_NODE,
    UiTestPlanExecutor,
    UiTestPlanPromptBuilder,
)
from devscene_flow_host.host.ui_test_plan_exits import act_on_ui_test_plan_exit
from devscene_flow_host.host.ui_test_plan_step import UiTestPlanFunctions
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import AnsweredPair, read_answered_pairs
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    UI_TEST_PLAN_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.ui_test_plan_parks import read_open_update_parks, read_update_pairs

COMMIT_UPDATE_NODE: Final = "commit_update"
TICK_NODE: Final = "tick"
CONTINUED_NODES: Final = (COMMIT_UPDATE_NODE, TICK_NODE)
# The longest run of calls after the writer: the update's commit, then the tick.
FOLLOWING_CALLS: Final = 2


class UiTestPlanBoundary:
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if not any(isinstance(member, Dispatch) for member in pending):
            return None
        return set_seconds(pending, MAX_CONCURRENT_DISPATCHES) + FOLLOWING_CALLS * CALL_SECONDS


async def run_ui_test_plan_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    number = active_review_round(worktree, state_dir, branch)
    if number is None:
        raise RecordError(NO_REVIEW.format(branch=branch))
    graph = bind_review_round(request.graph, number)

    parks = read_open_update_parks(worktree, state_dir, branch, graph.flow, number)
    if parks:
        nodes = dict.fromkeys(origin_node(graph, park.raised_by) for park in parks)
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(nodes)))
        return RowOutcome("park")

    pairs = read_update_pairs(worktree, state_dir, branch, graph.flow, number)
    top_level = read_answered_pairs(worktree, state_dir, branch)
    writer_pairs = [pair for pair in pairs if _raised_by_writer(graph, pair)]

    walker = open_walker(worktree, branch, graph)
    saved: Step | None = None
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError as error:
        request.narrate(LOST_WALK_NARRATION.format(reason=error))

    signals = KillSwitchSignals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=UiTestPlanBoundary(),
            first_exempt=not worked_in_this_drive,
        ),
        request.main_repo,
    )
    latch = HeldPushLatch()
    run_signals = HeldPushSignals(signals, latch)
    counter = FileDispatchCounter(worktree, state_dir)
    if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
        counter.reset()
    functions = UiTestPlanFunctions(
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        narrate=request.narrate,
        observations=request.observations,
        latch=latch,
    )
    limits = planning_limits()
    sessions = NodeSessions(
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrate,
        backoff_seconds=limits.backoff_seconds,
        undelivered_limit=UNDELIVERED_LIMIT,
        run_reports=request.run_reports,
    )
    executor = FirstDispatchExecutor(
        lambda: _executor(request, graph, number, writer_pairs, sessions)
    )
    exit_: RunExit
    try:
        if _continues(saved):
            exit_ = await continue_run(
                walker,
                executor,
                signals=run_signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                outcome=saved.resume_outcome if isinstance(saved, Interrupt) else None,
                functions=functions,
                call_sink=sessions,
            )
        else:
            exit_ = await start_run(
                walker,
                executor,
                signals=run_signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                functions=functions,
                call_sink=sessions,
            )
    finally:
        sessions.close()

    raise_after_held_push(exit_, latch)
    kind = await act_on_ui_test_plan_exit(
        exit_,
        graph=graph,
        walker=walker,
        signals=signals,
        sessions=sessions,
        repo_root=worktree,
        main_repo=request.main_repo,
        home=request.environ.get("HOME"),
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        observations=request.observations,
        narrate=request.narrate,
    )
    return RowOutcome(
        kind, _consumed(request, graph, [pair for pair in pairs if pair in top_level])
    )


def _continues(saved: Step | None) -> bool:
    if isinstance(saved, Call):
        return saved.node in CONTINUED_NODES
    return (
        isinstance(saved, Interrupt)
        and saved.node in CONTINUED_NODES
        and saved.resume == saved.node
    )


def _raised_by_writer(graph: FlowGraph, pair: AnsweredPair) -> bool:
    return origin_node(graph, pair.raised_by) == UI_TESTS_WRITER_NODE


def _executor(
    request: RowRequest,
    graph: FlowGraph,
    number: int,
    pairs: Sequence[AnsweredPair],
    sessions: NodeSessions,
) -> Executor:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    plugin_dir = request.plugin_dir
    contracts = graph_contracts(graph, plugin_dir)
    claude = ClaudeExecutor(
        command=request.command,
        plugin_dir=plugin_dir,
        plugin_name=read_plugin_name(plugin_dir),
        cwd=worktree,
        contracts=contracts,
        inactivity_limit_seconds=NODE_INACTIVITY_LIMIT_SECONDS,
        usage_sink=sessions,
        stream_sink=sessions,
        agent_prompt_builder=UiTestPlanPromptBuilder(
            graph,
            plugin_dir=plugin_dir,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            pairs=pairs,
        ),
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )
    return UiTestPlanExecutor(
        claude,
        graph=graph,
        documents=sessions.return_document,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        narrate=request.narrate,
    )


def _consumed(
    request: RowRequest, graph: FlowGraph, pairs: Sequence[AnsweredPair]
) -> tuple[int, ...]:
    entries = read_committed_ledger_entries(request.worktree, request.state_dir, request.branch)
    landed = any(
        entry.id == UI_TEST_PLAN_ENTRY and entry.mark in RESOLVED_VALUES for entry in entries
    )
    return tuple(
        pair.index
        for pair in pairs
        if function_origin(graph, pair) is not None or (landed and _raised_by_writer(graph, pair))
    )
