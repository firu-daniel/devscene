"""The function nodes of the `task_docs_survey` and `user_review_docs_survey` graphs as one
GraphScene `FunctionHost`, `DocsSurveyFunctions`, with `DOCS_SURVEY_FUNCTIONS`, the table of their
step-mode outcomes.

The rule: the docs phase is best-effort, so a survey not made, a target list not committed and a
document not written are each logged, observed and walked past, never parked; only a docs phase
found off and a ledger entry that could not be committed park.
- `run` names the run whose section is this run's, `TASK_RUN` or a user-review round's, and `entry`
  is the ledger entry ticked and reported under, `DOCS_ENTRY` or `REVIEW_DOCS_ENTRY`. `flow` is the
  walked graph's, which the answers `settle_docs_phase_off` reads are raised under.
- `leave_clean`, for a round, returns to `HEAD` what the docs step left modified, by
  `host/open_docs_step.py` → `put_back_docs_step`: a round's next launch parks on a modified tracked
  file once its docs entry is resolved. So it comes before the entry is resolved: before
  `tick_entry` and before `settle_docs_phase_off` skips it, with nothing kept, and before the commit
  of an empty survey, which carries the tick, keeping the list. Each path is one
  `LEFT_PUT_BACK_LINE`, each failure or raised error one `LEFT_NOT_PUT_BACK_LINE`; none changes an
  outcome or parks. A task run gets no put-back.
- `users_checkout`, for a round working in the user's own checkout, narrows that put-back to the
  paths of `host/docs_phase_changes.py` → `runs_docs_changes`. An error while finding them is one
  `LEFT_NOT_PUT_BACK_LINE`, and nothing is put back. These then stay on disk although a headless
  round would put them back:
  - what is shown to be the user's;
  - a document no target names, whoever changed it, since a writer's stray edit cannot be told from
    the user's;
  - without a section of targets for `run` on disk, an empty survey included, everything but the
    list, since nothing else can then be shown to be the run's.
- `check_docs_survey` answers only `Completed`, by the first of these that holds:
  1. A configuration that cannot be read, or a `phases.docs` that is not `True`, is `NO_SURVEY_LINE`
     and `PHASE_OFF_OUTCOME`. No `docs.root` is `NOT_SURVEYED_OUTCOME`.
  2. A list at `HEAD` that cannot be read, one that is not UTF-8 text included, and a section at
     `HEAD` that does not parse, this run's or one before it, are each `UNREADABLE_LINE`, one
     `silent-failure` observation and `UNREADABLE_OUTCOME`; the list is not edited. The sections
     before this run's are not read when its own is an empty survey.
  3. `HEAD`'s list has this run's section: `NOTHING_OUTCOME` for an empty survey, `OPEN_OUTCOME` for
     targets. In 2 and 3 the file on disk is not touched, since an ended session may have left a
     tick in it.
  4. `HEAD`'s list has other runs' sections only. They are read from `HEAD` alone:
     - A valid section of this run on disk is `WRITTEN_OUTCOME`. The list becomes `HEAD`'s text with
       that section added and the open targets taken over, which repairs a takeover cut short. It is
       written only when its bytes change.
     - Any other text on disk that differs from `HEAD`'s, a missing file included, is put back. One
       that still differs is `NOT_SURVEYED_OUTCOME`, so no section is added to a list that lost the
       earlier ones.
  5. `HEAD`'s list has no survey section, and the list on disk has this run's: `WRITTEN_OUTCOME`. A
     list that does not parse, or has other runs' sections only, is put back first; one that is
     still so after that is `NOT_SURVEYED_OUTCOME`.
  6. The range is what changed since the last earlier section's `surveyed` commit, or the whole
     branch with no such section. Where a changed path needs a survey, the state takes the range and
     the docs root, `SURVEY_OUTCOME`. Otherwise this run's section saying so is written with the
     open targets it takes over, `WRITTEN_OUTCOME`: `SKIPPED_LINE` when it takes over none, else
     `NOT_NEEDED_LINE` and `TAKEN_OVER_LINE`.
  Any `Exception` after 1 is `NOT_SURVEYED_OUTCOME`. Each `NOT_SURVEYED_OUTCOME` is
  `NOT_SURVEYED_LINE` and one `silent-failure` observation.
- `commit_docs_targets` answers only `Completed`. A list on disk with no valid section for this run
  is `RECHECK_OUTCOME`. One pushed `docs-targets` commit carries the list, and the tick of `entry`
  only for an empty survey, a ref lock retried by `host/commit_points.py` →
  `commit_artifact_retrying`. A commit as asked, or the wrapper's nothing-to-commit, is
  `COMMITTED_OUTCOME` for targets and `NOTHING_OUTCOME` for an empty survey. Any `Exception` or a
  `landed_wrong_reason` is `NOT_COMMITTED_LINE` and one `silent-failure` observation, then
  `RECHECK_OUTCOME` when `HEAD` holds this run's section after all; otherwise the list is put back,
  `NOT_COMMITTED_OUTCOME`.
- The list is put back by `host/docs_files.py` → `put_back`. A failure is `NOT_PUT_BACK_LINE` and
  changes no outcome; one to unstage the list leaves it on disk.
- `settle_docs_phase_off` is `host/docs_phase_off.py` → `DocsPhaseOff`, whose `used_answers` is
  `used_phase_off_answers`; the ones given to `DocsSurveyFunctions` are used from the start.
- `next_docs_target` is `host/docs_next_target.py` → `NextDocsTarget`; `commit_docs_document`,
  `close_docs_target` and `finish_docs_list` are `host/docs_document_commits.py` →
  `DocsDocumentCommits`' `save`, `close` and `finish`.
- `tick_docs_survey` is `host/entry_ticks.py` → `tick_entry` over `entry`, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome, and notes a held push on `latch`.
- Every quoted cause is flattened to one line. The commit wrapper comes from the main checkout. An
  unknown function raises `LookupError`.

Deliberately not covered:
- The survey's dispatch and writing its answer: `host/docs_survey_dispatch.py`'s. The documents'
  dispatches: `host/docs_documents_dispatch.py`'s.
- The walk, its signals, its exits and its park: the row runner's.
"""

