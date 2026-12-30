"""The rule this file exists to enforce: `devscene-run-summary write <branch>` appends the task-run
section once, keeping any earlier section's bytes as a prefix, renders each staleness state a drive
or a `report` left in the run reports record, and survives an unreadable source; any other command
line, `report …` and `put-back <branch>` included, is refused with exit `1`, one `run-summary: `
stderr line and no stdout; and no committed summary carries the fixture's root or `HOME`. These
cases are the branch's acceptance.

Cases (a), (e) and the machine-path case commit through the shipped
`cli/templates/scripts/commit-on-branch.sh` and its `lib/`, copied under the fixture's `scriptsDir`
so the fixture is the wrapper's main checkout, as `cli/test/commit-on-branch-unit.test.mjs` plants
them. Cases (c) and (d) plant and commit the run reports record a drive and `report` leave, in
`devscene-flow-host/src/devscene_flow_host/records/run_reports.py`'s shape, then call this command.
Every expected value is a literal written from the task plan's rules, never taken from the output
of the code under test.

Deliberately not covered:
- Each fact form's wording: `tests/test_run_summary.py`.
- How the readers read their sources: `tests/test_task_run_phases.py` and
  `tests/test_task_run_review.py`; the reports record's reader is `devscene-flow-host`'s.
- How a drive or `report` writes the reports record: `devscene-flow-host`'s suites.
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

from devscene_run_report.commands.run_summary import main
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "harness-runs"
_SUMMARY: Final = "harness-runs/run_summaries/feat_x.md"
_RECORD: Final = "harness-runs/run_summaries/feat_x_reports.json"
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_TEMPLATE_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_STALE_RULE: Final = "stale-rule: .claude/context/cli.md names a retired script"
_UNDESCRIBED: Final = "undescribed-layer: graphscene/ has no conventions document"
_CODE_INDEX: Final = "harness-runs/code_reviews/feat_x_code_review.md"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_CLEAN_REVIEW_INDEX: Final = (
    "# Review\n"
    "\n"
    "## Context\n"
    "\n"
    "The review found nothing to fix.\n"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "No findings.\n"
)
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
    "harness-runs/architecture_branch_reviews/feat_x_arch_review.md": _CLEAN_REVIEW_INDEX,
    _CODE_INDEX: (
        f"# Review\n\n{_HEADING}\n\n1. [x] **Finding 1** — Fix it\n2. [ ] **Finding 2** — Later\n"
    ),
    "harness-runs/skeptic_reviews/feat_x_skeptic_review.md": _CLEAN_REVIEW_INDEX,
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


def _record(reports: Mapping[str, list[str]]) -> str:
    """The run reports record holding one return per agent, carrying `reports[agent]`."""
    entries = {
        agent: {"corpus_staleness": staleness, "returns": 1} for agent, staleness in reports.items()
    }
    return json.dumps({"reports": entries}) + "\n"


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


# --- (c) staleness a planning drive leaves -------------------------------------------------------


def _planted_and_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reports: Mapping[str, list[str]]
) -> tuple[Path, _Result]:
    root = _repo(tmp_path, monkeypatch, {**_COMPLETED_RUN, _RECORD: _record(reports)})
    return root, _call(root, "write", _BRANCH)


def test_a_planning_drives_two_entries_are_listed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, result = _planted_and_written(
        tmp_path, monkeypatch, {"task-plan-writer": [_STALE_RULE, _UNDESCRIBED]}
    )
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == (
        "- **Corpus staleness:**\n"
        f"  - plan writer: {_STALE_RULE}\n"
        f"  - plan writer: {_UNDESCRIBED}\n"
    )


def test_a_planning_drive_whose_writer_omits_the_field_reports_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, result = _planted_and_written(tmp_path, monkeypatch, {"task-plan-writer": []})
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == (
        "- **Corpus staleness:**\n  - plan writer: none reported (the plan writer returned none)\n"
    )


def test_a_drive_with_no_plan_writer_return_reports_it_not_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, result = _planted_and_written(tmp_path, monkeypatch, {"branch-reviewer": []})
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == "- **Corpus staleness:**\n" + _PLAN_WRITER_NOT_REPORTED


# --- (d) reviewer staleness ----------------------------------------------------------------------


def test_reviewer_entries_from_a_drive_and_from_report_are_listed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, result = _planted_and_written(tmp_path, monkeypatch, {"branch-reviewer": [_STALE_RULE]})
    assert result.status == 0, result.stderr
    assert _owed_after(result.stdout) == (
        "- **Corpus staleness:**\n"
        + _PLAN_WRITER_NOT_REPORTED
        + f"  - branch-reviewer: {_STALE_RULE}\n"
    )

    reported = {"branch-reviewer": [_STALE_RULE], "skeptic-reviewer": [_UNDESCRIBED]}
    _commit(root, {_RECORD: _record(reported)}, "chore: Plant the reported skeptic return")
    (root / _SUMMARY).unlink()
    rewritten = _call(root, "write", _BRANCH)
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
    "argv",
    [
        ("report", _BRANCH, "task-plan-writer", "harness-runs/scratch/r.json"),
        ("put-back", _BRANCH),
    ],
    ids=["report", "put-back"],
)
def test_a_verb_the_command_lacks_is_refused_with_the_usage_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, argv: tuple[str, ...]
) -> None:
    root = _repo(tmp_path, monkeypatch, _COMPLETED_RUN)
    _write(root, "harness-runs/scratch/r.json", json.dumps({"outcome": "returned"}))
    result = _call(root, *argv)
    assert result == _Result(
        1,
        "",
        "run-summary: usage: devscene-run-summary write <branch> | write-round <branch> | "
        "write-docs <branch>\n",
    )
    assert not (root / _RECORD).exists()


def test_no_machine_path_reaches_the_committed_summary(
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
    _commit(root, {_RECORD: _record({"skeptic-reviewer": staleness})}, "chore: Plant the reports")
    assert _call(root, "write", _BRANCH).status == 0
    assert _commit_artifact(root, "run-summary") == 0

    needles = {str(root), str(root.resolve()), home, str(Path(home).resolve())}
    text = git(root, "show", f"HEAD:{_SUMMARY}")
    assert [needle for needle in needles if needle in text] == [], text
    assert "  - skeptic-reviewer: stale-rule: docs/a.md is gone\n" in text
