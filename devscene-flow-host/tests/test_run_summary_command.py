"""The rule this file exists to enforce: `devscene-run-summary write <branch>` appends the task-run
section once, keeping any earlier section's bytes as a prefix, renders each staleness state a drive
or a `report` left in the run reports record, and survives an unreadable source; `report` refuses a
path outside `<stateDir>/scratch/`, an unknown agent and a malformed return with exit `1`, one
`run-summary: ` stderr line and no stdout; and no committed summary or record carries the fixture's
root or `HOME`. These cases are the branch's acceptance.

Cases (a) and (e) commit through the shipped `cli/templates/scripts/commit-on-branch.sh` and its
`lib/`, copied under the fixture's `scriptsDir` so the fixture is the wrapper's main checkout, as
`cli/test/commit-on-branch-unit.test.mjs` plants them. Cases (c) and (d) drive `devscene-run-driver`
in `observed_run.py`'s run, then call this command in its run copy. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Each fact form's wording: `tests/test_run_summary.py`.
- How the readers read their sources: `tests/test_task_run_phases.py`,
  `tests/test_task_run_review.py` and `tests/test_run_reports.py`.
- The wrapper's own stage sets and refusals: the `cli` suite's.
"""

import io
import json
import os
import shutil
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.commands.run_summary import main
from drive_scripts import CLEAN_REVIEW_INDEX
from observed_run import Answer, ObservedRun, writes_plan
from round_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "harness-runs"
_SUMMARY: Final = "harness-runs/run_summaries/feat_x.md"
_RECORD: Final = "harness-runs/run_summaries/feat_x_reports.json"
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_TEMPLATE_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_HANDS_OFF_E: Final = Answer(0, "consumed:\nnext: E\n", "")
_STALE_RULE: Final = "stale-rule: .claude/context/cli.md names a retired script"
_UNDESCRIBED: Final = "undescribed-layer: graphscene/ has no conventions document"
_CODE_INDEX: Final = "harness-runs/code_reviews/feat_x_code_review.md"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_CONFIG: Final = {
    "version": 1,
    "defaultBranch": "main",
    "protectedBranches": ["main"],
    "stateDir": _STATE,
    "scriptsDir": "scripts",
    "githooksDir": "githooks",
    "layers": [{"name": "general", "path": ".", "conventions": "c.md"}],
}
_IDS: Final = "P0 P1 P2 P3 A A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f E G Dd Ds Do Dc D".split()
_SKIPPED: Final = frozenset({"A1.5g", "A1.5f", "E", "Dd"})
_LEDGER: Final = (
    "# Flow progress — feat_x   (engine: task)\n\n"
    "## Run mode\n"
    "- phases: parity=false, qa=false, docs=false   (from devscene.config.json)\n"
    "- remote-skipped: none   (from the launch prompt)\n\n"
    "## Implementation\n"
    + "".join(f"- [{'-' if id_ in _SKIPPED else 'x'}] {id_}. Entry {id_}\n" for id_ in _IDS)
)
_STORY: Final = (
    "# Story\n\n## Context\n\nNothing to set up.\n\n"
    f"{_HEADING}\n\n"
    "1. [x] **Task 1** — Add a _(points: 3)_\n"
    "2. [x] **Task 2** — Add b _(points: 2)_\n"
)
_COMPLETED_RUN: Final[Mapping[str, str]] = {
    "harness-runs/flow_progress/feat_x_progress.md": _LEDGER,
    "harness-runs/story_plans/feat_x_story_plan.md": _STORY,
    "harness-runs/task_plans/feat_x/task_1_plan.md": "# Task 1\n\n- **Assumption:** kept it\n",
    "harness-runs/architecture_branch_reviews/feat_x_arch_review.md": CLEAN_REVIEW_INDEX,
    _CODE_INDEX: (
        f"# Review\n\n{_HEADING}\n\n1. [x] **Finding 1** — Fix it\n2. [ ] **Finding 2** — Later\n"
    ),
    "harness-runs/skeptic_reviews/feat_x_skeptic_review.md": CLEAN_REVIEW_INDEX,
    "harness-runs/review_plan_reviews/feat_x/review_1.md": "verdict: PASS\n",
    "harness-runs/branch_statistics/feat_x/statistics.md": (
        "# Branch statistics\n\n## Summary\n\n- `success_rate`: **`80%`** — headline metric.\n"
    ),
}
_PLAN_WRITER_NOT_REPORTED: Final = (
    "  - plan writer: not reported (no plan writer return reached the record)\n"
)
_SECTION: Final = (
    "## Task run\n"
    "\n"
    "**Outcome:** ready for review — 1 commit(s) on feat_x ahead of main, none known to be on the "
    "remote (no origin/feat_x) (measured before this file's own commit)\n"
    "\n"
    "### Phases\n"
    "\n"
    "- **Tasks:** 2 of 2 done (5 of 5 story points)\n"
    "- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: "
    "line the run's ledger recorded)\n"
    "- **Architecture review:** passed clean (no findings)\n"
    "- **Branch review:** converged on attempt 1\n"
    "- **Review fixes:** 1 of 2 findings fixed\n"
    "- **Skeptic review:** passed clean (no findings)\n"
    "- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger "
    "recorded)\n"
    "- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed "
    "across the rounds\n"
    "- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger "
    "recorded)\n"
    "- **Branch statistics:** `80%` (pre-user-review), written to "
    "harness-runs/branch_statistics/feat_x/statistics.md\n"
    "- **Improvement observations:** nothing to write\n"
    "- **Clarification digest:** nothing to write\n"
    "\n"
    "### To check in your review\n"
    "\n"
    "**Assumptions:**\n"
    "- Task 1: kept it\n"
    "\n"
    "**Dispositioned units:**\n"
    "- none\n"
    "\n"
    "📌 Dispatch additions: none\n"
    "\n"
    "### Owed before branch merge\n"
    "\n"
    "- **Manual setup:** none\n"
    "- **Dispositioned units to settle:** none\n"
    "- **Unpushed commits:** no push recorded for `feat_x` — all 1 are local\n"
    "\n"
    "### Owed after branch merge\n"
    "\n"
    "- **Corpus staleness:**\n" + _PLAN_WRITER_NOT_REPORTED
)


