"""`CatalogCommits`, the work of the `docs_catalog_documents` graph's `save` and `leave` nodes: a
docs catalog entry's document committed with its ticked box and its records, or the entry left open
with its cause in the log.

The rule: each method answers only `Completed`, whatever was refused, missing or unreadable, and
each is safe to run again. A landed commit whose push was held is noted on the row's `HeldPushLatch`
by `report_push` and changes no answer. The box is ticked on disk only while its commit is being
made.
- `save` finds its entry from the progress record alone. It is `RECHECK_OUTCOME`, with nothing
  written, unless the record is at a step of `_SAVED_STEPS`, describes an open entry and
  `document_fits` holds. The final entry counts only when it is the `INDEX`, every other entry is
  ticked and the record's slug and path are the index's.
- `save` first stores a `written` record, whose review could not be made, as `unreviewed` with its
  `cause` kept: the next launch then saves it and makes no second review, so the register line that
  says the review was not made stays true. Then it writes `needs_review.md`, the parity gaps and,
  last, the tick.
- The commit goes through `host/commit_points.py` → `commit_artifact_twice`. It landed when `HEAD`'s
  checklist holds the entry ticked at the same line. Landed, or nothing to commit, clears the record
  and is `COMMITTED_OUTCOME`.
- A record, register or checklist not written, and a commit refused twice, open the box again and
  unstage the paths. The document and the record stay as they are, so the next launch tries the
  commit again.
- `leave` puts the document back to `HEAD` and the record to `open`. It keeps the `reports`, which a
  person must still read, and the `cause`, so a second call narrates the same line.
- An entry that stays open sets `state.left` and is one `STAYS_OPEN_LINE`, its cause one line, free
  of this machine's paths. It is `LEFT_OUTCOME`.

Deliberately not covered:
- A drive that ended between the tick and its commit: `host/catalog_ticks.py` →
  `reopen_uncommitted_ticks`, before the walk starts.
- Choosing the entry: the `next` node's. A record's own texts: cleaned by the module that wrote it.
"""

import asyncio
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

from graphscene import Completed

