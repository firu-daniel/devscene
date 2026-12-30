"""`run_docs_row`: one drive of a docs row's walk, from the survey to the last document, through
`host/single_row.py` → `run_single_row`; and `run_docs_survey_row`, that drive for the
`task_docs_survey` row.

The rule:
- `run_docs_row` is given what differs between a task run and a user-review round: `run`, whose
  section of the target list is worked on; `entry`, the ledger entry; `leave_clean` and
  `used_phase_off_answers`, which `DocsSurveyFunctions` takes; `require_screened`, which
  `ScreenedExecutor` takes; and `reentry_command` and `worked_in_this_drive`, which `run_single_row`
  takes. `run_docs_survey_row` gives `TASK_RUN`, `DOCS_ENTRY`, `require_screened_prompt`,
  `REENTRY_COMMANDS[TASK_ENGINE]`, both flags false and no used answer.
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
- The outcome is `run_single_row`'s but for `consumed`: every pair raised at the row's
  `switched_off` (`host/docs_phase_off.py` → `raised_at_switched_off`) is taken out, then
  `DocsSurveyFunctions.used_phase_off_answers` is added, ascending and without duplicates. So a pair
  raised there is consumed only by a drive that was given it as used or in which
  `settle_docs_phase_off` acted on it, and any other drive leaves it where the next one reads it. An
  error reading the pairs propagates. A pair consumed is archived, so an agent that reports the
  phase off later asks again.
- With a `terminal`, over the same graph, functions and prompt builders:
  - one `TerminalExecutor` stands where the `ClaudeExecutor` does, its heartbeat
    `host/docs_documents_dispatch.py` → `agent_heartbeat`, and no agent flag, MCP file or session
    environment is built. `ScreenedExecutor` goes outside the executor chosen by node, and
    `GuardedDocsFunctions` before the functions, which get `users_checkout`.
  - A drive that `resumes` the graph's flow has both states rebuilt from its `row_state()` before
    anything runs; a state that does not decode is `restored_docs_row`'s `ValueError`. The record's
    `users_paths`, read before the walk goes on, are the paths a refused answer never puts back.
  - `AgentsNeeded` and `PromptEdited` first give `note_consumed` the pairs a row that ended here
    would report as `consumed`; `AgentsNeeded` then has the row call `hold`. Both go on. Any other
    exception notes nothing.

Deliberately not covered:
- Whether the row runs, and where the drive hands off: the engine's, `host/engine_run.py`.
- A round's row, and its re-entry rule: `host/review_docs_run.py`'s.
- Each agent's answer and its log lines: the two dispatch modules'. Each function node's work:
  `host/docs_survey_step.py`'s.
"""

import asyncio
from collections.abc import Iterable
from dataclasses import replace
from pathlib import PurePosixPath
from typing import Final

