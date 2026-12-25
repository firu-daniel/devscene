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
  digest of the checklist the run may commit, and the exception goes on. A drive that `resumes` the
  graph's flow has the target rebuilt from its `row_state()` before anything runs; a state that does
  not decode is a `ValueError` naming the flow. Its `users_paths`, read before the walk goes on, are
  the paths a refused answer never puts back.
- With a `terminal`, `GuardedCatalogFunctions` stands before the functions, and what it refuses is a
  `Failed("agent", …)` with the inner function not run:
  - `next_catalog_entry` and `commit_catalog_entry`, when the checklist on disk is not the one the
    run may commit: the request's `screened_checklist` and, after a committed document, `HEAD`'s.
    The row then raises `ChecklistEdited`, and no question is written;
  - those two and both summary functions, when `host/users_changes.py` → `users_changes` names a
    path or cannot be read. The graph then asks.
- `worked_in_this_drive` is true, because the start has already run a session: no step is exempt
  from the job's time check.
- A walk that ends with `CatalogState.left` set is `unfinished`; every other outcome is
  `run_single_row`'s as it came.

Deliberately not covered:
- Whether the row runs, and what its answer does to the drive: the engine's, `host/engine_run.py`.
- Each agent's answer and its log lines: `host/docs_documents_dispatch.py`'s.
- A user's edit made while a guarded function is running, between its check and its commit.
"""

import asyncio
import contextlib
import hashlib
from collections.abc import Callable, Mapping
from dataclasses import asdict, fields, replace
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Executor, Failed, FunctionHost, NodeResult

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
from devscene_flow_host.host.docs_progress import DocsProgressStore, document_digest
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
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.users_changes import (
    ChecklistEdited,
    ChecklistEditLatch,
    users_changes,
)
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_file
from devscene_flow_host.records.ledger import DOCS_ENGINE
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.text import encodable_line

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
_READS_CHECKLIST: Final = frozenset({NEXT_CATALOG_ENTRY, COMMIT_CATALOG_ENTRY})
_GUARDED: Final = _READS_CHECKLIST | {WRITE_CATALOG_SUMMARY, COMMIT_CATALOG_SUMMARY}
CHECKLIST_EDITED_CAUSE: Final = "the docs checklist has changed since it was screened"
USERS_CHANGES_CAUSE: Final = (
    "you have uncommitted changes in files this run would put back or commit: {paths}. "
    "Commit them or move them away, then answer."
)
NOT_CHECKED_CAUSE: Final = "your uncommitted changes could not be checked: {cause}"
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


class GuardedCatalogFunctions:
    """`checklist` is the SHA-256 of the checklist the run may commit now."""

    def __init__(
        self,
        inner: FunctionHost,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        checklist: str | None,
        edits: ChecklistEditLatch,
    ) -> None:
        self._inner = inner
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._edits = edits
        self._rel = DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch)
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )
        self.checklist = checklist

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        if call.function in _GUARDED:
            try:
                refusal = await asyncio.to_thread(self._refusal, call.function)
            except Exception as error:
                cause = self._take_out_paths(encodable_line(str(error))).strip()
                refusal = NOT_CHECKED_CAUSE.format(cause=cause or type(error).__name__)
            if refusal is not None:
                return Failed("agent", refusal)
        result = await self._inner.run(call)
        if (
            call.function == COMMIT_CATALOG_ENTRY
            and isinstance(result, Completed)
            and result.outcome == COMMITTED_OUTCOME
        ):
            # A digest that could not be read stays the old one, so the checklist is screened again.
            with contextlib.suppress(RecordError, OSError):
                self.checklist = await asyncio.to_thread(self._digest_at_head)
        return result

    def _refusal(self, function: str) -> str | None:
        if (
            function in _READS_CHECKLIST
            and document_digest(self._repo_root / self._rel) != self.checklist
        ):
            self._edits.note()
            return CHECKLIST_EDITED_CAUSE
        paths = users_changes(self._repo_root, self._state_dir, self._branch)
        if not paths:
            return None
        return USERS_CHANGES_CAUSE.format(paths=", ".join(encodable_line(rel) for rel in paths))

    def _digest_at_head(self) -> str | None:
        committed = committed_file(self._repo_root, self._rel)
        return None if committed is None else hashlib.sha256(committed.data).hexdigest()


def _executor(
    request: RowRequest,
    state: CatalogState,
    progress: DocsProgressStore,
    sessions: NodeSessions,
    users_paths: tuple[str, ...],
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
        may_put_back=lambda rel: (
            not any(PurePosixPath(each).is_relative_to(rel) for each in users_paths)
        ),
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
    users_paths: tuple[str, ...] = ()
    if terminal is not None and terminal.resumes(flow):
        state = _catalog_state(flow, terminal.row_state())
        store = TerminalRecordStore(request.worktree, request.state_dir, request.branch)
        record = await asyncio.to_thread(store.read)
        users_paths = () if record is None else record.users_paths
    progress = DocsProgressStore(request.worktree, request.state_dir, request.branch)
    latch = HeldPushLatch()
    edits = ChecklistEditLatch()
    functions = CatalogFunctions(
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
    )
    guarded = GuardedCatalogFunctions(
        functions,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        home=request.environ.get("HOME"),
        checklist=request.screened_checklist,
        edits=edits,
    )

    def raise_after_edit() -> None:
        if edits.edited:
            raise ChecklistEdited(CHECKLIST_EDITED_CAUSE)

    try:
        outcome = await run_single_row(
            request,
            latch=latch,
            functions=functions if terminal is None else guarded,
            executor=lambda sessions: _executor(request, state, progress, sessions, users_paths),
            pause_phase=CATALOG_PHASE,
            already_parked=ALREADY_PARKED_NARRATION,
            reentry_command=REENTRY_COMMANDS[DOCS_ENGINE],
            worked_in_this_drive=True,
            before_acting=raise_after_edit,
        )
    except AgentsNeeded:
        if terminal is not None:
            await asyncio.to_thread(
                terminal.hold, flow, _row_state(state), checklist=guarded.checklist
            )
        raise
    if outcome.kind == "handed_off" and state.left:
        return replace(outcome, kind="unfinished")
    return outcome
