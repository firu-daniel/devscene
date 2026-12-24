"""`run_docs_row`: one drive of a docs row's walk, from the survey to the last document, through
`host/single_row.py` → `run_single_row`; and `run_docs_survey_row`, that drive for the
`task_docs_survey` row.

The rule:
- `run_docs_row` is given what differs between a task run and a user-review round: `run`, whose
  section of the target list is worked on; `entry`, the ledger entry; `leave_clean`, which
  `DocsSurveyFunctions` takes; and `reentry_command` and `worked_in_this_drive`, which
  `run_single_row` takes. `run_docs_survey_row` gives `TASK_RUN`, `DOCS_ENTRY`,
  `REENTRY_COMMANDS[TASK_ENGINE]` and both flags false.
- The walk's entry, the run and the exits are `run_single_row`'s, with `DocsSurveyFunctions`, the
  phase `DOCS_SURVEY_PAUSE_PHASE` and the text `ALREADY_PARKED_NARRATION`. A drive stopped at a
  function node is continued there.
- One `DocsSurveyState`, one `DocsDocumentsState` and one `DocsProgressStore` per drive are shared
  by the functions, the prompt builders and the executors. A drive stopped at a dispatch starts
  again from `check`, which fills the first for a survey; `next` fills the second for a document.
- The executor is one `ClaudeExecutor`, built at the first dispatch, so a drive that dispatches
  nothing reads no plugin file. Its prompt builder and the executor around it are chosen by node:
  `host/docs_survey_dispatch.py`'s for `SURVEY_NODE`, `host/docs_documents_dispatch.py`'s for every
  other.
- The outcome is `run_single_row`'s but for `consumed`: every pair raised by exactly
  `<flow> <SWITCHED_OFF_NODE>` + `RAISED_BY_SUFFIX` (`raised_at_switched_off`) is taken out, then
  `DocsSurveyFunctions.used_phase_off_answers` is added, ascending and without duplicates. So a pair
  raised there is consumed only by a drive in which `settle_docs_phase_off` acted on it, and a drive
  that ends before that leaves it where the next one reads it. An error reading the pairs
  propagates.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- A round's row, and its re-entry rule: `host/review_docs_run.py`'s.
- Each agent's answer and its log lines: the two dispatch modules'. Each function node's work:
  `host/docs_survey_step.py`'s.
"""

from dataclasses import replace
from typing import Final

from graphscene import Dispatch, Executor, NodeResult

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.claude_executor import (
    NODE_INACTIVITY_LIMIT_SECONDS,
    AgentPromptBuilder,
    ClaudeExecutor,
)
from devscene_flow_host.host.docs_documents_dispatch import (
    DocsDocumentsExecutor,
    DocsDocumentsPromptBuilder,
    DocsDocumentsState,
)
from devscene_flow_host.host.docs_phase_off import SWITCHED_OFF_NODE
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.docs_survey_dispatch import (
    SURVEY_NODE,
    DocsSurveyExecutor,
    DocsSurveyPromptBuilder,
    DocsSurveyState,
)
from devscene_flow_host.host.docs_survey_step import DocsSurveyFunctions
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, run_single_row
from devscene_flow_host.records.clarifications import AnsweredPair, read_answered_pairs
from devscene_flow_host.records.docs_targets import TASK_RUN
from devscene_flow_host.records.ledger import DOCS_ENTRY, TASK_ENGINE
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

DOCS_SURVEY_PAUSE_PHASE: Final = "D"
ALREADY_PARKED_NARRATION: Final = (
    "D: the park raised by {node} is still unanswered; not surveyed again"
)


class _PromptByNode:
    def __init__(self, *, survey: AgentPromptBuilder, documents: AgentPromptBuilder) -> None:
        self._survey = survey
        self._documents = documents

    def __call__(self, dispatch: Dispatch) -> str:
        build = self._survey if dispatch.node == SURVEY_NODE else self._documents
        return build(dispatch)


class _ExecutorByNode:
    def __init__(self, *, survey: Executor, documents: Executor) -> None:
        self._survey = survey
        self._documents = documents

    async def run(self, dispatch: Dispatch) -> NodeResult:
        executor = self._survey if dispatch.node == SURVEY_NODE else self._documents
        return await executor.run(dispatch)


def _executor(
    request: RowRequest,
    survey: DocsSurveyState,
    documents: DocsDocumentsState,
    progress: DocsProgressStore,
    sessions: NodeSessions,
    *,
    run: str,
) -> Executor:
    graph = request.graph
    worktree = request.worktree
    plugin_dir = request.plugin_dir
    home = request.environ.get("HOME")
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
        agent_prompt_builder=_PromptByNode(
            survey=DocsSurveyPromptBuilder(graph, plugin_dir=plugin_dir, state=survey),
            documents=DocsDocumentsPromptBuilder(
                graph,
                plugin_dir=plugin_dir,
                state=documents,
                progress=progress,
                state_dir=request.state_dir,
            ),
        ),
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )
    return _ExecutorByNode(
        survey=DocsSurveyExecutor(
            claude,
            graph=graph,
            documents=sessions.return_document,
            state=survey,
            repo_root=worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            branch=request.branch,
            home=home,
            narrate=request.narrate,
            observations=request.observations,
            run=run,
        ),
        documents=DocsDocumentsExecutor(
            claude,
            graph=graph,
            documents=sessions.return_document,
            state=documents,
            progress=progress,
            repo_root=worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            home=home,
            narrate=request.narrate,
            observations=request.observations,
        ),
    )


async def run_docs_survey_row(request: RowRequest) -> RowOutcome:
    return await run_docs_row(
        request,
        run=TASK_RUN,
        entry=DOCS_ENTRY,
        reentry_command=REENTRY_COMMANDS[TASK_ENGINE],
        worked_in_this_drive=False,
        leave_clean=False,
    )


async def run_docs_row(
    request: RowRequest,
    *,
    run: str,
    entry: str,
    reentry_command: str,
    worked_in_this_drive: bool,
    leave_clean: bool,
) -> RowOutcome:
    survey = DocsSurveyState()
    documents = DocsDocumentsState()
    progress = DocsProgressStore(request.worktree, request.state_dir, request.branch)
    flow = request.graph.flow
    functions = DocsSurveyFunctions(
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        home=request.environ.get("HOME"),
        state=survey,
        documents=documents,
        progress=progress,
        narrate=request.narrate,
        observations=request.observations,
        run=run,
        entry=entry,
        flow=flow,
        leave_clean=leave_clean,
    )
    outcome = await run_single_row(
        request,
        functions=functions,
        executor=lambda sessions: _executor(
            request, survey, documents, progress, sessions, run=run
        ),
        pause_phase=DOCS_SURVEY_PAUSE_PHASE,
        already_parked=ALREADY_PARKED_NARRATION,
        reentry_command=reentry_command,
        worked_in_this_drive=worked_in_this_drive,
    )
    pairs = read_answered_pairs(request.worktree, request.state_dir, request.branch)
    phase_off = {pair.index for pair in pairs if raised_at_switched_off(pair, flow)}
    consumed = {*outcome.consumed} - phase_off | {*functions.used_phase_off_answers}
    return replace(outcome, consumed=tuple(sorted(consumed)))


def raised_at_switched_off(pair: AnsweredPair, flow: str) -> bool:
    return pair.raised_by == f"{flow} {SWITCHED_OFF_NODE}{RAISED_BY_SUFFIX}"
