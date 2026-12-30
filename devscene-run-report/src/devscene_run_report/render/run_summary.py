"""The run summary's task-run section, the wording a user-review round's section shares with it, and
the append both use: `render_task_run_section` turns the task run's facts into its section, and
`append_section` adds a section once to `<state_dir>/run_summaries/<branch>.md`.

The rule:
- `render_task_run_section` is pure. It fills `summary_templates/task_run.md` with one rendered
  value per placeholder, each form worded as the task plan's section contract fixes it, and every
  `Unreadable` as `could not be read — <cause>`, so one unreadable fact leaves the section whole.
  Every value, and every list item inside one, is flattened to one line, and the substitution is one
  pass that never re-reads a value, so a `{` or `$` a value carries is text.
- A public function that renders a phase takes a `Noun`, which names what the ledger belongs to:
  *the run's ledger* or *the round's ledger*. The forms a round words its own way are
  `render/review_round.py`'s, which never passes them here.
- `append_section` writes nothing when the file holds a line exactly its `heading`, and returns
  `unchanged` with that section as the file holds it, up to the next `## ` line or the end;
  `append_task_run_section` is it with `TASK_RUN_HEADING`, which
  `devscene_flow_host.records.run_reports` owns. Otherwise the section passes through
  `rewrite_machine_paths` with the caller's needles and then `scrub_absolute_paths`, whose `roots`
  are the names directly under `/`, as `devscene-flow-host`'s `host/clarification_digest_step.py`
  applies them. A new file opens with `SUMMARY_HEADER`; an existing file's
  bytes stay an exact prefix, followed by a `\n` where it lacks a final one, one blank line and the
  section. The file is written whole through `devscene_flow_host.records.atomic_file` →
  `replace_file`.

Deliberately not covered:
- Committing the file: the flow host commits it on every route, through `--artifact run-summary`.
- Reading any record: the caller reads the three records and passes their values in.
"""

import functools
import os
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
)
from devscene_flow_host.records.ledger import LEDGER_DIRECTORY
from devscene_flow_host.records.machine_paths import (
    Needle,
    rewrite_machine_paths,
    scrub_absolute_paths,
)
from devscene_flow_host.records.run_reports import (
    REVIEWERS,
    TASK_RUN_HEADING,
    NoneReported,
    NotReported,
    RunReports,
    holds_section,
    run_summary_path,
)
from devscene_flow_host.records.text import one_line

from devscene_run_report.records.blocked_causes import BlockedTest
from devscene_run_report.records.phase_ledger import (
    GatesPassed,
    HeadlessSkipped,
    NotEnabled,
    SeededSkipped,
    Unreadable,
    Unresolved,
)
from devscene_run_report.records.task_run_phases import (
    BranchReviewFact,
    Converged,
    DocsFact,
    FileStepFact,
    FindingsFixed,
    GatesFact,
    NotCommitted,
    NotConverged,
    NothingToWrite,
    NotWritten,
    NoUiTestPlan,
    OutcomeFact,
    PassedClean,
    QaFact,
    QaPassed,
    ReviewFact,
    StatisticsFact,
    StatisticsWritten,
    TaskRunPhases,
    TasksDone,
    TasksFact,
    Written,
)
from devscene_run_report.records.task_run_review import (
    Delivery,
    DispatchAdditions,
    Disposition,
    TaskAssumptions,
    TaskRunReview,
)

SUMMARY_TEMPLATE_DIRECTORY: Final = "summary_templates"
TASK_RUN_TEMPLATE: Final = "task_run.md"
SUMMARY_HEADER: Final = "# Run summary — {branch}\n\n"
SECTION_HEADING_PREFIX: Final = "## "
UNREADABLE: Final = "could not be read — {cause}"
_PLACEHOLDER: Final = re.compile(r"\{([a-z_]+)\}")
_NO_BLOCKED_CAUSE: Final = "cause not recorded in any artifact; it is in the run log"
NO_RECORDED_CAUSE: Final = "no artifact records the cause; it is in the run log"
_NOT_COMMITTED: Final = "written to {path} but not committed — " + NO_RECORDED_CAUSE

AppendStatus = Literal["written", "unchanged"]
Noun = Literal["run", "round"]
Step = Literal["observations", "digest"]


@dataclass(frozen=True)
class AppendResult:
    status: AppendStatus
    section: str


@functools.cache
def summary_template(name: str) -> str:
    resource = files("devscene_run_report.render") / SUMMARY_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8")


