"""The function nodes of the `task_run_complete` and `user_review_run_complete` graphs, whose
function names are the same, as one GraphScene `FunctionHost`, `RunCompleteFunctions`, with
`RUN_COMPLETE_FUNCTIONS`, the table of their step-mode outcomes.

The rule: writing and committing the run summary are best-effort, so a summary that could not be
written or committed is logged, observed and walked past to the tick of the terminal entry, never
parked; only a failed completion check, a function that failed outright and a tick that did not
land leave the entry open.
- `engine` is `TASK_ENGINE` unless given. From it come the terminal entry
  (`host/completion_check.py` → `TERMINAL_ENTRIES`), the check's engine, the script's verb and the
  cost the two `silent-failure` observations carry. An unknown engine is a `KeyError` at
  construction.
- `check_run_complete` runs `host/completion_check.py` → `check_completion` off the event loop.
  A passed check is `COMPLETE_OUTCOME`. A failed one narrates `INCOMPLETE_LINE` over every
  unresolved id, then every disagreement's `phases.<name>`, and is `INCOMPLETE_OUTCOME` with
  `completion_detail` as its detail. A `RecordError` or an `OSError` is `Failed("agent", …)`.
- `write_run_summary` answers only `Completed`. It first awaits `host/push_points.py` →
  `push_waiting_commits`, so the summary counts as unpushed only the commits that stay local; that
  push changes no outcome. It then runs `host/summary_script.py` → `write_summary` and narrates
  each line of the answer's section verbatim, as the run's Done summary. `WRITTEN_OUTCOME` is
  a summary on disk that differs from its bytes at `HEAD`, so a summary an interrupted drive left
  uncommitted is committed too; otherwise `NOTHING_OUTCOME`. Any `Exception` is `NOT_WRITTEN_LINE`,
  one `silent-failure` observation and `NOT_WRITTEN_OUTCOME`.
- `commit_run_summary` answers only `Completed`. One `run-summary` commit carries the file, the
  terminal entry's tick and the push, a ref lock retried by `host/commit_points.py` →
  `commit_artifact_retrying`. A commit as asked, or the wrapper's nothing-to-commit, is
  `COMMITTED_OUTCOME`. A `CommitPointError`, a `RecordError`, an `OSError` or a
  `landed_wrong_reason` is `NOT_COMMITTED_LINE`, one `silent-failure` observation and
  `NOT_COMMITTED_OUTCOME`. The summary then goes back to its bytes at `HEAD`, because
  `refresh-branch.sh` refuses a dirty tracked file. After a ref lock, which leaves the refused
  summary staged, one more wrapper call with no flip and no push stages the restored bytes. A
  summary `HEAD` does not hold stays on disk and staged, since no wrapper call can clear it; the
  tick's `ledger-flip` commit carries the ledger alone, so that summary stays uncommitted. A
  failure to put it back is `NOT_PUT_BACK_LINE` and changes nothing else.
- For a user-review round, `NOT_WRITTEN_OUTCOME` puts the summary back too, and after either failure
  the summary is unstaged, unless the wrapper call above synced it, because a round's setup row
  parks on any tracked file that differs from `HEAD`, a staged new one included. The bytes go back
  by `host/put_back.py` → `put_back_to_head`. A summary `HEAD` does not hold stays on disk
  untracked, never deleted, so the next round adds its section below this one and commits both.
- `tick_run_complete` is `host/entry_ticks.py` → `tick_entry` over the terminal entry, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome, and notes a held push on `latch`.
- Every quoted cause is flattened by `one_line`. The commit wrapper and `run-summary.sh` come from
  the main checkout. An unknown function raises `LookupError`.

Deliberately not covered:
- The walk, its exits and its park: the row runner's.
- The completion check's predicate: `host/completion_check.py`.
- What the summary says: `run-summary.sh`'s.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    commit_artifact_retrying,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.completion_check import (
    TERMINAL_ENTRIES,
    check_completion,
    completion_detail,
)
from devscene_flow_host.host.docs_files import unstage
from devscene_flow_host.host.entry_ticks import (
    NOT_COMMITTED_OUTCOME,
    log_landed,
    report_push,
    tick_entry,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_failure
from devscene_flow_host.host.push_points import HeldPushLatch, push_waiting_commits
from devscene_flow_host.host.put_back import put_back_to_head
from devscene_flow_host.host.run_complete_park import INCOMPLETE_OUTCOME
from devscene_flow_host.host.summary_script import WRITE_ROUND_VERB, WRITE_VERB, write_summary
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.ledger import TASK_ENGINE, USER_REVIEW_ENGINE
from devscene_flow_host.records.run_reports import run_summary_path
from devscene_flow_host.records.text import one_line

CHECK_RUN_COMPLETE: Final = "check_run_complete"
WRITE_RUN_SUMMARY: Final = "write_run_summary"
COMMIT_RUN_SUMMARY: Final = "commit_run_summary"
TICK_RUN_COMPLETE: Final = "tick_run_complete"
COMPLETE_OUTCOME: Final = "complete"
WRITTEN_OUTCOME: Final = "written"
NOTHING_OUTCOME: Final = "nothing"
NOT_WRITTEN_OUTCOME: Final = "not_written"
RUN_COMPLETE_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        CHECK_RUN_COMPLETE: COMPLETE_OUTCOME,
        WRITE_RUN_SUMMARY: WRITTEN_OUTCOME,
        COMMIT_RUN_SUMMARY: COMMITTED_OUTCOME,
        TICK_RUN_COMPLETE: COMMITTED_OUTCOME,
    }
)
RUN_SUMMARY_ARTIFACT: Final = "run-summary"
INCOMPLETE_LINE: Final = "D: the run is not complete: {ids}"
NOT_WRITTEN_LINE: Final = "D: the run summary was not written: {cause}"
NOT_COMMITTED_LINE: Final = "D: the run summary was not committed: {cause}"
NOT_PUT_BACK_LINE: Final = "D: the run summary was not put back: {cause}"
SUMMARY_COMMITTED_LINE: Final = "D: run summary committed: {sha} {subject}"
_ID_SEPARATOR: Final = ", "
_PHASE_ID: Final = "phases.{name}"
_WRITE_VERBS: Final[Mapping[str, str]] = MappingProxyType(
    {TASK_ENGINE: WRITE_VERB, USER_REVIEW_ENGINE: WRITE_ROUND_VERB}
)
_MISSING_COSTS: Final[Mapping[str, str]] = MappingProxyType(
    {
        TASK_ENGINE: "the branch has no run summary for this run",
        USER_REVIEW_ENGINE: "the branch's run summary has no section for this round",
    }
)


class RunCompleteFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        environ: Mapping[str, str],
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
        engine: str = TASK_ENGINE,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._environ = environ
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._engine = engine
        self._entry = TERMINAL_ENTRIES[engine]
        self._verb = _WRITE_VERBS[engine]
        self._missing_cost = _MISSING_COSTS[engine]
        self._leave_clean = engine == USER_REVIEW_ENGINE
        self._path = run_summary_path(repo_root, state_dir, branch)
        self._rel = self._path.relative_to(repo_root).as_posix()

    def provides(self, function: str) -> bool:
        return function in RUN_COMPLETE_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == CHECK_RUN_COMPLETE:
            return await self._check()
        if call.function == WRITE_RUN_SUMMARY:
            return await self._write()
        if call.function == COMMIT_RUN_SUMMARY:
            return await self._commit()
        if call.function == TICK_RUN_COMPLETE:
            try:
                return await tick_entry(
                    self._entry,
                    repo_root=self._repo_root,
                    main_repo=self._main_repo,
                    state_dir=self._state_dir,
                    branch=self._branch,
                    narrate=self._narrate,
                    observations=self._observations,
                    latch=self._latch,
                )
            except (CommitPointError, RecordError) as error:
                return commit_failure(error)
        raise LookupError(f"RunCompleteFunctions provides no function '{call.function}'")

    async def _check(self) -> NodeResult:
        try:
            check = await asyncio.to_thread(
                check_completion,
                self._repo_root,
                self._state_dir,
                self._branch,
                engine=self._engine,
            )
        except (RecordError, OSError) as error:
            return Failed("agent", one_line(str(error)))
        if check.passed:
            return Completed(COMPLETE_OUTCOME)
        ids = [entry for entry, _text in check.unresolved]
        ids.extend(_PHASE_ID.format(name=item.phase) for item in check.disagreements)
        self._narrate(INCOMPLETE_LINE.format(ids=_ID_SEPARATOR.join(ids)))
        return Completed(INCOMPLETE_OUTCOME, detail=completion_detail(check))

    async def _write(self) -> Completed:
        try:
            await push_waiting_commits(self._main_repo, self._repo_root)
            answer = await write_summary(
                self._main_repo, self._repo_root, self._branch, self._environ, verb=self._verb
            )
            for line in answer.section:
                self._narrate(line)
            uncommitted = await asyncio.to_thread(self._uncommitted)
        except Exception as error:
            cause = one_line(str(error))
            self._narrate(NOT_WRITTEN_LINE.format(cause=cause))
            self._observations.add(
                "silent-failure", "The run summary was not written", cause, self._missing_cost
            )
            if self._leave_clean:
                await self._put_back()
            return Completed(NOT_WRITTEN_OUTCOME)
        return Completed(WRITTEN_OUTCOME if uncommitted else NOTHING_OUTCOME)

    def _uncommitted(self) -> bool:
        """Whether the summary exists and differs from its bytes at `HEAD`."""
        try:
            held = self._path.read_bytes()
        except FileNotFoundError:
            return False
        return held != committed_bytes(self._repo_root, self._rel)

    async def _commit(self) -> Completed:
        try:
            result = await self._commit_file()
        except (CommitPointError, RecordError, OSError) as error:
            return await self._not_committed(
                str(error), left_staged=isinstance(error, CommitRefLockError)
            )
        wrong = landed_wrong_reason(result, flip=self._entry)
        if wrong is not None:
            outcome = await self._not_committed(wrong)
        else:
            log_landed(SUMMARY_COMMITTED_LINE, self._entry, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME)
        report_push(self._entry, result, self._narrate, self._observations, self._latch)
        return outcome

    async def _commit_file(self) -> CommitResult:
        return await commit_artifact_retrying(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            RUN_SUMMARY_ARTIFACT,
            flip=self._entry,
            push=True,
        )

    async def _not_committed(self, cause: str, *, left_staged: bool = False) -> Completed:
        cause = one_line(cause)
        self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            "The run summary was written but not committed",
            cause,
            self._missing_cost,
        )
        await self._put_back(left_staged=left_staged)
        return Completed(NOT_COMMITTED_OUTCOME)

    async def _put_back(self, *, left_staged: bool = False) -> None:
        try:
            put_back = await asyncio.to_thread(self._put_back_committed)
            if put_back and left_staged:
                # Exit 4 left the refused bytes staged; this call exits 3 and syncs the index.
                await commit_artifact(
                    commit_wrapper_path(self._main_repo),
                    self._repo_root,
                    RUN_SUMMARY_ARTIFACT,
                    push=False,
                )
            elif self._leave_clean:
                await asyncio.to_thread(unstage, self._repo_root, [self._rel])
        except Exception as error:
            self._narrate(NOT_PUT_BACK_LINE.format(cause=one_line(str(error))))

    def _put_back_committed(self) -> bool:
        """Whether `HEAD` holds the summary, which is then put back."""
        if self._leave_clean:
            return put_back_to_head(self._repo_root, self._rel)
        committed = committed_bytes(self._repo_root, self._rel)
        if committed is None:
            return False
        replace_file(self._path, committed)
        return True
