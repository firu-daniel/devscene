"""`GuardedClosingFunctions`, a `FunctionHost` that keeps a closing row's function nodes off the
user's files in a run typed in a terminal; `closing_functions`, which puts it before a row's own
functions; and `asked_before_agent`, the guard's question before an agent that writes a closing
file.

The rule:
- Before a function of `_FILE_OF` runs, `host/closing_files.py` → `users_closing_changes` is asked,
  and only that function's file is looked at. A change of the user's in it is `Failed("agent", …)`
  worded `USERS_CHANGES_CAUSE`, and an error of the check is one worded `NOT_CHECKED_CAUSE`; the
  inner function has then not run. The graph asks and resumes at the same node, so the answer has
  the file checked again. In a user-review round, `review_round` goes with the question, so what an
  interrupted step of that round left is not asked about.
- After the inner function returned, whatever it answered, `ClosingFilesRecord` holds the digest of
  its file while the file differs from `HEAD`, and none otherwise. So a new file that a refused
  commit left on disk stays the run's. An error there is one `NOT_NOTED_LINE` and changes no
  answer: the function's effect has already happened.
- Any other function goes straight to the inner host: the completion check and the ticks touch no
  closing file.
- `closing_functions` gives the row's functions back unchanged without a `terminal`; with one it
  hands `review_round` on to the guard.
- `asked_before_agent` makes the guard's check of one file. Where it refuses, it writes one park
  raised by the agent's node, whose body is `terminal_closing_templates/users_changes.md` beside
  this module, read through `importlib.resources` less its one trailing newline, its tokens replaced
  in one pass, and answers true.

Deliberately not covered:
- A user's edit made while a guarded function is running, between its check and its commit.
- A function that raises: its file is not noted, and the next check judges it by its own rule.
"""

import asyncio
from collections.abc import Callable, Mapping
from importlib.resources import files
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Failed, FlowGraph, FunctionHost, NodeResult

from devscene_flow_host.host.clarification_digest_step import (
    COMMIT_CLARIFICATION_DIGEST,
    WRITE_CLARIFICATION_DIGEST,
    clarification_digest_path,
)
from devscene_flow_host.host.closing_files import ClosingFilesRecord, users_closing_changes
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.observations import Observations, observations_path
from devscene_flow_host.host.observations_step import (
    COMMIT_OBSERVATIONS,
    WRITE_CLOSING_OBSERVATIONS,
)
from devscene_flow_host.host.row_walk import park_once
from devscene_flow_host.host.run_complete_step import COMMIT_RUN_SUMMARY, WRITE_RUN_SUMMARY
from devscene_flow_host.host.single_row import RowRequest
from devscene_flow_host.host.statistics_step import COMMIT_STATISTICS, statistics_path
from devscene_flow_host.host.users_changes import (
    NOT_CHECKED_CAUSE,
    USERS_CHANGES_CAUSE,
    plain_path,
)
from devscene_flow_host.records.git_tracked import stored_as_committed, uncommitted_changes
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.run_reports import run_summary_path
from devscene_flow_host.records.text import encodable_line

NOT_NOTED_LINE: Final = "D: what the run left in {path} was not recorded: {cause}"
TERMINAL_CLOSING_TEMPLATE_DIRECTORY: Final = "terminal_closing_templates"
USERS_CHANGES_TEMPLATE: Final = "users_changes.md"
USERS_CHANGES_TITLE: Final = "The agent at {node} was not started: it writes {path}"


def _statistics(_repo_root: Path, state_dir: str, branch: str) -> str:
    return plain_path(statistics_path(state_dir, branch))


def _observations(repo_root: Path, state_dir: str, branch: str) -> str:
    return observations_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()


def _digest(_repo_root: Path, state_dir: str, branch: str) -> str:
    return plain_path(clarification_digest_path(state_dir, branch))


def _summary(repo_root: Path, state_dir: str, branch: str) -> str:
    return run_summary_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()


