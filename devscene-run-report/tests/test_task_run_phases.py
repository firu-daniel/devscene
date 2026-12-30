"""The rule this file exists to enforce: `read_task_run_phases` reads each phase of a task run into
one form, from the flow-progress ledger first — an open entry is `Unresolved`, all-`[-]` entries are
a skip explained by the recorded `- phases:` and `- remote-skipped:` lines — and otherwise from the
phase's artifact; the outcome reads every ledger entry but the run-complete entry `D`; one
unreadable source makes only its own field `Unreadable`, and a missing ledger makes every field
`Unreadable` with the ledger's message.

Every ledger is `devscene-flow-host`'s `host/ledger_templates/task.md` copied with its marks
filled; every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's
`git` configuration shut out; every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- An `OSError` launching `git`: no portable way to remove `git` from a test's `PATH` while the
  fixtures still need it.
"""

import os
from collections.abc import Mapping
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
    read_task_run_phases,
)
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "state"

# `devscene-flow-host`'s `host/ledger_templates/task.md`, line for line, with its branch and two
# run-mode placeholders left as format fields.
_TEMPLATE: Final = """# Flow progress — {branch}   (engine: task)

## Run mode
- phases: {phases}   (from devscene.config.json, read at this write; an unset flag is false)
- remote-skipped: {remote}   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)
- graph-hash: sha256:0000000000000000000000000000000000000000000000000000000000000000

## Planning
- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)
- [ ] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)
- [ ] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui
- [ ] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)

## Implementation
- [ ] A.      Tasks implemented (story-index readiness all [x])
- [ ] A1.5g.  Branch parity review resolved (index committed, with or without findings)
- [ ] A1.5f.  Parity findings fixed (findings index all [x], or listing none)
- [ ] A2g.    Branch architecture review resolved (index committed, with or without findings)
- [ ] A2f.    Architecture findings fixed (findings index all [x], or listing none)
- [ ] Bg.     Branch review generated & committed
- [ ] Bm.     Review-plan meta-review PASS (B.2)
- [ ] C.      Code-review findings fixed
- [ ] C2g.    Skeptic review resolved (index committed, with or without findings)
- [ ] C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)
- [ ] C2f.    Skeptic findings fixed (findings index all [x], or listing none)
- [ ] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] G.      Run gates passed (the Run gates wrapper printed pass: test passed, typecheck passed or not run for <none>)
- [ ] Dd.     Docs phase resolved (docs committed, nothing to write, or failed with the cause logged)
- [ ] Ds.     Branch statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] Do.     Improvement observations resolved (committed & pushed, none to write, or failed with the cause logged)
- [ ] Dc.     Clarification digest resolved (committed & pushed, nothing to digest, or failed with the cause logged)
- [ ] D.      Run complete (completion check passed; the Done summary follows)
"""  # noqa: E501