@dataclass(frozen=True)
class _Result:
    status: int
    stdout: str
    stderr: str


def _call(root: Path, *argv: str) -> _Result:
    out, err = io.StringIO(), io.StringIO()
    status = main(list(argv), stdout=out, stderr=err, cwd=root)
    return _Result(status, out.getvalue(), err.getvalue())


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, files: Mapping[str, str], message: str) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", message)


def _repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, run: Mapping[str, str]) -> Path:
    """A main checkout carrying the shipped commit wrapper, on `feat_x` with `run` in one commit."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DEVSCENE_MAIN_REPO", raising=False)
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "user.name", "Harness Fixture")
    _write(root, "devscene.config.json", json.dumps(_CONFIG) + "\n")
    _write(root, "githooks/README", "hooks\n")
    scripts = root / "scripts"
    scripts.mkdir()
    shutil.copy2(_TEMPLATE_SCRIPTS / "commit-on-branch.sh", scripts / "commit-on-branch.sh")
    shutil.copytree(_TEMPLATE_SCRIPTS / "lib", scripts / "lib")
    git(root, "add", "--", "devscene.config.json", "githooks", "scripts")
    git(root, "commit", "-q", "-m", "fixture: seed")
    git(root, "config", "core.hooksPath", "githooks")
    git(root, "checkout", "-q", "-b", _BRANCH)
    _commit(root, run, "chore: Plant the completed run")
    return root


def _commit_artifact(root: Path, kind: str) -> int:
    wrapper = root / "scripts" / "commit-on-branch.sh"
    command = ["bash", str(wrapper), "--repo", str(root), "--artifact", kind]
    return subprocess.run(command, capture_output=True, check=False).returncode


def _owed_after(stdout: str) -> str:
    return stdout.partition("### Owed after branch merge\n\n")[2]


def _assert_refused(result: _Result) -> None:
    assert result.status == 1
    assert result.stdout == ""
    assert result.stderr.startswith("run-summary: ")
    assert result.stderr.count("\n") == 1 and result.stderr.endswith("\n")


# --- (a) write and commit ------------------------------------------------------------------------


def test_write_appends_once_and_the_wrapper_commits_it_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repo(tmp_path, monkeypatch, _COMPLETED_RUN)
    first = _call(root, "write", _BRANCH)
    assert first == _Result(0, f"written: {_SUMMARY}\n{_SECTION}", "")

    tip = git(root, "rev-parse", "HEAD").strip()
    assert _commit_artifact(root, "run-summary") == 0
    assert git(root, "rev-parse", "HEAD~1").strip() == tip
    assert git(root, "log", "-1", "--format=%s").strip() == _SUMMARY_SUBJECT
    committed = git(root, "show", f"HEAD:{_SUMMARY}")
    assert committed == f"# Run summary — feat_x\n\n{_SECTION}"
    assert committed.split("\n").count("## Task run") == 1

    held = (root / _SUMMARY).read_bytes()
    second = _call(root, "write", _BRANCH)
    assert second == _Result(0, f"unchanged: {_SUMMARY}\n{_SECTION}", "")
    assert _commit_artifact(root, "run-summary") == 3
    assert (root / _SUMMARY).read_bytes() == held
    assert git(root, "rev-parse", "HEAD~1").strip() == tip


# --- (b) existing sections kept ------------------------------------------------------------------


def test_an_existing_section_stays_an_exact_prefix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    earlier = "# Run summary — feat_x\n\n## Planning run\n\nKept as written.\n"
    root = _repo(tmp_path, monkeypatch, {**_COMPLETED_RUN, _SUMMARY: earlier})
    result = _call(root, "write", _BRANCH)
    assert result.status == 0
    assert (root / _SUMMARY).read_text(encoding="utf-8") == f"{earlier}\n{_SECTION}"


# --- (c) staleness after a driver drive -----------------------------------------------------------


def _drive_and_write(monkeypatch: pytest.MonkeyPatch, run: ObservedRun) -> _Result:
    run.land_clean_reviews()
    assert run.drive() == _HANDS_OFF_E, run.log()
    monkeypatch.setenv("DEVSCENE_MAIN_REPO", str(run.main))
    return _call(run.worktree, "write", _BRANCH)


def test_a_planning_drives_two_entries_are_listed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"task-plan-writer": [writes_plan(stale=[_STALE_RULE, _UNDESCRIBED])]},
        qa_open=True,
        commits_run_reports=True,
    )
    result = _drive_and_write(monkeypatch, run)
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == (
        "- **Corpus staleness:**\n"
        f"  - plan writer: {_STALE_RULE}\n"
        f"  - plan writer: {_UNDESCRIBED}\n"
    )


def test_a_planning_drive_whose_writer_omits_the_field_reports_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"task-plan-writer": [writes_plan()]},
        qa_open=True,
        commits_run_reports=True,
    )
    result = _drive_and_write(monkeypatch, run)
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == (
        "- **Corpus staleness:**\n  - plan writer: none reported (the plan writer returned none)\n"
    )


def _branch_review(staleness: list[str]) -> dict[str, object]:
    document: dict[str, object] = {
        "outcome": "returned",
        "index_path": _CODE_INDEX,
        "findings_dir": "harness-runs/code_reviews/feat_x_code_review/",
        "finding_count": 0,
    }
    if staleness:
        document["corpus_staleness"] = staleness
    return {"return": document, "writes": {_CODE_INDEX: CLEAN_REVIEW_INDEX}}


def _reviewed_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, staleness: list[str]
) -> tuple[ObservedRun, _Result]:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"branch-reviewer": [_branch_review(staleness)]},
        planned=True,
        qa_open=True,
        commits_run_reports=True,
    )
    run.land_clean_reviews()
    run.reopen("Bg", "Bm", "C")
    assert run.drive() == _HANDS_OFF_E, run.log()
    monkeypatch.setenv("DEVSCENE_MAIN_REPO", str(run.main))
    return run, _call(run.worktree, "write", _BRANCH)


def test_a_drive_with_no_plan_writer_return_reports_it_not_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, result = _reviewed_run(tmp_path, monkeypatch, [])
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == "- **Corpus staleness:**\n" + _PLAN_WRITER_NOT_REPORTED


# --- (d) reviewer staleness ----------------------------------------------------------------------


def test_reviewer_entries_from_a_drive_and_from_report_are_listed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, result = _reviewed_run(tmp_path, monkeypatch, [_STALE_RULE])
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == (
        "- **Corpus staleness:**\n"
        + _PLAN_WRITER_NOT_REPORTED
        + f"  - branch-reviewer: {_STALE_RULE}\n"
    )

    _write(
        run.worktree,
        "harness-runs/scratch/skeptic.json",
        json.dumps({"outcome": "FAIL", "corpus_staleness": [_UNDESCRIBED]}),
    )
    reported = _call(
        run.worktree, "report", _BRANCH, "skeptic-reviewer", "harness-runs/scratch/skeptic.json"
    )
    assert reported == _Result(0, "recorded: skeptic-reviewer 1\n", "")
    (run.worktree / _SUMMARY).unlink()
    rewritten = _call(run.worktree, "write", _BRANCH)
    assert rewritten.status == 0, rewritten.stderr
    assert _owed_after(rewritten.stdout) == (
        "- **Corpus staleness:**\n"
        + _PLAN_WRITER_NOT_REPORTED
        + f"  - branch-reviewer: {_STALE_RULE}\n"
        + f"  - skeptic-reviewer: {_UNDESCRIBED}\n"
    )


# --- (e) refusals and sources --------------------------------------------------------------------


def test_a_missing_story_index_is_written_as_unreadable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = {
        rel: text
        for rel, text in _COMPLETED_RUN.items()
        if rel != "harness-runs/story_plans/feat_x_story_plan.md"
    }
    root = _repo(tmp_path, monkeypatch, run)
    result = _call(root, "write", _BRANCH)
    assert result.status == 0, result.stderr
    assert result.stdout.startswith(f"written: {_SUMMARY}\n")
    assert (
        "- **Tasks:** could not be read — the readiness index "
        "'harness-runs/story_plans/feat_x_story_plan.md' does not exist\n"
    ) in result.stdout


@pytest.mark.parametrize(
    ("argv", "return_object"),
    [
        pytest.param(
            ("skeptic-reviewer", "harness-runs/notes/skeptic.json"),
            {"outcome": "FAIL"},
            id="outside-scratch",
        ),
        pytest.param(
            ("skeptic-reviewer", "harness-runs/scratch/../notes/skeptic.json"),
            {"outcome": "FAIL"},
            id="resolves-outside-scratch",
        ),
        pytest.param(
            ("docs-writer", "harness-runs/scratch/skeptic.json"),
            {"outcome": "FAIL"},
            id="unknown-agent",
        ),
        pytest.param(
            ("skeptic-reviewer", "harness-runs/scratch/skeptic.json"),
            {"outcome": "FAIL", "corpus_staleness": [7]},
            id="number-entry",
        ),
    ],
)
def test_report_refuses(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    argv: tuple[str, str],
    return_object: Mapping[str, object],
) -> None:
    root = _repo(tmp_path, monkeypatch, _COMPLETED_RUN)
    for rel in ("harness-runs/notes/skeptic.json", "harness-runs/scratch/skeptic.json"):
        _write(root, rel, json.dumps(return_object))
    _assert_refused(_call(root, "report", _BRANCH, *argv))
    assert not (root / _RECORD).exists()


def test_no_machine_path_reaches_the_committed_summary_or_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = {
        rel: text
        for rel, text in _COMPLETED_RUN.items()
        if rel != "harness-runs/story_plans/feat_x_story_plan.md"
    }
    root = _repo(tmp_path, monkeypatch, run)
    home = os.environ["HOME"]
    staleness = [f"stale-rule: {root}/docs/a.md is gone", f"stale-rule: {home}/notes.md is read"]
    _write(
        root,
        "harness-runs/scratch/skeptic.json",
        json.dumps({"outcome": "FAIL", "corpus_staleness": staleness}),
    )
    reported = _call(
        root, "report", _BRANCH, "skeptic-reviewer", "harness-runs/scratch/skeptic.json"
    )
    assert reported == _Result(0, "recorded: skeptic-reviewer 2\n", "")
    assert _call(root, "write", _BRANCH).status == 0
    assert _commit_artifact(root, "run-reports") == 0
    assert _commit_artifact(root, "run-summary") == 0

    needles = {str(root), str(root.resolve()), home, str(Path(home).resolve())}
    for rel in (_SUMMARY, _RECORD):
        text = git(root, "show", f"HEAD:{rel}")
        assert [needle for needle in needles if needle in text] == [], text
    assert "  - skeptic-reviewer: stale-rule: docs/a.md is gone\n" in git(
        root, "show", f"HEAD:{_SUMMARY}"
    )
