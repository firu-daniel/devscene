"""The function nodes of the `task_clarification_digest` and `user_review_clarification_digest`
graphs, whose function names are the same, as one GraphScene `FunctionHost`,
`ClarificationDigestFunctions`, with `CLARIFICATION_DIGEST_FUNCTIONS`, the table of their step-mode
outcomes.

The rule: the step is best-effort, so a digest that could not be written or committed is logged,
observed and walked past, never parked; only a ledger entry nobody could tick parks, since an open
entry would repeat the step.
- `write_clarification_digest` answers only `Completed`. It writes `append_blocks` of the digest on
  disk and the branch's question files when that differs from the digest. The text it adds passes
  through `machine_path_cleaner`'s function; a block already in the file is left as it is.
  `WRITTEN_OUTCOME` is a file that
  differs from its bytes at `HEAD`, so a digest an interrupted drive left uncommitted is committed
  too; otherwise `NOTHING_OUTCOME`. With no digest and no question file, nothing is created. Any
  `Exception` is `NOT_WRITTEN_LINE`, one `silent-failure` observation and `NOT_WRITTEN_OUTCOME`.
- `commit_clarification_digest` answers only `Completed`. One `clarification-digest` commit carries
  the file, the `entry` tick and the push, a ref lock retried by
  `host/commit_points.py` → `commit_artifact_retrying`. A commit as asked, or the wrapper's
  nothing-to-commit, is `COMMITTED_OUTCOME`. A `CommitPointError`, a `RecordError`, an `OSError` or
  a `landed_wrong_reason` is `NOT_COMMITTED_LINE`, one `silent-failure` observation and
  `NOT_COMMITTED_OUTCOME`. The digest then goes back to its bytes at `HEAD`, because
  `refresh-branch.sh` refuses a dirty tracked file; an untracked one stays. After a ref lock, which
  leaves the refused digest staged, one more wrapper call with no flip and no push stages the
  restored bytes; a digest `HEAD` does not hold stays staged, since no wrapper call can clear it. A
  failure to put it back is `NOT_PUT_BACK_LINE` and changes nothing else.
- `entry` is the ledger entry the step commits and ticks, `CLARIFICATION_DIGEST_ENTRY` unless
  given, and `leave_clean` is false unless given. A user-review round passes both, a task run
  neither.
- With `leave_clean`, `NOT_WRITTEN_OUTCOME` puts the digest back too, and after either failure the
  digest is unstaged, unless the wrapper call above synced it; one `HEAD` does not hold stays on
  disk untracked, never deleted, since it may hold blocks an earlier run wrote. The reason is that
  a round's setup row parks on any tracked file that differs from `HEAD`, a staged new one
  included. Bytes already equal to `HEAD`'s are not written again, and where `replace_file` fails
  the file is written in place, because a directory that refused the digest's write refuses
  `replace_file`'s temporary file too.
- `tick_clarification_digest` is `host/entry_ticks.py` → `tick_entry` over `entry`, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome.
- Every quoted cause is flattened to one line. The commit wrapper comes from the main checkout. An
  unknown function raises `LookupError`.

Deliberately not covered:
- The walk, its signals, its exits and its park: the row runner's.
- The text of a block and which questions lack one: `host/clarification_digest.py`.
- A dropped machine needle: `Observations.start` has already logged it.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.clarification_digest import append_blocks
from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    commit_artifact_retrying,
    commit_wrapper_path,
    landed_wrong_reason,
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
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import (
    CLARIFICATION_DIGEST_DIRECTORY as CLARIFICATION_DIGEST_DIRECTORY,
)
from devscene_flow_host.records.clarifications import read_question_files
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.ledger import CLARIFICATION_DIGEST_ENTRY
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.text import one_line

WRITE_CLARIFICATION_DIGEST: Final = "write_clarification_digest"
COMMIT_CLARIFICATION_DIGEST: Final = "commit_clarification_digest"
TICK_CLARIFICATION_DIGEST: Final = "tick_clarification_digest"
WRITTEN_OUTCOME: Final = "written"
NOTHING_OUTCOME: Final = "nothing"
NOT_WRITTEN_OUTCOME: Final = "not_written"
CLARIFICATION_DIGEST_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        WRITE_CLARIFICATION_DIGEST: WRITTEN_OUTCOME,
        COMMIT_CLARIFICATION_DIGEST: COMMITTED_OUTCOME,
        TICK_CLARIFICATION_DIGEST: COMMITTED_OUTCOME,
    }
)
CLARIFICATION_DIGEST_ARTIFACT: Final = "clarification-digest"
NOT_WRITTEN_LINE: Final = "D: the clarification digest was not written: {cause}"
NOT_COMMITTED_LINE: Final = "D: the clarification digest was not committed: {cause}"
NOT_PUT_BACK_LINE: Final = "D: the clarification digest was not put back: {cause}"
DIGEST_COMMITTED_LINE: Final = "D: clarification digest committed: {sha} {subject}"
_MISSING_COST: Final = "the branch's clarification digest lacks this run's questions and answers"


def clarification_digest_path(state_dir: str, branch: str) -> str:
    return f"{state_dir}/{CLARIFICATION_DIGEST_DIRECTORY}/{branch}.md"


class ClarificationDigestFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        narrate: Callable[[str], None],
        observations: Observations,
        entry: str = CLARIFICATION_DIGEST_ENTRY,
        leave_clean: bool = False,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._home = home
        self._narrate = narrate
        self._observations = observations
        self._entry = entry
        self._leave_clean = leave_clean
        self._rel = clarification_digest_path(state_dir, branch)

    def provides(self, function: str) -> bool:
        return function in CLARIFICATION_DIGEST_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == WRITE_CLARIFICATION_DIGEST:
            return await self._write()
        if call.function == COMMIT_CLARIFICATION_DIGEST:
            return await self._commit()
        if call.function == TICK_CLARIFICATION_DIGEST:
            try:
                return await tick_entry(
                    self._entry,
                    repo_root=self._repo_root,
                    main_repo=self._main_repo,
                    state_dir=self._state_dir,
                    branch=self._branch,
                    narrate=self._narrate,
                    observations=self._observations,
                )
            except (CommitPointError, RecordError) as error:
                return commit_failure(error)
        raise LookupError(f"ClarificationDigestFunctions provides no function '{call.function}'")

    async def _write(self) -> Completed:
        try:
            uncommitted = await asyncio.to_thread(self._write_file)
        except Exception as error:
            cause = one_line(str(error))
            self._narrate(NOT_WRITTEN_LINE.format(cause=cause))
            self._observations.add(
                "silent-failure",
                "The clarification digest was not written",
                cause,
                _MISSING_COST,
            )
            if self._leave_clean:
                await self._put_back()
            return Completed(NOT_WRITTEN_OUTCOME)
        return Completed(WRITTEN_OUTCOME if uncommitted else NOTHING_OUTCOME)

    def _write_file(self) -> bool:
        """Whether the digest exists and differs from its bytes at `HEAD`."""
        path = self._repo_root / self._rel
        questions = read_question_files(self._repo_root, self._state_dir, self._branch)
        # Read before the write, so a git failure leaves the file as it was.
        committed = committed_bytes(self._repo_root, self._rel)
        try:
            held = path.read_bytes()
        except FileNotFoundError:
            held = None
        existing = (held or b"").decode("utf-8", errors="surrogateescape")
        clean = machine_path_cleaner(
            worktree=str(self._repo_root), main_repo=str(self._main_repo), home=self._home
        )
        text = append_blocks(existing, questions, clean)
        if text != existing:
            held = text.encode("utf-8", errors="surrogateescape")
            replace_file(path, held)
        return held is not None and held != committed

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
            log_landed(DIGEST_COMMITTED_LINE, self._entry, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME)
        report_push(self._entry, result, self._narrate, self._observations)
        return outcome

    async def _commit_file(self) -> CommitResult:
        return await commit_artifact_retrying(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            CLARIFICATION_DIGEST_ARTIFACT,
            flip=self._entry,
            push=True,
        )

    async def _not_committed(self, cause: str, *, left_staged: bool = False) -> Completed:
        cause = one_line(cause)
        self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            "The clarification digest was written but not committed",
            cause,
            _MISSING_COST,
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
                    CLARIFICATION_DIGEST_ARTIFACT,
                    push=False,
                )
            elif self._leave_clean:
                await asyncio.to_thread(unstage, self._repo_root, [self._rel])
        except Exception as error:
            self._narrate(NOT_PUT_BACK_LINE.format(cause=one_line(str(error))))

    def _put_back_committed(self) -> bool:
        """Whether `HEAD` holds the digest, which is then put back."""
        committed = committed_bytes(self._repo_root, self._rel)
        if committed is None:
            return False
        path = self._repo_root / self._rel
        if self._leave_clean:
            _restore(path, committed)
        else:
            replace_file(path, committed)
        return True


def _restore(path: Path, data: bytes) -> None:
    try:
        if path.read_bytes() == data:
            return
    except OSError:
        pass
    try:
        replace_file(path, data)
    except OSError:
        # The directory takes no temporary file; the digest itself may still be writable.
        path.write_bytes(data)
