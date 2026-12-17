"""Reads a task run's outcome and each phase's facts from the flow-progress ledger and the branch's
artifacts, into the forms the run summary's Outcome and Phases lines are rendered from.

The rule: `read_task_run_phases` fills each `TaskRunPhases` field from its own sources only, and a
field whose source raises a `RecordError` or an `OSError` is `Unreadable` carrying that error's
text, so one bad source never blanks another field; a missing ledger makes every field `Unreadable`
with the ledger's own message. A phase reads its ledger entries first, in this order:
- any `[ ]` is `Unresolved`, carrying the open ids in the entries' order;
- every entry `[-]` is a skip: `NotEnabled(<phase>)` when the recorded `- phases:` line has the
  phase `false`; for QA, else `HeadlessSkipped` when the recorded `- remote-skipped:` line names
  `qa` and the `- phases:` line has `qa=true`; else `SeededSkipped`;
- otherwise the phase's artifact gives the form:
  - a review index (parity, architecture, review fixes, skeptic) must be tracked, and is
    `PassedClean` with no readiness entry, else `FindingsFixed`;
  - the branch review is the first `review_<n>.md` of its meta-review folder, in ascending `<n>`,
    with no `## Must Fix` line outside a fence (a line opening three backticks toggles one):
    `Converged` at its 1-based position, else `NotConverged` with the file count;
  - QA is `NoUiTestPlan` when the UI-test index is absent from the working tree; else `QaPassed`,
    its round the consecutive QA round folders that exist, its `fixed` the `[x]` readiness entries
    of each folder's `qa_review_0.md` where one exists, its `blocked` the UI-test index's open
    `Test` entries;
  - Run gates is `GatesPassed`: an index of gate key `task` is complete when it is tracked and has
    no open entry, the round is 1 + the complete count, the fixes their `[x]` entries, and
    `typecheck_run` is false exactly when `commands.typecheck` trimmed is `<none>`;
  - docs is `Written(<count>, None)` over the branch commits
    `devscene_flow_host.records.unit_commits` → `read_branch_commits` reads whose subject
    opens `docs: `, else `NoDocsCommit`;
  - statistics is `StatisticsWritten` when the file is tracked, its `success_rate` read from
    `HEAD`'s `## Summary` section, else `NotWritten(None)`;
  - observations and the digest are `Written` with `HEAD`'s count of their `## ` / `## question_`
    headings when tracked, else `NotCommitted` when the file is in the working tree, else
    `NothingToWrite`.
- Tasks are `TasksDone` over the story index's readiness entries, an entry with no points tag
  counting 0 points. The outcome is `LedgerOutcome` over every ledger entry but `D`, the terminal
  entry, since the summary is written as part of ticking it.
Every path is composed from `devscene_flow_host.records.branch_artifacts`'s names. No bash reader
of these forms exists; each phase's arm reads as `plan_orchestration_instructions_core.md` →
`### D.2 Done summary` words it. It reads values and decides no wording.

Deliberately not covered:
- A best-effort step's failure cause, which lives only in the run log: so `NotWritten.cause` is
  `None`, `NotCommitted` carries no cause, and `NoDocsCommit` does not say whether the docs phase
  wrote nothing or failed.
- A blocked QA test's cause, which no artifact records.
- A Run gates index pending an answer: a `G` marked `[x]` means the gates passed, so none is.
- An entry mixing `[x]` and `[-]` marks, which reads the artifact as an `[x]` would.
"""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Final, TypeAlias, TypeVar

from devscene_flow_host.records.branch_artifacts import (
    ARCH_INDEX,
    CLARIFICATION_DIGEST_DIRECTORY,
    CODE_REVIEW_INDEX,
    OBSERVATIONS_DIRECTORY,
    PARITY_INDEX,
    QA_REVIEW_FOLDER,
    REVIEW_PLAN_REVIEWS,
    SKEPTIC_INDEX,
    STATISTICS_DIRECTORY,
    STATISTICS_FILENAME,
    STORY_PATH,
    UI_TEST_INDEX,
)
from devscene_flow_host.records.config import TYPECHECK_NONE, HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text, is_tracked
from devscene_flow_host.records.ledger import (
    ARCHITECTURE_REVIEW_ENTRIES,
    BRANCH_REVIEW_ENTRIES,
    CLARIFICATION_DIGEST_ENTRY,
    CODE_REVIEW_ENTRY,
    DOCS_ENTRY,
    IMPLEMENTATION_ENTRY,
    OBSERVATIONS_ENTRY,
    OPEN_VALUE,
    PARITY_REVIEW_ENTRIES,
    QA_ENTRY,
    RESOLVED_VALUES,
    RUN_COMPLETE_ENTRY,
    RUN_GATES_ENTRY,
    SKEPTIC_REVIEW_ENTRIES,
    SKIPPED_VALUE,
    STATISTICS_ENTRY,
    LedgerMark,
    RecordedRunMode,
    ledger_path,
    read_ledger_entries,
    read_ledger_entry_texts,
    read_recorded_run_mode,
)
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.round_files import (
    MUST_FIX_HEADING,
    REVIEW_FILE_PREFIX,
    REVIEW_FILE_SUFFIX,
)
from devscene_flow_host.records.test_fix_plans import (
    TASK_GATE_KEY,
    done_entry_count,
    has_open_entry,
    list_fix_plan_indices,
    read_index_text,
)
from devscene_flow_host.records.unit_commits import read_branch_commits

