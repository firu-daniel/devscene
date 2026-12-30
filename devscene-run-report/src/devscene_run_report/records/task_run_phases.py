"""Reads a task run's outcome and each phase's facts from the flow-progress ledger and the branch's
artifacts, into the forms the run summary's Outcome and Phases lines are rendered from.

The rule: `read_task_run_phases` fills each `TaskRunPhases` field from its own sources only, and a
field whose source raises a `RecordError` or an `OSError` is `Unreadable` carrying that error's
text, so one bad source never blanks another field; a missing ledger makes every field `Unreadable`
with the ledger's own message. A phase asks `phase_ledger.PhaseLedger.gate` over its ledger entries
first, and where that gives no answer the phase's artifact gives the form:
- a review index (parity, architecture, review fixes, skeptic) must be tracked, and is
  `PassedClean` with no readiness entry, else `FindingsFixed`;
- the branch review is the first `review_<n>.md` of its meta-review folder, in ascending `<n>`,
  with no `## Must Fix` line outside a fence (a line opening three backticks toggles one):
  `Converged` at its 1-based position, else `NotConverged` with the file count;
- QA is `NoUiTestPlan` when the UI-test index is absent from the working tree; else `QaPassed`,
  its round the consecutive QA round folders that exist, its `fixed` what
  `test_finding_commits.fixed_findings` counts among the branch's commits over each folder's
  `qa_review_0.md` where one exists, its `blocked` the UI-test index's open `Test` entries, each
  with the cause `blocked_causes.read_blocked_tests` finds, those folders' indices its own;
- Run gates is `phase_ledger.gates_passed` over the indices of gate key `task`;
- docs is what `devscene_flow_host.records.docs_targets` → `read_docs_targets` reads from the
  committed target list: `DocsTargets`, `NothingToDocument`, or `NoDocsTargetList`;
- statistics is `StatisticsWritten` when the file is tracked, its rate what
  `phase_ledger.success_rate` reads from `HEAD`'s text, else `NotWritten(None)`;
- observations and the digest are `Written` with `HEAD`'s count of their `## ` / `## question_`
  headings when tracked, else `NotCommitted` when the file is in the working tree, else
  `NothingToWrite`.
Tasks are `TasksDone` over the story index's readiness entries, an entry with no points tag
counting 0 points. The outcome is `PhaseLedger.outcome` with `D` the terminal entry.
Every path is composed from `devscene_flow_host.records.branch_artifacts`'s names. No bash reader
of these forms exists; each phase's arm reads as `plan_orchestration_instructions_core.md` →
`### D.2 Done summary` words it. It reads values and decides no wording.

Deliberately not covered:
- A best-effort step's failure cause, which lives only in the run log: so `NotWritten.cause` is
  `None`, `NotCommitted` carries no cause, and `NoDocsTargetList` does not say why the docs phase
  ended before its survey was committed.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

from devscene_flow_host.records.branch_artifacts import (
    ARCH_INDEX,
    CLARIFICATION_DIGEST_DIRECTORY,
    CODE_REVIEW_INDEX,
    OBSERVATIONS_DIRECTORY,
    PARITY_INDEX,
    REVIEW_PLAN_REVIEWS,
    SKEPTIC_INDEX,
    STATISTICS_DIRECTORY,
    STATISTICS_FILENAME,
    STORY_PATH,
    UI_TEST_INDEX,
)
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    read_docs_targets,
)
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
    PARITY_REVIEW_ENTRIES,
    QA_ENTRY,
    RUN_COMPLETE_ENTRY,
    RUN_GATES_ENTRY,
    SKEPTIC_REVIEW_ENTRIES,
    STATISTICS_ENTRY,
)
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.round_files import (
    MUST_FIX_HEADING,
    REVIEW_FILE_PREFIX,
    REVIEW_FILE_SUFFIX,
)
from devscene_flow_host.records.test_fix_plans import TASK_GATE_KEY
from devscene_flow_host.records.ui_test_rounds import merged_index_path, test_round_folder
from devscene_flow_host.records.unit_commits import read_branch_commits

from devscene_run_report.records.blocked_causes import BlockedTest, read_blocked_tests
from devscene_run_report.records.phase_ledger import (
    QA_PHASE,
    GatesPassed,
    LedgerOutcome,
    PhaseLedger,
    Skip,
    Unreadable,
    Unresolved,
    gates_passed,
    guarded,
    read_text,
    success_rate,
)
from devscene_run_report.records.test_finding_commits import fixed_findings

PARITY_PHASE: Final = "parity"
DOCS_PHASE: Final = "docs"
OBSERVATION_HEADING: Final = "## "
QUESTION_HEADING: Final = "## question_"
TEST_WORD: Final = "Test"
_FENCE: Final = "```"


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
class NoUiTestPlan:
    pass


@dataclass(frozen=True)
class QaPassed:
    round: int
    fixed: int
    blocked: tuple[BlockedTest, ...]


@dataclass(frozen=True)
class Converged:
    attempt: int


@dataclass(frozen=True)
class NotConverged:
    attempts: int


@dataclass(frozen=True)
class Written:
    """`path` is the repo-relative file."""

    count: int
    path: str


@dataclass(frozen=True)
class NothingToWrite:
    pass


@dataclass(frozen=True)
class NotCommitted:
    path: str


@dataclass(frozen=True)
class StatisticsWritten:
    success_rate: str
    path: str


@dataclass(frozen=True)
class NotWritten:
    cause: str | None


ReviewFact: TypeAlias = Unreadable | Unresolved | Skip | PassedClean | FindingsFixed
BranchReviewFact: TypeAlias = Unreadable | Unresolved | Skip | Converged | NotConverged
QaFact: TypeAlias = Unreadable | Unresolved | Skip | NoUiTestPlan | QaPassed
GatesFact: TypeAlias = Unreadable | Unresolved | Skip | GatesPassed
DocsFact: TypeAlias = (
    Unreadable | Unresolved | Skip | DocsTargets | NothingToDocument | NoDocsTargetList
)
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
        outcome=guarded(run.outcome),
        tasks=guarded(run.tasks),
        parity=guarded(lambda: run.review(PARITY_REVIEW_ENTRIES, PARITY_INDEX, PARITY_PHASE)),
        architecture=guarded(lambda: run.review(ARCHITECTURE_REVIEW_ENTRIES, ARCH_INDEX, None)),
        branch_review=guarded(run.branch_review),
        review_fixes=guarded(lambda: run.review((CODE_REVIEW_ENTRY,), CODE_REVIEW_INDEX, None)),
        skeptic=guarded(lambda: run.review(SKEPTIC_REVIEW_ENTRIES, SKEPTIC_INDEX, None)),
        qa=guarded(run.qa),
        run_gates=guarded(run.run_gates),
        docs=guarded(run.docs),
        statistics=guarded(run.statistics),
        observations=guarded(
            lambda: run.file_step(OBSERVATIONS_ENTRY, OBSERVATIONS_DIRECTORY, OBSERVATION_HEADING)
        ),
        digest=guarded(
            lambda: run.file_step(
                CLARIFICATION_DIGEST_ENTRY, CLARIFICATION_DIGEST_DIRECTORY, QUESTION_HEADING
            )
        ),
    )


class _Run:
    def __init__(self, repo_root: Path, config: HarnessConfig, branch: str) -> None:
        self._root = repo_root
        self._config = config
        self._state_dir = config.state_dir
        self._branch = branch
        self._ledger = PhaseLedger(repo_root, config, branch)

    def _rel(self, template: str) -> str:
        return template.format(state_dir=self._state_dir, branch=self._branch)

    def outcome(self) -> LedgerOutcome:
        return self._ledger.outcome(RUN_COMPLETE_ENTRY)

    def tasks(self) -> TasksFact:
        gate = self._ledger.gate((IMPLEMENTATION_ENTRY,), None)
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
        gate = self._ledger.gate(ids, phase)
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
        gate = self._ledger.gate(BRANCH_REVIEW_ENTRIES, None)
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
            if not _has_must_fix(read_text(path)):
                return Converged(attempt)
        return NotConverged(len(numbered))

    def qa(self) -> QaFact:
        gate = self._ledger.gate((QA_ENTRY,), QA_PHASE)
        if gate is not None:
            return gate
        index = self._root / self._rel(UI_TEST_INDEX)
        if not index.exists():
            return NoUiTestPlan()
        tests = blocked_tests(index)
        rounds = 0
        merged: list[str] = []
        while (self._root / test_round_folder(self._state_dir, self._branch, rounds + 1)).is_dir():
            rounds += 1
            rel = merged_index_path(self._state_dir, self._branch, rounds)
            if (self._root / rel).exists():
                # Read only so that a broken index makes the field `Unreadable`.
                read_readiness(self._root / rel)
                merged.append(rel)
        commits = read_branch_commits(self._root, self._config.default_branch).commits
        blocked = read_blocked_tests(
            self._root,
            self._state_dir,
            self._branch,
            tests,
            own_indices=[
                merged_index_path(self._state_dir, self._branch, number)
                for number in range(rounds, 0, -1)
            ],
        )
        return QaPassed(round=rounds, fixed=fixed_findings(commits, merged), blocked=blocked)

    def run_gates(self) -> GatesFact:
        gate = self._ledger.gate((RUN_GATES_ENTRY,), None)
        if gate is not None:
            return gate
        return gates_passed(self._root, self._config, self._branch, TASK_GATE_KEY)

    def docs(self) -> DocsFact:
        gate = self._ledger.gate((DOCS_ENTRY,), DOCS_PHASE)
        if gate is not None:
            return gate
        return read_docs_targets(self._root, self._state_dir, self._branch)

    def statistics(self) -> StatisticsFact:
        gate = self._ledger.gate((STATISTICS_ENTRY,), None)
        if gate is not None:
            return gate
        rel = f"{self._state_dir}/{STATISTICS_DIRECTORY}/{self._branch}/{STATISTICS_FILENAME}"
        text = committed_text(self._root, rel)
        if text is None:
            return NotWritten(cause=None)
        return StatisticsWritten(success_rate=success_rate(self._root / rel, text), path=rel)

    def file_step(self, entry: str, directory: str, heading: str) -> FileStepFact:
        gate = self._ledger.gate((entry,), None)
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


def _has_must_fix(text: str) -> bool:
    fenced = False
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith(_FENCE):
            fenced = not fenced
        elif not fenced and line.rstrip() == MUST_FIX_HEADING:
            return True
    return False


def blocked_tests(index: Path) -> tuple[int, ...]:
    """The UI-test index's open `Test` ids, in its order."""
    return tuple(
        _test_number(index, entry.id)
        for entry in read_readiness(index)
        if entry.word == TEST_WORD and entry.open
    )


def _test_number(index: Path, test_id: str) -> int:
    if not test_id.isdigit():
        raise RecordError(f"{index}: the open entry 'Test {test_id}' is not a test number")
    return int(test_id)
