"""Reads a user-review round's outcome and what each of its steps did, into the forms the round's
section of the run summary is rendered from.

The rule: `read_review_round_phases` fills each `ReviewRoundPhases` field from its own sources only,
and a field whose source raises a `RecordError` or an `OSError` is `Unreadable` carrying that
error's text. The outcome is `phase_ledger.PhaseLedger.outcome` with `R5` the terminal entry. Every
other field asks `PhaseLedger.gate` over its ledger entry first, and where that gives no answer:
- fixes is the fix-plan index at `HEAD`: `NoFindings` when it lists none, else `FindingsFixed`; an
  index `HEAD` does not hold is a `RecordError`;
- the UI-test plan is `NoUiTestPlan` when its index is absent from the working tree, else
  `UiTestPlanUpdated` when a round commit has `UI_TEST_PLAN_SUBJECT`, else `UiTestPlanUnchanged`;
- QA is `NoUiTestPlan` when that index is absent, also where the gate answers `HeadlessSkipped`,
  because nothing is then owed; else `QaPassed` over the QA folders holding a path a round commit
  changed. One with a `qa_review_0.md` at `HEAD` is a failed round; `round` is one more than those,
  and 0 when the round has no QA folder and no blocked test; `fixed` is what
  `test_finding_commits.fixed_findings` counts among the round's commits over those indices;
  `blocked` is the UI-test index's open `Test` entries, each with the cause
  `blocked_causes.read_blocked_tests` finds, those indices its own and every other one of the
  branch at `HEAD` the rest;
- Run gates is `phase_ledger.gates_passed` over the indices of gate key `review_<n>`;
- docs is what `devscene_flow_host.records.docs_targets` → `read_docs_targets` reads for the round;
- statistics is `StatisticsWritten` when a round commit has `STATISTICS_SUBJECT`, its rate read from
  `HEAD`'s text, else `NotWritten` with `statistics_failure_cause` over the observation entries the
  round added;
- observations and the digest are `Written` with the count the round added, else `NotCommitted` when
  only the working tree has the file, else `NothingAdded`.

Each line form and subject read, and its writer; no bash reader of these forms exists except where
one is named:
- the readiness entries, which `records/readiness.py` reads as `unit-commit-lib.sh` does: the
  fix-plan index's by `plugin/agents/user-review-fix-plan-writer.md`, the UI-test index's by
  `plugin/agents/ui-tests-plan-writer.md`, a `qa_review_0.md`'s by
  `plugin/instructions/plan_orchestration_instructions_core.md` → Phase E, a test fix plan's by
  `plugin/agents/test-fix-plan-writer.md`;
- `UI_TEST_PLAN_SUBJECT` and `STATISTICS_SUBJECT` by `cli/templates/scripts/lib/unit-commit-lib.sh`
  → `ucl_artifact`, kinds `ui-test-plan` and `statistics-update`;
- the `success_rate` line by `plugin/agents/statistics-plan-writer.md`;
- the target list by `devscene-flow-host`'s `host/docs_target_list.py`;
- an observation's `## ` and `- **evidence:** ` lines by `devscene-flow-host`'s
  `host/observations.py`; the statistics failure titles by `host/statistics_step.py` alone;
- a digest's `## question_<n>` keys by `devscene-flow-host`'s `host/clarification_digest.py`.

It returns values and decides no wording.

Deliberately not covered:
- What a session alone knows: a gate run that was stopped, and why a step wrote nothing, a
  statistics failure the run driver recorded excepted.
- Entries added to an observations or digest file `HEAD` holds but not committed: they are not
  counted.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Final, TypeAlias

from devscene_flow_host.records.branch_artifacts import (
    CLARIFICATION_DIGEST_DIRECTORY,
    OBSERVATIONS_DIRECTORY,
    QA_REVIEW_FOLDER,
    QA_REVIEW_INDEX_FILENAME,
    REVIEW_FIX_PLAN,
    STATISTICS_DIRECTORY,
    STATISTICS_FILENAME,
    UI_TEST_INDEX,
)
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.docs_targets import read_docs_targets, review_round_run
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes, committed_files
from devscene_flow_host.records.ledger import (
    FIX_IMPLEMENTATION_ENTRY,
    REVIEW_DIGEST_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_QA_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
)
from devscene_flow_host.records.readiness import read_committed_readiness, read_readiness
from devscene_flow_host.records.review_rounds import round_suffix
from devscene_flow_host.records.statistics_failures import STATISTICS_FAILURE_PROBLEMS
from devscene_flow_host.records.test_fix_plans import review_gate_key

from devscene_run_report.records.blocked_causes import read_blocked_tests
from devscene_run_report.records.phase_ledger import (
    QA_PHASE,
    HeadlessSkipped,
    LedgerOutcome,
    PhaseLedger,
    Skip,
    Unreadable,
    Unresolved,
    gates_passed,
    guarded,
    success_rate,
)
from devscene_run_report.records.review_round_scope import (
    ENTRY_HEADING,
    EVIDENCE_PREFIX,
    RoundScope,
    added_digest_keys,
    added_entries,
    added_headings,
)
from devscene_run_report.records.task_run_phases import (
    DOCS_PHASE,
    TEST_WORD,
    DocsFact,
    FindingsFixed,
    GatesFact,
    NotCommitted,
    NotWritten,
    NoUiTestPlan,
    OutcomeFact,
    QaFact,
    QaPassed,
    StatisticsFact,
    StatisticsWritten,
    Written,
    blocked_tests,
)
from devscene_run_report.records.test_finding_commits import fixed_findings

UI_TEST_PLAN_SUBJECT: Final = "chore: Add UI-test plan for {branch}"
STATISTICS_SUBJECT: Final = "chore: Update branch statistics for {branch}"


@dataclass(frozen=True)
class NoFindings:
    pass


@dataclass(frozen=True)
class UiTestPlanUpdated:
    tests: int


@dataclass(frozen=True)
class UiTestPlanUnchanged:
    tests: int


@dataclass(frozen=True)
class NothingAdded:
    pass


FixesFact: TypeAlias = Unreadable | Unresolved | Skip | NoFindings | FindingsFixed
UiTestPlanFact: TypeAlias = (
    Unreadable | Unresolved | Skip | NoUiTestPlan | UiTestPlanUpdated | UiTestPlanUnchanged
)
AddedFact: TypeAlias = Unreadable | Unresolved | Skip | Written | NotCommitted | NothingAdded


@dataclass(frozen=True)
class ReviewRoundPhases:
    outcome: OutcomeFact
    fixes: FixesFact
    ui_test_plan: UiTestPlanFact
    qa: QaFact
    run_gates: GatesFact
    docs: DocsFact
    statistics: StatisticsFact
    observations: AddedFact
    digest: AddedFact


def read_review_round_phases(scope: RoundScope, config: HarnessConfig) -> ReviewRoundPhases:
    steps = _Round(scope, config)
    return ReviewRoundPhases(
        outcome=guarded(steps.outcome),
        fixes=guarded(steps.fixes),
        ui_test_plan=guarded(steps.ui_test_plan),
        qa=guarded(steps.qa),
        run_gates=guarded(steps.run_gates),
        docs=guarded(steps.docs),
        statistics=guarded(steps.statistics),
        observations=guarded(steps.observations),
        digest=guarded(steps.digest),
    )


def statistics_failure_cause(text: str) -> str | None:
    """The evidence of the last statistics failure among the observation entries in `text`."""
    cause: str | None = None
    in_failure = False
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith(ENTRY_HEADING):
            in_failure = line.removeprefix(ENTRY_HEADING) in STATISTICS_FAILURE_PROBLEMS
            if in_failure:
                cause = None
        elif in_failure and line.startswith(EVIDENCE_PREFIX):
            cause = line.removeprefix(EVIDENCE_PREFIX)
    return cause


class _Round:
    def __init__(self, scope: RoundScope, config: HarnessConfig) -> None:
        self._scope = scope
        self._config = config
        self._root = scope.repo_root
        self._state_dir = config.state_dir
        self._branch = scope.branch
        self._ledger = PhaseLedger(scope.repo_root, config, scope.branch)

    def _rel(self, template: str) -> str:
        return template.format(state_dir=self._state_dir, branch=self._branch)

    def outcome(self) -> LedgerOutcome:
        return self._ledger.outcome(ROUND_COMPLETE_ENTRY)

    def fixes(self) -> FixesFact:
        gate = self._ledger.gate((FIX_IMPLEMENTATION_ENTRY,), None)
        if gate is not None:
            return gate
        plan = REVIEW_FIX_PLAN.format(
            state_dir=self._state_dir, branch=self._branch, suffix=round_suffix(self._scope.number)
        )
        rel = f"{plan}.md"
        if committed_bytes(self._root, rel) is None:
            raise RecordError(f"{self._root / rel}: not committed")
        entries = read_committed_readiness(self._root, rel)
        if not entries:
            return NoFindings()
        fixed = sum(1 for entry in entries if not entry.open)
        return FindingsFixed(fixed=fixed, total=len(entries))

    def ui_test_plan(self) -> UiTestPlanFact:
        gate = self._ledger.gate((UI_TEST_PLAN_ENTRY,), QA_PHASE)
        if gate is not None:
            return gate
        index = self._root / self._rel(UI_TEST_INDEX)
        if not index.exists():
            return NoUiTestPlan()
        tests = sum(1 for entry in read_readiness(index) if entry.word == TEST_WORD)
        if self._scope.has_subject(UI_TEST_PLAN_SUBJECT.format(branch=self._branch)):
            return UiTestPlanUpdated(tests)
        return UiTestPlanUnchanged(tests)

    def qa(self) -> QaFact:
        gate = self._ledger.gate((REVIEW_QA_ENTRY,), QA_PHASE)
        if gate is not None and not isinstance(gate, HeadlessSkipped):
            return gate
        index = self._root / self._rel(UI_TEST_INDEX)
        if not index.exists():
            return NoUiTestPlan()
        if gate is not None:
            return gate
        tests = blocked_tests(index)
        folders = self._qa_folders()
        own: list[str] = []
        others: list[str] = []
        for rel in self._merged_indices():
            if rel.rpartition("/")[0] in folders:
                # Read only so that a broken index makes the field `Unreadable`.
                read_committed_readiness(self._root, rel)
                own.append(rel)
            else:
                others.append(rel)
        rounds = len(own) + 1 if folders or tests else 0
        fixed = fixed_findings(self._scope.commits, own)
        blocked = read_blocked_tests(
            self._root,
            self._state_dir,
            self._branch,
            tests,
            own_indices=own,
            other_indices=others,
            review_round=self._scope.number,
        )
        return QaPassed(round=rounds, fixed=fixed, blocked=blocked)

    def _merged_indices(self) -> tuple[str, ...]:
        """Every merged index of the branch at `HEAD`, newest first."""
        first = self._rel(QA_REVIEW_FOLDER)
        name = re.compile(
            rf"{re.escape(first)}(?:_([0-9]+))?/{re.escape(QA_REVIEW_INDEX_FILENAME)}"
        )
        numbered = [
            (int(match[1] or 1), rel)
            for rel in committed_files(self._root, f"{first.rpartition('/')[0]}/")
            if (match := name.fullmatch(rel)) is not None
        ]
        return tuple(rel for _, rel in sorted(numbered, reverse=True))

    def _qa_folders(self) -> frozenset[str]:
        """The QA folders holding a path a commit of this round changed."""
        folder = re.compile(rf"({re.escape(self._rel(QA_REVIEW_FOLDER))}(?:_[0-9]+)?)/")
        return frozenset(
            match[1] for path in self._scope.paths if (match := folder.match(path)) is not None
        )

    def run_gates(self) -> GatesFact:
        gate = self._ledger.gate((USER_REVIEW_RUN_GATES_ENTRY,), None)
        if gate is not None:
            return gate
        key = review_gate_key(self._scope.number)
        return gates_passed(self._root, self._config, self._branch, key)

    def docs(self) -> DocsFact:
        gate = self._ledger.gate((REVIEW_DOCS_ENTRY,), DOCS_PHASE)
        if gate is not None:
            return gate
        run = review_round_run(self._scope.number)
        return read_docs_targets(self._root, self._state_dir, self._branch, run=run)

    def statistics(self) -> StatisticsFact:
        gate = self._ledger.gate((REVIEW_STATISTICS_ENTRY,), None)
        if gate is not None:
            return gate
        if not self._scope.has_subject(STATISTICS_SUBJECT.format(branch=self._branch)):
            added = added_entries(self._scope, self._branch_file(OBSERVATIONS_DIRECTORY))
            return NotWritten(cause=statistics_failure_cause(added))
        rel = f"{self._state_dir}/{STATISTICS_DIRECTORY}/{self._branch}/{STATISTICS_FILENAME}"
        rate = success_rate(self._root / rel, self._scope.text_now(rel))
        return StatisticsWritten(success_rate=rate, path=rel)

    def observations(self) -> AddedFact:
        return self._added(
            REVIEW_OBSERVATIONS_ENTRY,
            self._branch_file(OBSERVATIONS_DIRECTORY),
            lambda rel: added_headings(self._scope, rel, ENTRY_HEADING),
        )

    def digest(self) -> AddedFact:
        return self._added(
            REVIEW_DIGEST_ENTRY,
            self._branch_file(CLARIFICATION_DIGEST_DIRECTORY),
            lambda rel: added_digest_keys(self._scope, rel),
        )

    def _branch_file(self, directory: str) -> str:
        return f"{self._state_dir}/{directory}/{self._branch}.md"

    def _added(self, entry: str, rel: str, count_added: Callable[[str], int]) -> AddedFact:
        gate = self._ledger.gate((entry,), None)
        if gate is not None:
            return gate
        count = count_added(rel)
        if count:
            return Written(count=count, path=rel)
        if committed_bytes(self._root, rel) is None and (self._root / rel).exists():
            return NotCommitted(path=rel)
        return NothingAdded()