PARITY_PHASE: Final = "parity"
QA_PHASE: Final = "qa"
DOCS_PHASE: Final = "docs"
DOCS_SUBJECT_PREFIX: Final = "docs: "
OBSERVATION_HEADING: Final = "## "
QUESTION_HEADING: Final = "## question_"
SUMMARY_HEADING: Final = "## Summary"
QA_REVIEW_INDEX_FILENAME: Final = "qa_review_0.md"
TEST_WORD: Final = "Test"
_FENCE: Final = "```"
_SUCCESS_RATE: Final = re.compile(r"- `success_rate`: \*\*`(?P<value>[^`]+)`\*\*.*")

_Fact = TypeVar("_Fact")


@dataclass(frozen=True)
class Unreadable:
    cause: str


@dataclass(frozen=True)
class LedgerOutcome:
    ready: bool
    unresolved: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class TasksDone:
    done: int
    total: int
    done_points: int
    total_points: int


@dataclass(frozen=True)
class FindingsFixed:
    fixed: int
    total: int


@dataclass(frozen=True)
class PassedClean:
    pass


@dataclass(frozen=True)
class NotEnabled:
    phase: str


@dataclass(frozen=True)
class SeededSkipped:
    pass


@dataclass(frozen=True)
class HeadlessSkipped:
    pass


@dataclass(frozen=True)
class NoUiTestPlan:
    pass


@dataclass(frozen=True)
class QaPassed:
    round: int
    fixed: int
    blocked: tuple[int, ...]


@dataclass(frozen=True)
class Converged:
    attempt: int


@dataclass(frozen=True)
class NotConverged:
    attempts: int


@dataclass(frozen=True)
class GatesPassed:
    round: int
    fixes: int
    typecheck_run: bool


@dataclass(frozen=True)
class Written:
    """`path` is the repo-relative file, `None` for docs."""

    count: int
    path: str | None


@dataclass(frozen=True)
class NothingToWrite:
    pass


@dataclass(frozen=True)
class NotCommitted:
    path: str


@dataclass(frozen=True)
class NoDocsCommit:
    pass


@dataclass(frozen=True)
class StatisticsWritten:
    success_rate: str
    path: str


@dataclass(frozen=True)
class NotWritten:
    cause: str | None


@dataclass(frozen=True)
class Unresolved:
    ids: tuple[str, ...]


Skip: TypeAlias = NotEnabled | SeededSkipped | HeadlessSkipped
ReviewFact: TypeAlias = Unreadable | Unresolved | Skip | PassedClean | FindingsFixed
BranchReviewFact: TypeAlias = Unreadable | Unresolved | Skip | Converged | NotConverged
QaFact: TypeAlias = Unreadable | Unresolved | Skip | NoUiTestPlan | QaPassed
GatesFact: TypeAlias = Unreadable | Unresolved | Skip | GatesPassed
DocsFact: TypeAlias = Unreadable | Unresolved | Skip | Written | NoDocsCommit
StatisticsFact: TypeAlias = Unreadable | Unresolved | Skip | StatisticsWritten | NotWritten
FileStepFact: TypeAlias = Unreadable | Unresolved | Skip | Written | NothingToWrite | NotCommitted
TasksFact: TypeAlias = Unreadable | Unresolved | Skip | TasksDone
OutcomeFact: TypeAlias = Unreadable | LedgerOutcome


@dataclass(frozen=True)
class TaskRunPhases:
    outcome: OutcomeFact
    tasks: TasksFact
    parity: ReviewFact
    architecture: ReviewFact
    branch_review: BranchReviewFact
    review_fixes: ReviewFact
    skeptic: ReviewFact
    qa: QaFact
    run_gates: GatesFact
    docs: DocsFact
    statistics: StatisticsFact
    observations: FileStepFact
    digest: FileStepFact