def render_task_run_section(
    phases: TaskRunPhases,
    review: TaskRunReview,
    reports: RunReports | Unreadable,
    *,
    branch: str,
    state_dir: str,
) -> str:
    values = {
        "outcome": outcome_line(phases.outcome, review.delivery, branch),
        "tasks": _tasks(phases.tasks, state_dir, branch),
        "parity": _review(phases.parity, state_dir, branch, net_new=False),
        "architecture": _review(phases.architecture, state_dir, branch, net_new=False),
        "branch_review": _branch_review(phases.branch_review, state_dir, branch),
        "review_fixes": _review(phases.review_fixes, state_dir, branch, net_new=False),
        "skeptic": _review(phases.skeptic, state_dir, branch, net_new=True),
        "qa": qa_line(phases.qa, state_dir, branch, "run"),
        "run_gates": run_gates_line(phases.run_gates, state_dir, branch, "run"),
        "docs": docs_line(phases.docs, state_dir, branch, "run"),
        "statistics": _statistics(phases.statistics, state_dir, branch),
        "observations": file_step_line(
            phases.observations, "observations", state_dir, branch, "run"
        ),
        "digest": file_step_line(phases.digest, "digest", state_dir, branch, "run"),
        "assumptions": _assumptions(review.assumptions),
        "dispositions": disposition_items(review.dispositions),
        "dispatch_additions": dispatch_additions_line(review.dispatch_additions),
        "owed_before": _owed_before(phases.qa, review, branch),
        "owed_after": _owed_after(reports),
    }
    return fill_template(summary_template(TASK_RUN_TEMPLATE), values)


def fill_template(template: str, values: Mapping[str, str]) -> str:
    return _PLACEHOLDER.sub(lambda match: values[match.group(1)], template)


def one_line_each(items: Sequence[str]) -> str:
    return "\n".join(one_line(item) for item in items)


def unreadable_text(fact: Unreadable) -> str:
    return one_line(UNREADABLE.format(cause=fact.cause))


def phase_form(fact: object, state_dir: str, branch: str, noun: Noun) -> str | None:
    """The forms every phase may take, `None` for a phase's own form."""
    if isinstance(fact, Unreadable):
        return unreadable_text(fact)
    if isinstance(fact, Unresolved):
        return one_line(f"not resolved — ledger entries {', '.join(fact.ids)} still [ ]")
    if isinstance(fact, NotEnabled):
        return one_line(
            f"not enabled (authority: phases.{fact.phase} is false on the phases: line the "
            f"{noun}'s ledger recorded)"
        )
    if isinstance(fact, SeededSkipped):
        ledger = f"{state_dir}/{LEDGER_DIRECTORY}/{branch}_progress.md"
        return one_line(f"skipped — seeded [-] at ledger creation (authority: {ledger})")
    if isinstance(fact, HeadlessSkipped):
        return (
            f"skipped — this {noun} was launched headless by the watcher, locally or on GitHub "
            "Actions, and its sandboxed session cannot drive a browser (authority: the "
            f"`remote-skipped:` line the {noun}'s ledger recorded)"
        )
    return None


def outcome_line(outcome: OutcomeFact, delivery: Delivery | Unreadable, branch: str) -> str:
    counts = _counts(delivery, branch)
    if isinstance(outcome, Unreadable):
        return one_line(f"{unreadable_text(outcome)}; {counts}")
    if outcome.ready:
        return one_line(f"ready for review — {counts}")
    entries = ", ".join(f"{entry} ({text})" for entry, text in outcome.unresolved)
    return one_line(f"not complete — unresolved ledger entries: {entries}; {counts}")


def _counts(delivery: Delivery | Unreadable, branch: str) -> str:
    if isinstance(delivery, Unreadable):
        return unreadable_text(delivery)
    remote = (
        f"none known to be on the remote (no origin/{branch})"
        if delivery.unpushed is None
        else f"{delivery.unpushed} not on the remote"
    )
    return (
        f"{delivery.ahead} commit(s) on {branch} ahead of {delivery.base}, {remote} "
        "(measured before this file's own commit)"
    )


def _tasks(fact: TasksFact, state_dir: str, branch: str) -> str:
    common = phase_form(fact, state_dir, branch, "run")
    if common is not None:
        return common
    assert isinstance(fact, TasksDone)
    points = f"({fact.done_points} of {fact.total_points} story points)"
    return f"{fact.done} of {fact.total} done {points}"


