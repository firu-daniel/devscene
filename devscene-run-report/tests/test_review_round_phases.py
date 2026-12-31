"""The rule this file exists to enforce: `read_review_round_phases` reads each step of a user-review
round into one form, from the round's ledger first and then from the step's own records; no figure
of the task run or of an earlier round is counted; and one unreadable source makes only its own
field `Unreadable`.

Every case reads round 2 of a branch that also has a task run and a round 1 whose figures differ.
The ledger is `devscene-flow-host`'s `host/ledger_templates/user_review.md` copied with its marks
filled; every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's
`git` configuration shut out; every expected value is a literal written from the task plan's rules,
never taken from the output of the code under test.

Deliberately not covered:
- A source broken for the outcome alone: it reads only the ledger, which every field needs.
"""

import os
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    SkippedTarget,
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
from devscene_run_report.records.review_round_phases import (
    NoFindings,
    NothingAdded,
    ReviewRoundPhases,
    UiTestPlanUnchanged,
    UiTestPlanUpdated,
    read_review_round_phases,
    statistics_failure_cause,
)
from devscene_run_report.records.review_round_scope import RoundScope
from devscene_run_report.records.task_run_phases import (
    FindingsFixed,
    NotCommitted,
    NotWritten,
    NoUiTestPlan,
    QaPassed,
    StatisticsWritten,
    Written,
)
from repo_fixtures import git

# `devscene-flow-host`'s `host/ledger_templates/user_review.md`, line for line, with its branch
# filled and its round and run-mode placeholders left as format fields.
_TEMPLATE: Final = """# Flow progress — feat_x   (engine: user_review, round {number})

## Run mode
- phases: {phases}   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: {remote}   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)

## Fix planning
- [ ] R0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [ ] R1. Fix plan written & converged (parity + architecture gates PASS)
- [ ] R2. Fix plan + source review committed
## Fixing
- [ ] R3. All fix-plan findings implemented (fix-plan index all [x])
- [ ] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or no_ui)
- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] RG. Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] R5. Round complete (completion check passed; the Done summary follows)
"""  # noqa: E501

_ALL_ON: Final = "parity=true, qa=true, docs=true"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_UI_SUBJECT: Final = "chore: Add UI-test plan for feat_x"
_STATISTICS_SUBJECT: Final = "chore: Update branch statistics for feat_x"
_FIX_PLAN: Final = "state/user_reviews/feat_x_fix_plan_2.md"
_UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_QA: Final = "state/qa_reviews/feat_x_qa_review"
_GATES: Final = "state/test_fix_plans/feat_x_review_2_round_1.md"
_DOCS: Final = "state/docs_catalog/feat_x_doc_targets.md"
_STATISTICS: Final = "state/branch_statistics/feat_x/statistics.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_DIGEST: Final = "state/clarification_digests/feat_x.md"

_EARLIER_DOCS: Final = """# Documentation targets — feat_x

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: none
- reason: the task run changed no documented behaviour

## Survey — user_review round 1
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [x] `a` · new · docs/a.md
- [x] `b` · new · docs/b.md
"""
_SURVEY: Final = (
    f"{_EARLIER_DOCS}\n## Survey — user_review round 2\n"
    "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
)
# A list as the run driver leaves it, round 2 having taken over the target the task run left open.
# The texts are those of `devscene-flow-host`'s `host/docs_target_list.py` and
# `host/docs_target_edits.py`; the refusal is its `host/docs_document_commits.py` →
# `COMMIT_REFUSED_CAUSE`'s.
_DRIVER_ROUND_LIST: Final = """\
# Documentation targets — feat_x

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [x] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [-] `setup` · update · docs/setup.md
  - reason: a flag was renamed
  - hints:
  - cause: moved to user_review round 2

## Survey — user_review round 2
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: commit refused — the branch moved
- [ ] `setup` · update · docs/setup.md
  - reason: a flag was renamed
  - hints:
- [x] `index` · update · docs/INDEX.md
  - reason: documents written in this section
  - hints:
"""
_EARLIER_OBSERVATIONS: Final = (
    "# Run driver — 2026-12-15T00:00:00Z\n\n## One\n- **evidence:** a\n\n"
    "## The statistics writer wrote no branch statistics\n- **evidence:** an earlier failure\n"
)
_EARLIER_DIGEST: Final = "# Digest\n\n## question_1\nq\n\n## question_2\nq\n"
_FAILURE_TITLES: Final = (
    "The statistics writer wrote no branch statistics",
    "The statistics writer reported a file it did not write",
    "The statistics writer reported an update it did not make",
    "The branch statistics were written but not committed",
)