def read_task_run_phases(repo_root: Path, config: HarnessConfig, branch: str) -> TaskRunPhases:
    run = _Run(repo_root, config, branch)
    return TaskRunPhases(
        outcome=_guarded(run.outcome),
        tasks=_guarded(run.tasks),
        parity=_guarded(lambda: run.review(PARITY_REVIEW_ENTRIES, PARITY_INDEX, PARITY_PHASE)),
        architecture=_guarded(lambda: run.review(ARCHITECTURE_REVIEW_ENTRIES, ARCH_INDEX, None)),
        branch_review=_guarded(run.branch_review),
        review_fixes=_guarded(lambda: run.review((CODE_REVIEW_ENTRY,), CODE_REVIEW_INDEX, None)),
        skeptic=_guarded(lambda: run.review(SKEPTIC_REVIEW_ENTRIES, SKEPTIC_INDEX, None)),
        qa=_guarded(run.qa),
        run_gates=_guarded(run.run_gates),
        docs=_guarded(run.docs),
        statistics=_guarded(run.statistics),
        observations=_guarded(
            lambda: run.file_step(OBSERVATIONS_ENTRY, OBSERVATIONS_DIRECTORY, OBSERVATION_HEADING)
        ),
        digest=_guarded(
            lambda: run.file_step(
                CLARIFICATION_DIGEST_ENTRY, CLARIFICATION_DIGEST_DIRECTORY, QUESTION_HEADING
            )
        ),
    )


def _guarded(read: Callable[[], _Fact]) -> _Fact | Unreadable:
    try:
        return read()
    except (RecordError, OSError) as error:
        return Unreadable(str(error))


