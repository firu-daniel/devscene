"""The `task_docs_survey` graph's function nodes as one GraphScene `FunctionHost`,
`DocsSurveyFunctions`, with `DOCS_SURVEY_FUNCTIONS`, the table of their step-mode outcomes.

The rule: the docs phase is best-effort, so a survey not made, a target list not committed and a
document not written are each logged, observed and walked past, never parked; only a ledger entry
nobody could tick parks.
- `check_docs_survey` answers only `Completed`, by the first of these that holds:
  1. A configuration that cannot be read, or a `phases.docs` that is not `True`, is `PHASE_OFF_LINE`
     and `LISTED_OUTCOME`, so `Dd` stays open. No `docs.root` is `NOT_SURVEYED_OUTCOME`.
  2. `HEAD`'s list has this run's section: `NOTHING_OUTCOME` for an empty survey,
     `OPEN_OUTCOME` for targets. A section that does not parse, and targets that stand after
     another run's section, are each one line and `LISTED_OUTCOME`: the engine session continues
     them. The file on disk is not touched, since an ended session may have left a tick in it.
  3. `HEAD`'s list has another run's section only: `LISTED_OUTCOME`. The engine session surveys what
     changed since.
  4. The list on disk has this run's section: `WRITTEN_OUTCOME`. A list that does not parse is put
     back first; one that still does not parse after that is `NOT_SURVEYED_OUTCOME`.
  5. No changed path needs a survey: the section saying so is written, `WRITTEN_OUTCOME`. Otherwise
     the state takes the range and the docs root, `SURVEY_OUTCOME`.
  Any `Exception` after 1 is `NOT_SURVEYED_OUTCOME`. Each `NOT_SURVEYED_OUTCOME` is
  `NOT_SURVEYED_LINE` and one `silent-failure` observation.
- `commit_docs_targets` answers only `Completed`. A list on disk with no valid section for this run
  is `RECHECK_OUTCOME`. One pushed `docs-targets` commit carries the list, and the `DOCS_ENTRY` tick
  only for an empty survey, a ref lock retried by `host/commit_points.py` →
  `commit_artifact_retrying`. A commit as asked, or the wrapper's nothing-to-commit, is
  `COMMITTED_OUTCOME` for targets and `NOTHING_OUTCOME` for an empty survey. Any `Exception` or a
  `landed_wrong_reason` is `NOT_COMMITTED_LINE` and one `silent-failure` observation, then
  `RECHECK_OUTCOME` when `HEAD` holds this run's section after all; otherwise the list is put back,
  `NOT_COMMITTED_OUTCOME`.
- The list is put back by `host/docs_files.py` → `put_back`. A failure is `NOT_PUT_BACK_LINE` and
  changes no outcome; one to unstage the list leaves it on disk.
- `next_docs_target` is `host/docs_next_target.py` → `NextDocsTarget`; `commit_docs_document`,
  `close_docs_target` and `finish_docs_list` are `host/docs_document_commits.py` →
  `DocsDocumentCommits`' `save`, `close` and `finish`.
- `tick_docs_survey` is `host/entry_ticks.py` → `tick_entry` over `DOCS_ENTRY`, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome.
- Every quoted cause is flattened to one line. The commit wrapper comes from the main checkout. An
  unknown function raises `LookupError`.

Deliberately not covered:
- The survey's dispatch and writing its answer: `host/docs_survey_dispatch.py`'s. The documents'
  dispatches: `host/docs_documents_dispatch.py`'s.
- The since-last-survey range and the entries a later survey carries over: the engine session's.
- The walk, its signals, its exits and its park: the row runner's.
"""

