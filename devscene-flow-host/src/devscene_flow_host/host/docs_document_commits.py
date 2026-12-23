"""`DocsDocumentCommits`, the work of the `task_docs_survey` and `user_review_docs_survey` graphs'
`save`, `close` and `finish` nodes: a document committed with its tick, a target closed as skipped,
and the list's last commit.

The rule: the docs phase is best-effort, so each method answers only `Completed`, whatever was
refused, missing or unreadable, and each is safe to run again.
- The targets read, changed and counted are those of the section of `run` alone. A pushed commit is
  reported under `entry`.
- Every commit goes through `host/commit_points.py` → `commit_artifact_twice`, which owns the second
  try and the wait after a ref lock. A commit that landed although the wrapper reported an error is
  one `LANDED_ANYWAY_LINE`.
- `save` is `RECHECK_OUTCOME`, with nothing written, unless the record describes a target of the
  list at `written`, `failed` or `passed` and the document still bears it out: the same digest for
  `written` and `passed`; for `failed`, a file that no reset took back to `HEAD`. It adds the
  target's entries to `needs_review.md`, then writes the list once, ticked and with the missed
  documents, then commits both, the document and the review folder. Landed, or nothing to commit,
  clears the record, `COMMITTED_OUTCOME`. A list or register not written and a commit refused twice
  are a `refused` record with the cause and `REFUSED_OUTCOME`, the paths unstaged.
- `close` is `CLOSED_OUTCOME`, with nothing written, when the record describes no target of the
  list: an earlier drive finished this close, and no other open target is taken in its place.
  Otherwise it puts the document back when its path is under `docs.root`, records the reports and
  writes the entry `[-]` with the record's cause, in that order, so a stopped drive loses no
  report. Its commit never names the document; one refused twice waits for the next commit of the
  list. A list it cannot write is `STOPPED_OUTCOME`, since `next` would give the same target for
  ever.
- `finish` commits what still differs from `HEAD` and logs the totals, always `FINISHED_OUTCOME`.
- A missed slug's path is the one file under `docs.root` whose name equals `<slug>.md`, never a
  glob's match, because an agent chose the slug.
- A cause written here is free of this machine's paths, because it is committed.

Deliberately not covered:
- Choosing the target: the `next` node's. A record's own texts: cleaned by the module that wrote it.
- Ticking the docs entry `Dd`: the `tick` node's.
"""

import asyncio
import os
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from graphscene import Completed

