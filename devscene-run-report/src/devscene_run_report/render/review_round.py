"""The run summary's section for one user-review round: `render_review_round_section` turns the
round's facts into it, and `run_summary.append_section` adds it under `round_heading`.

The rule: `render_review_round_section` is pure and fills `summary_templates/review_round.md` in one
pass, every value and every list item flattened to one line and every `Unreadable` rendered in
place, as `run_summary.render_task_run_section` does. The outcome, QA, Run gates, skip and
unreadable forms are `run_summary`'s, worded for a `round`; the forms only a round has, or words its
own way, are here. `round_heading` fills `REVIEW_ROUND_HEADING`, which
`devscene_flow_host.records.run_reports` owns. The heading line and the `**Outcome:** ` line are
what other readers find the section and its outcome by, so neither changes form.

Deliberately not covered:
- Reports owed after the merge: they are the task run's, and a round has none.
- Reading any record, and appending or committing the section.
"""

from typing import Final

from devscene_flow_host.records.docs_targets import NoDocsTargetList
from devscene_flow_host.records.run_reports import REVIEW_ROUND_HEADING
from devscene_flow_host.records.text import one_line

from devscene_run_report.records.phase_ledger import Unreadable
from devscene_run_report.records.review_round_phases import (
    AddedFact,
    FixesFact,
    NoFindings,
    NothingAdded,
    ReviewRoundPhases,
    UiTestPlanFact,
    UiTestPlanUnchanged,
    UiTestPlanUpdated,
)
from devscene_run_report.records.review_round_review import ReviewRoundReview, UnitAssumptions
from devscene_run_report.records.task_run_phases import (
    DocsFact,
    FindingsFixed,
    NotWritten,
    NoUiTestPlan,
    QaFact,
    StatisticsFact,
    StatisticsWritten,
)
from devscene_run_report.render.run_summary import (
    NO_RECORDED_CAUSE,
    Noun,
    Step,
    dispatch_additions_line,
    disposition_items,
    docs_line,
    file_step_line,
    fill_template,
    one_line_each,
    outcome_line,
    owed_before_items,
    phase_form,
    qa_line,
    run_gates_line,
    summary_template,
    unreadable_text,
)

REVIEW_ROUND_TEMPLATE: Final = "review_round.md"
_NOUN: Final[Noun] = "round"


def round_heading(number: int) -> str:
    return REVIEW_ROUND_HEADING.format(number=number)


def render_review_round_section(
    number: int,
    phases: ReviewRoundPhases,
    review: ReviewRoundReview,
    *,
    branch: str,
    state_dir: str,
) -> str:
    values = {
        "heading": round_heading(number),
        "outcome": outcome_line(phases.outcome, review.delivery, branch),
        "fixes": _fixes(phases.fixes, state_dir, branch),
        "ui_test_plan": _ui_test_plan(phases.ui_test_plan, state_dir, branch),
        "qa": _qa(phases.qa, state_dir, branch),
        "run_gates": run_gates_line(phases.run_gates, state_dir, branch, _NOUN),
        "docs": _docs(phases.docs, state_dir, branch),
        "statistics": _statistics(phases.statistics, state_dir, branch),
        "observations": _added(phases.observations, "observations", state_dir, branch),
        "digest": _added(phases.digest, "digest", state_dir, branch),
        "assumptions": _assumptions(review.assumptions),
        "dispositions": disposition_items(review.dispositions),
        "reviewer_observations": _reviewer_observations(review.reviewer_observations),
        "dispatch_additions": dispatch_additions_line(review.dispatch_additions),
        "owed_before": owed_before_items(phases.qa, review.dispositions, review.delivery, branch),
    }
    return fill_template(summary_template(REVIEW_ROUND_TEMPLATE), values)


def _fixes(fact: FixesFact, state_dir: str, branch: str) -> str:
    common = phase_form(fact, state_dir, branch, _NOUN)
    if common is not None:
        return common
    if isinstance(fact, NoFindings):
        return "none — the round's fix plan lists no finding"
    assert isinstance(fact, FindingsFixed)
    return f"{fact.fixed} of {fact.total} fix(es) done"


def _ui_test_plan(fact: UiTestPlanFact, state_dir: str, branch: str) -> str:
    common = phase_form(fact, state_dir, branch, _NOUN)
    if common is not None:
        return common
    if isinstance(fact, NoUiTestPlan):
        return "no plan — the branch renders no UI"
    if isinstance(fact, UiTestPlanUpdated):
        return f"updated for this round's fixes, {fact.tests} test(s) in the plan"
    assert isinstance(fact, UiTestPlanUnchanged)
    return f"nothing to add for this round's fixes, {fact.tests} test(s) in the plan"


def _qa(fact: QaFact, state_dir: str, branch: str) -> str:
    if isinstance(fact, NoUiTestPlan):
        return "skipped — nothing to run: the branch renders no UI, so it has no UI-test plan"
    return qa_line(fact, state_dir, branch, _NOUN)


def _docs(fact: DocsFact, state_dir: str, branch: str) -> str:
    if isinstance(fact, NoDocsTargetList):
        return (
            "no documents written — the branch holds no docs target list for this round; the "
            "cause is in the run log"
        )
    return docs_line(fact, state_dir, branch, _NOUN)


def _statistics(fact: StatisticsFact, state_dir: str, branch: str) -> str:
    common = phase_form(fact, state_dir, branch, _NOUN)
    if common is not None:
        return common
    if isinstance(fact, StatisticsWritten):
        return one_line(f"`{fact.success_rate}` (post-user-review), written to {fact.path}")
    assert isinstance(fact, NotWritten)
    cause = NO_RECORDED_CAUSE if fact.cause is None else fact.cause
    return one_line(f"no branch statistics were written for this round — {cause}")


def _added(fact: AddedFact, step: Step, state_dir: str, branch: str) -> str:
    if isinstance(fact, NothingAdded):
        return (
            "none added in this round — there was nothing to add, or the step failed and its "
            "cause is in the run log"
        )
    return file_step_line(fact, step, state_dir, branch, _NOUN)


def _assumptions(fact: tuple[UnitAssumptions, ...] | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        return f"- {unreadable_text(fact)}"
    items = [f"- {unit.unit}: {line}" for unit in fact for line in unit.lines]
    return one_line_each(items or ["- none"])


def _reviewer_observations(fact: tuple[str, ...] | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        return f"- {unreadable_text(fact)}"
    return one_line_each([f"- {path}" for path in fact] or ["- none"])