# What `_full` leaves for round 2.
_FULL: Final = ReviewRoundPhases(
    outcome=LedgerOutcome(ready=True, unresolved=()),
    fixes=FindingsFixed(fixed=2, total=3),
    ui_test_plan=UiTestPlanUpdated(tests=4),
    qa=QaPassed(round=2, fixed=1, blocked=(BlockedTest(2, "no test account is configured"),)),
    run_gates=GatesPassed(round=2, fixes=1, typecheck_run=True),
    docs=DocsTargets(written=1, skipped=(SkippedTarget("d", "refused"),), open=0),
    statistics=StatisticsWritten(success_rate="72.0%", path=_STATISTICS),
    observations=Written(count=3, path=_OBSERVATIONS),
    digest=Written(count=1, path=_DIGEST),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, message: str, files: Mapping[str, str]) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", message)


def _index(word: str, marks: str) -> str:
    """A readiness index with one entry per character of `marks`, `x` done and `.` open."""
    entries = "".join(
        f"{number}. [{'x' if mark == 'x' else ' '}] **{word} {number}** — t _(layer: cli)_\n"
        for number, mark in enumerate(marks, start=1)
    )
    return f"# Index\n\n{_HEADING}\n\n{entries}"


def _merged(marks: str, blocked: str) -> str:
    """A failed test round's merged index whose context lists `blocked`."""
    context = f"## Context\n\nRound: 0 passed, 1 failed, 1 blocked. Blocked: {blocked}\n\n"
    return context + _index("Finding", marks)


def _statistics(rate: str) -> str:
    return f"# Branch statistics\n\n## Summary\n\n- `success_rate`: **`{rate}`** — headline.\n"


def _ledger(
    number: int, marks: Mapping[str, str], *, phases: str = _ALL_ON, remote: str = "none"
) -> str:
    """Round `number`'s ledger, every entry `[x]` unless `marks` says otherwise."""
    lines = []
    for line in _TEMPLATE.format(number=number, phases=phases, remote=remote).split("\n"):
        if line.startswith("- [ ] "):
            text = line.removeprefix("- [ ] ")
            line = f"- [{marks.get(text.split('.')[0], 'x')}] {text}"
        lines.append(line)
    return "\n".join(lines)