from devscene_flow_host.host.commit_points import commit_artifact_twice, commit_wrapper_path
from devscene_flow_host.host.docs_files import (
    append_needs_review,
    in_docs_root,
    open_findings_entry,
    put_back,
    review_folder,
    review_not_made_entry,
    revision_not_made_entry,
    unstage,
    untrusted_report_entry,
)
from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    PASSED_STEP,
    REFUSED_STEP,
    WRITTEN_STEP,
    DocsProgressStore,
    TargetProgress,
    describes,
    document_digest,
    taken_back,
)
from devscene_flow_host.host.docs_target_edits import (
    MissedDocument,
    missed_slug,
    with_missed,
    with_skipped,
    with_written,
)
from devscene_flow_host.host.entry_ticks import log_landed, report_push
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_NEEDS_REVIEW, DOCS_TARGETS
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_targets import (
    OPEN_MARK,
    SKIPPED_MARK,
    TASK_RUN,
    WRITTEN_MARK,
    DocsSection,
    DocsTarget,
    docs_list_text,
    parse_docs_section,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes, committed_files, committed_text
from devscene_flow_host.records.ledger import DOCS_ENTRY
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.text import encodable_line

REFUSED_OUTCOME: Final = "refused"
RECHECK_OUTCOME: Final = "recheck"
CLOSED_OUTCOME: Final = "closed"
STOPPED_OUTCOME: Final = "stopped"
FINISHED_OUTCOME: Final = "finished"
DOCS_DOCUMENT_ARTIFACT: Final = "docs-document"
DOCS_TARGETS_ARTIFACT: Final = "docs-targets"
NO_CAUSE: Final = "no cause was recorded"
EMPTY_CAUSE: Final = "the recorded cause is empty"
COMMIT_REFUSED_CAUSE: Final = "commit refused — {cause}"
NOT_WRITTEN_CAUSE: Final = "its records could not be written: {cause}"
# `log_landed` fills `{entry}` with the target's slug.
DOCUMENT_COMMITTED_LINE: Final = "D: docs target {entry} committed: {sha} {subject}"
LIST_COMMITTED_LINE: Final = "D: docs target list committed: {sha} {subject}"
LANDED_ANYWAY_LINE: Final = (
    "D: the {kind} commit landed although the commit wrapper reported an error"
)
NOT_COMMITTED_LINE: Final = "D: the {kind} commit was refused twice: {cause}"
NOT_DONE_LINE: Final = "D: docs phase: {what}: {cause}"
SKIPPED_LINE: Final = "D: docs target {slug} skipped: {cause}"
STOPPED_LINE: Final = "D: the docs phase stopped: the target list was not written: {cause}"
TOTALS_LINE: Final = "D: docs phase: {written} written, {skipped} skipped, {open} open"


class DocsDocumentCommits:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        progress: DocsProgressStore,
        narrate: Callable[[str], None],
        observations: Observations,
        run: str = TASK_RUN,
        entry: str = DOCS_ENTRY,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._progress = progress
        self._narrate = narrate
        self._observations = observations
        self._run = run
        self._entry = entry
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )
        self._rel = DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
        self._path = repo_root / self._rel
        self._register = DOCS_NEEDS_REVIEW.format(state_dir=state_dir)

    async def save(self) -> Completed:
        held = await asyncio.to_thread(self._held)
        if held is None or not await asyncio.to_thread(self._still_there, held[0]):
            return Completed(RECHECK_OUTCOME)
        record, target = held
        paths = (target.path, self._register, review_folder(self._state_dir, target.slug))
        try:
            await asyncio.to_thread(self._write_saved, record, target)
        except Exception as error:
            cause = NOT_WRITTEN_CAUSE.format(cause=self._cause(error))
        else:
            refusal = await self._commit(
                DOCS_DOCUMENT_ARTIFACT,
                paths,
                landed=lambda: asyncio.to_thread(self._ticked_at_head, record),
                line=DOCUMENT_COMMITTED_LINE,
                name=target.slug,
            )
            if refusal is None:
                await self._attempt("the progress record was not cleared", self._progress.clear)
                return Completed(COMMITTED_OUTCOME)
            cause = COMMIT_REFUSED_CAUSE.format(cause=refusal)
        refused = replace(record, step=REFUSED_STEP, cause=cause)
        await self._attempt("the refusal was not recorded", lambda: self._progress.write(refused))
        await self._unstage((self._rel, *paths))
        return Completed(REFUSED_OUTCOME)

    async def close(self) -> Completed:
        held = await asyncio.to_thread(self._held)
        if held is None:
            return Completed(CLOSED_OUTCOME)
        record, target = held
        cause = NO_CAUSE if record.cause is None else record.cause.strip() or EMPTY_CAUSE
        await self._attempt(
            f"the document of {target.slug} was not put back",
            lambda: self._put_back(target),
        )
        await self._attempt(
            f"the reports on {target.slug} were not recorded",
            lambda: append_needs_review(
                self._repo_root, self._state_dir, self._report_entries(record)
            ),
        )
        try:
            await asyncio.to_thread(
                self._write_list,
                record,
                lambda text: with_skipped(text, target, cause, run=self._run),
            )
        except Exception as error:
            stopped = self._cause(error)
            self._narrate(STOPPED_LINE.format(cause=stopped))
            self._observations.add(
                "silent-failure",
                "The docs phase stopped because its target list could not be written",
                stopped,
                "the targets still open in the list are not documented",
            )
            return Completed(STOPPED_OUTCOME)
        await self._commit_list([review_folder(self._state_dir, target.slug)])
        self._narrate(SKIPPED_LINE.format(slug=target.slug, cause=cause))
        self._observations.add(
            "silent-failure",
            f"The docs target {target.slug} was skipped",
            cause,
            f"the branch's changes are not documented in {target.path}",
        )
        await self._attempt("the progress record was not cleared", self._progress.clear)
        return Completed(CLOSED_OUTCOME)

    async def finish(self) -> Completed:
        try:
            section = self._section(self._list_text())
            folders = tuple(
                dict.fromkeys(
                    review_folder(self._state_dir, target.slug) for target in section.targets
                )
            )
            if not await asyncio.to_thread(self._as_at_head, folders):
                await self._commit_list(folders)
        except Exception as error:
            self._not_done("the target list was not finished", error)
            return Completed(FINISHED_OUTCOME)
        marks = [target.mark for target in section.targets]
        self._narrate(
            TOTALS_LINE.format(
                written=marks.count(WRITTEN_MARK),
                skipped=marks.count(SKIPPED_MARK),
                open=marks.count(OPEN_MARK),
            )
        )
        return Completed(FINISHED_OUTCOME)

    def _held(self) -> tuple[TargetProgress, DocsTarget] | None:
        try:
            record = self._progress.read()
            if record is None:
                return None
            target = _described(record, self._section(self._list_text()))
        except (RecordError, OSError):
            return None
        return None if target is None else (record, target)

    def _still_there(self, record: TargetProgress) -> bool:
        if record.step not in (WRITTEN_STEP, FAILED_STEP, PASSED_STEP):
            return False
        try:
            digest = document_digest(self._repo_root / record.path)
            if digest is None:
                return False
            if record.step == FAILED_STEP:
                return not taken_back(self._repo_root, record)
        except (RecordError, OSError):
            return False
        return digest == record.digest

    def _list_text(self) -> str:
        text = docs_list_text(self._path)
        if text is None:
            raise RecordError(f"{self._path}: no such file")
        return text

    def _section(self, text: str) -> DocsSection:
        section = parse_docs_section(text, self._path, run=self._run)
        if section is None:
            raise RecordError(f"{self._path}: no targets for this run")
        return section

    def _put_back(self, target: DocsTarget) -> None:
        docs_root = read_config(self._repo_root).docs_root
        if docs_root is None:
            raise RecordError("docs.root is not set")
        if in_docs_root(target.path, docs_root):
            put_back(self._repo_root, target.path)

    def _write_saved(self, record: TargetProgress, target: DocsTarget) -> None:
        entries = [*self._report_entries(record), *self._step_entries(record)]
        append_needs_review(self._repo_root, self._state_dir, entries)
        self._write_list(record, lambda text: with_written(text, target, run=self._run))

    def _write_list(self, record: TargetProgress, mark: Callable[[str], str]) -> None:
        text = self._list_text()
        edited = mark(text)
        slugs = [slug for slug in map(missed_slug, record.missed) if slug is not None]
        if slugs:
            docs_root = read_config(self._repo_root).docs_root
            if docs_root is None:
                raise RecordError("docs.root is not set")
            missed = [
                MissedDocument(slug, record.slug, self._path_named(slug, docs_root))
                for slug in slugs
            ]
            edited = with_missed(edited, missed, docs_root, run=self._run)
        if edited != text:
            replace_file(self._path, edited.encode("utf-8"))

    def _path_named(self, slug: str, docs_root: str) -> str | None:
        name = f"{slug}.md"
        found = [
            Path(folder, name).relative_to(self._repo_root).as_posix()
            for folder, _, names in os.walk(self._repo_root / docs_root)
            if name in names
        ]
        return found[0] if len(found) == 1 else None

    def _report_entries(self, record: TargetProgress) -> list[str]:
        return [
            untrusted_report_entry(slug=record.slug, branch=self._branch, report=report)
            for report in record.reports
        ]

    def _step_entries(self, record: TargetProgress) -> list[str]:
        slug, branch = record.slug, self._branch
        if record.step == WRITTEN_STEP:
            return [review_not_made_entry(slug=slug, branch=branch, cause=record.cause or NO_CAUSE)]
        if record.step != FAILED_STEP:
            return []
        summary = record.summary or ""
        findings = record.review_path or review_folder(self._state_dir, slug)
        if record.cause is None:
            return [
                open_findings_entry(
                    slug=slug, branch=branch, summary=summary, findings_file=findings
                )
            ]
        return [
            revision_not_made_entry(
                slug=slug,
                branch=branch,
                cause=record.cause,
                summary=summary,
                findings_file=findings,
            )
        ]

    async def _commit_list(self, folders: Sequence[str]) -> None:
        paths = (self._register, *folders)
        refusal = await self._commit(
            DOCS_TARGETS_ARTIFACT,
            paths,
            landed=lambda: asyncio.to_thread(self._as_at_head, folders),
            line=LIST_COMMITTED_LINE,
            name=self._entry,
        )
        if refusal is not None:
            self._narrate(NOT_COMMITTED_LINE.format(kind=DOCS_TARGETS_ARTIFACT, cause=refusal))
            await self._unstage((self._rel, *paths))

    async def _commit(
        self,
        kind: str,
        paths: Sequence[str],
        *,
        landed: Callable[[], Awaitable[bool]],
        line: str,
        name: str,
    ) -> str | None:
        """The cause of a commit that did not land, or `None`."""
        try:
            wrapper = await asyncio.to_thread(commit_wrapper_path, self._main_repo)
            result = await commit_artifact_twice(
                wrapper, self._repo_root, kind, landed=landed, paths=paths, push=True
            )
        except Exception as error:
            return self._cause(error)
        if result is None:
            self._narrate(LANDED_ANYWAY_LINE.format(kind=kind))
        else:
            log_landed(line, name, result, self._narrate)
            report_push(self._entry, result, self._narrate, self._observations)
        return None

    def _ticked_at_head(self, record: TargetProgress) -> bool:
        try:
            text = committed_text(self._repo_root, self._rel)
            target = None if text is None else _described(record, self._section(text))
        except (RecordError, OSError):
            return False
        return target is not None and target.mark == WRITTEN_MARK

    def _as_at_head(self, folders: Sequence[str]) -> bool:
        """Whether the list, the register and the review folders all equal `HEAD`'s."""
        try:
            files = {self._rel, self._register}
            for folder in folders:
                files.update(committed_files(self._repo_root, folder))
                files.update(
                    path.relative_to(self._repo_root).as_posix()
                    for path in (self._repo_root / folder).rglob("*")
                    if path.is_file()
                )
            return all(
                _bytes_on_disk(self._repo_root / rel) == committed_bytes(self._repo_root, rel)
                for rel in files
            )
        except (RecordError, OSError):
            return False

    async def _unstage(self, rels: Sequence[str]) -> None:
        await self._attempt(
            "the refused commit's paths were not unstaged", lambda: unstage(self._repo_root, rels)
        )

    async def _attempt(self, what: str, act: Callable[[], None]) -> None:
        try:
            await asyncio.to_thread(act)
        except Exception as error:
            self._not_done(what, error)

    def _not_done(self, what: str, error: Exception) -> None:
        self._narrate(NOT_DONE_LINE.format(what=what, cause=self._cause(error)))

    def _cause(self, error: Exception) -> str:
        return self._take_out_paths(encodable_line(str(error))).strip() or type(error).__name__


def _described(record: TargetProgress, section: DocsSection) -> DocsTarget | None:
    return next(
        (
            target
            for target in section.targets
            if describes(record, surveyed=section.surveyed, target=target)
        ),
        None,
    )


def _bytes_on_disk(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None
