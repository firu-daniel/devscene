"""`NextCatalogEntry`, the work of the `docs_catalog_documents` graph's `next` node: which step a
docs catalog run takes next.

The rule: the answer comes from the checklist, the document and the progress record on disk, never
from memory, so every launch goes on at the step the last one stopped at.
- `DONE_OUTCOME` is answered only when no entry is open, whatever the final entry is. It clears the
  record, but not with `phases.docs` off.
- `phases.docs` not `True` with an entry open is `LEFT_OUTCOME`, with nothing written and the record
  kept.
- Otherwise the first open entry is the state's target, so the final one is taken only when every
  other is ticked. It must be the `INDEX`, `host/catalog_index.py` → `is_index`: another document
  there stays open with nothing written. The `INDEX`'s slug, path, type and title are the index's
  own, and nothing but its box line is read.
- The record counts only when its digest is the entry's, its slug and path are the target's and,
  past `open`, `document_fits` holds. It then gives the step:
  `written` is reviewed, with a `cause` too; `failed` is revised `MAX_FIXES` times at most, then
  saved; `passed` and `unreviewed` are saved.
- With no such record the entry starts over: its document is put back, since an interrupted writer
  may have left half of one, an `open` record is written and the document is asked for. That record
  keeps the `reports` of an earlier one with the entry's slug and path, even when the entry's text
  was edited since, because a person must still read them. It drops the `gaps`, which the new writer
  reports itself.
- A document that no longer matches its record is written again `MAX_REWRITES` times in a row at
  most, then its entry is left with `CHANGED_CAUSE` and an `open` record that counts from 0, so the
  next launch tries again.
- An entry that cannot be worked on is `LEFT_OUTCOME`, with `state.left` set and one
  `STAYS_OPEN_LINE`; an error before an entry is chosen is one `CHECKLIST_STAYS_OPEN_LINE`. A cause
  is one line, free of this machine's paths.
- `run` answers only `Completed`: any `Exception` is `LEFT_OUTCOME`.

Deliberately not covered:
- A tick no commit holds: `host/catalog_ticks.py` → `reopen_uncommitted_ticks` opens it before the
  walk starts.
- Ticking and committing, and putting back the document of a writer that failed: the `save` and
  `leave` nodes'.
"""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Final

from graphscene import Completed