from devscene_flow_host.host.catalog_dispatch import CatalogState
from devscene_flow_host.host.catalog_index import is_index
from devscene_flow_host.host.catalog_ticks import with_box
from devscene_flow_host.host.commit_points import commit_artifact_twice, commit_wrapper_path
from devscene_flow_host.host.docs_document_commits import (
    COMMIT_REFUSED_CAUSE,
    NOT_WRITTEN_CAUSE,
    RECHECK_OUTCOME,
)
from devscene_flow_host.host.docs_files import (
    NO_CAUSE,
    append_needs_review,
    append_parity_gaps,
    ending_entries,
    put_back,
    report_entries,
    review_folder,
    unstage,
)
from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    OPEN_STEP,
    PASSED_STEP,
    UNREVIEWED_STEP,
    WRITTEN_STEP,
    DocsProgressStore,
    TargetProgress,
    document_fits,
)
from devscene_flow_host.host.docs_target_edits import INDEX_SLUG, index_path
from devscene_flow_host.host.entry_ticks import log_landed, report_push
from devscene_flow_host.host.next_catalog_entry import (
    CHECKLIST_STAYS_OPEN_LINE,
    LEFT_OUTCOME,
    STAYS_OPEN_LINE,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import (
    DOCS_CHECKLIST,
    DOCS_NEEDS_REVIEW,
    DOCS_PARITY_GAPS,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_checklist import (
    ChecklistEntry,
    checklist_entries,
    checklist_text,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import DOCS_ENTRY
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.text import encodable_line

DOCS_CATALOG_DOCUMENT_ARTIFACT: Final = "docs-catalog-document"
CATALOG_PHASE: Final = "docs"
# `log_landed` fills `{entry}` with the entry's slug.
ENTRY_COMMITTED_LINE: Final = "{phase}: docs target {entry} committed: {sha} {subject}"
ENTRY_LANDED_ANYWAY_LINE: Final = (
    f"docs: the {DOCS_CATALOG_DOCUMENT_ARTIFACT} commit landed although the commit wrapper "
    "reported an error"
)
ENTRY_NOT_DONE_LINE: Final = "docs: {what}: {cause}"
_SAVED_STEPS: Final = (WRITTEN_STEP, UNREVIEWED_STEP, FAILED_STEP, PASSED_STEP)


class CatalogCommits:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        state: CatalogState,
        progress: DocsProgressStore,
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._state = state
        self._progress = progress
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )
        self._rel = DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch)
        self._path = repo_root / self._rel

    async def save(self) -> Completed:
        held = await asyncio.to_thread(self._held)
        if held is None:
            return Completed(RECHECK_OUTCOME)
        record, entry = held
        paths = (
            record.path,
            DOCS_NEEDS_REVIEW.format(state_dir=self._state_dir),
            DOCS_PARITY_GAPS.format(state_dir=self._state_dir),
            review_folder(self._state_dir, record.slug),
        )
        try:
            await asyncio.to_thread(self._write_saved, record, entry)
        except Exception as error:
            cause = NOT_WRITTEN_CAUSE.format(cause=self._cause(error))
        else:
            refusal = await self._commit(record.slug, entry, paths)
            if refusal is None:
                await self._attempt("the progress record was not cleared", self._progress.clear)
                return Completed(COMMITTED_OUTCOME)
            cause = COMMIT_REFUSED_CAUSE.format(cause=refusal)
        await self._attempt(
            f"the box of {self._clean(record.slug)} was not opened again",
            lambda: self._set_box(entry, ticked=False),
        )
        await self._attempt(
            "the refused commit's paths were not unstaged",
            lambda: unstage(self._repo_root, (self._rel, *paths)),
        )
        return self._left(record.slug, cause)

    async def leave(self) -> Completed:
        record: TargetProgress | None = None
        cause = NO_CAUSE
        try:
            record = await asyncio.to_thread(self._progress.read)
        except OSError as error:
            cause = self._cause(error)
        target = record or self._state.target
        if target is None:
            self._state.left = True
            self._narrate(CHECKLIST_STAYS_OPEN_LINE.format(cause=cause))
            return Completed(LEFT_OUTCOME)
        is_back = await self._attempt(
            f"the document of {self._clean(target.slug)} was not put back",
            lambda: put_back(self._repo_root, target.path),
        )
        if record is not None:
            cause = record.cause or NO_CAUSE
            reopened = replace(
                record,
                step=OPEN_STEP,
                fixes=0,
                digest=None,
                review_path=None,
                summary=None,
                missed=(),
                gaps=(),
                agent_out=record.agent_out and not is_back,
            )
            await self._attempt(
                "the progress record was not set back", lambda: self._progress.write(reopened)
            )
        return self._left(target.slug, cause)

    def _held(self) -> tuple[TargetProgress, ChecklistEntry] | None:
        try:
            record = self._progress.read()
            if record is None or record.step not in _SAVED_STEPS:
                return None
            entry = self._open_entry(record)
            if entry is None or not document_fits(self._repo_root, record):
                return None
        except (RecordError, OSError, ValueError):
            return None
        return record, entry

    def _open_entry(self, record: TargetProgress) -> ChecklistEntry | None:
        entries = checklist_entries(self._checklist())
        named = (record.slug, record.path)
        entry = next(
            (each for each in entries if not each.ticked and each.digest == record.surveyed), None
        )
        if entry is None:
            return None
        if entry is not entries[-1]:
            return entry if entry.key == named else None
        if not all(each.ticked for each in entries[:-1]):
            return None
        docs_root = read_config(self._repo_root).docs_root
        if docs_root is None or not is_index(entry, docs_root):
            return None
        return entry if named == (INDEX_SLUG, str(index_path(docs_root))) else None

    def _checklist(self) -> str:
        text = checklist_text(self._path)
        if text is None:
            raise RecordError(f"{self._path}: no such file")
        return text

    def _write_saved(self, record: TargetProgress, entry: ChecklistEntry) -> None:
        if record.step == WRITTEN_STEP:
            record = replace(record, step=UNREVIEWED_STEP)
            self._progress.write(record)
        entries = [
            *report_entries(record, branch=self._branch),
            *ending_entries(record, branch=self._branch, state_dir=self._state_dir),
        ]
        append_needs_review(self._repo_root, self._state_dir, entries)
        append_parity_gaps(self._repo_root, self._state_dir, slug=record.slug, gaps=record.gaps)
        self._set_box(entry, ticked=True)

    def _set_box(self, entry: ChecklistEntry, *, ticked: bool) -> None:
        text = self._checklist()
        edited = with_box(text, entry, ticked=ticked)
        if edited != text:
            replace_file(self._path, edited.encode("utf-8"))

    async def _commit(self, slug: str, entry: ChecklistEntry, paths: Sequence[str]) -> str | None:
        """The cause of a commit that did not land, or `None`."""
        try:
            wrapper = await asyncio.to_thread(commit_wrapper_path, self._main_repo)
            result = await commit_artifact_twice(
                wrapper,
                self._repo_root,
                DOCS_CATALOG_DOCUMENT_ARTIFACT,
                landed=lambda: asyncio.to_thread(self._ticked_at_head, entry),
                paths=paths,
                push=True,
            )
        except Exception as error:
            return self._cause(error)
        if result is None:
            self._narrate(ENTRY_LANDED_ANYWAY_LINE)
        else:
            log_landed(
                ENTRY_COMMITTED_LINE, self._clean(slug), result, self._narrate, phase=CATALOG_PHASE
            )
            report_push(
                DOCS_ENTRY,
                result,
                self._narrate,
                self._observations,
                self._latch,
                phase=CATALOG_PHASE,
            )
        return None

    def _ticked_at_head(self, entry: ChecklistEntry) -> bool:
        try:
            text = committed_text(self._repo_root, self._rel)
        except (RecordError, OSError):
            return False
        return text is not None and any(
            found.ticked and found.line == entry.line and found.digest == entry.digest
            for found in checklist_entries(text)
        )

    def _left(self, slug: str, cause: str) -> Completed:
        self._state.left = True
        self._narrate(STAYS_OPEN_LINE.format(slug=self._clean(slug), cause=cause))
        return Completed(LEFT_OUTCOME)

    async def _attempt(self, what: str, act: Callable[[], None]) -> bool:
        """Whether `act` succeeded."""
        try:
            await asyncio.to_thread(act)
        except Exception as error:
            self._narrate(ENTRY_NOT_DONE_LINE.format(what=what, cause=self._cause(error)))
            return False
        return True

    def _cause(self, error: Exception) -> str:
        return self._clean(str(error)) or type(error).__name__

    def _clean(self, text: str) -> str:
        return self._take_out_paths(encodable_line(text)).strip()