_ALL_ON: Final = "parity=true, qa=true, docs=true"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_CLEAN_INDEX: Final = f"# Review\n\n{_HEADING}\n\nNo findings.\n"
_ARCH_INDEX: Final = "state/architecture_branch_reviews/feat_x_arch_review.md"
_UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_QA_INDEX: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
_DOCS_TARGETS: Final = "state/docs_catalog/feat_x_doc_targets.md"
_DOCS_TASK_SECTION: Final = (
    "# Documentation targets — feat_x\n\n## Survey — task\n"
    "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
)
# Two lists as the run driver commits them; `devscene-flow-host`'s `tests/test_docs_target_list.py`
# holds the driver's builders to the same texts.
_DRIVER_TARGETS_LIST: Final = """\
# Documentation targets — feat_docs

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [ ] `index` · update · docs/INDEX.md
  - reason: the index lists every document
  - hints:
"""
_DRIVER_NONE_LIST: Final = """\
# Documentation targets — feat_docs

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: none
- reason: no product-code changes
"""
# The entry texts are `devscene-flow-host`'s `host/docs_target_edits.py`'s and its
# `host/docs_document_commits.py` → `COMMIT_REFUSED_CAUSE`'s.
_DRIVER_WORKED_LIST: Final = """\
# Documentation targets — feat_docs

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [x] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [-] `setup` · update · docs/setup.md
  - reason: a flag was renamed
  - hints:
  - cause: commit refused — the branch moved
- [ ] `flags` · update · docs/flags.md
  - reason: reported as missed by the review of guide
  - hints:
- [-] `limits` · update · none
  - reason: reported as missed by the review of guide
  - hints:
  - cause: no single document named limits
- [x] `index` · update · docs/INDEX.md
  - reason: documents written in this section
  - hints:
"""
# A task run that took over the three targets a user-review round left open.
_DRIVER_TAKEN_OVER_LIST: Final = """\
# Documentation targets — feat_docs

## Survey — user_review round 1
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
- [x] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
  - cause: moved to task
- [-] `setup` · update · docs/setup.md
  - reason: a flag was renamed
  - hints:
  - cause: moved to task
- [-] `flags` · update · docs/flags.md
  - reason: a new flag
  - hints:
  - cause: moved to task

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [x] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [-] `setup` · update · docs/setup.md
  - reason: a flag was renamed
  - hints:
  - cause: commit refused — the branch moved
- [ ] `flags` · update · docs/flags.md
  - reason: a new flag
  - hints:
"""
_PASS: Final = "verdict: PASS\n"
_FAIL: Final = "verdict: FAIL\n## Must Fix\n1. **f**\n   **Class:** c\n   **Failure:** x\n"
_STATISTICS: Final = (
    "# Branch statistics\n\n## Summary\n\n"
    "- `success_rate`: **`54.5%`** — headline metric.\n"
    "- `story_points_total`: `55` — denominator.\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _config(typecheck: str | None = None) -> HarnessConfig:
    return HarnessConfig(
        state_dir=_STATE,
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=typecheck,
    )


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, message: str, files: Mapping[str, str]) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "--allow-empty", "-m", message)


def _qa_index(marks: str) -> str:
    """A test round's merged index with one finding per character of `marks`, `x` or a space."""
    entries = "".join(
        f"{number}. [{mark}] **Finding {number}** — t _(layer: cli)_\n"
        for number, mark in enumerate(marks, start=1)
    )
    return f"# QA\n\n{_HEADING}\n\n{entries}"


def _repo(
    root: Path,
    marks: Mapping[str, str] | None = None,
    *,
    phases: str = _ALL_ON,
    remote: str = "none",
    branch: str = _BRANCH,
) -> None:
    """A repository on `branch` with the ledger planted, every entry `[x]` unless `marks` says
    otherwise."""
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n"})
    git(root, "checkout", "-q", "-b", branch)
    lines = []
    for line in _TEMPLATE.format(branch=branch, phases=phases, remote=remote).split("\n"):
        if line.startswith("- [ ] "):
            entry = line[len("- [ ] ") :].split()[0].removesuffix(".")
            line = f"- [{(marks or {}).get(entry, 'x')}] " + line[len("- [ ] ") :]
        lines.append(line)
    _write(root, f"{_STATE}/flow_progress/{branch}_progress.md", "\n".join(lines))


def _read(root: Path, typecheck: str | None = None, *, branch: str = _BRANCH) -> TaskRunPhases:
    return read_task_run_phases(root, _config(typecheck), branch)


def test_parity_seeded_off_by_the_recorded_phases_is_not_enabled(tmp_path: Path) -> None:
    _repo(tmp_path, {"A1.5g": "-", "A1.5f": "-"}, phases="parity=false, qa=true, docs=true")
    assert _read(tmp_path).parity == NotEnabled("parity")


def test_parity_skipped_with_the_phase_on_is_seeded_skipped(tmp_path: Path) -> None:
    _repo(tmp_path, {"A1.5g": "-", "A1.5f": "-"})
    assert _read(tmp_path).parity == SeededSkipped()


def test_qa_remote_skipped_with_the_phase_on_is_headless_skipped(tmp_path: Path) -> None:
    _repo(tmp_path, {"E": "-"}, remote="qa")
    assert _read(tmp_path).qa == HeadlessSkipped()


