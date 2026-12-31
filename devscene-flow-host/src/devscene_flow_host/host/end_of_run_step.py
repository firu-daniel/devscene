"""`run_end_of_run_step`: every configured end-of-run check over the run copy, its failures fixed,
the fixes committed once, and the answer `passed` or `park`.

The rule:
- An open question of this step is `park`, with nothing run or written: only an answer leaves a
  park. The answer's text is never read, so no answer waves a finding through.
- The check list, the scripts and the commit wrapper come from the main checkout, never the run
  copy. No check configured is `passed` with no git call, script, record or log line.
- The checks run in rounds, and only a round in which every check passes ends them, so each passed
  over the tree the run ends with. A failing check gets its fix and then runs again, whatever the
  fix's exit; still failing, it parks. At most `MAX_FIX_ROUNDS` rounds may fix. A script that could
  not be run and a check list that cannot be read park at once.
- **The record, not a check's answer, says what is owed.** `uncommitted_changes` is recorded before
  the first fix; an existing record belongs to an interrupted step and is kept. While there is one,
  every path whose fingerprint differs from it is committed before every return. No such path is no
  call, and no record is no commit.
- A commit that did not land, or left such a path, parks with the record kept. Otherwise `passed`
  clears the record, and `park`, without `users_checkout`, rewrites it once its question is written,
  so an edit a person leaves uncommitted is committed on resume.
- The commit wrapper refuses a path under a git filter driver, so only a person commits one. At the
  start of a drive with a record, before a file is put back or a script runs, an owed filtered path
  whose entry at `HEAD` has changed since the record, or any owed filtered path when the repository
  does not hold the recorded commit, is recorded as it now stands. A later change to it is owed.
- The commit wrapper stores a file's bytes with no line-ending conversion. At that same start, an
  owed path with no filter driver whose content git would store as what `HEAD` holds is recorded as
  it now stands, so a file a person committed is not committed again in another form.
- No unattended run may commit a file under the root's `WORKFLOWS_DIRECTORY`: an owed one is put
  back to what `HEAD` holds after each fix, and at the start when there is a record. Nothing is
  written through a symbolic link, since the file behind it may be outside the run copy.
- With `users_checkout` set, the run copy is a checkout the user works in:
  - A first fix, with no record yet, is not started over an uncommitted change: the step parks with
    `users_changes_park`. Not counted are a file git would store as what `HEAD` holds, and a file at
    `HEAD` that is under a filter driver, which cannot be judged without running the filter.
  - Nor is a path `own_changes` answers, which the run itself left uncommitted. It is asked only
    when a first fix is due, and an error of it leaves none out. Such a file is recorded with the
    tree, so it is committed with the fixes only when a fix changes it.
  - A step that parks clears its record once nothing is owed, before it writes the question, so an
    edit left uncommitted while answering stays the user's and is not committed.
  - A record a headless step left at its question is cleared at the start, since every change after
    it is the user's. Any other record is a fix cut short, by either route, and is finished as
    above.

Deliberately not covered:
- When a drive runs the step: `host/drive_end.py`'s. What its command prints: the command's.
- An observation of a failed push: the observations file is already committed.
- An uncommitted edit already in such a settled filtered file when the drive started: it is recorded
  with the file, so it is neither committed nor asked about.
- With `users_checkout` set, an edit the user makes while a record of a fix cut short exists: it
  counts as the fix's.
- A `RecordError` of git and an `OSError`, which propagate; the record makes the next drive safe.
"""

import asyncio
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact_twice,
    commit_wrapper_path,
)
from devscene_flow_host.host.end_of_run_parks import (
    EndOfRunPark,
    not_committed_park,
    not_run_park,
    still_failing_park,
    unreadable_list_park,
    users_changes_park,
)
from devscene_flow_host.host.end_of_run_record import EndOfRunRecord, RecordedTree
from devscene_flow_host.host.end_of_run_scripts import ScriptNotRunError, ScriptRun, run_script
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.clarifications import read_answered_pairs, read_open_questions
from devscene_flow_host.records.end_of_run_checks import EndOfRunCheck, read_end_of_run_checks
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    ABSENT,
    EXECUTABLE_MODE,
    LINK_MODE,
    WORKFLOWS_DIRECTORY,
    committed_file,
    committed_files,
    filtered_paths,
    head_commit,
    holds_commit,
    stored_as_committed,
    uncommitted_changes,
)
from devscene_flow_host.records.text import encodable_line

