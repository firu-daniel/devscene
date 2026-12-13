"""`run_statistics_row`: one drive of the `task_branch_statistics` row's walk, run with GraphScene's
`start_run` / `continue_run` to its `RunExit`, and acted on. The graph dispatches the writer once
at `write`, then commits its file at `commit` or ticks the ledger entry alone at `tick`.

The rule:
- The entry, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting
  as none, decided in this order:
  - any node of the graph in `host/row_walk.py` → `open_park_nodes` is `park`: `run_exits.
    STILL_PARKED_LINE` is narrated with those nodes, joined by `, `, and nothing runs or is
    written (`harness-runs/lessons.md` → "A park is left only by its answer");
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued with
    its `resume_outcome` when `host/call_failures.py` → `answered_function_interrupt` holds for
    this graph's own answered pairs; otherwise it is `park` as above;
  - a saved `Call` is continued with `outcome=None`, so a drive stopped at `commit` or `tick`
    never dispatches the writer again;
  - anything else is `start_run` from the graph's start, `write`.
- The run: `FileRunSignals` with `EverySet(MAX_CONCURRENT_DISPATCHES)` as its boundary and a
  `TimeBudget` over `read_deadline(environ)`, wrapped in `KillSwitchSignals` over the main
  checkout; a `FileDispatchCounter` never reset, created at `0` when its file is absent;
  `planning_limits()`; `call_failures.FAILURE_OUTCOME`; one `NodeSessions` as launch, call, usage
  and stream sink, closed in a `finally`; `StatisticsFunctions`; and a `ClaudeExecutor` with
  `CorePromptBuilder` inside `StatisticsExecutor`, built at the first dispatch, so a resumed
  commit reads no plugin file. That PAUSE and the budget never stop the drive between `write` and
  `commit`, while STOP does, is the graph's `atomicWithPredecessor`.
- Acting on the exit:
  - `End` is `handed_off`;
  - an `Interrupt` bound `ASK_BINDING` at function node `N` is `park`, its title and body
    `call_failures.function_failure_park`'s over the node's `launch_result`, written through
    `park_once`, raised by `task_branch_statistics <N>`;
  - `Halt("stop")` is `run_exits.act_on_exit` over `PlanningOutcome("kill_switch")` while the kill
    switch is present, else `PlanningOutcome("stop_file")`;
  - `Halt("pause")` and `Halt("undelivered")` write `run_records.write_pause` with phase
    `STATISTICS_PAUSE_PHASE` over `pending_node`, and narrate `run_exits.PAUSED_LINE`; a pause the
    budget raised carries the signals' `time_stop` in its next step and is `budget`;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`.
- This graph's own answered pairs are those raised by exactly `<flow> <node>` +
  `run_records.RAISED_BY_SUFFIX`: `commit` is a node id other graphs use, so a bare or foreign
  origin is never this row's. `consumed` is their indices, ascending, whenever a walk ran;
  `session_rows` is the sessions' rows.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The writer's log lines, the commit and the tick: `host/statistics_step.py`.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    End,
    Executor,
    FlowGraph,
    FunctionNode,
    Halt,
    Interrupt,
    RunExit,
    Stop,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.agent_prompts import CorePromptBuilder
from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    answered_function_interrupt,
    function_failure_park,
)
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome, graph_contracts
from devscene_flow_host.host.row_walk import (
    NO_NODE,
    FirstDispatchExecutor,
    KillSwitchSignals,
    open_park_nodes,
    park_once,
    pending_node,
)
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.run_exits import (
    PAUSED_LINE,
    STILL_PARKED_LINE,
    StopKind,
    act_on_exit,
)
from devscene_flow_host.host.run_gates_run import (
    ASK_BINDING,
    BUDGET_NEXT_STEP,
    PAUSE_NEXT_STEP,
    UNBOUND_EXIT,
)
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_pause
from devscene_flow_host.host.statistics_step import StatisticsExecutor, StatisticsFunctions
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

STATISTICS_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not written again"
)


@dataclass(frozen=True)
class StatisticsRequest:
    """`RunGatesRequest`'s fields but its process-table reader, meaning what they mean there."""

    branch: str
    worktree: Path
    main_repo: Path
    state_dir: str
    graph: FlowGraph
    log_path: Path
    formatter: str
    observations: Observations
    narrate: Callable[[str], None]
    environ: Mapping[str, str]
    plugin_dir: Path
    plugin_dir_added: bool
    command: tuple[str, ...]
    shared_args: tuple[str, ...]
    venv: Path | None
    scratch: Path