def test_qa_off_in_the_recorded_phases_is_not_enabled(tmp_path: Path) -> None:
    _repo(tmp_path, {"E": "-"}, phases="parity=true, qa=false, docs=true", remote="qa")
    assert _read(tmp_path).qa == NotEnabled("qa")


def test_qa_skipped_with_neither_line_explaining_it_is_seeded_skipped(tmp_path: Path) -> None:
    _repo(tmp_path, {"E": "-"})
    assert _read(tmp_path).qa == SeededSkipped()


def test_qa_done_with_no_ui_test_index_has_no_ui_test_plan(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _read(tmp_path).qa == NoUiTestPlan()


def test_qa_passed_counts_rounds_fixes_and_the_blocked_tests(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(
        tmp_path,
        "state/ui_test_plans/feat_x_ui_test_plan.md",
        f"# UI tests\n\n{_HEADING}\n\n"
        "1. [x] **Test 1** — Opens\n"
        "2. [ ] **Test 2** — Saves\n"
        "3. [x] **Test 3** — Closes\n"
        "4. [ ] **Test 5** — Shares\n",
    )
    _commit(tmp_path, "fix: QA finding 1 — a", {_QA_INDEX: _qa_index("x  ")})
    _commit(tmp_path, "fix: QA finding 2 — b", {_QA_INDEX: _qa_index("xx ")})
    _write(tmp_path, "state/qa_reviews/feat_x_qa_review_2/qa_review_0_t1.md", "pass\n")
    _commit(
        tmp_path,
        "fix: QA finding 1 — after a gap",
        {"state/qa_reviews/feat_x_qa_review_4/qa_review_0.md": _qa_index("x")},
    )
    assert _read(tmp_path).qa == QaPassed(
        round=2, fixed=2, blocked=(BlockedTest(2, None), BlockedTest(5, None))
    )


def test_a_blocked_test_carries_the_cause_its_newest_merged_index_lists(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _UI_INDEX, f"{_HEADING}\n1. [ ] **Test 5** — Shares\n")
    context = "## Context\n\nRound: 0 passed, 1 failed, 1 blocked. Blocked: Test 5 — {cause}\n\n"
    second = _QA_INDEX.replace("_qa_review/", "_qa_review_2/")
    _commit(
        tmp_path,
        "chore: QA rounds",
        {
            _QA_INDEX: context.format(cause="an older cause") + _qa_index("x"),
            second: context.format(cause="no test account is configured") + _qa_index("x"),
        },
    )
    assert _read(tmp_path).qa == QaPassed(
        round=2, fixed=0, blocked=(BlockedTest(5, "no test account is configured"),)
    )


def test_a_blocked_test_carries_the_cause_the_observations_give(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _UI_INDEX, f"{_HEADING}\n1. [ ] **Test 5** — Shares\n")
    observations = "## UI test 5 was blocked\n- **evidence:** the page asks for a code\n"
    _commit(
        tmp_path,
        "chore: observations",
        {"state/improvement_observations/feat_x.md": observations},
    )
    assert _read(tmp_path).qa == QaPassed(
        round=0, fixed=0, blocked=(BlockedTest(5, "the page asks for a code"),)
    )


def test_qa_counts_only_the_findings_the_run_fixed(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _UI_INDEX, f"{_HEADING}\n1. [x] **Test 1** — Opens\n")
    _commit(tmp_path, "fix: QA finding 1 — a", {_QA_INDEX: _qa_index("x  ")})
    _commit(
        tmp_path,
        "fix: QA finding 2 — b\n\nrecord disposition of Finding 2 — guard refused",
        {_QA_INDEX: _qa_index("xx ")},
    )
    _commit(
        tmp_path,
        "fix: QA finding 3 — c\n\nmark Finding 3 done — index",
        {_QA_INDEX: _qa_index("xxx")},
    )
    assert _read(tmp_path).qa == QaPassed(round=1, fixed=1, blocked=())


def test_an_unreadable_round_index_makes_qa_unreadable(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _UI_INDEX, f"{_HEADING}\n1. [x] **Test 1** — Opens\n")
    _commit(tmp_path, "fix: QA finding 1 — a", {_QA_INDEX: "# QA\n"})
    phases = _read(tmp_path)
    assert phases.qa == Unreadable(f"{tmp_path / _QA_INDEX}: no '{_HEADING}' section")
    assert phases.outcome == LedgerOutcome(ready=True, unresolved=())


def test_qa_passed_with_every_ui_test_done_blocks_none(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(
        tmp_path,
        "state/ui_test_plans/feat_x_ui_test_plan.md",
        f"{_HEADING}\n1. [x] **Test 1** — Opens\n2. [x] **Test 2** — Saves\n",
    )
    assert _read(tmp_path).qa == QaPassed(round=0, fixed=0, blocked=())


def test_a_committed_review_index_with_no_entry_passed_clean(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "review", {_ARCH_INDEX: _CLEAN_INDEX})
    assert _read(tmp_path).architecture == PassedClean()


def test_a_committed_review_index_with_entries_counts_the_fixed_ones(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "review",
        {
            _ARCH_INDEX: (
                f"{_HEADING}\n"
                "1. [x] **Finding 1** — a _(layer: cli)_\n"
                "2. [ ] **Finding 2** — b _(layer: cli)_\n"
                "3. [x] **Finding 3** — c _(layer: cli)_\n"
            )
        },
    )
    assert _read(tmp_path).architecture == FindingsFixed(fixed=2, total=3)


def test_an_untracked_review_index_is_unreadable(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, "state/code_reviews/feat_x_code_review.md", _CLEAN_INDEX)
    assert _read(tmp_path).review_fixes == Unreadable(
        f"{tmp_path / 'state/code_reviews/feat_x_code_review.md'}: not committed"
    )


def test_an_open_entry_among_a_phases_entries_is_unresolved(tmp_path: Path) -> None:
    _repo(tmp_path, {"C2m": " ", "C2f": " "})
    assert _read(tmp_path).skeptic == Unresolved(("C2m", "C2f"))


def test_the_branch_review_converges_on_the_first_file_with_no_must_fix(tmp_path: Path) -> None:
    _repo(tmp_path)
    folder = "state/review_plan_reviews/feat_x"
    _write(tmp_path, f"{folder}/review_0.md", _FAIL)
    _write(tmp_path, f"{folder}/review_1.md", "verdict: PASS\n```\n## Must Fix\n```\n")
    _write(tmp_path, f"{folder}/review_10.md", _FAIL)
    _write(tmp_path, f"{folder}/notes.md", _FAIL)
    assert _read(tmp_path).branch_review == Converged(2)


def test_a_branch_review_with_no_passing_file_has_not_converged(tmp_path: Path) -> None:
    _repo(tmp_path)
    folder = "state/review_plan_reviews/feat_x"
    _write(tmp_path, f"{folder}/review_0.md", _FAIL)
    _write(tmp_path, f"{folder}/review_1.md", _FAIL)
    assert _read(tmp_path).branch_review == NotConverged(2)


@pytest.mark.parametrize(("typecheck", "run"), [("<none>", False), ("make typecheck", True)])
def test_the_gates_passed_on_the_round_after_the_complete_indices(
    tmp_path: Path, typecheck: str, run: bool
) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "test fix plan",
        {
            "state/test_fix_plans/feat_x_task_round_1.md": (
                f"{_HEADING}\nMark each [x] when fixed.\n"
                "1. [x] **Finding 1** — a _(layer: cli)_\n"
                "2. [x] **Finding 2** — b _(layer: cli)_\n"
            )
        },
    )
    _write(
        tmp_path,
        "state/test_fix_plans/feat_x_task_round_2.md",
        f"{_HEADING}\n1. [x] **Finding 1** — untracked\n",
    )
    assert _read(tmp_path, typecheck).run_gates == GatesPassed(round=2, fixes=2, typecheck_run=run)


def test_each_committed_best_effort_file_is_written_with_its_count(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "feat: artifacts",
        {
            "state/improvement_observations/feat_x.md": (
                "# Run driver — 2026-12-15T00:00:00Z\n\n## One\n- **category:** convention\n\n"
                "## Two\n- **category:** convention\n# Task run (Phase D)\n"
            ),
            "state/clarification_digests/feat_x.md": (
                "# Digest\n\n## question_1\nq\n\n## question_2\nq\n\n## Other\n"
            ),
        },
    )
    phases = _read(tmp_path)
    assert phases.observations == Written(count=2, path="state/improvement_observations/feat_x.md")
    assert phases.digest == Written(count=2, path="state/clarification_digests/feat_x.md")


def test_an_absent_best_effort_file_is_nothing_to_write(tmp_path: Path) -> None:
    _repo(tmp_path)
    phases = _read(tmp_path)
    assert phases.observations == NothingToWrite()
    assert phases.digest == NothingToWrite()


def test_an_untracked_best_effort_file_is_not_committed(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, "state/improvement_observations/feat_x.md", "## One\n")
    _write(tmp_path, "state/clarification_digests/feat_x.md", "## question_1\n")
    phases = _read(tmp_path)
    assert phases.observations == NotCommitted("state/improvement_observations/feat_x.md")
    assert phases.digest == NotCommitted("state/clarification_digests/feat_x.md")


def test_docs_done_with_a_committed_list_reads_its_targets(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "docs: new X",
        {
            _DOCS_TARGETS: (
                f"{_DOCS_TASK_SECTION}- result: targets\n"
                "- [x] `x` · new · docs/x.md\n  - reason: r\n  - hints:\n"
                "- [-] `y` · update · docs/y.md\n  - reason: r\n  - hints:\n  - cause: refused\n"
            )
        },
    )
    assert _read(tmp_path).docs == DocsTargets(
        written=1, skipped=(SkippedTarget("y", "refused"),), open=0
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            _DRIVER_TARGETS_LIST, DocsTargets(written=0, skipped=(), open=2), id="targets"
        ),
        pytest.param(_DRIVER_NONE_LIST, NothingToDocument("no product-code changes"), id="nothing"),
        pytest.param(
            _DRIVER_WORKED_LIST,
            DocsTargets(
                written=2,
                skipped=(
                    SkippedTarget("setup", "commit refused — the branch moved"),
                    SkippedTarget("limits", "no single document named limits"),
                ),
                open=1,
            ),
            id="worked-through",
        ),
        pytest.param(
            _DRIVER_TAKEN_OVER_LIST,
            DocsTargets(
                written=2,
                skipped=(SkippedTarget("setup", "commit refused — the branch moved"),),
                open=1,
            ),
            id="taken-over",
        ),
    ],
)
def test_a_list_the_driver_committed_reads_as_a_terminal_sessions_does(
    tmp_path: Path, text: str, expected: DocsTargets | NothingToDocument
) -> None:
    _repo(tmp_path, branch="feat_docs")
    _commit(tmp_path, "chore: targets", {"state/docs_catalog/feat_docs_doc_targets.md": text})
    assert _read(tmp_path, branch="feat_docs").docs == expected