def _started(
    root: Path,
    marks: Mapping[str, str] | None = None,
    *,
    phases: str = _ALL_ON,
    remote: str = "none",
    ui_tests: str = "xxx",
) -> None:
    """A branch with a task run and a round 1, and round 2's ledger just committed. With no
    `ui_tests` the branch has no UI-test index."""
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n"})
    git(root, "checkout", "-q", "-b", "feat_x")
    _commit(root, _LEDGER_SUBJECT, {_LEDGER: "# Flow progress — feat_x   (engine: task)\n"})
    if ui_tests:
        _commit(root, _UI_SUBJECT, {_UI_INDEX: _index("Test", ui_tests)})
    _commit(
        root,
        "chore: Add branch statistics for feat_x",
        {
            _STATISTICS: _statistics("10.0%"),
            _OBSERVATIONS: "# Run driver — 2026-12-15T00:00:00Z\n\n## One\n- **evidence:** a\n",
            _DIGEST: "# Digest\n\n## question_1\nq\n",
            f"{_QA}/qa_review_0.md": _index("Finding", "xxxxx"),
            "state/test_fix_plans/feat_x_task_round_1.md": _index("Finding", "xxxxx"),
        },
    )
    _commit(root, _LEDGER_SUBJECT, {_LEDGER: _ledger(1, {})})
    _commit(root, _UI_SUBJECT, {"state/ui_test_plans/feat_x/test_1.md": "round 1\n"})
    _commit(
        root,
        _STATISTICS_SUBJECT,
        {
            _STATISTICS: _statistics("20.0%"),
            _OBSERVATIONS: _EARLIER_OBSERVATIONS,
            _DIGEST: _EARLIER_DIGEST,
            _DOCS: _EARLIER_DOCS,
            f"{_QA}_2/qa_review_0.md": _index("Finding", "xxxx"),
            "state/user_reviews/feat_x_fix_plan.md": _index("Finding", "xxxxxx"),
            "state/test_fix_plans/feat_x_review_1_round_1.md": _index("Finding", "xxxx"),
        },
    )
    _commit(root, _LEDGER_SUBJECT, {_LEDGER: _ledger(2, marks or {}, phases=phases, remote=remote)})


def _full(root: Path) -> None:
    """Round 2 with every step having written something: what `_FULL` states."""
    _started(root)
    _commit(root, "fix: User review finding 1 — a", {_FIX_PLAN: _index("Finding", "xx.")})
    _commit(root, _UI_SUBJECT, {_UI_INDEX: _index("Test", "x.xx")})
    listed = _merged("x.", "Test 2 — no test account is configured")
    _commit(root, "fix: QA finding 1 — a", {f"{_QA}_3/qa_review_0.md": listed})
    _commit(root, "chore: QA pass", {f"{_QA}_4/qa_review_0_t1.md": "pass\n"})
    _commit(root, "fix: Test fix 1 — a", {_GATES: _index("Finding", "x")})
    _commit(
        root,
        "chore: Record docs targets for feat_x",
        {
            _DOCS: (
                f"{_SURVEY}- result: targets\n- [x] `c` · new · docs/c.md\n"
                "- [-] `d` · update · docs/d.md\n  - cause: refused\n"
            )
        },
    )
    _commit(root, _STATISTICS_SUBJECT, {_STATISTICS: _statistics("72.0%")})
    _commit(
        root,
        "chore: Log improvement observations for feat_x",
        {_OBSERVATIONS: f"{_EARLIER_OBSERVATIONS}\n## Three\n\n## Four\n\n## Five\n"},
    )
    _commit(
        root,
        "chore: Record clarification digest for feat_x",
        {_DIGEST: f"{_EARLIER_DIGEST}\n## question_3\nq\n"},
    )


def _read(root: Path, typecheck: str | None = None) -> ReviewRoundPhases:
    config = HarnessConfig(
        state_dir="state",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=typecheck,
    )
    return read_review_round_phases(RoundScope(root, config, "feat_x", 2), config)


def test_a_round_whose_every_step_wrote_something(tmp_path: Path) -> None:
    _full(tmp_path)
    assert _read(tmp_path) == _FULL


def test_a_round_that_has_done_nothing_counts_no_earlier_figure(tmp_path: Path) -> None:
    _started(tmp_path)
    assert _read(tmp_path) == ReviewRoundPhases(
        outcome=LedgerOutcome(ready=True, unresolved=()),
        fixes=Unreadable(f"{tmp_path / _FIX_PLAN}: not committed"),
        ui_test_plan=UiTestPlanUnchanged(tests=3),
        qa=QaPassed(round=0, fixed=0, blocked=()),
        run_gates=GatesPassed(round=1, fixes=0, typecheck_run=True),
        docs=NoDocsTargetList(),
        statistics=NotWritten(None),
        observations=NothingAdded(),
        digest=NothingAdded(),
    )


