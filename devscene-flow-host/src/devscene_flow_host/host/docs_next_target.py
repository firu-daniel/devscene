"""`NextDocsTarget`, the work of the `task_docs_survey` and `user_review_docs_survey` graphs'
`next` node: which step the docs phase takes next.

The rule: the answer comes from the target list, `HEAD`, the documents and the progress record on
disk, never from memory, since every resumed drive arrives here; with nothing changed, a second call
answers the same.
- "The section" below is the section of `run`, on disk and at `HEAD` alike.
- A list on disk with no targets for `run`, or with a malformed section before the run's own, is put
  back to `HEAD`'s and read once more.
- The state takes the target, the section's written documents and, for an open target, its range,
  which ends at the section's `surveyed` commit. A target taken over from an earlier section gets
  the whole branch. Every other one, the index added in 6 included, gets what changed since the
  `surveyed` commit of the section just before the run's own, or the whole branch when there is no
  such section or its commit is not in the branch's history. When that range cannot be read, it is
  the whole branch up to `HEAD`.
- The record counts only when it describes the target and, past `open`, `document_fits` holds. A
  `refused` record counts without that test.
- The first of these that holds is the answer:
  1. No `docs.root` and a `phases.docs` that is not `True`: `PHASE_OFF_LINE` and
     `PHASE_OFF_OUTCOME`, before the list is read, with nothing committed or put back.
  2. An entry `[x]` on disk and not at `HEAD`, a commit cut short: `CLOSE_OUTCOME` for a `refused`
     record, else `SAVE_OUTCOME`. With no usable record the tick vouches for the document, so a
     `passed` one is written; with no document either, a `refused` one.
  3. A `phases.docs` that is not `True`: `PHASE_OFF_LINE` and `PHASE_OFF_OUTCOME`, the first `[ ]`
     entry's document put back and its record `open`.
  4. The first `[ ]` entry with a usable record past `open`: the step that record asks for. A failed
     review is revised `MAX_FIXES` times at most, then saved as it is.
  5. The first `[ ]` entry otherwise: its document is put back, since an interrupted writer may have
     left half of one, an `open` record is written and the document is asked for. A path outside
     `docs.root` and a document that cannot be put back are a `refused` record, `CLOSE_OUTCOME`.
     A document that no longer matches a record past `open` is written again `MAX_REWRITES` times
     at most, then it is a `refused` record with `CHANGED_CAUSE`, `CLOSE_OUTCOME`.
  6. No `[ ]` entry, a written document and an index the section does not list: the index's entry is
     added and taken as in 5, with `INDEX_NODE` in place of `WRITE_NODE`. An index entry taken over
     is written and reviewed as any other document: its section may hold no written document, which
     the index dispatch needs.
  7. `DONE_OUTCOME`, the record cleared.
- A new record keeps the `missed`, `reports` and `gaps` of the one it replaces for the same target,
  still to be recorded, and its count of `rewrites`.
- A cause in a record is free of this machine's paths, because it is committed in the list.
- `run` answers only `Completed`. Any `Exception` is `DONE_OUTCOME`, one `STOPPED_LINE` and one
  `silent-failure` observation; the open targets stay open.

Deliberately not covered:
- Ticking, skipping and committing: the `save`, `close` and `finish` nodes'.
"""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Final

from graphscene import Completed

