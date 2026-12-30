"""The rule this file exists to enforce: `render/review_round.py` → `render_review_round_section`
renders every fact form of a user-review round as the task plan words it, under the heading
`## User-review round <n>`, a missing fact as `could not be read — <cause>` with the section still
whole, and a value carrying a newline, `{` or a heading as one line of plain text;
`render/run_summary.py` → `append_section` appends that section once, keeping the file's bytes as an
exact prefix, and writes no machine path.

Every expected text is a literal written from that contract, never taken from the module's output.

Deliberately not covered:
- Reading the records and committing the file, which neither module does.
- The task run's own section and append, which `test_run_summary.py` covers.
"""

import dataclasses
from pathlib import Path

import pytest
from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    SkippedTarget,
)
from devscene_flow_host.records.machine_paths import machine_needles

from devscene_run_report.records.blocked_causes import BlockedTest
from devscene_run_report.records.phase_ledger import (
    GatesPassed,
    HeadlessSkipped,
    LedgerOutcome,
    NotEnabled,
    SeededSkipped,
    Unreadable,
    Unresolved,
)
from devscene_run_report.records.review_round_phases import (
    NoFindings,
    NothingAdded,
    ReviewRoundPhases,
    UiTestPlanUnchanged,
    UiTestPlanUpdated,
)
from devscene_run_report.records.review_round_review import ReviewRoundReview, UnitAssumptions
from devscene_run_report.records.task_run_phases import (
    FindingsFixed,
    NotCommitted,
    NotWritten,
    NoUiTestPlan,
    QaPassed,
    StatisticsWritten,
    Written,
)
from devscene_run_report.records.task_run_review import Delivery, DispatchAdditions, Disposition
from devscene_run_report.render.review_round import render_review_round_section, round_heading
from devscene_run_report.render.run_summary import append_section

_BRANCH = "feat_x"
_STATE_DIR = "harness-runs"

_PHASES = ReviewRoundPhases(
    outcome=LedgerOutcome(ready=True, unresolved=()),
    fixes=FindingsFixed(fixed=3, total=4),
    ui_test_plan=UiTestPlanUpdated(6),
    qa=QaPassed(round=2, fixed=1, blocked=()),
    run_gates=GatesPassed(round=2, fixes=1, typecheck_run=True),
    docs=DocsTargets(written=1, skipped=(), open=0),
    statistics=StatisticsWritten(success_rate="75%", path="harness-runs/statistics/feat_x/s.md"),
    observations=Written(count=2, path="harness-runs/observations/feat_x.md"),
    digest=Written(count=1, path="harness-runs/digests/feat_x.md"),
)
_REVIEW = ReviewRoundReview(
    assumptions=(
        UnitAssumptions(unit="Finding 2", lines=("used 45", "kept the name")),
        UnitAssumptions(unit="Gate round 1, Finding 1", lines=("no cache",)),
    ),
    dispositions=(
        Disposition(unit_label="Finding 4", cause="tool-layer guard refused"),
        Disposition(unit_label="Item 1", cause="waits on phase D"),
    ),
    reviewer_observations=(
        "harness-runs/r/item_1/review_0.md",
        "harness-runs/r/item_2/review_1.md",
    ),
    dispatch_additions=DispatchAdditions(count=2, path="harness-runs/dispatch_additions/feat_x.md"),
    delivery=Delivery(ahead=9, base="main", unpushed=3),
)

_FULL = """\
## User-review round 2

**Outcome:** ready for review — 9 commit(s) on feat_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Phases

- **Fixes:** 3 of 4 fix(es) done
- **UI-test plan:** updated for this round's fixes, 6 test(s) in the plan
- **QA:** passed on round 2, with 1 finding(s) fixed across the rounds
- **Run gates:** passed on round 2, covering type check and tests, with 1 test fix(es) landed across the rounds
- **Docs:** 1 document(s) written
- **Branch statistics:** `75%` (post-user-review), written to harness-runs/statistics/feat_x/s.md
- **Improvement observations:** 2 observation(s) logged → harness-runs/observations/feat_x.md
- **Clarification digest:** 1 clarification(s) digested → harness-runs/digests/feat_x.md

### To check in your review

**Assumptions:**
- Finding 2: used 45
- Finding 2: kept the name
- Gate round 1, Finding 1: no cache

**Dispositioned units:**
- Finding 4 — tool-layer guard refused
- Item 1 — waits on phase D

**Should Fix and Nice to Have observations from reviewers:**
- harness-runs/r/item_1/review_0.md
- harness-runs/r/item_2/review_1.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/feat_x.md

### Owed before branch merge

- **Dispositioned units to settle:** Finding 4, Item 1
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_ALL_UNREADABLE = """\
## User-review round 2

**Outcome:** could not be read — c1; could not be read — c14

### Phases

- **Fixes:** could not be read — c2
- **UI-test plan:** could not be read — c3
- **QA:** could not be read — c4
- **Run gates:** could not be read — c5
- **Docs:** could not be read — c6
- **Branch statistics:** could not be read — c7
- **Improvement observations:** could not be read — c8
- **Clarification digest:** could not be read — c9

### To check in your review

**Assumptions:**
- could not be read — c10

**Dispositioned units:**
- could not be read — c11

**Should Fix and Nice to Have observations from reviewers:**
- could not be read — c12

📌 Dispatch additions: could not be read — c13

### Owed before branch merge

- **Dispositioned units to settle:** could not be read — c11
- **Unpushed commits:** could not be read — c14
"""

_SEEDED = (
    "skipped — seeded [-] at ledger creation "
    "(authority: harness-runs/flow_progress/feat_x_progress.md)"
)
_NOTHING_ADDED = (
    "none added in this round — there was nothing to add, or the step failed and its cause is in "
    "the run log"
)


def _render(
    phases: ReviewRoundPhases = _PHASES, review: ReviewRoundReview = _REVIEW, number: int = 2
) -> str:
    return render_review_round_section(number, phases, review, branch=_BRANCH, state_dir=_STATE_DIR)


def _value(section: str, prefix: str) -> str:
    return next(line for line in section.split("\n") if line.startswith(prefix)).removeprefix(
        prefix
    )


def _phase(label: str, **change: object) -> str:
    phases = dataclasses.replace(_PHASES, **change)  # type: ignore[arg-type]
    return _value(_render(phases=phases), f"- **{label}:** ")


def _outcome(phases: ReviewRoundPhases = _PHASES, review: ReviewRoundReview = _REVIEW) -> str:
    return _value(_render(phases, review), "**Outcome:** ")


def _block(section: str, heading: str) -> str:
    """The lines after `heading` up to the next `### ` heading or the end."""
    lines = section.split("\n")
    start = lines.index(heading) + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith("### ")),
        len(lines),
    )
    return "\n".join(lines[start:end]).strip("\n")


def test_the_whole_section_renders_as_the_contract_fixes_it() -> None:
    assert _render() == _FULL


def test_the_heading_carries_the_round_as_a_plain_decimal() -> None:
    assert round_heading(1) == "## User-review round 1"
    assert _render(number=10).split("\n")[0] == "## User-review round 10"


def test_the_outcome_forms() -> None:
    open_ledger = dataclasses.replace(
        _PHASES, outcome=LedgerOutcome(ready=False, unresolved=(("R1", "QA"), ("R2", "Run gates")))
    )
    assert _outcome(phases=open_ledger) == (
        "not complete — unresolved ledger entries: R1 (QA), R2 (Run gates); 9 commit(s) on feat_x "
        "ahead of main, 3 not on the remote (measured before this file's own commit)"
    )
    no_remote = dataclasses.replace(_REVIEW, delivery=Delivery(ahead=9, base="main", unpushed=None))
    assert _outcome(review=no_remote) == (
        "ready for review — 9 commit(s) on feat_x ahead of main, none known to be on the remote "
        "(no origin/feat_x) (measured before this file's own commit)"
    )


def test_the_fixes_forms() -> None:
    assert _phase("Fixes", fixes=NoFindings()) == "none — the round's fix plan lists no finding"
    assert _phase("Fixes", fixes=FindingsFixed(0, 1)) == "0 of 1 fix(es) done"
    assert _phase("Fixes", fixes=Unresolved(("A",))) == (
        "not resolved — ledger entries A still [ ]"
    )
    assert _phase("Fixes", fixes=SeededSkipped()) == _SEEDED


def test_the_ui_test_plan_forms() -> None:
    assert _phase("UI-test plan", ui_test_plan=UiTestPlanUnchanged(5)) == (
        "nothing to add for this round's fixes, 5 test(s) in the plan"
    )
    assert _phase("UI-test plan", ui_test_plan=NoUiTestPlan()) == (
        "no plan — the branch renders no UI"
    )
    assert _phase("UI-test plan", ui_test_plan=NotEnabled("qa")) == (
        "not enabled (authority: phases.qa is false on the phases: line the round's ledger "
        "recorded)"
    )
    assert _phase("UI-test plan", ui_test_plan=Unresolved(("A", "B"))) == (
        "not resolved — ledger entries A, B still [ ]"
    )


def test_the_qa_forms() -> None:
    assert _phase("QA", qa=NoUiTestPlan()) == (
        "skipped — nothing to run: the branch renders no UI, so it has no UI-test plan"
    )
    assert _phase("QA", qa=HeadlessSkipped()) == (
        "skipped — this round was launched headless by the watcher, locally or on GitHub Actions, "
        "and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line "
        "the round's ledger recorded)"
    )
    assert _phase("QA", qa=NotEnabled("qa")) == (
        "not enabled (authority: phases.qa is false on the phases: line the round's ledger "
        "recorded)"
    )
    assert _phase("QA", qa=SeededSkipped()) == _SEEDED
    assert _phase("QA", qa=QaPassed(0, 0, ())) == (
        "already complete (every UI test was already [x])"
    )
    blocked = (
        BlockedTest(2, "no test account is configured"),
        BlockedTest(4, Unreadable("o.md: not UTF-8 text")),
        BlockedTest(6, None),
    )
    assert _phase("QA", qa=QaPassed(1, 0, blocked)) == (
        "passed on round 1, with 0 finding(s) fixed across the rounds; 3 test(s) blocked — "
        "Test 2 — no test account is configured, Test 4 — could not be read — o.md: not UTF-8 "
        "text, Test 6 — cause not recorded in any artifact; it is in the run log"
    )


def test_the_run_gates_forms() -> None:
    no_typecheck = GatesPassed(round=1, fixes=0, typecheck_run=False)
    assert _phase("Run gates", run_gates=no_typecheck) == (
        "passed on round 1, covering tests; type check not run (`commands.typecheck` is "
        "`<none>`), with 0 test fix(es) landed across the rounds"
    )
    assert _phase("Run gates", run_gates=SeededSkipped()) == _SEEDED


def test_the_docs_forms() -> None:
    assert _phase("Docs", docs=NoDocsTargetList()) == (
        "no documents written — the branch holds no docs target list for this round; the cause "
        "is in the run log"
    )
    assert _phase("Docs", docs=NothingToDocument("no product-code changes")) == (
        "nothing to write — no product-code changes"
    )
    skipped = (SkippedTarget("setup", "commit refused"),)
    assert _phase("Docs", docs=DocsTargets(written=0, skipped=skipped, open=2)) == (
        "0 document(s) written; 1 target(s) skipped — setup — commit refused; 2 target(s) left open"
    )
    assert _phase("Docs", docs=NotEnabled("docs")) == (
        "not enabled (authority: phases.docs is false on the phases: line the round's ledger "
        "recorded)"
    )


def test_the_statistics_forms() -> None:
    assert _phase("Branch statistics", statistics=NotWritten("disk full")) == (
        "no branch statistics were written for this round — disk full"
    )
    assert _phase("Branch statistics", statistics=NotWritten(None)) == (
        "no branch statistics were written for this round — no artifact records the cause; it is "
        "in the run log"
    )
    assert _phase("Branch statistics", statistics=SeededSkipped()) == _SEEDED


def test_the_observations_and_digest_forms() -> None:
    not_committed = NotCommitted("harness-runs/f.md")
    not_committed_text = (
        "written to harness-runs/f.md but not committed — no artifact records the cause; it is in "
        "the run log"
    )
    assert _phase("Improvement observations", observations=NothingAdded()) == _NOTHING_ADDED
    assert _phase("Clarification digest", digest=NothingAdded()) == _NOTHING_ADDED
    assert _phase("Improvement observations", observations=not_committed) == not_committed_text
    assert _phase("Clarification digest", digest=not_committed) == not_committed_text
    assert _phase("Improvement observations", observations=SeededSkipped()) == _SEEDED


def test_every_field_unreadable_at_once_leaves_the_section_whole() -> None:
    phases = ReviewRoundPhases(
        outcome=Unreadable("c1"),
        fixes=Unreadable("c2"),
        ui_test_plan=Unreadable("c3"),
        qa=Unreadable("c4"),
        run_gates=Unreadable("c5"),
        docs=Unreadable("c6"),
        statistics=Unreadable("c7"),
        observations=Unreadable("c8"),
        digest=Unreadable("c9"),
    )
    review = ReviewRoundReview(
        assumptions=Unreadable("c10"),
        dispositions=Unreadable("c11"),
        reviewer_observations=Unreadable("c12"),
        dispatch_additions=Unreadable("c13"),
        delivery=Unreadable("c14"),
    )
    assert _render(phases, review) == _ALL_UNREADABLE


def test_the_empty_review_and_owed_forms() -> None:
    empty = ReviewRoundReview(
        assumptions=(),
        dispositions=(),
        reviewer_observations=(),
        dispatch_additions=DispatchAdditions(count=0, path=None),
        delivery=Delivery(ahead=4, base="main", unpushed=0),
    )
    section = _render(review=empty)
    assert _block(section, "### To check in your review") == (
        "**Assumptions:**\n- none\n\n**Dispositioned units:**\n- none\n\n"
        "**Should Fix and Nice to Have observations from reviewers:**\n- none\n\n"
        "📌 Dispatch additions: none"
    )
    assert _block(section, "### Owed before branch merge") == (
        "- **Dispositioned units to settle:** none\n- **Unpushed commits:** none"
    )
    no_remote = dataclasses.replace(empty, delivery=Delivery(ahead=4, base="main", unpushed=None))
    assert _block(_render(review=no_remote), "### Owed before branch merge") == (
        "- **Dispositioned units to settle:** none\n"
        "- **Unpushed commits:** no push recorded for `feat_x` — all 4 are local"
    )


def test_the_qa_owed_line_is_added_only_for_a_headless_skip() -> None:
    headless = _render(phases=dataclasses.replace(_PHASES, qa=HeadlessSkipped()))
    assert _block(headless, "### Owed before branch merge") == (
        "- **QA:** run /devscene:branch-qa-test feat_x from a terminal session before merging.\n"
        "- **Dispositioned units to settle:** Finding 4, Item 1\n"
        "- **Unpushed commits:** 3 not on the remote"
    )
    for qa in (
        NoUiTestPlan(),
        SeededSkipped(),
        NotEnabled("qa"),
        QaPassed(1, 0, ()),
        Unresolved(("E",)),
        Unreadable("x"),
    ):
        section = _render(phases=dataclasses.replace(_PHASES, qa=qa))
        assert "/devscene:branch-qa-test" not in section


def test_a_value_with_a_newline_a_placeholder_or_a_heading_stays_one_plain_line() -> None:
    hostile = "a {outcome}\n## User-review round 1\nb"
    flat = "a {outcome} ## User-review round 1 b"
    phases = dataclasses.replace(_PHASES, statistics=NotWritten(hostile), fixes=Unreadable(hostile))
    review = dataclasses.replace(
        _REVIEW,
        assumptions=(UnitAssumptions(unit="Finding 2", lines=(hostile,)),),
        dispositions=(Disposition(unit_label="Finding 4", cause=hostile),),
        reviewer_observations=(hostile,),
    )
    section = _render(phases, review)
    lines = section.split("\n")
    assert f"- **Fixes:** could not be read — {flat}" in lines
    assert (
        f"- **Branch statistics:** no branch statistics were written for this round — {flat}"
        in lines
    )
    assert f"- Finding 2: {flat}" in lines
    assert f"- Finding 4 — {flat}" in lines
    assert f"- {flat}" in lines
    assert [line for line in lines if line.startswith("## ")] == ["## User-review round 2"]


def _summary(root: Path) -> Path:
    return root / "harness-runs" / "run_summaries" / "feat_x.md"


def _plant(root: Path, held: bytes) -> None:
    _summary(root).parent.mkdir(parents=True)
    _summary(root).write_bytes(held)


@pytest.mark.parametrize(
    "held",
    [
        "# Run summary — feat_x\n\n## Task run\n\n- built it\n",
        "# Run summary — feat_x\n\n## Task run\n\n- built it\n\n## User-review round 1\n\n- one\n",
    ],
    ids=["after-the-task-run", "after-round-1"],
)
def test_the_section_is_appended_after_the_earlier_ones(tmp_path: Path, held: str) -> None:
    _plant(tmp_path, held.encode("utf-8"))
    result = append_section(tmp_path, _STATE_DIR, _BRANCH, "## User-review round 2", _FULL, ())
    assert result.status == "written"
    assert result.section == _FULL
    assert _summary(tmp_path).read_bytes() == held.encode("utf-8") + b"\n" + _FULL.encode("utf-8")


def test_a_new_file_opens_with_the_header_line(tmp_path: Path) -> None:
    result = append_section(tmp_path, _STATE_DIR, _BRANCH, "## User-review round 2", _FULL, ())
    assert result.status == "written"
    assert _summary(tmp_path).read_text(encoding="utf-8") == "# Run summary — feat_x\n\n" + _FULL


def test_a_second_append_changes_nothing_and_returns_the_held_section(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Task run\n\n- built it\n")
    append_section(tmp_path, _STATE_DIR, _BRANCH, "## User-review round 2", _FULL, ())
    after_first = _summary(tmp_path).read_bytes()
    second = append_section(
        tmp_path,
        _STATE_DIR,
        _BRANCH,
        "## User-review round 2",
        "## User-review round 2\n\nother\n",
        (),
    )
    assert second.status == "unchanged"
    assert second.section == _FULL
    assert _summary(tmp_path).read_bytes() == after_first


def test_round_1_is_appended_to_a_file_holding_round_10(tmp_path: Path) -> None:
    held = b"## User-review round 10\n\n- ten\n"
    _plant(tmp_path, held)
    section = "## User-review round 1\n\n- one\n"
    result = append_section(tmp_path, _STATE_DIR, _BRANCH, "## User-review round 1", section, ())
    assert result.status == "written"
    assert _summary(tmp_path).read_bytes() == held + b"\n" + section.encode("utf-8")


def test_no_machine_path_reaches_the_file(tmp_path: Path) -> None:
    repo = tmp_path / "copies" / "repo"
    home = tmp_path / "users" / "someone"
    needles = machine_needles(
        worktree=str(repo), main_repo=str(repo), home=str(home), log=lambda _line: None
    )
    phases = dataclasses.replace(
        _PHASES, fixes=Unreadable(f"{repo}/harness-runs/plan.md: not committed")
    )
    append_section(
        repo, _STATE_DIR, _BRANCH, "## User-review round 2", _render(phases=phases), needles
    )
    written = _summary(repo).read_text(encoding="utf-8")
    assert "- **Fixes:** could not be read — harness-runs/plan.md: not committed\n" in written
    assert str(tmp_path) not in written
    assert str(tmp_path.resolve()) not in written