def test_every_open_entry_is_unresolved(tmp_path: Path) -> None:
    ids = ("R3", "RU", "R4", "RG", "R5d", "R5s", "R5o", "R5c")
    _started(tmp_path, dict.fromkeys((*ids, "R5"), " "))
    phases = _read(tmp_path)
    assert isinstance(phases.outcome, LedgerOutcome)
    assert not phases.outcome.ready
    assert tuple(entry for entry, _ in phases.outcome.unresolved) == ids
    assert phases == ReviewRoundPhases(
        outcome=phases.outcome,
        fixes=Unresolved(("R3",)),
        ui_test_plan=Unresolved(("RU",)),
        qa=Unresolved(("R4",)),
        run_gates=Unresolved(("RG",)),
        docs=Unresolved(("R5d",)),
        statistics=Unresolved(("R5s",)),
        observations=Unresolved(("R5o",)),
        digest=Unresolved(("R5c",)),
    )


def test_the_round_complete_entry_alone_open_is_ready(tmp_path: Path) -> None:
    _started(tmp_path, {"R5": " "})
    assert _read(tmp_path).outcome == LedgerOutcome(ready=True, unresolved=())


def test_steps_skipped_with_their_phase_off_are_not_enabled(tmp_path: Path) -> None:
    _started(
        tmp_path,
        {"RU": "-", "R4": "-", "R5d": "-"},
        phases="parity=true, qa=false, docs=false",
    )
    phases = _read(tmp_path)
    assert phases.ui_test_plan == NotEnabled("qa")
    assert phases.qa == NotEnabled("qa")
    assert phases.docs == NotEnabled("docs")


def test_skipped_steps_nothing_explains_are_seeded_skipped(tmp_path: Path) -> None:
    _started(tmp_path, dict.fromkeys(("R3", "RU", "R4", "RG", "R5d", "R5s", "R5o", "R5c"), "-"))
    skipped = SeededSkipped()
    assert _read(tmp_path) == ReviewRoundPhases(
        outcome=LedgerOutcome(ready=True, unresolved=()),
        fixes=skipped,
        ui_test_plan=skipped,
        qa=skipped,
        run_gates=skipped,
        docs=skipped,
        statistics=skipped,
        observations=skipped,
        digest=skipped,
    )


def test_a_fix_plan_listing_no_finding(tmp_path: Path) -> None:
    _started(tmp_path)
    _commit(tmp_path, "chore: fix plan", {_FIX_PLAN: _index("Finding", "")})
    assert _read(tmp_path).fixes == NoFindings()


def test_the_fixes_are_read_at_head(tmp_path: Path) -> None:
    _started(tmp_path)
    _commit(tmp_path, "chore: fix plan", {_FIX_PLAN: _index("Finding", "x.")})
    _write(tmp_path, _FIX_PLAN, _index("Finding", "xx"))
    assert _read(tmp_path).fixes == FindingsFixed(fixed=1, total=2)


def test_a_branch_with_no_ui_test_index_has_no_ui_test_plan(tmp_path: Path) -> None:
    _started(tmp_path, ui_tests="")
    phases = _read(tmp_path)
    assert phases.ui_test_plan == NoUiTestPlan()
    assert phases.qa == NoUiTestPlan()


def test_qa_remote_skipped_with_an_index_is_headless_skipped(tmp_path: Path) -> None:
    _started(tmp_path, {"R4": "-"}, remote="qa")
    assert _read(tmp_path).qa == HeadlessSkipped()


@pytest.mark.parametrize(
    ("mark", "phases", "remote", "expected"),
    [
        ("-", "parity=true, qa=false, docs=true", "none", NotEnabled("qa")),
        (" ", _ALL_ON, "none", Unresolved(("R4",))),
        ("-", _ALL_ON, "none", SeededSkipped()),
        ("-", _ALL_ON, "qa", NoUiTestPlan()),
    ],
)
def test_qa_with_no_index_on_disk(
    tmp_path: Path, mark: str, phases: str, remote: str, expected: object
) -> None:
    _started(tmp_path, {"R4": mark}, phases=phases, remote=remote, ui_tests="")
    assert _read(tmp_path).qa == expected


