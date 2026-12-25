"""`run_catalog_row`: one drive of the `docs_catalog_documents` graph's walk, through
`host/single_row.py` → `run_single_row`, answering whether the docs catalog run may go on or an
entry was left open; with `CatalogFunctions`, the graph's function nodes as one GraphScene
`FunctionHost`, and `CATALOG_FUNCTIONS`, the table of their step-mode outcomes.

The rule:
- `next_catalog_entry` is `host/next_catalog_entry.py` → `NextCatalogEntry`; `commit_catalog_entry`
  and `leave_catalog_entry` are `host/catalog_commits.py` → `CatalogCommits`' `save` and `leave`;
  `write_catalog_summary` and `commit_catalog_summary` are `host/catalog_summary.py` →
  `CatalogSummary`'s `write` and `commit`. An unknown function raises `LookupError`.
- One `CatalogState` and one `DocsProgressStore` per drive are shared by the functions, the prompt
  builder and the executor.
- The executor is built at the first dispatch, so a drive that dispatches nothing reads no plugin
  file. Only when `phases.parity` is `True` does it keep a writer's parity gaps and give the prompt
  builder a parity name: `parity.referenceName`, or `DEFAULT_PARITY_NAME` when that is unset.
- With a `terminal`, `DocsDocumentsExecutor` wraps a `TerminalExecutor` with the same prompt
  builder, and no agent flag, MCP file or session environment is built, since no session is
  launched. When `AgentsNeeded` passes, the row calls `hold` with `CatalogState`'s target and the
  request's `screened_checklist`, and the exception goes on. A drive that `resumes` the graph's flow
  has the target rebuilt from its `row_state()` before anything runs; a state that does not decode
  is a `ValueError` naming the flow.
- `worked_in_this_drive` is true, because the start has already run a session: no step is exempt
  from the job's time check.
- A walk that ends with `CatalogState.left` set is `unfinished`; every other outcome is
  `run_single_row`'s as it came.

Deliberately not covered:
- Whether the row runs, and what its answer does to the drive: the engine's, `host/engine_run.py`.
- Each agent's answer and its log lines: `host/docs_documents_dispatch.py`'s.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import asdict, fields, replace
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Executor, NodeResult

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.catalog_commits import CATALOG_PHASE, CatalogCommits
from devscene_flow_host.host.catalog_dispatch import (
    CatalogPromptBuilder,
    CatalogState,
    CatalogTarget,
)
from devscene_flow_host.host.catalog_summary import CatalogSummary
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.docs_documents_dispatch import WRITE_NODE, DocsDocumentsExecutor
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.next_catalog_entry import LEFT_OUTCOME, NextCatalogEntry
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.run_complete_step import WRITTEN_OUTCOME
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.single_row import (
    BAD_ROW_STATE,
    RowOutcome,
    RowRequest,
    run_single_row,
)
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalExecutor
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.ledger import DOCS_ENGINE
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

NEXT_CATALOG_ENTRY: Final = "next_catalog_entry"
COMMIT_CATALOG_ENTRY: Final = "commit_catalog_entry"
LEAVE_CATALOG_ENTRY: Final = "leave_catalog_entry"
WRITE_CATALOG_SUMMARY: Final = "write_catalog_summary"
COMMIT_CATALOG_SUMMARY: Final = "commit_catalog_summary"
CATALOG_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        # The graph names the outcome that leads to `write` as that node.
        NEXT_CATALOG_ENTRY: WRITE_NODE,
        COMMIT_CATALOG_ENTRY: COMMITTED_OUTCOME,
        LEAVE_CATALOG_ENTRY: LEFT_OUTCOME,
        WRITE_CATALOG_SUMMARY: WRITTEN_OUTCOME,
        COMMIT_CATALOG_SUMMARY: COMMITTED_OUTCOME,
    }
)
DEFAULT_PARITY_NAME: Final = "reference implementation"
ALREADY_PARKED_NARRATION: Final = (
    f"{CATALOG_PHASE}: the park raised by {{node}} is still unanswered; not asked again"
)


class CatalogFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        environ: Mapping[str, str],
        state: CatalogState,
        progress: DocsProgressStore,
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
    ) -> None:
        home = environ.get("HOME")
        self._next = NextCatalogEntry(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            home=home,
            state=state,
            progress=progress,
            narrate=narrate,
        )
        self._commits = CatalogCommits(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            home=home,
            state=state,
            progress=progress,
            narrate=narrate,
            observations=observations,
            latch=latch,
        )
        self._summary = CatalogSummary(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            environ=environ,
            narrate=narrate,
            observations=observations,
            latch=latch,
        )

    def provides(self, function: str) -> bool:
        return function in CATALOG_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == NEXT_CATALOG_ENTRY:
            return await self._next.run()
        if call.function == COMMIT_CATALOG_ENTRY:
            return await self._commits.save()
        if call.function == LEAVE_CATALOG_ENTRY:
            return await self._commits.leave()
        if call.function == WRITE_CATALOG_SUMMARY:
            return await self._summary.write()
        if call.function == COMMIT_CATALOG_SUMMARY:
            return await self._summary.commit()
        raise LookupError(f"CatalogFunctions provides no function '{call.function}'")


def _executor(
    request: RowRequest,
    state: CatalogState,
    progress: DocsProgressStore,
    sessions: NodeSessions,
) -> Executor:
    graph = request.graph
    worktree = request.worktree
    plugin_dir = request.plugin_dir
    contracts = graph_contracts(graph, plugin_dir)
    config = read_config(worktree)
    parity = config.phases["parity"] is True
    parity_name = config.reference_name
    if parity_name is None:
        parity_name = DEFAULT_PARITY_NAME
    prompt_builder = CatalogPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        state=state,
        progress=progress,
        parity_name=parity_name if parity else None,
    )
    agents: Executor
    if request.terminal is not None:
        agents = TerminalExecutor(
            contracts=contracts,
            prompt_builder=prompt_builder,
            usage_sink=sessions,
            cwd=worktree,
            drive=request.terminal,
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
    return DocsDocumentsExecutor(
        agents,
        graph=graph,
        documents=sessions.return_document,
        state=state,
        progress=progress,
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        home=request.environ.get("HOME"),
        narrate=request.narrate,
        observations=request.observations,
        phase=CATALOG_PHASE,
        keep_gaps=parity,
    )


def _row_state(state: CatalogState) -> dict[str, object]:
    target = state.target
    if target is None:
        return {"target": None}
    return {"target": {**asdict(target), "existing": list(target.existing)}}


def _catalog_state(flow: str, stored: Mapping[str, object]) -> CatalogState:
    try:
        if set(stored) != {"target"}:
            raise ValueError("its keys are not the row's")
        target = stored["target"]
        return CatalogState(None if target is None else _catalog_target(target))
    except ValueError as error:
        raise ValueError(BAD_ROW_STATE.format(flow=flow, cause=error)) from None


def _catalog_target(value: object) -> CatalogTarget:
    if not isinstance(value, dict) or set(value) != {each.name for each in fields(CatalogTarget)}:
        raise ValueError("the target's keys are not an entry's")
    existing, line, index = value["existing"], value["line"], value["index"]
    if not isinstance(existing, list):
        raise ValueError("existing is not a list")
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if type(line) is not int:
        raise ValueError("line is not a number")
    if not isinstance(index, bool):
        raise ValueError("index is not a boolean")
    return CatalogTarget(
        slug=_string(value["slug"]),
        path=_string(value["path"]),
        doc_type=_string(value["doc_type"]),
        title=_string(value["title"]),
        entry=_string(value["entry"]),
        existing=tuple(_string(path) for path in existing),
        digest=_string(value["digest"]),
        line=line,
        index=index,
    )


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("a value is not a string")
    return value


async def run_catalog_row(request: RowRequest) -> RowOutcome:
    flow = request.graph.flow
    terminal = request.terminal
    state = CatalogState()
    if terminal is not None and terminal.resumes(flow):
        state = _catalog_state(flow, terminal.row_state())
    progress = DocsProgressStore(request.worktree, request.state_dir, request.branch)
    latch = HeldPushLatch()
    try:
        outcome = await run_single_row(
            request,
            latch=latch,
            functions=CatalogFunctions(
                repo_root=request.worktree,
                main_repo=request.main_repo,
                state_dir=request.state_dir,
                branch=request.branch,
                environ=request.environ,
                state=state,
                progress=progress,
                narrate=request.narrate,
                observations=request.observations,
                latch=latch,
            ),
            executor=lambda sessions: _executor(request, state, progress, sessions),
            pause_phase=CATALOG_PHASE,
            already_parked=ALREADY_PARKED_NARRATION,
            reentry_command=REENTRY_COMMANDS[DOCS_ENGINE],
            worked_in_this_drive=True,
        )
    except AgentsNeeded:
        if terminal is not None:
            await asyncio.to_thread(
                terminal.hold, flow, _row_state(state), checklist=request.screened_checklist
            )
        raise
    if outcome.kind == "handed_off" and state.left:
        return replace(outcome, kind="unfinished")
    return outcome