def _review(fact: ReviewFact, state_dir: str, branch: str, *, net_new: bool) -> str:
    common = phase_form(fact, state_dir, branch, "run")
    if common is not None:
        return common
    if isinstance(fact, PassedClean):
        return "passed clean (no findings)"
    assert isinstance(fact, FindingsFixed)
    findings = "net-new findings" if net_new else "findings"
    return f"{fact.fixed} of {fact.total} {findings} fixed"


def _branch_review(fact: BranchReviewFact, state_dir: str, branch: str) -> str:
    common = phase_form(fact, state_dir, branch, "run")
    if common is not None:
        return common
    if isinstance(fact, Converged):
        return f"converged on attempt {fact.attempt}"
    assert isinstance(fact, NotConverged)
    return f"did not converge — no passing meta-review among {fact.attempts}"


def qa_line(fact: QaFact, state_dir: str, branch: str, noun: Noun) -> str:
    common = phase_form(fact, state_dir, branch, noun)
    if common is not None:
        return common
    if isinstance(fact, NoUiTestPlan):
        return "skipped (no UI-test plan for this branch)"
    assert isinstance(fact, QaPassed)
    if fact.round == 0:
        line = "already complete (every UI test was already [x])"
    else:
        line = f"passed on round {fact.round}, with {fact.fixed} finding(s) fixed across the rounds"
    if fact.blocked:
        tests = ", ".join(f"Test {item.test} — {_blocked_cause(item)}" for item in fact.blocked)
        line += f"; {len(fact.blocked)} test(s) blocked — {tests}"
    return one_line(line)


def _blocked_cause(item: BlockedTest) -> str:
    if isinstance(item.cause, Unreadable):
        return unreadable_text(item.cause)
    return _NO_BLOCKED_CAUSE if item.cause is None else item.cause


def run_gates_line(fact: GatesFact, state_dir: str, branch: str, noun: Noun) -> str:
    common = phase_form(fact, state_dir, branch, noun)
    if common is not None:
        return common
    assert isinstance(fact, GatesPassed)
    gates = (
        "type check and tests"
        if fact.typecheck_run
        else "tests; type check not run (`commands.typecheck` is `<none>`)"
    )
    return (
        f"passed on round {fact.round}, covering {gates}, with {fact.fixes} test fix(es) "
        "landed across the rounds"
    )


def docs_line(fact: DocsFact, state_dir: str, branch: str, noun: Noun) -> str:
    common = phase_form(fact, state_dir, branch, noun)
    if common is not None:
        return common
    if isinstance(fact, NoDocsTargetList):
        return one_line(
            "no target list for this run on the branch — the docs phase ended before its survey "
            "was committed; the cause is in the run log"
        )
    if isinstance(fact, NothingToDocument):
        return one_line(f"nothing to write — {fact.reason}")
    assert isinstance(fact, DocsTargets)
    line = f"{fact.written} document(s) written"
    if fact.skipped:
        targets = ", ".join(f"{target.slug} — {target.cause}" for target in fact.skipped)
        line += f"; {len(fact.skipped)} target(s) skipped — {targets}"
    if fact.open:
        line += f"; {fact.open} target(s) left open"
    return one_line(line)


def _statistics(fact: StatisticsFact, state_dir: str, branch: str) -> str:
    common = phase_form(fact, state_dir, branch, "run")
    if common is not None:
        return common
    if isinstance(fact, StatisticsWritten):
        return one_line(f"`{fact.success_rate}` (pre-user-review), written to {fact.path}")
    assert isinstance(fact, NotWritten)
    cause = NO_RECORDED_CAUSE if fact.cause is None else fact.cause
    return one_line(f"no branch statistics were written — {cause}")


def file_step_line(fact: FileStepFact, step: Step, state_dir: str, branch: str, noun: Noun) -> str:
    common = phase_form(fact, state_dir, branch, noun)
    if common is not None:
        return common
    if isinstance(fact, NothingToWrite):
        return "nothing to write"
    if isinstance(fact, NotCommitted):
        return one_line(_NOT_COMMITTED.format(path=fact.path))
    assert isinstance(fact, Written)
    logged = "observation(s) logged" if step == "observations" else "clarification(s) digested"
    return one_line(f"{fact.count} {logged} → {fact.path}")