import asyncio
from collections.abc import Callable, Mapping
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
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.docs_survey import needs_survey
from devscene_flow_host.host.docs_survey_dispatch import DocsSurveyState, write_section
from devscene_flow_host.host.docs_target_list import nothing_section
from devscene_flow_host.host.entry_ticks import (
    NOT_COMMITTED_OUTCOME,
    log_landed,
    report_push,
    tick_entry,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_failure
from devscene_flow_host.records.branch_artifacts import DOCS_TARGETS
from devscene_flow_host.records.config import HarnessConfig, read_config
from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    has_survey_section,
    parse_docs_section,
    parse_docs_targets,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import DOCS_ENTRY
from devscene_flow_host.records.survey_range import read_survey_range
from devscene_flow_host.records.text import one_line

CHECK_DOCS_SURVEY: Final = "check_docs_survey"
COMMIT_DOCS_TARGETS: Final = "commit_docs_targets"
NEXT_DOCS_TARGET: Final = "next_docs_target"
COMMIT_DOCS_DOCUMENT: Final = "commit_docs_document"
CLOSE_DOCS_TARGET: Final = "close_docs_target"
FINISH_DOCS_LIST: Final = "finish_docs_list"
TICK_DOCS_SURVEY: Final = "tick_docs_survey"
SURVEY_OUTCOME: Final = "survey"
OPEN_OUTCOME: Final = "open"
LISTED_OUTCOME: Final = "listed"
NOTHING_OUTCOME: Final = "nothing"
NOT_SURVEYED_OUTCOME: Final = "not_surveyed"
DOCS_SURVEY_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        CHECK_DOCS_SURVEY: SURVEY_OUTCOME,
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
PHASE_OFF_LINE: Final = "D: no docs survey: {cause}; the docs entry stays open"
SKIPPED_LINE: Final = f"docs phase: {NO_PRODUCT_CHANGES} — skipped"
OTHER_RUN_LINE: Final = (
    "D: no docs survey: the target list holds another run's section only; the engine session "
    "surveys what changed since"
)
FOLLOWS_LINE: Final = (
    "D: no documents written: the target list holds another run's section before this run's; the "
    "engine session continues the list"
)
UNREADABLE_LINE: Final = "D: the committed docs target list does not parse: {cause}"
NO_ENTRY_CAUSE: Final = "no entry under '- result: targets'"
DISCARDED_LINE: Final = "D: the uncommitted docs target list is put back: {cause}"
NOT_SURVEYED_LINE: Final = "D: the docs survey was not made: {cause}"
NOT_COMMITTED_LINE: Final = "D: the docs target list was not committed: {cause}"
NOT_PUT_BACK_LINE: Final = "D: the docs target list was not put back: {cause}"
_MISSING_COST: Final = "the driver records no documentation targets for the branch"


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
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._state = state
        self._narrate = narrate
        self._observations = observations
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
        )

    def provides(self, function: str) -> bool:
        return function in DOCS_SURVEY_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == CHECK_DOCS_SURVEY:
            return await self._check()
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
            try:
                return await tick_entry(
                    DOCS_ENTRY,
                    repo_root=self._repo_root,
                    main_repo=self._main_repo,
                    state_dir=self._state_dir,
                    branch=self._branch,
                    narrate=self._narrate,
                    observations=self._observations,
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
            return await self._decide(config)
        except Exception as error:
            return self._not_surveyed(str(error))

    async def _decide(self, config: HarnessConfig) -> Completed:
        committed = await asyncio.to_thread(committed_text, self._repo_root, self._rel)
        if committed is not None:
            try:
                survey = parse_docs_targets(committed, self._path)
                section = parse_docs_section(committed, self._path)
            except RecordError as error:
                return self._unreadable(str(error))
            except ValueError:
                # The reader's strict `zip` raises this for `result: targets` with no entry.
                return self._unreadable(f"{self._path}: {NO_ENTRY_CAUSE}")
            if isinstance(survey, NothingToDocument):
                return Completed(NOTHING_OUTCOME)
            if section is not None and section.follows_another:
                self._narrate(FOLLOWS_LINE)
                return Completed(LISTED_OUTCOME)
            if section is not None:
                return Completed(OPEN_OUTCOME)
            if has_survey_section(committed):
                self._narrate(OTHER_RUN_LINE)
                return Completed(LISTED_OUTCOME)
        try:
            held = self._held_on_disk()
        except RecordError as error:
            self._narrate(DISCARDED_LINE.format(cause=one_line(str(error))))
            await self._put_back()
            # A list that could not be put back raises again here; a survey written after it would
            # never be read, and commit's `recheck` would survey for ever.
            held = self._held_on_disk()
        if not isinstance(held, NoDocsTargetList):
            return Completed(WRITTEN_OUTCOME)
        survey_range = await asyncio.to_thread(
            read_survey_range, self._repo_root, config, self._branch
        )
        if needs_survey(survey_range.names, config):
            self._state.range = survey_range
            self._state.docs_root = config.docs_root
            return Completed(SURVEY_OUTCOME)
        write_section(
            repo_root=self._repo_root,
            state_dir=self._state_dir,
            branch=self._branch,
            section=nothing_section(survey_range.surveyed, NO_PRODUCT_CHANGES),
        )
        self._narrate(SKIPPED_LINE)
        return Completed(WRITTEN_OUTCOME)

    def _unreadable(self, cause: str) -> Completed:
        self._narrate(UNREADABLE_LINE.format(cause=one_line(cause)))
        return Completed(LISTED_OUTCOME)

    def _phase_off(self, cause: str) -> Completed:
        self._narrate(PHASE_OFF_LINE.format(cause=cause))
        return Completed(LISTED_OUTCOME)

    def _not_surveyed(self, cause: str) -> Completed:
        cause = one_line(cause)
        self._narrate(NOT_SURVEYED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure", "The docs survey was not made", cause, _MISSING_COST
        )
        return Completed(NOT_SURVEYED_OUTCOME)

    def _held_on_disk(self) -> DocsTargets | NothingToDocument | NoDocsTargetList:
        try:
            text = self._path.read_bytes().decode("utf-8")
        except FileNotFoundError:
            return NoDocsTargetList()
        except UnicodeDecodeError:
            raise RecordError(f"{self._path}: not UTF-8 text") from None
        return parse_docs_targets(text, self._path)

    async def _commit(self) -> Completed:
        try:
            held = self._held_on_disk()
        except (RecordError, OSError):
            return Completed(RECHECK_OUTCOME)
        if isinstance(held, NoDocsTargetList):
            return Completed(RECHECK_OUTCOME)
        flip = DOCS_ENTRY if isinstance(held, NothingToDocument) else None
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
            log_landed(LIST_COMMITTED_LINE, DOCS_ENTRY, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME if flip is None else NOTHING_OUTCOME)
        report_push(DOCS_ENTRY, result, self._narrate, self._observations)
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
                parse_docs_targets(text, self._path), NoDocsTargetList
            )
        except (RecordError, OSError):
            return False

    async def _put_back(self) -> None:
        try:
            await asyncio.to_thread(put_back, self._repo_root, self._rel)
        except Exception as error:
            self._narrate(NOT_PUT_BACK_LINE.format(cause=one_line(str(error))))
