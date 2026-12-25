"""`run_fix_planning_row`: one drive of a user-review round's fix planning, from its opening checks
to its stop, and `FixPlanBoundary`, the row's stopping points.

The rule: in this order —
1. the kill switch in the main checkout, then the worktree's STOP, each acted on before anything
   else is read or written, with `consumed` `()`;
2. the active user-review round (`records/review_rounds.py` → `active_review_round`), none being a
   `RecordError`, and the graph bound to it;
3. the dispatch counter's reset, then `host/drive_start.py` → `publish_landed`. No restore runs: it
   would remove a person's untracked files. `Observations.note_restore(None)` records that;
4. `decide_fix_plan_entry`. `PlanningDone` is `done` and `StillParked` is `parked`; a `StartWalk`
   runs `start_run`, first narrating `LOST_WALK_NARRATION` when its `lost_walk` is set, and a
   `ContinueWalk` runs `continue_run`. A start at the round first runs `restore_writer_files`: the
   round's commit stages the plan, so what a killed writer left half-revised would land in it;
5. `act_on_fix_plan_exit` on the outcome, its `pending` read from the walker after a `Halt`.
- The executor is `ClaudeExecutor` inside `PlanningExecutor` inside `FixPlanExecutor`, built at the
  first dispatch, so a drive of calls alone reads no agent contract and cuts no prompt.
- `FixPlanBoundary` answers `None` for a set with no dispatch, so a pause or a time stop always
  falls before an agent is sent and after the last commit. Any other set needs `set_seconds` plus
  `FOLLOWING_CALLS` times `CALL_SECONDS`, for the commits and the push after it.
- `consumed` is, ascending, the pairs of this fix plan answered when the drive began that a function
  node raised, and those whose number the answers record in `HEAD` lists. It is `()` when no walk
  ran and the record lists none of them. The record is read after the exit is acted on, since a halt
  may commit the draft that carries it. A pair whose writer asked again, failed, or was killed
  before its draft was committed is left for the next launch.

Deliberately not covered:
- Registering the row, and everything before it in a launch: the engine's, `host/engine_run.py`.
- Changes an interrupted drive left uncommitted: `host/fix_plan_entry.py` → `interrupted_paths`
  names them for the caller.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Final

from graphscene import Call, Dispatch, Executor, FlowGraph, Halt, RunExit, continue_run, start_run

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_origin
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.drive_start import publish_landed
from devscene_flow_host.host.entry_loop import RETURNED_OUTCOME
from devscene_flow_host.host.fix_plan_dispatch import (
    FixPlanExecutor,
    FixPlanPromptBuilder,
    restore_writer_files,
)
from devscene_flow_host.host.fix_plan_entry import applied_answers, decide_fix_plan_entry
from devscene_flow_host.host.fix_plan_exits import FixPlanOutcome, act_on_fix_plan_exit
from devscene_flow_host.host.fix_plan_functions import FixPlanFunctions
from devscene_flow_host.host.fix_plan_graph import (
    INDEX_PATH,
    ROUND_NODE,
    WRITER_NODE,
    bind_review_round,
)
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_entry import (
    ContinueWalk,
    PlanningDone,
    StartWalk,
    StillParked,
)
from devscene_flow_host.host.planning_executor import PlanningExecutor
from devscene_flow_host.host.planning_run import LOST_WALK_NARRATION, graph_contracts
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.row_walk import FirstDispatchExecutor
from devscene_flow_host.host.run_control import (
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    KillSwitchSignals,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.time_budget import (
    CALL_SECONDS,
    TimeBudget,
    read_deadline,
    set_seconds,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.fix_plan_parks import read_fix_plan_pairs
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.run_reports import OUTCOME_KEY

NO_REVIEW: Final = "no user-review file exists for branch '{branch}'"
# The longest run of calls after a set: the lessons commit, the draft commit and the push.
FOLLOWING_CALLS: Final = 3


class FixPlanBoundary:
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if not any(isinstance(member, Dispatch) for member in pending):
            return None
        return set_seconds(pending, MAX_CONCURRENT_DISPATCHES) + FOLLOWING_CALLS * CALL_SECONDS


async def run_fix_planning_row(request: RowRequest) -> RowOutcome:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    signals = KillSwitchSignals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=FixPlanBoundary(),
        ),
        request.main_repo,
    )
    if signals.stop_requested():
        killed = kill_switch_present(request.main_repo)
        stopped = FixPlanOutcome("kill_switch" if killed else "stop_file")
        # A stop names no path of the round, so which round is bound does not matter.
        graph = bind_review_round(request.graph, 1)
        return RowOutcome(await _act(request, stopped, graph, 1, _functions(request, graph, 1)))

    number = active_review_round(worktree, state_dir, branch)
    if number is None:
        raise RecordError(NO_REVIEW.format(branch=branch))
    graph = bind_review_round(request.graph, number)
    functions = _functions(request, graph, number)
    walker = open_walker(worktree, branch, graph)
    counter = FileDispatchCounter(worktree, state_dir)
    counter.reset()
    await publish_landed(
        push_script_path(request.main_repo), worktree, request.narrate, request.observations
    )
    request.observations.note_restore(None)

    index = render_path(graph.paths[INDEX_PATH], state_dir, branch)
    answered = read_fix_plan_pairs(worktree, state_dir, branch, index)
    entry = decide_fix_plan_entry(walker, worktree, state_dir, branch)
    if isinstance(entry, (PlanningDone, StillParked)):
        idle = FixPlanOutcome("done" if isinstance(entry, PlanningDone) else "parked")
        kind = await _act(request, idle, graph, number, functions)
        return RowOutcome(kind, _consumed(request, graph, answered, walked=False))
    if isinstance(entry, StartWalk) and entry.lost_walk is not None:
        request.narrate(LOST_WALK_NARRATION.format(reason=entry.lost_walk))
    if isinstance(entry, StartWalk) and entry.entry == ROUND_NODE:
        await asyncio.to_thread(restore_writer_files, graph, worktree, state_dir, branch, number)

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
    pairs = entry.pairs
    executor = FirstDispatchExecutor(lambda: _executor(request, graph, number, pairs, sessions))
    exit_: RunExit
    try:
        if isinstance(entry, ContinueWalk):
            exit_ = await continue_run(
                walker,
                executor,
                signals=signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                outcome=entry.outcome,
                functions=functions,
                call_sink=sessions,
            )
        else:
            exit_ = await start_run(
                walker,
                executor,
                signals=signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                entry=entry.entry,
                resume=entry.resume,
                functions=functions,
                call_sink=sessions,
            )
    finally:
        sessions.close()

    budget_stop = (
        isinstance(exit_, Halt) and exit_.reason == "pause" and signals.halted_by == "budget"
    )
    outcome = FixPlanOutcome(
        "run",
        exit=exit_,
        sessions=sessions,
        pending=await asyncio.to_thread(walker.current) if isinstance(exit_, Halt) else None,
        time_stop=signals.time_stop if budget_stop else None,
        writer_counts=_writer_counts(sessions),
    )
    kind = await _act(request, outcome, graph, number, functions)
    return RowOutcome(kind, _consumed(request, graph, answered, walked=True))


def _functions(request: RowRequest, graph: FlowGraph, number: int) -> FixPlanFunctions:
    return FixPlanFunctions(
        graph,
        repo_root=request.worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        review_round=number,
        commit_wrapper=commit_wrapper_path(request.main_repo),
        push_script=push_script_path(request.main_repo),
        observations=request.observations,
    )


def _executor(
    request: RowRequest,
    graph: FlowGraph,
    number: int,
    pairs: Sequence[AnsweredPair],
    sessions: NodeSessions,
) -> Executor:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    plugin_dir = request.plugin_dir
    builder = FixPlanPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        pairs=pairs,
    )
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
        agent_prompt_builder=builder,
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )
    return FixPlanExecutor(
        PlanningExecutor(
            claude, graph=graph, repo_root=worktree, state_dir=state_dir, branch=branch
        ),
        builder=builder,
        graph=graph,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
    )


async def _act(
    request: RowRequest,
    outcome: FixPlanOutcome,
    graph: FlowGraph,
    number: int,
    functions: FixPlanFunctions,
) -> StopKind:
    return await act_on_fix_plan_exit(
        outcome,
        graph=graph,
        functions=functions,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        review_round=number,
        wrapper=commit_wrapper_path(request.main_repo),
        observations=request.observations,
        narrate=request.narrate,
        now=datetime.now(UTC),
    )


def _writer_counts(sessions: NodeSessions) -> Mapping[str, object] | None:
    document = sessions.return_document(WRITER_NODE)
    if document is None or document.get(OUTCOME_KEY) != RETURNED_OUTCOME:
        return None
    return document


def _consumed(
    request: RowRequest, graph: FlowGraph, answered: Sequence[AnsweredPair], *, walked: bool
) -> tuple[int, ...]:
    applied = applied_answers(graph, request.worktree, request.state_dir, request.branch).indices
    if not walked and not any(pair.index in applied for pair in answered):
        return ()
    return tuple(
        pair.index
        for pair in answered
        if pair.index in applied or function_origin(graph, pair) is not None
    )
