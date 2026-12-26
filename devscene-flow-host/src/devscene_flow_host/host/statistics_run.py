"""`run_statistics_row`: one drive of the `task_branch_statistics` row's walk, through
`host/single_row.py` → `run_single_row`. The graph dispatches the writer once at `write`, then
commits its file at `commit` or ticks the ledger entry alone at `tick`.

The rule:
- The entry, the run and the exits are `run_single_row`'s, with `StatisticsFunctions` over
  `STATISTICS_ENTRY` and `STATISTICS_ARTIFACT` with `require_change` false, the phase
  `STATISTICS_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`. A drive stopped at `commit` or
  `tick` is continued there, so it never dispatches the writer again.
- The executor is `statistics_executor`'s: a `ClaudeExecutor` with `CorePromptBuilder` inside
  `StatisticsExecutor`, built at the first dispatch, so a resumed commit reads no plugin file.
- With a `terminal`, over the same graph, functions, contracts and prompt builder:
  - A `TerminalExecutor` stands where the `ClaudeExecutor` does, and no agent flag, MCP file or
    session environment is built. `ScreenedExecutor` goes outside `StatisticsExecutor`, and
    `GuardedClosingFunctions` before the functions.
  - Before a walk that would start at the writer, `asked_before_agent` checks the statistics file,
    and a refusal ends the row as `park` with nothing run. No such check is made when the drive
    `resumes` the row, a park of the row is open, `STATISTICS_ENTRY` is resolved in the ledger, or
    the saved walk stands at a function node, whose own guard asks.
  - `ClosingFilesRecord` forgets the file before its writer is handed out, so what an interrupted
    writer left is the run's, and notes it once a return was taken, so a later edit is the user's.
  - `AgentsNeeded` and `PromptEdited` first give `note_consumed` the row's own answered pairs;
    `AgentsNeeded` then has the row call `hold`, with an empty state. Both go on.
- That PAUSE and the budget never stop the drive between `write` and `commit`, while STOP does, is
  the graph's `atomicWithPredecessor`.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The writer's log lines, the commit and the tick: `host/statistics_step.py`.
- A user's edit made while the saved walk waits at `write` with no writer handed out, after a PAUSE
  or an edited task prompt. `host/closing_files.py` reads that walk as an interrupted writer's, so
  the edit counts as the run's.
"""

import asyncio
from typing import Final, TypeAlias

from graphscene import Call, Dispatch, Executor, FunctionHost, Interrupt, NodeResult

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.agent_prompts import CorePromptBuilder
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.row_walk import open_park_nodes
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import (
    RowOutcome,
    RowRequest,
    own_answered_pairs,
    run_single_row,
)
from devscene_flow_host.host.statistics_step import (
    STATISTICS_ARTIFACT,
    StatisticsExecutor,
    StatisticsFunctions,
    statistics_path,
)
from devscene_flow_host.host.terminal_closing import asked_before_agent, guarded_functions
from devscene_flow_host.host.terminal_docs_phase import ScreenedExecutor
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalExecutor
from devscene_flow_host.host.users_changes import plain_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    STATISTICS_ENTRY,
    read_ledger_entries,
)
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

STATISTICS_PAUSE_PHASE: Final = "D"
WRITER_NODE: Final = "write"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not written again"
)

StatisticsRequest: TypeAlias = RowRequest
StatisticsOutcome: TypeAlias = RowOutcome


class _RecordedWriter:
    def __init__(self, inner: Executor, *, record: ClosingFilesRecord, rel: str) -> None:
        self._inner = inner
        self._record = record
        self._rel = rel

    async def run(self, dispatch: Dispatch) -> NodeResult:
        try:
            result = await self._inner.run(dispatch)
        except AgentsNeeded:
            await asyncio.to_thread(self._record.forget, self._rel)
            raise
        await asyncio.to_thread(self._record.note, self._rel)
        return result


def statistics_executor(request: StatisticsRequest, sessions: NodeSessions) -> Executor:
    graph = request.graph
    worktree = request.worktree
    plugin_dir = request.plugin_dir
    contracts = graph_contracts(graph, plugin_dir)
    prompt_builder = CorePromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
    )
    writer: Executor
    if request.terminal is not None:
        writer = _RecordedWriter(
            TerminalExecutor(
                contracts=contracts,
                prompt_builder=prompt_builder,
                usage_sink=sessions,
                cwd=worktree,
                drive=request.terminal,
            ),
            record=ClosingFilesRecord(worktree, request.state_dir, request.branch),
            rel=_statistics_file(request),
        )
    else:
        writer = ClaudeExecutor(
            command=request.command,
            plugin_dir=plugin_dir,
            plugin_name=read_plugin_name(plugin_dir),
            cwd=worktree,
            contracts=contracts,
            inactivity_limit_seconds=NODE_INACTIVITY_LIMIT_SECONDS,
            usage_sink=sessions,
            stream_sink=sessions,
            agent_prompt_builder=prompt_builder,
            session_args=session_args(
                request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
            ),
            agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
            env=session_env(request.environ, venv=request.venv),
        )
    statistics = StatisticsExecutor(
        writer,
        graph=graph,
        documents=sessions.return_document,
        narrate=request.narrate,
        observations=request.observations,
    )
    if request.terminal is None:
        return statistics
    return ScreenedExecutor(
        statistics,
        drive=request.terminal,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
    )


async def run_statistics_row(request: StatisticsRequest) -> StatisticsOutcome:
    flow = request.graph.flow
    terminal = request.terminal
    latch = HeldPushLatch()
    functions: FunctionHost = StatisticsFunctions(
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        narrate=request.narrate,
        observations=request.observations,
        latch=latch,
        entry=STATISTICS_ENTRY,
        artifact=STATISTICS_ARTIFACT,
        require_change=False,
    )
    if terminal is not None:
        guard = guarded_functions(request, functions)
        functions = guard
        if (
            not terminal.resumes(flow)
            and await asyncio.to_thread(_starts_at_the_writer, request)
            and await asked_before_agent(
                request,
                guard,
                node=WRITER_NODE,
                rel=_statistics_file(request),
                already_parked=ALREADY_PARKED_NARRATION,
            )
        ):
            return RowOutcome("park", _own_answers(request))
    try:
        return await run_single_row(
            request,
            latch=latch,
            functions=functions,
            executor=lambda sessions: statistics_executor(request, sessions),
            pause_phase=STATISTICS_PAUSE_PHASE,
            already_parked=ALREADY_PARKED_NARRATION,
        )
    except AgentsNeeded:
        if terminal is not None:
            terminal.note_consumed(_own_answers(request))
            await asyncio.to_thread(terminal.hold, flow, {}, checklist=None)
        raise
    except PromptEdited:
        if terminal is not None:
            terminal.note_consumed(_own_answers(request))
        raise


def _statistics_file(request: StatisticsRequest) -> str:
    return plain_path(statistics_path(request.state_dir, request.branch))


def _own_answers(request: StatisticsRequest) -> tuple[int, ...]:
    pairs = own_answered_pairs(request.graph, request.worktree, request.state_dir, request.branch)
    return tuple(pair.index for pair in pairs)


def _starts_at_the_writer(request: StatisticsRequest) -> bool:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    if open_park_nodes(request.graph, worktree, state_dir, branch):
        return False
    entries = read_ledger_entries(worktree, state_dir, branch)
    if any(entry.id == STATISTICS_ENTRY and entry.mark in RESOLVED_VALUES for entry in entries):
        return False
    try:
        saved = open_walker(worktree, branch, request.graph).current()
    except ValueError:
        return True
    return not isinstance(saved, (Call, Interrupt))