def test_qa_passed_in_its_first_round(tmp_path: Path) -> None:
    _started(tmp_path)
    _commit(
        tmp_path,
        "chore: QA pass",
        {
            f"{_QA}_3/qa_review_0_t1.md": "pass\n",
            f"{_QA}_old/qa_review_0.md": _index("Finding", "x"),
        },
    )
    assert _read(tmp_path).qa == QaPassed(round=1, fixed=0, blocked=())


def test_qa_counts_only_the_findings_the_round_fixed(tmp_path: Path) -> None:
    _started(tmp_path)
    index = f"{_QA}_3/qa_review_0.md"
    _commit(tmp_path, "fix: QA finding 1 — a", {index: _index("Finding", "x..")})
    _commit(
        tmp_path,
        "fix: QA finding 2 — b\n\nrecord disposition of Finding 2 — guard refused",
        {index: _index("Finding", "xx.")},
    )
    _commit(
        tmp_path,
        "fix: QA finding 3 — c\n\nmark Finding 3 done — index",
        {index: _index("Finding", "xxx")},
    )
    assert _read(tmp_path).qa == QaPassed(round=2, fixed=1, blocked=())


def test_qa_with_only_blocked_tests_ran_one_round(tmp_path: Path) -> None:
    _started(tmp_path, ui_tests="x.x.")
    assert _read(tmp_path).qa == QaPassed(
        round=1, fixed=0, blocked=(BlockedTest(2, None), BlockedTest(4, None))
    )


_TASK_RUN_ENTRY: Final = "## UI test 2 was blocked\n- **evidence:** the task run's\n"
_ROUND_ENTRY: Final = (
    "## UI test 2 was blocked in user-review round 2\n- **evidence:** the round's\n"
)


@pytest.mark.parametrize(
    ("files", "rounds", "cause"),
    [
        pytest.param(
            {
                f"{_QA}_9/qa_review_0.md": _merged("x", "Test 2 — round 9's"),
                f"{_QA}_10/qa_review_0.md": _merged("x", "Test 2 — round 10's"),
                _OBSERVATIONS: f"{_ROUND_ENTRY}\n{_TASK_RUN_ENTRY}",
            },
            3,
            "round 10's",
            id="its-own-newest-index",
        ),
        pytest.param(
            {_OBSERVATIONS: f"{_ROUND_ENTRY}\n{_TASK_RUN_ENTRY}"},
            1,
            "the round's",
            id="its-own-entry",
        ),
        pytest.param({_OBSERVATIONS: _TASK_RUN_ENTRY}, 1, "the task run's", id="task-run-entry"),
    ],
)
def test_a_blocked_test_carries_its_recorded_cause(
    tmp_path: Path, files: Mapping[str, str], rounds: int, cause: str
) -> None:
    _started(tmp_path, ui_tests="x.")
    _commit(tmp_path, "chore: QA", files)
    assert _read(tmp_path).qa == QaPassed(round=rounds, fixed=0, blocked=(BlockedTest(2, cause),))


def test_a_blocked_test_carries_the_cause_an_earlier_rounds_index_lists(tmp_path: Path) -> None:
    _started(tmp_path, ui_tests="x.")
    _commit(
        tmp_path,
        "chore: earlier rounds",
        {
            f"{_QA}/qa_review_0.md": _merged("x", "Test 2 — the first index's"),
            f"{_QA}_2/qa_review_0.md": _merged("x", "Test 2 — the second index's"),
            _OBSERVATIONS: _TASK_RUN_ENTRY,
        },
    )
    # A second write of round 2's ledger after another round's starts the round here.
    _commit(tmp_path, _LEDGER_SUBJECT, {_LEDGER: _ledger(1, {})})
    _commit(tmp_path, _LEDGER_SUBJECT, {_LEDGER: _ledger(2, {})})
    assert _read(tmp_path).qa == QaPassed(
        round=1, fixed=0, blocked=(BlockedTest(2, "the second index's"),)
    )