class _Run:
    def __init__(self, repo_root: Path, config: HarnessConfig, branch: str) -> None:
        self._root = repo_root
        self._config = config
        self._state_dir = config.state_dir
        self._branch = branch

    @cached_property
    def _marks(self) -> Mapping[str, LedgerMark]:
        entries = read_ledger_entries(self._root, self._state_dir, self._branch)
        return {entry.id: entry.mark for entry in entries}

    @cached_property
    def _run_mode(self) -> RecordedRunMode:
        return read_recorded_run_mode(self._root, self._state_dir, self._branch)

    def _rel(self, template: str) -> str:
        return template.format(state_dir=self._state_dir, branch=self._branch)

    def _gate(self, ids: tuple[str, ...], phase: str | None) -> Unresolved | Skip | None:
        """The ledger's answer for a phase, `None` when its artifact decides."""
        marks = self._marks
        for entry in ids:
            if entry not in marks:
                path = ledger_path(self._root, self._state_dir, self._branch)
                raise RecordError(f"{path}: no '{entry}.' entry")
        open_ids = tuple(entry for entry in ids if marks[entry] == OPEN_VALUE)
        if open_ids:
            return Unresolved(open_ids)
        if any(marks[entry] != SKIPPED_VALUE for entry in ids):
            return None
        if phase is None:
            return SeededSkipped()
        recorded = self._run_mode
        if recorded.phases.get(phase) is False:
            return NotEnabled(phase)
        if (
            phase == QA_PHASE
            and QA_PHASE in recorded.remote_skipped
            and recorded.phases.get(QA_PHASE) is True
        ):
            return HeadlessSkipped()
        return SeededSkipped()

    def outcome(self) -> LedgerOutcome:
        marks = self._marks
        texts = read_ledger_entry_texts(self._root, self._state_dir, self._branch)
        unresolved = tuple(
            (entry, texts[entry])
            for entry, mark in marks.items()
            if entry != RUN_COMPLETE_ENTRY and mark not in RESOLVED_VALUES
        )
        return LedgerOutcome(ready=not unresolved, unresolved=unresolved)

    def tasks(self) -> TasksFact:
        gate = self._gate((IMPLEMENTATION_ENTRY,), None)
        if gate is not None:
            return gate
        entries = read_readiness(self._root / self._rel(STORY_PATH))
        done = [entry for entry in entries if not entry.open]
        return TasksDone(
            done=len(done),
            total=len(entries),
            done_points=sum(entry.points or 0 for entry in done),
            total_points=sum(entry.points or 0 for entry in entries),
        )

    def review(self, ids: tuple[str, ...], index: str, phase: str | None) -> ReviewFact:
        gate = self._gate(ids, phase)
        if gate is not None:
            return gate
        rel = self._rel(index)
        if not is_tracked(self._root, rel):
            raise RecordError(f"{self._root / rel}: not committed")
        entries = read_readiness(self._root / rel)
        if not entries:
            return PassedClean()
        fixed = sum(1 for entry in entries if not entry.open)
        return FindingsFixed(fixed=fixed, total=len(entries))

    def branch_review(self) -> BranchReviewFact:
        gate = self._gate(BRANCH_REVIEW_ENTRIES, None)
        if gate is not None:
            return gate
        folder = self._root / self._rel(REVIEW_PLAN_REVIEWS)
        name = re.compile(
            re.escape(REVIEW_FILE_PREFIX) + "([0-9]+)" + re.escape(REVIEW_FILE_SUFFIX)
        )
        numbered = sorted(
            (int(match.group(1)), entry)
            for entry in folder.iterdir()
            if (match := name.fullmatch(entry.name)) is not None
        )
        if not numbered:
            raise RecordError(f"{folder}: no {REVIEW_FILE_PREFIX}<n>{REVIEW_FILE_SUFFIX} file")
        for attempt, (_, path) in enumerate(numbered, start=1):
            if not _has_must_fix(_text(path)):
                return Converged(attempt)
        return NotConverged(len(numbered))

    def qa(self) -> QaFact:
        gate = self._gate((QA_ENTRY,), QA_PHASE)
        if gate is not None:
            return gate
        index = self._root / self._rel(UI_TEST_INDEX)
        if not index.exists():
            return NoUiTestPlan()
        blocked = tuple(
            _test_number(index, entry.id)
            for entry in read_readiness(index)
            if entry.word == TEST_WORD and entry.open
        )
        first = self._root / self._rel(QA_REVIEW_FOLDER)
        rounds = 0
        fixed = 0
        while (folder := first if rounds == 0 else Path(f"{first}_{rounds + 1}")).is_dir():
            rounds += 1
            round_index = folder / QA_REVIEW_INDEX_FILENAME
            if round_index.exists():
                fixed += sum(1 for entry in read_readiness(round_index) if not entry.open)
        return QaPassed(round=rounds, fixed=fixed, blocked=blocked)

    def run_gates(self) -> GatesFact:
        gate = self._gate((RUN_GATES_ENTRY,), None)
        if gate is not None:
            return gate
        complete = 0
        fixes = 0
        for index in list_fix_plan_indices(
            self._root, self._state_dir, self._branch, TASK_GATE_KEY
        ):
            if not is_tracked(self._root, index.rel):
                continue
            text = read_index_text(self._root, index.rel)
            if has_open_entry(text):
                continue
            complete += 1
            fixes += done_entry_count(text)
        command = self._config.typecheck_command
        typecheck_run = command is None or command.strip() != TYPECHECK_NONE
        return GatesPassed(round=1 + complete, fixes=fixes, typecheck_run=typecheck_run)

    def docs(self) -> DocsFact:
        gate = self._gate((DOCS_ENTRY,), DOCS_PHASE)
        if gate is not None:
            return gate
        commits = read_branch_commits(self._root, self._config.default_branch).commits
        count = sum(1 for commit in commits if commit.subject.startswith(DOCS_SUBJECT_PREFIX))
        return Written(count=count, path=None) if count else NoDocsCommit()

    def statistics(self) -> StatisticsFact:
        gate = self._gate((STATISTICS_ENTRY,), None)
        if gate is not None:
            return gate
        rel = f"{self._state_dir}/{STATISTICS_DIRECTORY}/{self._branch}/{STATISTICS_FILENAME}"
        text = committed_text(self._root, rel)
        if text is None:
            return NotWritten(cause=None)
        return StatisticsWritten(success_rate=_success_rate(self._root / rel, text), path=rel)

    def file_step(self, entry: str, directory: str, heading: str) -> FileStepFact:
        gate = self._gate((entry,), None)
        if gate is not None:
            return gate
        rel = f"{self._state_dir}/{directory}/{self._branch}.md"
        text = committed_text(self._root, rel)
        if text is not None:
            count = sum(1 for line in text.split("\n") if line.startswith(heading))
            return Written(count=count, path=rel)
        if (self._root / rel).exists():
            return NotCommitted(path=rel)
        return NothingToWrite()


def _text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def _has_must_fix(text: str) -> bool:
    fenced = False
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith(_FENCE):
            fenced = not fenced
        elif not fenced and line.rstrip() == MUST_FIX_HEADING:
            return True
    return False


def _test_number(index: Path, test_id: str) -> int:
    if not test_id.isdigit():
        raise RecordError(f"{index}: the open entry 'Test {test_id}' is not a test number")
    return int(test_id)


def _success_rate(path: Path, text: str) -> str:
    in_summary = False
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith("## "):
            in_summary = line == SUMMARY_HEADING
            continue
        if in_summary and (match := _SUCCESS_RATE.fullmatch(line)):
            return match["value"]
    raise RecordError(
        f"{path}: no '- `success_rate`: **`<value>`**' line under '{SUMMARY_HEADING}'"
    )