RAISED_BY: Final = "end-of-run-checks"
END_OF_RUN_ARTIFACT: Final = "end-of-run-fixes"
MAX_FIX_ROUNDS: Final = 3

CHECK_LINE: Final = "{name}: running the check {script}"
FIX_LINE: Final = "{name}: running the fix {script}"
FAILED_LINE: Final = "{name}: the check failed, exit {code}"
NOT_RUN_LINE: Final = "{name}: not run: {cause}"
UNREADABLE_LINE: Final = "the check list could not be read: {cause}"
PUT_BACK_LINE: Final = "workflow file put back to what HEAD holds: {rel}"
COMMITTED_LINE: Final = "end-of-run fixes committed: {sha} {subject}"
LANDED_ANYWAY_LINE: Final = (
    "the end-of-run fixes commit landed although the commit wrapper reported an error"
)
NOT_COMMITTED_LINE: Final = "the end-of-run fixes were not committed: {cause}"
PUSH_LINE: Final = "the push did not land: {value}"
PARKED_LINE: Final = "parked: {question}: {title}"
STILL_UNCOMMITTED_CAUSE: Final = (
    "the commit wrapper reported no error, but these files are still uncommitted: {paths}"
)
_PUSH_LANDED: Final = "yes"


@dataclass(frozen=True)
class EndOfRunRequest:
    worktree: Path
    main_repo: Path
    state_dir: str
    branch: str
    environ: Mapping[str, str]
    narrate: Callable[[str], None]
    users_checkout: bool = False
    # Called while `RefusalStore`'s lock is held, so it must not take that lock.
    own_changes: Callable[[], tuple[str, ...]] | None = None


@dataclass(frozen=True)
class EndOfRunOutcome:
    """`consumed` holds the indices of this step's answered questions, ascending."""

    kind: Literal["passed", "park"]
    consumed: tuple[int, ...]


async def run_end_of_run_step(request: EndOfRunRequest) -> EndOfRunOutcome:
    channel = (request.worktree, request.state_dir, request.branch)
    origin = RAISED_BY + RAISED_BY_SUFFIX
    pairs = await asyncio.to_thread(read_answered_pairs, *channel)
    consumed = tuple(pair.index for pair in pairs if pair.raised_by == origin)
    standing = await asyncio.to_thread(read_open_questions, *channel)
    if any(question.raised_by == origin for question in standing):
        return EndOfRunOutcome("park", consumed)
    passed = await _EndOfRunStep(request).run()
    return EndOfRunOutcome("passed" if passed else "park", consumed)