def test_docs_commits_with_no_list_are_no_docs_target_list(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: describe x", {"docs/x.md": "x\n"})
    assert _read(tmp_path).docs == NoDocsTargetList()


def test_docs_skipped_by_the_ledger_never_reads_the_list(tmp_path: Path) -> None:
    _repo(tmp_path, {"Dd": "-"}, phases="parity=true, qa=true, docs=false")
    _commit(tmp_path, "targets", {_DOCS_TARGETS: f"{_DOCS_TASK_SECTION}- result: some\n"})
    assert _read(tmp_path).docs == NotEnabled("docs")


def test_a_malformed_target_list_blanks_only_the_docs(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "artifacts",
        {
            _DOCS_TARGETS: f"{_DOCS_TASK_SECTION}- result: some\n",
            _ARCH_INDEX: _CLEAN_INDEX,
        },
    )
    phases = _read(tmp_path)
    assert phases.docs == Unreadable(
        f"{tmp_path / _DOCS_TARGETS}: unknown result 'some' under '## Survey — task'"
    )
    assert phases.architecture == PassedClean()
    assert phases.outcome == LedgerOutcome(ready=True, unresolved=())
    assert phases.observations == NothingToWrite()
    assert phases.statistics == NotWritten(None)


def test_tracked_statistics_carry_their_success_rate(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "statistics", {"state/branch_statistics/feat_x/statistics.md": _STATISTICS})
    assert _read(tmp_path).statistics == StatisticsWritten(
        success_rate="54.5%", path="state/branch_statistics/feat_x/statistics.md"
    )


def test_untracked_statistics_are_not_written_with_no_cause(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, "state/branch_statistics/feat_x/statistics.md", _STATISTICS)
    assert _read(tmp_path).statistics == NotWritten(None)


def test_the_tasks_count_entries_and_points(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(
        tmp_path,
        "state/story_plans/feat_x_story_plan.md",
        f"# Story\n\n{_HEADING}\n\n"
        "1. [x] **Task 1** — a _(layer: cli)_ _(points: 5)_\n"
        "2. [x] **Task 2** — b _(layer: cli)_ _(points: 3)_\n"
        "3. [ ] **Task 3** — c _(layer: cli)_ _(points: 2)_\n"
        "4. [x] **Task 4** — d _(layer: cli)_\n",
    )
    assert _read(tmp_path).tasks == TasksDone(done=3, total=4, done_points=8, total_points=10)


def test_the_outcome_names_each_open_entry(tmp_path: Path) -> None:
    _repo(tmp_path, {"G": " "})
    phases = _read(tmp_path)
    assert phases.outcome == LedgerOutcome(
        ready=False,
        unresolved=(
            (
                "G",
                "Run gates passed (the Run gates wrapper printed pass: test passed, typecheck "
                "passed or not run for <none>)",
            ),
        ),
    )
    assert phases.run_gates == Unresolved(("G",))


def test_the_run_complete_entry_alone_open_is_ready(tmp_path: Path) -> None:
    _repo(tmp_path, {"D": " "})
    assert _read(tmp_path).outcome == LedgerOutcome(ready=True, unresolved=())


def test_the_outcome_leaves_the_open_run_complete_entry_out(tmp_path: Path) -> None:
    _repo(tmp_path, {"G": " ", "D": " "})
    assert _read(tmp_path).outcome == LedgerOutcome(
        ready=False,
        unresolved=(
            (
                "G",
                "Run gates passed (the Run gates wrapper printed pass: test passed, typecheck "
                "passed or not run for <none>)",
            ),
        ),
    )


def test_a_ledger_of_done_and_skipped_entries_is_ready(tmp_path: Path) -> None:
    _repo(tmp_path, {"E": "-", "Dd": "-"})
    assert _read(tmp_path).outcome == LedgerOutcome(ready=True, unresolved=())


def test_an_unreadable_story_index_blanks_only_the_tasks(tmp_path: Path) -> None:
    _repo(tmp_path)
    story = tmp_path / "state/story_plans/feat_x_story_plan.md"
    story.mkdir(parents=True)
    _commit(tmp_path, "review", {_ARCH_INDEX: _CLEAN_INDEX})
    phases = _read(tmp_path)
    assert phases.tasks == Unreadable(f"[Errno 21] Is a directory: '{story}'")
    assert phases.architecture == PassedClean()
    assert phases.outcome == LedgerOutcome(ready=True, unresolved=())
    assert phases.qa == NoUiTestPlan()


def test_a_missing_ledger_makes_every_field_unreadable(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "dev")
    missing = Unreadable(
        f"the flow-progress ledger '{tmp_path / 'state/flow_progress/feat_x_progress.md'}' "
        "does not exist"
    )
    assert _read(tmp_path) == TaskRunPhases(
        outcome=missing,
        tasks=missing,
        parity=missing,
        architecture=missing,
        branch_review=missing,
        review_fixes=missing,
        skeptic=missing,
        qa=missing,
        run_gates=missing,
        docs=missing,
        statistics=missing,
        observations=missing,
        digest=missing,
    )
