"""What stands around a docs row's own parts in a run typed in a terminal: `GuardedDocsFunctions`, a
`FunctionHost` that keeps the function nodes off the user's files, and `ScreenedExecutor`, a
`graphscene.Executor` that lets no agent out over an input file that was not screened.

The rule:
- `GuardedDocsFunctions` asks `host/docs_phase_changes.py` → `docs_phase_changes` before the inner
  function runs. A change of the user's that the function would put back or commit, `_LOOKS_AT`, is
  `Failed("agent", …)` worded `USERS_CHANGES_CAUSE`, and an error of the check is one worded
  `NOT_CHECKED_CAUSE`; the inner function has then not run. The graph asks and resumes at the same
  node, so the answer has the files checked again.
- `settle_docs_phase_off` and `tick_docs_survey` are not guarded: they commit the ledger alone, and
  a user-review round's clean-up before that puts back only what `host/docs_phase_changes.py` →
  `runs_docs_changes` names. Neither is `check_docs_survey` while `phases.docs` is not `True` or the
  configuration cannot be read, since it then touches nothing.
- `ScreenedExecutor` asks `require_screened`, by default `require_screened_prompt`, before each
  dispatch whose return the drive does not owe, and `PromptEdited` passes. An owed return is taken
  whatever the input files hold. It goes outside `DocsDocumentsExecutor`, which records that an
  agent is out before it calls its inner one, and inside `TerminalDrive.wrap`, which gives back a
  stored result without asking.

Deliberately not covered:
- A user's edit made while a guarded function is running, between its check and its commit.
- An edit of the user's that `runs_docs_changes` cannot tell from the run's: a user-review round's
  clean-up puts it back without asking.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final, TypeAlias

from graphscene import Call, Dispatch, Executor, Failed, FunctionHost, NodeResult

from devscene_flow_host.host.docs_phase_changes import DocsPhaseChanges, docs_phase_changes
from devscene_flow_host.host.docs_survey_step import (
    CHECK_DOCS_SURVEY,
    CLOSE_DOCS_TARGET,
    COMMIT_DOCS_DOCUMENT,
    COMMIT_DOCS_TARGETS,
    FINISH_DOCS_LIST,
    NEXT_DOCS_TARGET,
)
from devscene_flow_host.host.screened_prompt import require_screened_prompt
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.users_changes import NOT_CHECKED_CAUSE, USERS_CHANGES_CAUSE
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.text import encodable_line

# Called with the run copy, the state directory and the branch; raises `PromptEdited`.
RequireScreened: TypeAlias = Callable[[Path, str, str], None]


def _the_list(changes: DocsPhaseChanges) -> tuple[str, ...]:
    return changes.target_list


def _the_list_and_records(changes: DocsPhaseChanges) -> tuple[str, ...]:
    return (*changes.target_list, *changes.records)


def _everything(changes: DocsPhaseChanges) -> tuple[str, ...]:
    return (*changes.target_list, *changes.documents, *changes.records)


_LOOKS_AT: Final[Mapping[str, Callable[[DocsPhaseChanges], tuple[str, ...]]]] = MappingProxyType(
    {
        CHECK_DOCS_SURVEY: _the_list,
        COMMIT_DOCS_TARGETS: _the_list,
        NEXT_DOCS_TARGET: _everything,
        COMMIT_DOCS_DOCUMENT: _everything,
        CLOSE_DOCS_TARGET: _everything,
        FINISH_DOCS_LIST: _the_list_and_records,
    }
)


class GuardedDocsFunctions:
    """`run` names the run whose section of the target list is worked on."""

    def __init__(
        self,
        inner: FunctionHost,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        run: str,
    ) -> None:
        self._inner = inner
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._run = run
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        refusal = await asyncio.to_thread(self._refusal, call.function)
        if refusal is not None:
            return Failed("agent", refusal)
        return await self._inner.run(call)

    def _refusal(self, function: str) -> str | None:
        looks_at = _LOOKS_AT.get(function)
        if looks_at is None or (function == CHECK_DOCS_SURVEY and not self._phase_is_on()):
            return None
        try:
            paths = looks_at(
                docs_phase_changes(self._repo_root, self._state_dir, self._branch, run=self._run)
            )
        except Exception as error:
            cause = self._clean(str(error)) or type(error).__name__
            return NOT_CHECKED_CAUSE.format(cause=cause)
        if not paths:
            return None
        return USERS_CHANGES_CAUSE.format(paths=", ".join(self._clean(rel) for rel in paths))

    def _phase_is_on(self) -> bool:
        try:
            return read_config(self._repo_root).phases["docs"] is True
        except Exception:
            # The inner function answers a configuration it cannot read as a phase that is off.
            return False

    def _clean(self, text: str) -> str:
        return self._take_out_paths(encodable_line(text)).strip()


class ScreenedExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        drive: TerminalDrive,
        repo_root: Path,
        state_dir: str,
        branch: str,
        require_screened: RequireScreened = require_screened_prompt,
    ) -> None:
        self._inner = inner
        self._drive = drive
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._require_screened = require_screened

    async def run(self, dispatch: Dispatch) -> NodeResult:
        if self._drive.owed_return(dispatch.node) is None:
            self._require_screened(self._repo_root, self._state_dir, self._branch)
        return await self._inner.run(dispatch)