def _assumptions(fact: tuple[TaskAssumptions, ...] | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        return f"- {unreadable_text(fact)}"
    items = [f"Task {task.task}: {line}" for task in fact for line in task.lines]
    return one_line_each([f"- {item}" for item in items] or ["- none"])


def disposition_items(fact: tuple[Disposition, ...] | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        return f"- {unreadable_text(fact)}"
    items = [f"- {item.unit_label} — {item.cause}" for item in fact]
    return one_line_each(items or ["- none"])


def dispatch_additions_line(fact: DispatchAdditions | Unreadable) -> str:
    if isinstance(fact, Unreadable):
        detail = unreadable_text(fact)
    elif fact.count > 0:
        detail = f"{fact.count} recorded → {fact.path}"
    else:
        detail = "none"
    return one_line(f"📌 Dispatch additions: {detail}")


def _owed_before(qa: QaFact, review: TaskRunReview, branch: str) -> str:
    lines: list[str] = []
    setup = review.manual_setup
    if isinstance(setup, Unreadable):
        lines.append(f"- **Manual setup:** {unreadable_text(setup)}")
    elif setup:
        lines.append("- **Manual setup:**")
        lines.extend(f"  - {one_line(item)}" for item in setup)
    else:
        lines.append("- **Manual setup:** none")
    lines.append(owed_before_items(qa, review.dispositions, review.delivery, branch))
    return "\n".join(lines)


def owed_before_items(
    qa: QaFact,
    dispositions: tuple[Disposition, ...] | Unreadable,
    delivery: Delivery | Unreadable,
    branch: str,
) -> str:
    """The items a task run and a round both owe before the branch merges."""
    lines: list[str] = []
    if isinstance(qa, HeadlessSkipped):
        lines.append(
            f"- **QA:** run /devscene:branch-qa-test {one_line(branch)} from a terminal session "
            "before merging."
        )
    if isinstance(dispositions, Unreadable):
        settle = unreadable_text(dispositions)
    else:
        settle = ", ".join(item.unit_label for item in dispositions) or "none"
    lines.append(one_line(f"- **Dispositioned units to settle:** {settle}"))
    lines.append(one_line(f"- **Unpushed commits:** {unpushed_text(delivery, branch)}"))
    return "\n".join(lines)


def unpushed_text(delivery: Delivery | Unreadable, branch: str) -> str:
    if isinstance(delivery, Unreadable):
        return unreadable_text(delivery)
    if delivery.unpushed is None:
        return f"no push recorded for `{branch}` — all {delivery.ahead} are local"
    if delivery.unpushed == 0:
        return "none"
    return f"{delivery.unpushed} not on the remote"


def _owed_after(reports: RunReports | Unreadable) -> str:
    lines = ["- **Corpus staleness:**"]
    if isinstance(reports, Unreadable):
        lines.append(f"  - {unreadable_text(reports)}")
        return "\n".join(lines)
    writer = reports.plan_writer
    if isinstance(writer, NotReported):
        lines.append("  - plan writer: not reported (no plan writer return reached the record)")
    elif isinstance(writer, NoneReported):
        lines.append("  - plan writer: none reported (the plan writer returned none)")
    else:
        lines.extend(f"  - plan writer: {one_line(entry)}" for entry in writer.entries)
    for agent in REVIEWERS:
        lines.extend(
            f"  - {agent}: {one_line(entry)}" for entry in reports.reviewers.get(agent, ())
        )
    return "\n".join(lines)


def append_task_run_section(
    repo_root: Path, state_dir: str, branch: str, section: str, needles: Sequence[Needle]
) -> AppendResult:
    return append_section(repo_root, state_dir, branch, TASK_RUN_HEADING, section, needles)


def append_section(
    repo_root: Path,
    state_dir: str,
    branch: str,
    heading: str,
    section: str,
    needles: Sequence[Needle],
) -> AppendResult:
    path = run_summary_path(repo_root, state_dir, branch)
    try:
        held: bytes | None = path.read_bytes()
    except FileNotFoundError:
        held = None
    if held is not None:
        existing = held.decode("utf-8", errors="surrogateescape")
        found = _held_section(existing, heading)
        if found is not None:
            return AppendResult("unchanged", found)
    roots = frozenset(os.listdir("/"))
    cleaned = scrub_absolute_paths(rewrite_machine_paths(section, needles), roots=roots)
    body = cleaned.encode("utf-8", errors="surrogateescape")
    if held is None:
        data = SUMMARY_HEADER.format(branch=branch).encode("utf-8") + body
    else:
        separator = b"\n" if held.endswith(b"\n") else b"\n\n"
        data = held + separator + body
    replace_file(path, data)
    return AppendResult("written", cleaned)


def _held_section(text: str, heading: str) -> str | None:
    if not holds_section(text, heading):
        return None
    lines = text.split("\n")
    start = lines.index(heading)
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith(SECTION_HEADING_PREFIX)
        ),
        len(lines),
    )
    return "\n".join(lines[start:end]) + ("\n" if end < len(lines) else "")