@dataclass(frozen=True)
class StatisticsOutcome:
    kind: StopKind
    consumed: tuple[int, ...] = ()
    session_rows: tuple[str, ...] = ()


def _executor(request: StatisticsRequest, sessions: NodeSessions) -> Executor:
    graph = request.graph
    worktree = request.worktree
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
        agent_prompt_builder=CorePromptBuilder(
            graph,
            plugin_dir=plugin_dir,
            repo_root=worktree,
            state_dir=request.state_dir,
            branch=request.branch,
        ),
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )
    return StatisticsExecutor(
        claude,
        graph=graph,
        documents=sessions.return_document,
        narrate=request.narrate,
        observations=request.observations,
    )


async def run_statistics_row(request: StatisticsRequest) -> StatisticsOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    walker = open_walker(worktree, branch, graph)
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None

    standing = await asyncio.to_thread(open_park_nodes, graph, worktree, state_dir, branch)
    if standing:
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(standing)))
        return StatisticsOutcome("park")
    raisers = {f"{graph.flow} {node}{RAISED_BY_SUFFIX}" for node in graph.nodes}
    pairs = [
        pair
        for pair in read_answered_pairs(worktree, state_dir, branch)
        if pair.raised_by in raisers
    ]
    outcome: str | None = None
    continuing = isinstance(saved, Call)
    if (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        if not answered_function_interrupt(graph, saved, pairs):
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=saved.node))
            return StatisticsOutcome("park")
        outcome, continuing = saved.resume_outcome, True

    limits = planning_limits()
    sessions = NodeSessions(
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrate,
        backoff_seconds=limits.backoff_seconds,
        undelivered_limit=UNDELIVERED_LIMIT,
    )
    signals = KillSwitchSignals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=EverySet(MAX_CONCURRENT_DISPATCHES),
        ),
        request.main_repo,
    )
    exit_: RunExit
    try:
        counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            counter.reset()
        functions = StatisticsFunctions(
            repo_root=worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            narrate=request.narrate,
            observations=request.observations,
        )
        executor = FirstDispatchExecutor(lambda: _executor(request, sessions))
        if continuing:
            exit_ = await continue_run(
                walker,
                executor,
                signals=signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                outcome=outcome,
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
                functions=functions,
                call_sink=sessions,
            )
    finally:
        sessions.close()

    kind = await _act(request, walker, sessions, signals, exit_)
    return StatisticsOutcome(kind, tuple(pair.index for pair in pairs), sessions.rows)


async def _act(
    request: StatisticsRequest,
    walker: Walker,
    sessions: NodeSessions,
    signals: KillSwitchSignals,
    exit_: RunExit,
) -> StopKind:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        return "handed_off"
    if isinstance(exit_, Interrupt) and exit_.binding == ASK_BINDING:
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            park = function_failure_park(node, sessions.launch_result(node.id))
            await park_once(
                graph=graph,
                node=node.id,
                title=park.title,
                body=park.body,
                repo_root=request.worktree,
                state_dir=state_dir,
                branch=branch,
                narrate=request.narrate,
                already_parked=ALREADY_PARKED_NARRATION.format(node=node.id),
            )
            return "park"
    if isinstance(exit_, Halt) and exit_.reason == "stop":
        killed = kill_switch_present(request.main_repo)
        return await act_on_exit(
            PlanningOutcome("kill_switch" if killed else "stop_file"),
            graph=graph,
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            wrapper=commit_wrapper_path(request.main_repo),
            observations=request.observations,
            narrate=request.narrate,
            now=datetime.now(UTC),
        )
    if isinstance(exit_, Halt) and exit_.reason in ("pause", "undelivered"):
        pending = await pending_node(walker)
        budget = exit_.reason == "pause" and signals.halted_by == "budget"
        if budget:
            next_step = BUDGET_NEXT_STEP.format(node=pending, detail=signals.time_stop)
        else:
            next_step = PAUSE_NEXT_STEP.format(node=pending)
        await asyncio.to_thread(
            write_pause,
            request.worktree,
            state_dir,
            branch,
            phase=STATISTICS_PAUSE_PHASE,
            next_step=next_step,
            now=datetime.now(UTC),
        )
        request.narrate(PAUSED_LINE.format(branch=branch, phase=STATISTICS_PAUSE_PHASE))
        if exit_.reason == "undelivered":
            return "undelivered"
        return "budget" if budget else "pause"
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )
