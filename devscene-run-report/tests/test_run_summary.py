"""The rule this file exists to enforce: `render/run_summary.py` → `render_task_run_section`
renders every fact form as the task plan's section contract words it, a missing fact as
`could not be read — <cause>` with the section still whole, and a value carrying a newline, `{`
or `$` as one line of plain text; `append_task_run_section` appends the section once, keeping the
file's bytes as an exact prefix, and writes no machine path.

Every expected text is a literal written from that contract, never taken from the module's output.

Deliberately not covered:
- Committing the file and reading the records, which the module does not do.
- The path rewriting itself, which `devscene-flow-host`'s `tests/test_machine_paths.py` covers:
  one planted root and one home path show it is applied.
"""

import dataclasses
from pathlib import Path
from types import MappingProxyType

from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    SkippedTarget,
)
from devscene_flow_host.records.machine_paths import machine_needles
from devscene_flow_host.records.run_reports import (
    NoneReported,
    NotReported,
    Reported,
    RunReports,
)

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
from devscene_run_report.records.task_run_phases import (
    Converged,
    FindingsFixed,
    NotCommitted,
    NotConverged,
    NothingToWrite,
    NotWritten,
    NoUiTestPlan,
    PassedClean,
    QaPassed,
    StatisticsWritten,
    TaskRunPhases,
    TasksDone,
    Written,
)
from devscene_run_report.records.task_run_review import (
    Delivery,
    DispatchAdditions,
    Disposition,
    TaskAssumptions,
    TaskRunReview,
)
from devscene_run_report.render.run_summary import (
    append_task_run_section,
    render_task_run_section,
)

_BRANCH = "feat_x"
_STATE_DIR = "harness-runs"
_REVIEWERS = MappingProxyType(
    {"branch-reviewer": ("stale-rule a.md",), "skeptic-reviewer": ("undescribed-layer b/",)}
)

_BLOCKED = (
    BlockedTest(2, "no test account is configured"),
    BlockedTest(5, Unreadable("o.md: not UTF-8 text")),
    BlockedTest(7, None),
)

_PHASES = TaskRunPhases(
    outcome=LedgerOutcome(ready=True, unresolved=()),
    tasks=TasksDone(done=3, total=3, done_points=8, total_points=8),
    parity=NotEnabled("parity"),
    architecture=PassedClean(),
    branch_review=Converged(2),
    review_fixes=FindingsFixed(fixed=4, total=5),
    skeptic=FindingsFixed(fixed=1, total=2),
    qa=NoUiTestPlan(),
    run_gates=GatesPassed(round=2, fixes=3, typecheck_run=True),
    docs=DocsTargets(written=2, skipped=(), open=0),
    statistics=StatisticsWritten(success_rate="80%", path="harness-runs/statistics/feat_x/s.md"),
    observations=Written(count=4, path="harness-runs/observations/feat_x.md"),
    digest=NothingToWrite(),
)
_REVIEW = TaskRunReview(
    assumptions=(
        TaskAssumptions(task=2, lines=("used 45", "kept the name")),
        TaskAssumptions(task=5, lines=("no cache",)),
    ),
    dispositions=(Disposition(unit_label="Task 3", cause="tool-layer guard refused"),),
    dispatch_additions=DispatchAdditions(count=2, path="harness-runs/dispatch_additions/feat_x.md"),
    manual_setup=("Create the bucket",),
    delivery=Delivery(ahead=7, base="main", unpushed=2),
)
_REPORTS = RunReports(plan_writer=Reported(("stale-rule c.md owes x",)), reviewers=_REVIEWERS)

_FULL = """\
## Task run

**Outcome:** ready for review — 7 commit(s) on feat_x ahead of main, 2 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 3 of 3 done (8 of 8 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** passed clean (no findings)
- **Branch review:** converged on attempt 2
- **Review fixes:** 4 of 5 findings fixed
- **Skeptic review:** 1 of 2 net-new findings fixed
- **QA:** skipped (no UI-test plan for this branch)
- **Run gates:** passed on round 2, covering type check and tests, with 3 test fix(es) landed across the rounds
- **Docs:** 2 document(s) written
- **Branch statistics:** `80%` (pre-user-review), written to harness-runs/statistics/feat_x/s.md
- **Improvement observations:** 4 observation(s) logged → harness-runs/observations/feat_x.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: used 45
- Task 2: kept the name
- Task 5: no cache

**Dispositioned units:**
- Task 3 — tool-layer guard refused

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/feat_x.md

### Owed before branch merge

- **Manual setup:**
  - Create the bucket
- **Dispositioned units to settle:** Task 3
- **Unpushed commits:** 2 not on the remote

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule c.md owes x
  - branch-reviewer: stale-rule a.md
  - skeptic-reviewer: undescribed-layer b/
"""  # noqa: E501


def _render(
    phases: TaskRunPhases = _PHASES,
    review: TaskRunReview = _REVIEW,
    reports: RunReports | Unreadable = _REPORTS,
) -> str:
    return render_task_run_section(phases, review, reports, branch=_BRANCH, state_dir=_STATE_DIR)


def _phase(label: str, **change: object) -> str:
    section = _render(phases=dataclasses.replace(_PHASES, **change))  # type: ignore[arg-type]
    prefix = f"- **{label}:** "
    return next(line for line in section.split("\n") if line.startswith(prefix)).removeprefix(
        prefix
    )


def _outcome(phases: TaskRunPhases = _PHASES, review: TaskRunReview = _REVIEW) -> str:
    prefix = "**Outcome:** "
    section = _render(phases, review)
    return next(line for line in section.split("\n") if line.startswith(prefix)).removeprefix(
        prefix
    )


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


def test_the_outcome_forms() -> None:
    no_remote = dataclasses.replace(_REVIEW, delivery=Delivery(ahead=7, base="main", unpushed=None))
    assert _outcome(review=no_remote) == (
        "ready for review — 7 commit(s) on feat_x ahead of main, none known to be on the remote "
        "(no origin/feat_x) (measured before this file's own commit)"
    )
    open_ledger = dataclasses.replace(
        _PHASES, outcome=LedgerOutcome(ready=False, unresolved=(("E", "QA"), ("G", "Run gates")))
    )
    assert _outcome(phases=open_ledger) == (
        "not complete — unresolved ledger entries: E (QA), G (Run gates); 7 commit(s) on feat_x "
        "ahead of main, 2 not on the remote (measured before this file's own commit)"
    )
    unreadable_ledger = dataclasses.replace(_PHASES, outcome=Unreadable("ledger: gone"))
    assert _outcome(phases=unreadable_ledger) == (
        "could not be read — ledger: gone; 7 commit(s) on feat_x ahead of main, 2 not on the "
        "remote (measured before this file's own commit)"
    )
    unreadable_delivery = dataclasses.replace(_REVIEW, delivery=Unreadable("git: exited 128"))
    assert _outcome(review=unreadable_delivery) == (
        "ready for review — could not be read — git: exited 128"
    )


def test_the_skip_and_unresolved_forms() -> None:
    assert _phase("Architecture review", architecture=SeededSkipped()) == (
        "skipped — seeded [-] at ledger creation "
        "(authority: harness-runs/flow_progress/feat_x_progress.md)"
    )
    assert _phase("QA", qa=HeadlessSkipped()) == (
        "skipped — this run was launched headless by the watcher, locally or on GitHub Actions, "
        "and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` "
        "line the run's ledger recorded)"
    )
    assert _phase("Docs", docs=NotEnabled("docs")) == (
        "not enabled (authority: phases.docs is false on the phases: line the run's ledger "
        "recorded)"
    )
    assert _phase("Tasks", tasks=Unresolved(("A", "B"))) == (
        "not resolved — ledger entries A, B still [ ]"
    )


def test_the_branch_review_and_run_gates_forms() -> None:
    assert _phase("Branch review", branch_review=NotConverged(3)) == (
        "did not converge — no passing meta-review among 3"
    )
    no_typecheck = GatesPassed(round=1, fixes=0, typecheck_run=False)
    assert _phase("Run gates", run_gates=no_typecheck) == (
        "passed on round 1, covering tests; type check not run (`commands.typecheck` is "
        "`<none>`), with 0 test fix(es) landed across the rounds"
    )


def test_the_qa_passed_forms() -> None:
    assert _phase("QA", qa=QaPassed(0, 0, ())) == (
        "already complete (every UI test was already [x])"
    )
    assert _phase("QA", qa=QaPassed(1, 0, ())) == (
        "passed on round 1, with 0 finding(s) fixed across the rounds"
    )
    assert _phase("QA", qa=QaPassed(1, 0, _BLOCKED)) == (
        "passed on round 1, with 0 finding(s) fixed across the rounds; 3 test(s) blocked — "
        "Test 2 — no test account is configured, Test 5 — could not be read — o.md: not UTF-8 "
        "text, Test 7 — cause not recorded in any artifact; it is in the run log"
    )
    assert _phase("QA", qa=QaPassed(1, 0, (BlockedTest(5, "no test account\nis {set}"),))) == (
        "passed on round 1, with 0 finding(s) fixed across the rounds; 1 test(s) blocked — "
        "Test 5 — no test account is {set}"
    )
    assert _phase("QA", qa=QaPassed(0, 0, (BlockedTest(4, None),))) == (
        "already complete (every UI test was already [x]); 1 test(s) blocked — Test 4 — cause "
        "not recorded in any artifact; it is in the run log"
    )


def test_the_best_effort_forms() -> None:
    assert _phase("Clarification digest", digest=Written(3, "harness-runs/d/feat_x.md")) == (
        "3 clarification(s) digested → harness-runs/d/feat_x.md"
    )
    assert _phase("Improvement observations", observations=NothingToWrite()) == "nothing to write"
    assert _phase("Improvement observations", observations=NotCommitted("harness-runs/o.md")) == (
        "written to harness-runs/o.md but not committed — no artifact records the cause; it is "
        "in the run log"
    )
    assert _phase("Clarification digest", digest=NotCommitted("harness-runs/d.md")) == (
        "written to harness-runs/d.md but not committed — no artifact records the cause; it is "
        "in the run log"
    )
    assert _phase("Branch statistics", statistics=NotWritten(None)) == (
        "no branch statistics were written — no artifact records the cause; it is in the run log"
    )
    assert _phase("Branch statistics", statistics=NotWritten("disk full")) == (
        "no branch statistics were written — disk full"
    )
    assert _phase("Business-parity review", parity=FindingsFixed(0, 1)) == "0 of 1 findings fixed"


def test_the_docs_forms() -> None:
    history = SkippedTarget("search-history", "commit refused")
    filters = SkippedTarget("search-filters", "no single document named\nsearch-filters")
    assert _phase("Docs", docs=DocsTargets(written=3, skipped=(history, filters), open=2)) == (
        "3 document(s) written; 2 target(s) skipped — search-history — commit refused, "
        "search-filters — no single document named search-filters; 2 target(s) left open"
    )
    setup = SkippedTarget("setup", "commit refused — the branch moved")
    limits = SkippedTarget("limits", "no single document named limits")
    assert _phase("Docs", docs=DocsTargets(written=2, skipped=(setup, limits), open=1)) == (
        "2 document(s) written; 2 target(s) skipped — setup — commit refused — the branch moved, "
        "limits — no single document named limits; 1 target(s) left open"
    )
    assert _phase("Docs", docs=DocsTargets(written=0, skipped=(history,), open=0)) == (
        "0 document(s) written; 1 target(s) skipped — search-history — commit refused"
    )
    assert _phase("Docs", docs=DocsTargets(written=1, skipped=(), open=1)) == (
        "1 document(s) written; 1 target(s) left open"
    )
    assert _phase("Docs", docs=NothingToDocument("no product-code\nchanges")) == (
        "nothing to write — no product-code changes"
    )
    assert _phase("Docs", docs=NoDocsTargetList()) == (
        "no target list for this run on the branch — the docs phase ended before its survey was "
        "committed; the cause is in the run log"
    )
    assert _phase("Docs", docs=Unreadable("targets.md: unknown result 'some'")) == (
        "could not be read — targets.md: unknown result 'some'"
    )


def test_an_unreadable_field_renders_its_cause_and_the_section_stays_whole() -> None:
    section = _render(phases=dataclasses.replace(_PHASES, qa=Unreadable("ui index: not UTF-8")))
    assert "- **QA:** could not be read — ui index: not UTF-8\n" in section
    restored = section.replace(
        "could not be read — ui index: not UTF-8", "skipped (no UI-test plan for this branch)"
    )
    assert restored == _FULL


def test_a_value_with_a_newline_or_template_syntax_stays_one_plain_line() -> None:
    reports = RunReports(
        plan_writer=Reported(("stale-rule {outcome} costs $HOME\nsecond line",)),
        reviewers=MappingProxyType({}),
    )
    section = _render(reports=reports)
    assert _block(section, "### Owed after branch merge") == (
        "- **Corpus staleness:**\n  - plan writer: stale-rule {outcome} costs $HOME second line"
    )


def test_the_three_staleness_states_and_an_unreadable_record() -> None:
    no_reviewers = MappingProxyType({"branch-reviewer": (), "skeptic-reviewer": ()})
    not_reported = RunReports(plan_writer=NotReported(), reviewers=no_reviewers)
    assert _block(_render(reports=not_reported), "### Owed after branch merge") == (
        "- **Corpus staleness:**\n"
        "  - plan writer: not reported (no plan writer return reached the record)"
    )
    none_reported = RunReports(plan_writer=NoneReported(), reviewers=_REVIEWERS)
    assert _block(_render(reports=none_reported), "### Owed after branch merge") == (
        "- **Corpus staleness:**\n"
        "  - plan writer: none reported (the plan writer returned none)\n"
        "  - branch-reviewer: stale-rule a.md\n"
        "  - skeptic-reviewer: undescribed-layer b/"
    )
    unreadable = _render(reports=Unreadable("r.json: not valid JSON"))
    assert _block(unreadable, "### Owed after branch merge") == (
        "- **Corpus staleness:**\n  - could not be read — r.json: not valid JSON"
    )


def test_the_qa_owed_line_is_added_only_for_a_headless_skip() -> None:
    headless = _render(phases=dataclasses.replace(_PHASES, qa=HeadlessSkipped()))
    assert _block(headless, "### Owed before branch merge") == (
        "- **Manual setup:**\n"
        "  - Create the bucket\n"
        "- **QA:** run /devscene:branch-qa-test feat_x from a terminal session before merging.\n"
        "- **Dispositioned units to settle:** Task 3\n"
        "- **Unpushed commits:** 2 not on the remote"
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
        assert "- **QA:** run" not in section


def test_the_empty_review_and_owed_forms() -> None:
    empty = TaskRunReview(
        assumptions=(),
        dispositions=(),
        dispatch_additions=DispatchAdditions(count=0, path=None),
        manual_setup=(),
        delivery=Delivery(ahead=4, base="main", unpushed=0),
    )
    section = _render(review=empty)
    assert _block(section, "### To check in your review") == (
        "**Assumptions:**\n- none\n\n**Dispositioned units:**\n- none\n\n"
        "📌 Dispatch additions: none"
    )
    assert _block(section, "### Owed before branch merge") == (
        "- **Manual setup:** none\n"
        "- **Dispositioned units to settle:** none\n"
        "- **Unpushed commits:** none"
    )
    no_remote = dataclasses.replace(empty, delivery=Delivery(ahead=4, base="main", unpushed=None))
    assert _block(_render(review=no_remote), "### Owed before branch merge").endswith(
        "- **Unpushed commits:** no push recorded for `feat_x` — all 4 are local"
    )


def _summary(root: Path) -> Path:
    return root / "harness-runs" / "run_summaries" / "feat_x.md"


def test_a_new_file_opens_with_the_header_line(tmp_path: Path) -> None:
    result = append_task_run_section(tmp_path, _STATE_DIR, _BRANCH, _FULL, ())
    assert result.status == "written"
    assert result.section == _FULL
    assert _summary(tmp_path).read_text(encoding="utf-8") == "# Run summary — feat_x\n\n" + _FULL


def test_an_existing_file_stays_an_exact_prefix(tmp_path: Path) -> None:
    held = b"# Run summary \xe2\x80\x94 feat_x\n\n## User-review round 1\n\n- fixed the button"
    _summary(tmp_path).parent.mkdir(parents=True)
    _summary(tmp_path).write_bytes(held)
    append_task_run_section(tmp_path, _STATE_DIR, _BRANCH, _FULL, ())
    assert _summary(tmp_path).read_bytes() == held + b"\n\n" + _FULL.encode("utf-8")


def test_a_second_append_changes_nothing_and_returns_the_same_section(tmp_path: Path) -> None:
    _summary(tmp_path).parent.mkdir(parents=True)
    _summary(tmp_path).write_bytes(b"## User-review round 1\n\n- one\n")
    first = append_task_run_section(tmp_path, _STATE_DIR, _BRANCH, _FULL, ())
    after_first = _summary(tmp_path).read_bytes()
    assert after_first == b"## User-review round 1\n\n- one\n\n" + _FULL.encode("utf-8")
    second = append_task_run_section(tmp_path, _STATE_DIR, _BRANCH, "## Task run\n\nother\n", ())
    assert second.status == "unchanged"
    assert second.section == first.section == _FULL
    assert _summary(tmp_path).read_bytes() == after_first


def test_a_held_section_is_returned_up_to_the_next_section(tmp_path: Path) -> None:
    _summary(tmp_path).parent.mkdir(parents=True)
    _summary(tmp_path).write_text(
        "## Task run\n\n### Phases\n\n- a\n\n## User-review round 1\n\n- b\n", encoding="utf-8"
    )
    result = append_task_run_section(tmp_path, _STATE_DIR, _BRANCH, _FULL, ())
    assert result.status == "unchanged"
    assert result.section == "## Task run\n\n### Phases\n\n- a\n\n"


def test_no_machine_path_reaches_the_file(tmp_path: Path) -> None:
    repo = tmp_path / "copies" / "repo"
    home = tmp_path / "users" / "someone"
    needles = machine_needles(
        worktree=str(repo), main_repo=str(repo), home=str(home), log=lambda _line: None
    )
    section = f"## Task run\n\n- see {repo}/harness-runs/a.md\n- and {home}/notes/b.md\n"
    result = append_task_run_section(repo, _STATE_DIR, _BRANCH, section, needles)
    written = _summary(repo).read_text(encoding="utf-8")
    assert written == (
        "# Run summary — feat_x\n\n## Task run\n\n- see harness-runs/a.md\n- and ~/notes/b.md\n"
    )
    assert result.section == "## Task run\n\n- see harness-runs/a.md\n- and ~/notes/b.md\n"
    assert str(tmp_path) not in written
    assert str(tmp_path.resolve()) not in written