def test_unreadable_observations_leave_the_rest_of_the_qa_whole(tmp_path: Path) -> None:
    _started(tmp_path, ui_tests="x.")
    (tmp_path / _OBSERVATIONS).write_bytes(b"\xff\n")
    git(tmp_path, "commit", "-q", "-a", "-m", "chore: break")
    broken = Unreadable(f"{tmp_path / _OBSERVATIONS} at HEAD: not UTF-8 text")
    assert _read(tmp_path).qa == QaPassed(round=1, fixed=0, blocked=(BlockedTest(2, broken),))


def test_the_gates_with_no_typecheck_command(tmp_path: Path) -> None:
    _started(tmp_path)
    assert _read(tmp_path, "<none>").run_gates == GatesPassed(round=1, fixes=0, typecheck_run=False)


def test_a_docs_survey_that_found_nothing(tmp_path: Path) -> None:
    _started(tmp_path)
    _commit(tmp_path, "chore: docs", {_DOCS: f"{_SURVEY}- result: none\n- reason: only tests\n"})
    assert _read(tmp_path).docs == NothingToDocument("only tests")


def test_a_list_the_driver_wrote_counts_the_rounds_own_targets(tmp_path: Path) -> None:
    _started(tmp_path)
    _commit(tmp_path, "chore: docs", {_DOCS: _DRIVER_ROUND_LIST})
    assert _read(tmp_path).docs == DocsTargets(
        written=2,
        skipped=(SkippedTarget("panel", "commit refused — the branch moved"),),
        open=1,
    )


def test_statistics_not_written_carry_this_rounds_cause(tmp_path: Path) -> None:
    _started(tmp_path)
    _commit(
        tmp_path,
        "chore: observations",
        {
            _OBSERVATIONS: (
                f"{_EARLIER_OBSERVATIONS}\n"
                "## The branch statistics were written but not committed\n"
                "- **category:** silent-failure\n- **evidence:** the branch moved\n"
            )
        },
    )
    phases = _read(tmp_path)
    assert phases.statistics == NotWritten("the branch moved")
    assert phases.observations == Written(count=1, path=_OBSERVATIONS)


def test_files_only_the_disk_has_are_not_committed(tmp_path: Path) -> None:
    _started(tmp_path)
    git(tmp_path, "rm", "-q", "--", _OBSERVATIONS, _DIGEST)
    git(tmp_path, "commit", "-q", "-m", "chore: remove")
    assert _read(tmp_path).observations == NothingAdded()
    _write(tmp_path, _OBSERVATIONS, "## One\n")
    _write(tmp_path, _DIGEST, "## question_1\n")
    phases = _read(tmp_path)
    assert phases.observations == NotCommitted(_OBSERVATIONS)
    assert phases.digest == NotCommitted(_DIGEST)


@pytest.mark.parametrize(
    ("field", "rel", "content", "cause"),
    [
        ("fixes", _FIX_PLAN, b"# Index\n", f"{{path}}: no '{_HEADING}' section"),
        ("qa", f"{_QA}_3/qa_review_0.md", b"# QA\n", f"{{path}}: no '{_HEADING}' section"),
        ("run_gates", _GATES, b"\xff\n", "{path}: not UTF-8 text"),
        (
            "docs",
            _DOCS,
            b"## Survey \xe2\x80\x94 user_review round 2\n- result: some\n",
            "{path}: unknown result 'some' under '## Survey — user_review round 2'",
        ),
        (
            "statistics",
            _STATISTICS,
            b"# Branch statistics\n",
            "{path}: no '- `success_rate`: **`<value>`**' line under '## Summary'",
        ),
        ("observations", _OBSERVATIONS, b"\xff\n", "{path} at HEAD: not UTF-8 text"),
        ("digest", _DIGEST, b"\xff\n", "{path} at HEAD: not UTF-8 text"),
    ],
)
def test_a_broken_source_blanks_only_its_own_field(
    tmp_path: Path, field: str, rel: str, content: bytes, cause: str
) -> None:
    _full(tmp_path)
    (tmp_path / rel).write_bytes(content)
    git(tmp_path, "add", "--", rel)
    git(tmp_path, "commit", "-q", "-m", "chore: break")
    broken = Unreadable(cause.format(path=tmp_path / rel))
    assert _read(tmp_path) == replace(_FULL, **{field: broken})


def test_a_missing_ui_test_plan_entry_blanks_only_that_field(tmp_path: Path) -> None:
    _full(tmp_path)
    ledger = (tmp_path / _LEDGER).read_text(encoding="utf-8")
    _write(tmp_path, _LEDGER, ledger.replace("- [x] RU. ", "RU "))
    assert _read(tmp_path) == replace(
        _FULL, ui_test_plan=Unreadable(f"{tmp_path / _LEDGER}: no 'RU.' entry")
    )


def test_an_unreadable_ui_test_index_blanks_only_the_two_fields_it_feeds(tmp_path: Path) -> None:
    _full(tmp_path)
    _write(tmp_path, _UI_INDEX, "# UI tests\n")
    broken = Unreadable(f"{tmp_path / _UI_INDEX}: no '{_HEADING}' section")
    assert _read(tmp_path) == replace(_FULL, ui_test_plan=broken, qa=broken)


def test_a_missing_ledger_makes_every_field_unreadable(tmp_path: Path) -> None:
    _full(tmp_path)
    (tmp_path / _LEDGER).unlink()
    missing = Unreadable(f"the flow-progress ledger '{tmp_path / _LEDGER}' does not exist")
    assert _read(tmp_path) == ReviewRoundPhases(
        outcome=missing,
        fixes=missing,
        ui_test_plan=missing,
        qa=missing,
        run_gates=missing,
        docs=missing,
        statistics=missing,
        observations=missing,
        digest=missing,
    )


def test_a_round_whose_start_is_not_committed_keeps_what_needs_no_start(tmp_path: Path) -> None:
    _full(tmp_path)
    _commit(tmp_path, _LEDGER_SUBJECT, {_LEDGER: _ledger(1, {})})
    sha = git(tmp_path, "rev-parse", "--short", "HEAD").strip()
    _write(tmp_path, _LEDGER, _ledger(2, {}))
    lost = Unreadable(
        f"the newest ledger write, {sha}, is not round 2's: {_LEDGER} there is round 1's ledger"
    )
    assert _read(tmp_path) == replace(
        _FULL, ui_test_plan=lost, qa=lost, statistics=lost, observations=lost, digest=lost
    )


@pytest.mark.parametrize("title", _FAILURE_TITLES)
def test_each_failure_title_gives_its_cause(title: str) -> None:
    text = f"## Other\n- **evidence:** a\n\n## {title}\n- **evidence:** the cause\n"
    assert statistics_failure_cause(text) == "the cause"


def test_the_last_failure_entry_wins() -> None:
    text = (
        f"## {_FAILURE_TITLES[0]}\n- **evidence:** first\n\n"
        f"## {_FAILURE_TITLES[3]}\n- **evidence:** last\n\n"
        "## Other\n- **evidence:** not a failure\n"
    )
    assert statistics_failure_cause(text) == "last"


@pytest.mark.parametrize(
    "text",
    [
        "",
        "## Other\n- **evidence:** a\n",
        f"## {_FAILURE_TITLES[0]} again\n- **evidence:** a\n",
    ],
)
def test_no_failure_entry_gives_no_cause(text: str) -> None:
    assert statistics_failure_cause(text) is None
