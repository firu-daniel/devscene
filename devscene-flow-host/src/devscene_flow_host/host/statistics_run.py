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
- That PAUSE and the budget never stop the drive between `write` and `commit`, while STOP does, is
  the graph's `atomicWithPredecessor`.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The writer's log lines, the commit and the tick: `host/statistics_step.py`.
"""

from typing import Final, TypeAlias

from graphscene import Executor

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.agent_prompts import CorePromptBuilder
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, run_single_row
from devscene_flow_host.host.statistics_step import (
    STATISTICS_ARTIFACT,
    StatisticsExecutor,
    StatisticsFunctions,
)
from devscene_flow_host.records.ledger import STATISTICS_ENTRY
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

STATISTICS_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not written again"
)

StatisticsRequest: TypeAlias = RowRequest
StatisticsOutcome: TypeAlias = RowOutcome


def statistics_executor(request: StatisticsRequest, sessions: NodeSessions) -> Executor:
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
    latch = HeldPushLatch()
    return await run_single_row(
        request,
        latch=latch,
        functions=StatisticsFunctions(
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
        ),
        executor=lambda sessions: statistics_executor(request, sessions),
        pause_phase=STATISTICS_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
    )