from graphscene import Dispatch, DispatchNode, Executor, NodeResult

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
    agent_heartbeat,
)
from devscene_flow_host.host.docs_phase_off import raised_at_switched_off
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.docs_row_state import docs_row_state, restored_docs_row
from devscene_flow_host.host.docs_survey_dispatch import (
    SURVEY_NODE,
    DocsSurveyExecutor,
    DocsSurveyPromptBuilder,
    DocsSurveyState,
)
from devscene_flow_host.host.docs_survey_step import DocsSurveyFunctions
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.screened_prompt import PromptEdited, require_screened_prompt
from devscene_flow_host.host.single_row import (
    RowOutcome,
    RowRequest,
    own_answered_pairs,
    run_single_row,
)
from devscene_flow_host.host.terminal_docs_phase import (
    GuardedDocsFunctions,
    RequireScreened,
    ScreenedExecutor,
)
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalExecutor
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.records.clarifications import read_answered_pairs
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
    users_paths: tuple[str, ...],
    *,
    run: str,
    require_screened: RequireScreened,
) -> Executor:
    graph = request.graph
    worktree = request.worktree
    plugin_dir = request.plugin_dir
    home = request.environ.get("HOME")
    contracts = graph_contracts(graph, plugin_dir)
    prompt_builder = _PromptByNode(
        survey=DocsSurveyPromptBuilder(graph, plugin_dir=plugin_dir, state=survey),
        documents=DocsDocumentsPromptBuilder(
            graph,
            plugin_dir=plugin_dir,
            state=documents,
            progress=progress,
            state_dir=request.state_dir,
        ),
    )

    def heartbeat(dispatch: Dispatch) -> str:
        node = graph.nodes.get(dispatch.node)
        if not isinstance(node, DispatchNode):
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        return agent_heartbeat(dispatch.node, node, progress)

    agents: Executor
    if request.terminal is not None:
        agents = TerminalExecutor(
            contracts=contracts,
            prompt_builder=prompt_builder,
            usage_sink=sessions,
            cwd=worktree,
            drive=request.terminal,
            heartbeat=heartbeat,
        )
    else:
        agents = ClaudeExecutor(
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
    by_node = _ExecutorByNode(
        survey=DocsSurveyExecutor(
            agents,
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
            agents,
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
            may_put_back=lambda rel: (
                not any(PurePosixPath(each).is_relative_to(rel) for each in users_paths)
            ),
        ),
    )
    if request.terminal is None:
        return by_node
    return ScreenedExecutor(
        by_node,
        drive=request.terminal,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        require_screened=require_screened,
    )


async def run_docs_survey_row(request: RowRequest) -> RowOutcome:
    return await run_docs_row(
        request,
        run=TASK_RUN,
        entry=DOCS_ENTRY,
        reentry_command=REENTRY_COMMANDS[TASK_ENGINE],
        worked_in_this_drive=False,
        leave_clean=False,
        require_screened=require_screened_prompt,
        used_phase_off_answers=(),
    )


async def run_docs_row(
    request: RowRequest,
    *,
    run: str,
    entry: str,
    reentry_command: str,
    worked_in_this_drive: bool,
    leave_clean: bool,
    require_screened: RequireScreened,
    used_phase_off_answers: tuple[int, ...],
) -> RowOutcome:
    flow = request.graph.flow
    terminal = request.terminal
    survey = DocsSurveyState()
    documents = DocsDocumentsState()
    users_paths: tuple[str, ...] = ()
    if terminal is not None and terminal.resumes(flow):
        survey, documents = restored_docs_row(flow, terminal.row_state())
        store = TerminalRecordStore(request.worktree, request.state_dir, request.branch)
        record = await asyncio.to_thread(store.read)
        users_paths = () if record is None else record.users_paths
    progress = DocsProgressStore(request.worktree, request.state_dir, request.branch)
    latch = HeldPushLatch()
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
        latch=latch,
        run=run,
        entry=entry,
        flow=flow,
        leave_clean=leave_clean,
        users_checkout=terminal is not None,
        used_phase_off_answers=used_phase_off_answers,
    )
    guarded = GuardedDocsFunctions(
        functions,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        home=request.environ.get("HOME"),
        run=run,
    )

    def consumed(own: Iterable[int]) -> tuple[int, ...]:
        pairs = read_answered_pairs(request.worktree, request.state_dir, request.branch)
        phase_off = {pair.index for pair in pairs if raised_at_switched_off(pair, flow)}
        return tuple(sorted({*own} - phase_off | {*functions.used_phase_off_answers}))

    def used_so_far() -> tuple[int, ...]:
        own = own_answered_pairs(request.graph, request.worktree, request.state_dir, request.branch)
        return consumed(pair.index for pair in own)

    try:
        outcome = await run_single_row(
            request,
            latch=latch,
            functions=functions if terminal is None else guarded,
            executor=lambda sessions: _executor(
                request,
                survey,
                documents,
                progress,
                sessions,
                users_paths,
                run=run,
                require_screened=require_screened,
            ),
            pause_phase=DOCS_SURVEY_PAUSE_PHASE,
            already_parked=ALREADY_PARKED_NARRATION,
            reentry_command=reentry_command,
            worked_in_this_drive=worked_in_this_drive,
        )
    except AgentsNeeded:
        if terminal is not None:
            terminal.note_consumed(used_so_far())
            await asyncio.to_thread(
                terminal.hold, flow, docs_row_state(survey, documents), checklist=None
            )
        raise
    except PromptEdited:
        if terminal is not None:
            terminal.note_consumed(used_so_far())
        raise
    return replace(outcome, consumed=consumed(outcome.consumed))
