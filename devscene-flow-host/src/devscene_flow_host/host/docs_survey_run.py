"""`run_docs_survey_row`: one drive of the `task_docs_survey` row's walk, through
`host/single_row.py` → `run_single_row`, which tells the engine whether the docs entry is left open.

The rule:
- The entry, the run and the exits are `run_single_row`'s, with `DocsSurveyFunctions`, the phase
  `DOCS_SURVEY_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`. A drive stopped at `commit`,
  `land` or `tick` is continued there.
- One `DocsSurveyState` per drive is shared by the functions, the prompt builder and the executor. A
  drive stopped at `survey` starts again from `check`, which fills it.
- The executor is a `ClaudeExecutor` with `DocsSurveyPromptBuilder` inside `DocsSurveyExecutor`,
  built at the first dispatch, so a drive that dispatches nothing reads no plugin file.
- A `handed_off` outcome carries `next_entry=DOCS_ENTRY` when the ledger, read after the walk, has
  that entry open, whatever left it so. A `RecordError` of that read propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- The survey's answer and log lines: `host/docs_survey_dispatch.py`. The check, the commit and the
  tick: `host/docs_survey_step.py`.
"""

from dataclasses import replace
from typing import Final

from graphscene import Executor

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.docs_survey_dispatch import (
    DocsSurveyExecutor,
    DocsSurveyPromptBuilder,
    DocsSurveyState,
)
from devscene_flow_host.host.docs_survey_step import DocsSurveyFunctions
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, run_single_row
from devscene_flow_host.records.ledger import DOCS_ENTRY, OPEN_VALUE, read_ledger_entries
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

DOCS_SURVEY_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not surveyed again"
)


def _executor(request: RowRequest, state: DocsSurveyState, sessions: NodeSessions) -> Executor:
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
        agent_prompt_builder=DocsSurveyPromptBuilder(graph, plugin_dir=plugin_dir, state=state),
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )
    return DocsSurveyExecutor(
        claude,
        graph=graph,
        documents=sessions.return_document,
        state=state,
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        home=request.environ.get("HOME"),
        narrate=request.narrate,
        observations=request.observations,
    )


async def run_docs_survey_row(request: RowRequest) -> RowOutcome:
    state = DocsSurveyState()
    outcome = await run_single_row(
        request,
        functions=DocsSurveyFunctions(
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            branch=request.branch,
            state=state,
            narrate=request.narrate,
            observations=request.observations,
        ),
        executor=lambda sessions: _executor(request, state, sessions),
        pause_phase=DOCS_SURVEY_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
    )
    if outcome.kind == "handed_off" and _docs_entry_open(request):
        return replace(outcome, next_entry=DOCS_ENTRY)
    return outcome


def _docs_entry_open(request: RowRequest) -> bool:
    entries = read_ledger_entries(request.worktree, request.state_dir, request.branch)
    return any(entry.id == DOCS_ENTRY and entry.mark == OPEN_VALUE for entry in entries)