from devscene_flow_host.host.docs_documents_dispatch import (
    INDEX_NODE,
    REVIEW_NODE,
    WRITE_NODE,
    DocsDocumentsState,
)
from devscene_flow_host.host.docs_files import in_docs_root, put_back
from devscene_flow_host.host.docs_phase_off import PHASE_OFF_OUTCOME
from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    OPEN_STEP,
    PASSED_STEP,
    REFUSED_STEP,
    WRITTEN_STEP,
    DocsProgressStore,
    TargetProgress,
    describes,
    document_digest,
    document_fits,
)
from devscene_flow_host.host.docs_target_edits import (
    index_path,
    is_index_step,
    taken_over_slugs,
    with_index,
)
from devscene_flow_host.host.entry_loop import REVISE_NODE
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_TARGETS
from devscene_flow_host.records.config import HarnessConfig, read_config
from devscene_flow_host.records.docs_targets import (
    OPEN_MARK,
    TASK_RUN,
    WRITTEN_MARK,
    DocsSection,
    DocsTarget,
    SurveySection,
    docs_list_text,
    earlier_sections,
    parse_docs_section,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.survey_range import SurveyRange, read_survey_range
from devscene_flow_host.records.text import one_line

# The graph names the outcome that leads to a document dispatch as its node: `WRITE_NODE` and so on.
SAVE_OUTCOME: Final = "save"
CLOSE_OUTCOME: Final = "close"
DONE_OUTCOME: Final = "done"
MAX_FIXES: Final = 3
MAX_REWRITES: Final = 3
LIST_PUT_BACK_LINE: Final = "D: the docs target list on disk is put back: {cause}"
RANGE_LINE: Final = "D: the docs phase reads the branch up to HEAD: {cause}"
STOPPED_LINE: Final = "D: the docs phase stopped: {cause}"
PHASE_OFF_LINE: Final = "D: the docs phase was found off before its next document"
NOT_ON_DISK_CAUSE: Final = "the list marks it written, but its document is not on disk"
OUTSIDE_ROOT_CAUSE: Final = "its path is not under '{docs_root}'"
CHANGED_CAUSE: Final = "its document kept changing after it was written"
NOT_PUT_BACK_CAUSE: Final = "its document could not be put back: {cause}"


class NextDocsTarget:
    def __init__(
        self,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        state: DocsDocumentsState,
        progress: DocsProgressStore,
        narrate: Callable[[str], None],
        observations: Observations,
        run: str = TASK_RUN,
    ) -> None:
        self._repo_root = repo_root
        self._branch = branch
        self._state = state
        self._progress = progress
        self._narrate = narrate
        self._observations = observations
        self._run = run
        self._rel = DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
        self._path = repo_root / self._rel

    async def run(self) -> Completed:
        try:
            return Completed(await asyncio.to_thread(self._next))
        except Exception as error:
            cause = one_line(str(error)) or type(error).__name__
            self._narrate(STOPPED_LINE.format(cause=cause))
            self._observations.add(
                "silent-failure",
                "The docs phase stopped before its last document",
                cause,
                "the targets still open in the list are not documented",
            )
            return Completed(DONE_OUTCOME)

    def _next(self) -> str:
        config = read_config(self._repo_root)
        docs_root = config.docs_root
        phase_off = config.phases["docs"] is not True
        if docs_root is None:
            if phase_off:
                self._narrate(PHASE_OFF_LINE)
                return PHASE_OFF_OUTCOME
            raise RecordError("docs.root is not set")
        text, section, earlier = self._list()
        self._state.written = tuple(
            target for target in section.targets if target.mark == WRITTEN_MARK
        )
        committed = self._committed_ticks()
        for ticked in self._state.written:
            if (ticked.slug, ticked.path) not in committed:
                return self._cut_short(section.surveyed, ticked)
        target = _first_open(section)
        if phase_off:
            if target is not None:
                carried = target.slug in taken_over_slugs(earlier, section, run=self._run)
                self._start(section.surveyed, target, docs_root, carried)
            self._narrate(PHASE_OFF_LINE)
            return PHASE_OFF_OUTCOME
        if target is not None:
            carried = target.slug in taken_over_slugs(earlier, section, run=self._run)
            self._state.range = self._range(config, section.surveyed, earlier, carried)
            return self._step(section.surveyed, target, docs_root, carried)
        if self._state.written and (self._repo_root / index_path(docs_root)).is_file():
            indexed = with_index(text, docs_root, run=self._run)
            # The text comes back unchanged when the section already has an entry for the index.
            if indexed != text:
                replace_file(self._path, indexed.encode("utf-8"))
                section = self._section(indexed)
                added = _first_open(section)
                if added is not None:
                    carried = added.slug in taken_over_slugs(earlier, section, run=self._run)
                    self._state.range = self._range(config, section.surveyed, earlier, carried)
                    return self._start(section.surveyed, added, docs_root, carried)
        self._progress.clear()
        return DONE_OUTCOME

    def _list(self) -> tuple[str, DocsSection, tuple[SurveySection, ...]]:
        try:
            return self._list_on_disk()
        except RecordError as error:
            self._narrate(LIST_PUT_BACK_LINE.format(cause=one_line(str(error))))
            put_back(self._repo_root, self._rel)
            return self._list_on_disk()

    def _list_on_disk(self) -> tuple[str, DocsSection, tuple[SurveySection, ...]]:
        text = docs_list_text(self._path)
        if text is None:
            raise RecordError(f"{self._path}: no such file")
        return text, self._section(text), earlier_sections(text, self._path, run=self._run)

    def _section(self, text: str) -> DocsSection:
        section = parse_docs_section(text, self._path, run=self._run)
        if section is None:
            raise RecordError(f"{self._path}: no targets for this run")
        return section

    def _committed_ticks(self) -> set[tuple[str, str]]:
        text = committed_text(self._repo_root, self._rel)
        if text is None:
            return set()
        section = parse_docs_section(text, self._path, run=self._run)
        if section is None:
            return set()
        return {
            (target.slug, target.path) for target in section.targets if target.mark == WRITTEN_MARK
        }

    def _range(
        self,
        config: HarnessConfig,
        surveyed: str,
        earlier: tuple[SurveySection, ...],
        carried: bool,
    ) -> SurveyRange:
        since = earlier[-1].surveyed if earlier and not carried else None
        try:
            return read_survey_range(
                self._repo_root, config, self._branch, end=surveyed, since=since
            )
        except RecordError as error:
            self._narrate(RANGE_LINE.format(cause=one_line(str(error))))
            return read_survey_range(self._repo_root, config, self._branch)

    def _cut_short(self, surveyed: str, target: DocsTarget) -> str:
        self._state.target = target
        record = self._usable_record(surveyed, target)
        if record is not None and record.step == REFUSED_STEP:
            return CLOSE_OUTCOME
        if record is None or record.step == OPEN_STEP:
            digest = document_digest(self._repo_root / target.path)
            if digest is None:
                return self._refuse(surveyed, target, NOT_ON_DISK_CAUSE)
            self._record(surveyed, target, PASSED_STEP, digest=digest)
        return SAVE_OUTCOME

    def _step(self, surveyed: str, target: DocsTarget, docs_root: str, carried: bool) -> str:
        record = self._usable_record(surveyed, target)
        if record is None:
            held = self._held_record(surveyed, target)
            if held is None:
                return self._start(surveyed, target, docs_root, carried)
            if held.rewrites >= MAX_REWRITES:
                self._state.target = target
                return self._refuse(surveyed, target, CHANGED_CAUSE)
            return self._start(surveyed, target, docs_root, carried, rewrites=held.rewrites + 1)
        if record.step == OPEN_STEP:
            return self._start(surveyed, target, docs_root, carried)
        self._state.target = target
        if record.step == WRITTEN_STEP:
            return REVIEW_NODE
        if record.step == REFUSED_STEP:
            return CLOSE_OUTCOME
        if record.step == FAILED_STEP and record.fixes < MAX_FIXES:
            return REVISE_NODE
        return SAVE_OUTCOME

    def _start(
        self,
        surveyed: str,
        target: DocsTarget,
        docs_root: str,
        carried: bool,
        *,
        rewrites: int | None = None,
    ) -> str:
        self._state.target = target
        if not in_docs_root(target.path, docs_root):
            return self._refuse(surveyed, target, OUTSIDE_ROOT_CAUSE.format(docs_root=docs_root))
        try:
            put_back(self._repo_root, target.path)
        except (RecordError, OSError, ValueError) as error:
            root = str(self._repo_root)
            clean = machine_path_cleaner(worktree=root, main_repo=root, home=None)
            cause = NOT_PUT_BACK_CAUSE.format(cause=clean(one_line(str(error))))
            return self._refuse(surveyed, target, cause)
        self._record(surveyed, target, OPEN_STEP, rewrites=rewrites)
        return INDEX_NODE if is_index_step(target, docs_root) and not carried else WRITE_NODE

    def _refuse(self, surveyed: str, target: DocsTarget, cause: str) -> str:
        self._record(surveyed, target, REFUSED_STEP, cause=cause)
        return CLOSE_OUTCOME

    def _usable_record(self, surveyed: str, target: DocsTarget) -> TargetProgress | None:
        record = self._held_record(surveyed, target)
        if record is None or record.step in (OPEN_STEP, REFUSED_STEP):
            return record
        return record if document_fits(self._repo_root, record) else None

    def _held_record(self, surveyed: str, target: DocsTarget) -> TargetProgress | None:
        record = self._progress.read()
        if record is None or not describes(record, surveyed=surveyed, target=target):
            return None
        return record

    def _record(
        self,
        surveyed: str,
        target: DocsTarget,
        step: str,
        *,
        digest: str | None = None,
        cause: str | None = None,
        rewrites: int | None = None,
    ) -> None:
        held = self._held_record(surveyed, target)
        if rewrites is None:
            rewrites = 0 if held is None else held.rewrites
        self._progress.write(
            TargetProgress(
                surveyed=surveyed,
                slug=target.slug,
                path=target.path,
                step=step,
                fixes=0,
                rewrites=rewrites,
                digest=digest,
                review_path=None,
                summary=None,
                cause=cause,
                missed=() if held is None else held.missed,
                reports=() if held is None else held.reports,
                gaps=() if held is None else held.gaps,
            )
        )


def _first_open(section: DocsSection) -> DocsTarget | None:
    return next((target for target in section.targets if target.mark == OPEN_MARK), None)