_FILE_OF: Final[Mapping[str, Callable[[Path, str, str], str]]] = MappingProxyType(
    {
        COMMIT_STATISTICS: _statistics,
        WRITE_CLOSING_OBSERVATIONS: _observations,
        COMMIT_OBSERVATIONS: _observations,
        WRITE_CLARIFICATION_DIGEST: _digest,
        COMMIT_CLARIFICATION_DIGEST: _digest,
        WRITE_RUN_SUMMARY: _summary,
        COMMIT_RUN_SUMMARY: _summary,
    }
)


class GuardedClosingFunctions:
    def __init__(
        self,
        inner: FunctionHost,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        observations: Observations,
        graphs: Mapping[str, FlowGraph],
        narrate: Callable[[str], None],
        review_round: int | None = None,
    ) -> None:
        self._inner = inner
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._home = home
        self._observations = observations
        self._graphs = graphs
        self._narrate = narrate
        self._review_round = review_round
        self._record = ClosingFilesRecord(repo_root, state_dir, branch)
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        file_of = _FILE_OF.get(call.function)
        if file_of is None:
            return await self._inner.run(call)
        rel = file_of(self._repo_root, self._state_dir, self._branch)
        refusal = await asyncio.to_thread(self.refusal, rel)
        if refusal is not None:
            return Failed("agent", refusal)
        result = await self._inner.run(call)
        try:
            await asyncio.to_thread(self._note, rel)
        except Exception as error:
            self._narrate(NOT_NOTED_LINE.format(path=self._clean(rel), cause=self._cause(error)))
        return result

    def refusal(self, rel: str) -> str | None:
        try:
            users = users_closing_changes(
                self._repo_root,
                self._state_dir,
                self._branch,
                main_repo=self._main_repo,
                home=self._home,
                observations=self._observations,
                graphs=self._graphs,
                review_round=self._review_round,
            )
        except Exception as error:
            return NOT_CHECKED_CAUSE.format(cause=self._cause(error))
        return USERS_CHANGES_CAUSE.format(paths=self._clean(rel)) if rel in users else None

    def _note(self, rel: str) -> None:
        if rel in uncommitted_changes(self._repo_root) and rel not in stored_as_committed(
            self._repo_root, [rel]
        ):
            self._record.note(rel)
        else:
            self._record.forget(rel)

    def _cause(self, error: Exception) -> str:
        return self._clean(str(error)) or type(error).__name__

    def _clean(self, text: str) -> str:
        return self._take_out_paths(encodable_line(text)).strip()


def closing_functions(
    request: RowRequest, functions: FunctionHost, *, review_round: int | None = None
) -> FunctionHost:
    if request.terminal is None:
        return functions
    return guarded_functions(request, functions, review_round=review_round)


async def asked_before_agent(
    request: RowRequest,
    guard: GuardedClosingFunctions,
    *,
    node: str,
    rel: str,
    already_parked: str,
) -> bool:
    reason = await asyncio.to_thread(guard.refusal, rel)
    if reason is None:
        return False
    resource = files("devscene_flow_host.host") / TERMINAL_CLOSING_TEMPLATE_DIRECTORY
    template = (resource / USERS_CHANGES_TEMPLATE).read_bytes().decode("utf-8")
    values = {"node": node, "path": rel, "reason": reason}
    await park_once(
        graph=request.graph,
        node=node,
        title=USERS_CHANGES_TITLE.format(node=node, path=rel),
        body=render_loop_template(template.removesuffix("\n"), values),
        repo_root=request.worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        narrate=request.narrate,
        already_parked=already_parked.format(node=node),
    )
    return True


def guarded_functions(
    request: RowRequest, functions: FunctionHost, *, review_round: int | None = None
) -> GuardedClosingFunctions:
    return GuardedClosingFunctions(
        functions,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        home=request.environ.get("HOME"),
        observations=request.observations,
        graphs={request.graph.flow: request.graph},
        narrate=request.narrate,
        review_round=review_round,
    )