import asyncio
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact_retrying,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.docs_document_commits import (
    CLOSED_OUTCOME,
    DOCS_TARGETS_ARTIFACT,
    FINISHED_OUTCOME,
    LIST_COMMITTED_LINE,
    RECHECK_OUTCOME,
    DocsDocumentCommits,
)
from devscene_flow_host.host.docs_documents_dispatch import (
    WRITE_NODE,
    WRITTEN_OUTCOME,
    DocsDocumentsState,
)
from devscene_flow_host.host.docs_files import put_back
from devscene_flow_host.host.docs_next_target import NextDocsTarget
from devscene_flow_host.host.docs_phase_changes import runs_docs_changes
from devscene_flow_host.host.docs_phase_off import (
    PHASE_OFF_OUTCOME,
    SKIPPED_OUTCOME,
    DocsPhaseOff,
)
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.docs_survey import needs_survey
from devscene_flow_host.host.docs_survey_dispatch import (
    NO_SURVEY_LINE,
    TAKEN_OVER_LINE,
    DocsSurveyState,
    write_section,
)
from devscene_flow_host.host.docs_target_edits import section_text, with_taken_over
from devscene_flow_host.host.docs_target_list import nothing_section, with_section
from devscene_flow_host.host.entry_ticks import (
    NOT_COMMITTED_OUTCOME,
    log_landed,
    report_push,
    tick_entry,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_docs_step import put_back_docs_step
from devscene_flow_host.host.phases import DOCS_SURVEY_PHASE
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_failure
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_TARGETS
from devscene_flow_host.records.config import HarnessConfig, read_config
from devscene_flow_host.records.docs_targets import (
    TASK_RUN,
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    docs_list_text,
    earlier_sections,
    has_survey_section,
    parse_docs_targets,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import DOCS_ENTRY
from devscene_flow_host.records.survey_range import read_survey_range
from devscene_flow_host.records.text import encodable_line, one_line

CHECK_DOCS_SURVEY: Final = "check_docs_survey"
SETTLE_DOCS_PHASE_OFF: Final = "settle_docs_phase_off"
COMMIT_DOCS_TARGETS: Final = "commit_docs_targets"
NEXT_DOCS_TARGET: Final = "next_docs_target"
COMMIT_DOCS_DOCUMENT: Final = "commit_docs_document"
CLOSE_DOCS_TARGET: Final = "close_docs_target"
FINISH_DOCS_LIST: Final = "finish_docs_list"
TICK_DOCS_SURVEY: Final = "tick_docs_survey"
SURVEY_OUTCOME: Final = "survey"
OPEN_OUTCOME: Final = "open"
UNREADABLE_OUTCOME: Final = "unreadable"
NOTHING_OUTCOME: Final = "nothing"
NOT_SURVEYED_OUTCOME: Final = "not_surveyed"
DOCS_SURVEY_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        CHECK_DOCS_SURVEY: SURVEY_OUTCOME,
        SETTLE_DOCS_PHASE_OFF: SKIPPED_OUTCOME,
        COMMIT_DOCS_TARGETS: COMMITTED_OUTCOME,
        # The graph names the outcome that leads to `write` as that node.
        NEXT_DOCS_TARGET: WRITE_NODE,
        COMMIT_DOCS_DOCUMENT: COMMITTED_OUTCOME,
        CLOSE_DOCS_TARGET: CLOSED_OUTCOME,
        FINISH_DOCS_LIST: FINISHED_OUTCOME,
        TICK_DOCS_SURVEY: COMMITTED_OUTCOME,
    }
)
NO_PRODUCT_CHANGES: Final = "no product-code changes"
SKIPPED_LINE: Final = f"docs phase: {NO_PRODUCT_CHANGES} — skipped"
NOT_NEEDED_LINE: Final = f"docs phase: {NO_PRODUCT_CHANGES} since the last survey — not surveyed"
UNREADABLE_LINE: Final = "D: the committed docs target list does not parse: {cause}"
DISCARDED_LINE: Final = "D: the uncommitted docs target list is put back: {cause}"
NOT_SURVEYED_LINE: Final = "D: the docs survey was not made: {cause}"
NOT_COMMITTED_LINE: Final = "D: the docs target list was not committed: {cause}"
NOT_PUT_BACK_LINE: Final = "D: the docs target list was not put back: {cause}"
LEFT_PUT_BACK_LINE: Final = "D: left uncommitted by the docs step, put back or unstaged: {path}"
LEFT_NOT_PUT_BACK_LINE: Final = "D: left uncommitted by the docs step, not put back: {cause}"
_MISSING_COST: Final = "the driver records no documentation targets for the branch"
_UNREADABLE_COST: Final = "the documents the list still names are not written"


class DocsSurveyFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        state: DocsSurveyState,
        documents: DocsDocumentsState,
        progress: DocsProgressStore,
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
        run: str = TASK_RUN,
        entry: str = DOCS_ENTRY,
        flow: str = DOCS_SURVEY_PHASE.flow,
        leave_clean: bool = False,
        users_checkout: bool = False,
        used_phase_off_answers: Iterable[int] = (),
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._state = state
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._run = run
        self._entry = entry
        self._leave_clean = leave_clean
        self._users_checkout = users_checkout
        self._rel = DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
        self._path = repo_root / self._rel
        self._next = NextDocsTarget(
            repo_root=repo_root,
            state_dir=state_dir,
            branch=branch,
            state=documents,
            progress=progress,
            narrate=narrate,
            observations=observations,
            run=run,
        )
        self._commits = DocsDocumentCommits(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            home=home,
            progress=progress,
            narrate=narrate,
            observations=observations,
            latch=latch,
            run=run,
            entry=entry,
        )
        self._settling = DocsPhaseOff(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            flow=flow,
            entry=entry,
            put_back=self._put_back_left,
            narrate=narrate,
            observations=observations,
            latch=latch,
            used_answers=used_phase_off_answers,
        )

    @property
    def used_phase_off_answers(self) -> tuple[int, ...]:
        return self._settling.used_answers

    def provides(self, function: str) -> bool:
        return function in DOCS_SURVEY_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == CHECK_DOCS_SURVEY:
            return await self._check()
        if call.function == SETTLE_DOCS_PHASE_OFF:
            return await self._settling.settle()
        if call.function == COMMIT_DOCS_TARGETS:
            return await self._commit()
        if call.function == NEXT_DOCS_TARGET:
            return await self._next.run()
        if call.function == COMMIT_DOCS_DOCUMENT:
            return await self._commits.save()
        if call.function == CLOSE_DOCS_TARGET:
            return await self._commits.close()
        if call.function == FINISH_DOCS_LIST:
            return await self._commits.finish()
        if call.function == TICK_DOCS_SURVEY:
            await self._put_back_left()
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
        raise LookupError(f"DocsSurveyFunctions provides no function '{call.function}'")

    async def _check(self) -> Completed:
        try:
            config = await asyncio.to_thread(read_config, self._repo_root)
        except Exception as error:
            return self._phase_off(one_line(str(error)))
        phase = config.phases["docs"]
        if phase is not True:
            return self._phase_off(
                "phases.docs is not a boolean" if phase is None else "phases.docs is off"
            )
        if config.docs_root is None:
            return self._not_surveyed("docs.root is not set")
        try:
            return await self._decide(config, config.docs_root)
        except Exception as error:
            return self._not_surveyed(str(error))

    async def _decide(self, config: HarnessConfig, docs_root: str) -> Completed:
        since: str | None = None
        try:
            committed = await asyncio.to_thread(committed_text, self._repo_root, self._rel)
            if committed is not None:
                survey = parse_docs_targets(committed, self._path, run=self._run)
                if isinstance(survey, NothingToDocument):
                    return Completed(NOTHING_OUTCOME)
                earlier = earlier_sections(committed, self._path, run=self._run)
                if isinstance(survey, DocsTargets):
                    return Completed(OPEN_OUTCOME)
                if earlier:
                    since = earlier[-1].surveyed
        except RecordError as error:
            return self._unreadable(str(error))
        if committed is None or since is None:
            written = await self._written_alone()
        else:
            written = await self._written_after(committed, docs_root)
        if written:
            return Completed(WRITTEN_OUTCOME)
        survey_range = await asyncio.to_thread(
            read_survey_range, self._repo_root, config, self._branch, since=since
        )
        if needs_survey(survey_range.names, config):
            self._state.range = survey_range
            self._state.docs_root = docs_root
            return Completed(SURVEY_OUTCOME)
        taken_over = write_section(
            repo_root=self._repo_root,
            state_dir=self._state_dir,
            branch=self._branch,
            docs_root=docs_root,
            section=nothing_section(survey_range.surveyed, NO_PRODUCT_CHANGES, run=self._run),
            run=self._run,
        )
        if taken_over:
            self._narrate(NOT_NEEDED_LINE)
            slugs = encodable_line(", ".join(taken_over))
            self._narrate(TAKEN_OVER_LINE.format(slugs=slugs))
        else:
            self._narrate(SKIPPED_LINE)
        return Completed(WRITTEN_OUTCOME)

    async def _written_alone(self) -> bool:
        """Whether the list on disk has this run's section, where `HEAD` has no survey section."""
        try:
            return self._own_section_alone()
        except RecordError as error:
            await self._discard(str(error))
            # A list that could not be put back raises again here; a survey written after it would
            # never be read, and commit's `recheck` would survey for ever.
            return self._own_section_alone()

    def _own_section_alone(self) -> bool:
        text = docs_list_text(self._path)
        if text is None:
            return False
        if not isinstance(parse_docs_targets(text, self._path, run=self._run), NoDocsTargetList):
            return True
        if has_survey_section(text):
            raise RecordError(f"{self._path}: it has other runs' sections, which HEAD does not")
        return False

    async def _written_after(self, committed: str, docs_root: str) -> bool:
        """Whether the list on disk has this run's section, where `committed`, `HEAD`'s text, has
        other runs' sections only. The list on disk then holds those as `HEAD` does."""
        text: str | None = None
        own: str | None = None
        try:
            text = docs_list_text(self._path)
            cause = "no such file" if text is None else "it differs from HEAD's"
            cause = f"{self._path}: {cause}"
            if text is not None:
                # Only to refuse a malformed section of this run.
                parse_docs_targets(text, self._path, run=self._run)
                own = section_text(text, run=self._run)
        except RecordError as error:
            cause = str(error)
        if own is not None:
            added = with_section(committed, self._branch, own)
            rebuilt = with_taken_over(added, docs_root, run=self._run)
            if rebuilt != text:
                replace_file(self._path, rebuilt.encode("utf-8"))
            return True
        if text != committed:
            await self._discard(cause)
            if docs_list_text(self._path) != committed:
                raise RecordError(f"{self._path}: it still differs from HEAD's")
        return False

    async def _discard(self, cause: str) -> None:
        self._narrate(DISCARDED_LINE.format(cause=one_line(cause)))
        await self._put_back()

    def _unreadable(self, cause: str) -> Completed:
        cause = one_line(cause)
        self._narrate(UNREADABLE_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            "The committed docs target list cannot be read",
            cause,
            _UNREADABLE_COST,
        )
        return Completed(UNREADABLE_OUTCOME)

    def _phase_off(self, cause: str) -> Completed:
        self._narrate(NO_SURVEY_LINE.format(cause=cause))
        return Completed(PHASE_OFF_OUTCOME)

    def _not_surveyed(self, cause: str) -> Completed:
        cause = one_line(cause)
        self._narrate(NOT_SURVEYED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure", "The docs survey was not made", cause, _MISSING_COST
        )
        return Completed(NOT_SURVEYED_OUTCOME)

    def _held_on_disk(self) -> DocsTargets | NothingToDocument | NoDocsTargetList:
        text = docs_list_text(self._path)
        if text is None:
            return NoDocsTargetList()
        return parse_docs_targets(text, self._path, run=self._run)

    async def _commit(self) -> Completed:
        try:
            held = self._held_on_disk()
        except (RecordError, OSError):
            return Completed(RECHECK_OUTCOME)
        if isinstance(held, NoDocsTargetList):
            return Completed(RECHECK_OUTCOME)
        flip = self._entry if isinstance(held, NothingToDocument) else None
        if flip is not None:
            await self._put_back_left(keep=[self._rel])
        try:
            result = await commit_artifact_retrying(
                commit_wrapper_path(self._main_repo),
                self._repo_root,
                DOCS_TARGETS_ARTIFACT,
                flip=flip,
                push=True,
            )
        except Exception as error:
            return await self._not_committed(str(error))
        wrong = landed_wrong_reason(result, flip=flip)
        if wrong is not None:
            outcome = await self._not_committed(wrong)
        else:
            log_landed(LIST_COMMITTED_LINE, self._entry, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME if flip is None else NOTHING_OUTCOME)
        report_push(self._entry, result, self._narrate, self._observations, self._latch)
        return outcome

    async def _not_committed(self, cause: str) -> Completed:
        cause = one_line(cause)
        self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            "The docs target list was written but not committed",
            cause,
            _MISSING_COST,
        )
        if await asyncio.to_thread(self._head_holds_section):
            return Completed(RECHECK_OUTCOME)
        await self._put_back()
        return Completed(NOT_COMMITTED_OUTCOME)

    def _head_holds_section(self) -> bool:
        try:
            text = committed_text(self._repo_root, self._rel)
            return text is not None and not isinstance(
                parse_docs_targets(text, self._path, run=self._run), NoDocsTargetList
            )
        except (RecordError, OSError):
            return False

    async def _put_back(self) -> None:
        try:
            await asyncio.to_thread(put_back, self._repo_root, self._rel)
        except Exception as error:
            self._narrate(NOT_PUT_BACK_LINE.format(cause=one_line(str(error))))

    async def _put_back_left(self, *, keep: Sequence[str] = ()) -> None:
        if not self._leave_clean:
            return
        copy = (self._repo_root, self._state_dir, self._branch)
        only: tuple[str, ...] | None = None
        try:
            if self._users_checkout:
                only = await asyncio.to_thread(runs_docs_changes, *copy, run=self._run)
            result = await asyncio.to_thread(put_back_docs_step, *copy, keep=keep, only=only)
        except Exception as error:
            self._narrate(LEFT_NOT_PUT_BACK_LINE.format(cause=encodable_line(str(error))))
            return
        for path in result.paths:
            self._narrate(LEFT_PUT_BACK_LINE.format(path=encodable_line(path)))
        for failure in result.failures:
            self._narrate(LEFT_NOT_PUT_BACK_LINE.format(cause=failure))