class _EndOfRunStep:
    def __init__(self, request: EndOfRunRequest) -> None:
        self._request = request
        self._worktree = request.worktree
        self._record = EndOfRunRecord(request.worktree, request.state_dir, request.branch)
        self._store = RefusalStore(request.worktree, request.state_dir, request.branch)
        # Dicts for their order: the checks whose fix ran, with its last exit (`None`: it could not
        # be run), and the workflow files put back.
        self._fixes: dict[EndOfRunCheck, int | None] = {}
        self._put_back: dict[str, None] = {}

    async def run(self) -> bool:
        checks: tuple[EndOfRunCheck, ...] = ()
        park: EndOfRunPark | None = None
        try:
            checks = await asyncio.to_thread(read_end_of_run_checks, self._request.main_repo)
        except RecordError as error:
            self._narrate(UNREADABLE_LINE.format(cause=error))
            park = unreadable_list_park(str(error))
        if not checks and park is None:
            return True
        recorded = await asyncio.to_thread(self._record.read)
        if recorded is not None and recorded.parked and self._request.users_checkout:
            # Nothing of a fix was owed at that question: every later change is the user's.
            await asyncio.to_thread(self._clear_record)
        elif recorded is not None:
            await asyncio.to_thread(self._settle_committed)
            await self._put_workflows_back()
        if park is None:
            park = await self._check_and_fix(checks)
        return await self._finish(checks, park)

    async def _check_and_fix(self, checks: Sequence[EndOfRunCheck]) -> EndOfRunPark | None:
        rounds = 0
        while True:
            rounds += 1
            fixed = False
            for check in checks:
                run = await self._check(check)
                if isinstance(run, EndOfRunPark):
                    return run
                if run.passed:
                    continue
                if rounds > MAX_FIX_ROUNDS:
                    return self._still_failing(check, run, undone=True)
                fixed = True
                refused = await self._fix(check)
                if refused is not None:
                    return refused
                run = await self._check(check)
                if isinstance(run, EndOfRunPark):
                    return run
                if not run.passed:
                    return self._still_failing(check, run, undone=False)
            if not fixed:
                return None

    async def _check(self, check: EndOfRunCheck) -> ScriptRun | EndOfRunPark:
        run = await self._run(check, check.check, CHECK_LINE)
        if isinstance(run, ScriptRun) and not run.passed:
            self._narrate(FAILED_LINE.format(name=check.name, code=run.exit_code))
            for line in run.output.splitlines():
                self._narrate(line)
        return run

    async def _fix(self, check: EndOfRunCheck) -> EndOfRunPark | None:
        users = await asyncio.to_thread(self._record_once)
        if users:
            return users_changes_park(name=check.name, paths=users)
        run = await self._run(check, check.fix, FIX_LINE)
        # A fix that could not be run to its end may still have changed files.
        await self._put_workflows_back()
        if isinstance(run, EndOfRunPark):
            self._fixes[check] = None
            return run
        self._fixes[check] = run.exit_code
        return None

    async def _run(self, check: EndOfRunCheck, script: str, line: str) -> ScriptRun | EndOfRunPark:
        self._narrate(line.format(name=check.name, script=script))
        request = self._request
        try:
            return await run_script(request.main_repo, script, self._worktree, request.environ)
        except ScriptNotRunError as error:
            self._narrate(NOT_RUN_LINE.format(name=check.name, cause=error))
            return not_run_park(name=check.name, script=script, cause=str(error))

    def _still_failing(self, check: EndOfRunCheck, run: ScriptRun, *, undone: bool) -> EndOfRunPark:
        return still_failing_park(
            check,
            fix_exit=self._fixes.get(check),
            undone=undone,
            output=run.output,
            put_back=tuple(self._put_back),
        )

    async def _finish(self, checks: Sequence[EndOfRunCheck], park: EndOfRunPark | None) -> bool:
        recorded = await asyncio.to_thread(self._record.read) is not None
        if recorded:
            cause = await self._commit()
            if cause is not None:
                self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
                await self._write_park(
                    not_committed_park(
                        fixed=[check.name for check in self._fixes],
                        configured=[check.name for check in checks],
                        cause=cause,
                    )
                )
                return False
        if park is None:
            if recorded:
                await asyncio.to_thread(self._clear_record)
            return True
        users_checkout = self._request.users_checkout
        # Before the question: a step killed between the two must not leave a record that would
        # claim the user's next edit.
        if recorded and users_checkout:
            await asyncio.to_thread(self._clear_record)
        await self._write_park(park)
        if recorded and not users_checkout:
            await asyncio.to_thread(self._write_record)
        return False

    async def _commit(self) -> str | None:
        """The cause of a commit that did not land, or `None`."""
        paths = await asyncio.to_thread(self._owed)
        if not paths:
            return None
        try:
            result = await commit_artifact_twice(
                await asyncio.to_thread(commit_wrapper_path, self._request.main_repo),
                self._worktree,
                END_OF_RUN_ARTIFACT,
                landed=self._nothing_owed,
                paths=paths,
                push=True,
            )
        except (CommitPointError, RecordError) as error:
            return str(error)
        if result is None:
            self._narrate(LANDED_ANYWAY_LINE)
        else:
            if result.committed:
                line = COMMITTED_LINE.format(sha=result.commit_sha, subject=result.subject or "")
                self._narrate(line.rstrip())
            if result.pushed is not None and result.pushed != _PUSH_LANDED:
                self._narrate(PUSH_LINE.format(value=result.pushed))
        left = await asyncio.to_thread(self._owed)
        return STILL_UNCOMMITTED_CAUSE.format(paths=", ".join(left)) if left else None

    async def _nothing_owed(self) -> bool:
        return not await asyncio.to_thread(self._owed)

    def _owed(self) -> tuple[str, ...]:
        """The paths changed since the record was written, and not committed."""
        recorded = self._record.read()
        before = {} if recorded is None else recorded.changes
        changes = uncommitted_changes(self._worktree)
        return tuple(rel for rel, found in changes.items() if found != before.get(rel))

    def _settle_committed(self) -> None:
        """Records as it now stands each owed path with nothing left to commit: a filtered one a
        person has committed, or one git would store as what `HEAD` holds."""
        with self._store.lock():
            recorded = self._record.read()
            if recorded is None or recorded.head is None:
                return
            head = recorded.head
            owed = self._owed()
            settled = filtered_paths(self._worktree, owed)
            # A new checkout may not hold the commit: a force-push can leave it unreachable.
            if settled and holds_commit(self._worktree, head):
                settled = frozenset(
                    rel
                    for rel in settled
                    if committed_file(self._worktree, rel, commit=head)
                    != committed_file(self._worktree, rel)
                )
            settled |= stored_as_committed(self._worktree, owed)
            if not settled:
                return
            now = self._tree()
            kept = {rel: found for rel, found in now.changes.items() if rel in settled}
            changes = {**recorded.changes, **kept}
            self._record.write(RecordedTree(now.head, changes, parked=recorded.parked))

    def _tree(self) -> RecordedTree:
        return RecordedTree(head_commit(self._worktree), uncommitted_changes(self._worktree))

    async def _put_workflows_back(self) -> None:
        for rel in await asyncio.to_thread(self._owed):
            if rel == WORKFLOWS_DIRECTORY or rel.startswith(f"{WORKFLOWS_DIRECTORY}/"):
                await asyncio.to_thread(_restore, self._worktree, rel)
                self._put_back[rel] = None
                self._narrate(PUT_BACK_LINE.format(rel=rel))

    async def _write_park(self, park: EndOfRunPark) -> None:
        request = self._request
        question = await asyncio.to_thread(
            write_park,
            self._worktree,
            request.state_dir,
            request.branch,
            raised_by=RAISED_BY,
            title=park.title,
            body=park.body,
        )
        self._narrate(PARKED_LINE.format(question=question, title=park.title))

    def _record_once(self) -> tuple[str, ...]:
        """The user's changed paths, with no record written, or `()` with one in place."""
        with self._store.lock():
            recorded = self._record.read()
            if recorded is None:
                tree = self._tree()
                if self._request.users_checkout:
                    users = _users_changes(self._worktree, tree.changes)
                    if users:
                        own = self._own_changes()
                        users = tuple(rel for rel in users if rel not in own)
                    if users:
                        return users
                self._record.write(tree)
            elif recorded.parked:
                # A fix is about to start: killed after it, the step leaves a fix cut short.
                self._record.write(replace(recorded, parked=False))
        return ()

    def _own_changes(self) -> tuple[str, ...]:
        own_changes = self._request.own_changes
        if own_changes is None:
            return ()
        try:
            return own_changes()
        except Exception:
            return ()

    def _write_record(self) -> None:
        with self._store.lock():
            self._record.write(replace(self._tree(), parked=True))

    def _clear_record(self) -> None:
        with self._store.lock():
            self._record.clear()

    def _narrate(self, line: str) -> None:
        self._request.narrate(encodable_line(line))


def _users_changes(worktree: Path, changes: Mapping[str, str]) -> tuple[str, ...]:
    """`changes` less the files that differ from `HEAD` in a checkout nobody has edited."""
    if not changes:
        return ()
    held = set(committed_files(worktree, "."))
    present = [rel for rel, found in changes.items() if found != ABSENT and rel in held]
    left_out = filtered_paths(worktree, present) | stored_as_committed(worktree, present)
    return tuple(rel for rel in changes if rel not in left_out)


def _restore(worktree: Path, rel: str) -> None:
    path = worktree / rel
    held = committed_file(worktree, rel)
    if held is None:
        path.unlink(missing_ok=True)
        return
    folder = worktree
    for part in Path(rel).parts[:-1]:
        folder = folder / part
        # A link or a file where `HEAD` has a folder: the fix replaced it.
        if folder.is_symlink() or folder.is_file():
            folder.unlink()
    if held.mode == LINK_MODE:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.unlink(missing_ok=True)
        path.symlink_to(os.fsdecode(held.data))
        return
    replace_file(path, held.data)
    if held.mode == EXECUTABLE_MODE:
        path.chmod(0o755)