from devscene_flow_host.host.catalog_dispatch import CatalogState, CatalogTarget
from devscene_flow_host.host.catalog_index import index_title, is_index
from devscene_flow_host.host.docs_documents_dispatch import REVIEW_NODE, WRITE_NODE
from devscene_flow_host.host.docs_files import in_docs_root, put_back
from devscene_flow_host.host.docs_next_target import (
    CHANGED_CAUSE,
    DONE_OUTCOME,
    MAX_FIXES,
    MAX_REWRITES,
    NOT_PUT_BACK_CAUSE,
    OUTSIDE_ROOT_CAUSE,
    SAVE_OUTCOME,
)
from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    OPEN_STEP,
    WRITTEN_STEP,
    DocsProgressStore,
    TargetProgress,
    document_fits,
)
from devscene_flow_host.host.docs_target_edits import INDEX_SLUG, index_path
from devscene_flow_host.host.entry_loop import REVISE_NODE
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.config import HarnessConfig, read_config
from devscene_flow_host.records.digest_keys import UNTRUSTED_END_MARKER
from devscene_flow_host.records.docs_checklist import (
    ChecklistEntry,
    catalog_entry,
    checklist_entries,
    checklist_text,
    existing_documents,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.text import encodable_line

LEFT_OUTCOME: Final = "left"
STAYS_OPEN_LINE: Final = "docs: entry {slug} stays open: {cause}"
CHECKLIST_STAYS_OPEN_LINE: Final = "docs: the checklist's open entries stay open: {cause}"
PHASE_OFF_CAUSE: Final = "phases.docs is not true"
NO_ROOT_CAUSE: Final = "docs.root is not set"
NOT_INDEX_CAUSE: Final = "the checklist's final entry must be the INDEX, '{path}'"
INDEX_DOC_TYPE: Final = "concept"
RESERVED_MARKER_CAUSE: Final = f"its text holds '{UNTRUSTED_END_MARKER}'"


class NextCatalogEntry:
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
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state = state
        self._progress = progress
        self._narrate = narrate
        self._path = repo_root / DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch)
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    async def run(self) -> Completed:
        try:
            return Completed(await asyncio.to_thread(self._next))
        except Exception as error:
            self._state.left = True
            self._narrate(CHECKLIST_STAYS_OPEN_LINE.format(cause=self._cause(error)))
            return Completed(LEFT_OUTCOME)

    def _next(self) -> str:
        config = read_config(self._repo_root)
        docs_on = config.phases["docs"] is True
        entries = checklist_entries(self._checklist())
        entry = next((entry for entry in entries if not entry.ticked), None)
        if entry is None:
            if docs_on:
                self._progress.clear()
            return DONE_OUTCOME
        if not docs_on:
            raise RecordError(PHASE_OFF_CAUSE)
        try:
            if entry is entries[-1]:
                target = self._index_target(entry, config)
            else:
                target = self._target(entry, config.docs_root)
            self._state.target = target
            return self._step(target)
        except Exception as error:
            self._state.left = True
            self._narrate(STAYS_OPEN_LINE.format(slug=self._name(entry), cause=self._cause(error)))
            return LEFT_OUTCOME

    def _checklist(self) -> str:
        text = checklist_text(self._path)
        if text is None:
            raise RecordError(f"{self._path}: no such file")
        return text

    def _target(self, entry: ChecklistEntry, docs_root: str | None) -> CatalogTarget:
        read = catalog_entry(entry, self._path)
        if docs_root is None:
            raise RecordError(NO_ROOT_CAUSE)
        if not in_docs_root(read.output_path, docs_root):
            raise RecordError(OUTSIDE_ROOT_CAUSE.format(docs_root=docs_root))
        if UNTRUSTED_END_MARKER in entry.text:
            raise RecordError(RESERVED_MARKER_CAUSE)
        return CatalogTarget(
            slug=read.slug,
            path=read.output_path,
            doc_type=read.doc_type,
            title=read.title,
            entry=read.entry,
            existing=existing_documents(read, docs_root),
            digest=entry.digest,
            line=entry.line,
        )

    def _index_target(self, entry: ChecklistEntry, config: HarnessConfig) -> CatalogTarget:
        if config.docs_root is None:
            raise RecordError(NO_ROOT_CAUSE)
        path = str(index_path(config.docs_root))
        if not is_index(entry, config.docs_root):
            raise RecordError(NOT_INDEX_CAUSE.format(path=path))
        return CatalogTarget(
            slug=INDEX_SLUG,
            path=path,
            doc_type=INDEX_DOC_TYPE,
            title=index_title(config.project_name, self._main_repo),
            entry="",
            existing=(),
            digest=entry.digest,
            line=entry.line,
            index=True,
        )

    def _step(self, target: CatalogTarget) -> str:
        held = self._progress.read()
        if held is None or (held.slug, held.path) != (target.slug, target.path):
            return self._start(target)
        if held.surveyed != target.digest:
            return self._start(target, reports=held.reports)
        if held.step == OPEN_STEP:
            return self._start(target, reports=held.reports, rewrites=held.rewrites)
        if not document_fits(self._repo_root, held):
            if held.rewrites >= MAX_REWRITES:
                self._record_open(target, reports=held.reports, rewrites=0)
                raise RecordError(CHANGED_CAUSE)
            return self._start(target, reports=held.reports, rewrites=held.rewrites + 1)
        if held.step == WRITTEN_STEP:
            return REVIEW_NODE
        if held.step == FAILED_STEP and held.fixes < MAX_FIXES:
            return REVISE_NODE
        return SAVE_OUTCOME

    def _start(
        self, target: CatalogTarget, *, reports: tuple[str, ...] = (), rewrites: int = 0
    ) -> str:
        try:
            put_back(self._repo_root, target.path)
        except (RecordError, OSError, ValueError) as error:
            raise RecordError(NOT_PUT_BACK_CAUSE.format(cause=error)) from error
        self._record_open(target, reports=reports, rewrites=rewrites)
        return WRITE_NODE

    def _record_open(
        self, target: CatalogTarget, *, reports: tuple[str, ...], rewrites: int
    ) -> None:
        self._progress.write(
            TargetProgress(
                surveyed=target.digest,
                slug=target.slug,
                path=target.path,
                step=OPEN_STEP,
                fixes=0,
                rewrites=rewrites,
                digest=None,
                review_path=None,
                summary=None,
                cause=None,
                missed=(),
                reports=reports,
            )
        )

    def _name(self, entry: ChecklistEntry) -> str:
        # The key of a malformed box line is that line alone.
        named = entry.key[0] if len(entry.key) > 1 else entry.text.split("\n")[0]
        return self._clean(named)

    def _cause(self, error: Exception) -> str:
        return self._clean(str(error)) or type(error).__name__

    def _clean(self, text: str) -> str:
        return self._take_out_paths(encodable_line(text)).strip()
