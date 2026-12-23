"""The rule this file exists to enforce: `devscene-run-summary write-docs <branch>` appends a
finished docs catalog run's section once, below the earlier sections and holding that run's figures
alone, survives an unreadable register, and lets no machine path into the file; a run that is not
finished, or a docs phase that is not on, is a fault that leaves the disk as it was.

Every case plants one branch: registers holding another branch's lines, a task run whose docs phase
added its own, then a catalog run of three entries over three launches. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Each fact form's wording: `tests/test_docs_catalog_section.py`.
- How the facts are read, and the order of the refusals: `tests/test_docs_catalog_run.py` and
  `tests/test_docs_catalog_scope.py`.
- Committing the section: its callers', in the suites of their own layers.
"""

import io
import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from devscene_run_report.commands.run_summary import main
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "harness-runs"
_CONFIG_FILE: Final = "devscene.config.json"
_SUMMARIES: Final = f"{_STATE}/run_summaries"
_SUMMARY: Final = f"{_SUMMARIES}/feat_x.md"
_CHECKLIST: Final = f"{_STATE}/docs_catalog/feat_x_docs.md"
_REGISTER: Final = f"{_STATE}/docs_catalog/needs_review.md"
_GAPS: Final = f"{_STATE}/docs_catalog/parity_gaps.md"
_ADDITIONS: Final = f"{_STATE}/dispatch_additions/feat_x.md"
_USAGE_LINE: Final = (
    "run-summary: usage: devscene-run-summary write <branch> | write-round <branch> | "
    "write-docs <branch> | put-back <branch>\n"
)

_EARLIER: Final = (
    "# Run summary — feat_x\n\n## Task run\n\nThe task run's facts.\n"
    "\n## User-review round 1\n\nRound 1's facts.\n"
)
_OTHER_REGISTER: Final = "- other: another branch's\n"
_TASK_REGISTER: Final = f"{_OTHER_REGISTER}- task: the task run's\n"
_OTHER_GAPS: Final = "## other\n- another branch's gap\n"
_TASK_GAPS: Final = f"{_OTHER_GAPS}\n## task\n- the task run's gap\n"
_TASK_ADDITIONS: Final = "## [A · Task 1] → layer-implementer\nx\n"

_NEEDS_REVIEW_LINE: Final = (
    "- **Needs review:** 2 recorded → harness-runs/docs_catalog/needs_review.md\n"
)
_OWED_REVIEWS: Final = (
    "- **Documents that need a person's review:**\n  - a: open findings\n  - c: no review\n"
)
_SECTION: Final = (
    "## Docs catalog run\n"
    "\n"
    "**Outcome:** ready for review — 7 commit(s) on feat_x ahead of main, 2 not on the remote "
    "(measured before this file's own commit)\n"
    "\n"
    "### Results\n"
    "\n"
    "- **Documents:** 3 of 3 checklist entries written\n"
    f"{_NEEDS_REVIEW_LINE}"
    "- **Parity gaps:** 1 recorded → harness-runs/docs_catalog/parity_gaps.md\n"
    "\n"
    "📌 Dispatch additions: 1 recorded → harness-runs/dispatch_additions/feat_x.md\n"
    "\n"
    "### Owed before branch merge\n"
    "\n"
    f"{_OWED_REVIEWS}"
    "- **Unpushed commits:** 2 not on the remote\n"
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
    """`\\udcff` in `text` is written as the byte `0xff`, which is not UTF-8."""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", errors="surrogateescape")


def _commit(root: Path, message: str, files: Mapping[str, str]) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    if files:
        git(root, "add", "--", *files)
    git(root, "commit", "-q", "--allow-empty", "-m", message)


def _config(phases: Mapping[str, bool]) -> str:
    document = {
        "version": 1,
        "defaultBranch": "main",
        "protectedBranches": ["main"],
        "stateDir": _STATE,
        "scriptsDir": "scripts",
        "phases": phases,
        "layers": [{"name": "general", "path": ".", "conventions": "c.md"}],
    }
    return json.dumps(document) + "\n"


def _checklist(*, a: bool, b: bool, c: bool) -> str:
    entries = "".join(
        f"- [{'x' if ticked else ' '}] `{slug}` · feature · docs/{slug}.md\n"
        f"  title: {slug}\n  entry: {slug}\n"
        for slug, ticked in (("a", a), ("b", b), ("c", c))
    )
    return f"# Docs\n\n{entries}"


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    summaries: bool = True,
    reason: str = "open findings",
) -> Path:
    """Seven commits on `feat_x`, the last two not pushed: the task run's two, then the catalog
    run's five. Without `summaries` the summary commit holds no file."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DEVSCENE_MAIN_REPO", raising=False)
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    _commit(
        root,
        "fixture: seed",
        {
            _CONFIG_FILE: _config({"parity": True, "qa": False, "docs": True}),
            _REGISTER: _OTHER_REGISTER,
            _GAPS: _OTHER_GAPS,
        },
    )
    git(root, "checkout", "-q", "-b", _BRANCH)

    _commit(
        root,
        "docs: new Task",
        {
            "docs/task.md": "task\n",
            _REGISTER: _TASK_REGISTER,
            _GAPS: _TASK_GAPS,
            _ADDITIONS: _TASK_ADDITIONS,
        },
    )
    summary = {_SUMMARY: _EARLIER} if summaries else {}
    _commit(root, "chore: Add run summary for feat_x", summary)

    _commit(root, "chore: checklist", {_CHECKLIST: _checklist(a=False, b=False, c=False)})
    register = f"{_TASK_REGISTER}- a: {reason}\n"
    _commit(
        root,
        "docs: a",
        {
            _CHECKLIST: _checklist(a=True, b=False, c=False),
            "docs/a.md": "a\n",
            _REGISTER: register,
        },
    )
    _commit(
        root,
        "docs: b",
        {
            _CHECKLIST: _checklist(a=True, b=True, c=False),
            "docs/b.md": "b\n",
            _GAPS: f"{_TASK_GAPS}\n## b\n- no export\n",
        },
    )
    git(root, "update-ref", "refs/remotes/origin/feat_x", "HEAD")
    _commit(
        root,
        "docs: c",
        {
            _CHECKLIST: _checklist(a=True, b=True, c=True),
            "docs/c.md": "c\n",
            _REGISTER: f"{register}- c: no review\n",
        },
    )
    _commit(
        root,
        "chore: Log dispatch additions for feat_x",
        {_ADDITIONS: f"{_TASK_ADDITIONS}\n## [docs · a · write] → docs-writer (iter 0)\nx\n"},
    )
    return root


def _tree(root: Path) -> dict[str, bytes | None]:
    """Every path outside `.git`, a directory as `None`."""
    return {
        str(path.relative_to(root)): None if path.is_dir() else path.read_bytes()
        for path in root.rglob("*")
        if path.relative_to(root).parts[0] != ".git"
    }


def test_write_docs_appends_this_runs_section_once_below_the_earlier_ones(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch)
    tip = git(root, "rev-parse", "HEAD")
    first = _call(root, "write-docs", _BRANCH)
    assert first == _Result(0, f"written: {_SUMMARY}\n{_SECTION}", "")
    held = (root / _SUMMARY).read_bytes()
    assert held.decode("utf-8") == f"{_EARLIER}\n{_SECTION}"

    second = _call(root, "write-docs", _BRANCH)
    assert second == _Result(0, f"unchanged: {_SUMMARY}\n{_SECTION}", "")
    assert (root / _SUMMARY).read_bytes() == held
    assert git(root, "rev-parse", "HEAD") == tip
    assert git(root, "status", "--porcelain") == f" M {_SUMMARY}\n"


def test_a_branch_with_no_summary_file_gets_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=False)
    result = _call(root, "write-docs", _BRANCH)
    assert result == _Result(0, f"written: {_SUMMARY}\n{_SECTION}", "")
    text = (root / _SUMMARY).read_text(encoding="utf-8")
    assert text == f"# Run summary — feat_x\n\n{_SECTION}"


def test_no_machine_path_reaches_the_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reason = f"read {tmp_path}/repo/docs/a.md and {tmp_path}/home/notes.md"
    root = _planted(tmp_path, monkeypatch, reason=reason)
    result = _call(root, "write-docs", _BRANCH)
    assert result.status == 0, result.stderr
    text = (root / _SUMMARY).read_text(encoding="utf-8")
    assert "  - a: read docs/a.md and " in text
    assert str(tmp_path) not in text
    assert str(tmp_path.resolve()) not in text


def test_an_unreadable_register_costs_its_own_lines_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch)
    _commit(root, "chore: broken", {_REGISTER: "- \udcff\n"})
    cause = "could not be read — harness-runs/docs_catalog/needs_review.md at HEAD: not UTF-8 text"
    expected = (
        _SECTION.replace(_NEEDS_REVIEW_LINE, f"- **Needs review:** {cause}\n")
        .replace(_OWED_REVIEWS, f"- **Documents that need a person's review:** {cause}\n")
        .replace("7 commit(s)", "8 commit(s)")
        .replace("2 not on the remote", "3 not on the remote")
    )
    result = _call(root, "write-docs", _BRANCH)
    assert result == _Result(0, f"written: {_SUMMARY}\n{expected}", "")


# --- refusals ------------------------------------------------------------------------------------


def _assert_refused(root: Path, cause: str, *, summaries: bool) -> None:
    before = _tree(root)
    assert _call(root, "write-docs", _BRANCH) == _Result(2, "", f"run-summary: {cause}\n")
    assert _tree(root) == before
    assert (root / _SUMMARIES).exists() is summaries


@pytest.mark.parametrize("summaries", [True, False], ids=["summary", "no-summary"])
@pytest.mark.parametrize("phases", [{"docs": False}, {}], ids=["off", "unset"])
def test_a_docs_phase_that_is_not_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, phases: Mapping[str, bool], summaries: bool
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=summaries)
    _write(root, _CONFIG_FILE, _config(phases))
    cause = "`phases.docs` is not `true` in devscene.config.json"
    _assert_refused(root, cause, summaries=summaries)


@pytest.mark.parametrize("summaries", [True, False], ids=["summary", "no-summary"])
@pytest.mark.parametrize(
    ("text", "cause"),
    [
        (_checklist(a=True, b=False, c=True), "the entry 'b · docs/b.md' is open at HEAD"),
        ("# Docs\n", "holds no entry at HEAD"),
    ],
    ids=["open", "empty"],
)
def test_a_committed_checklist_that_is_not_finished_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str, cause: str, summaries: bool
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=summaries)
    _commit(root, "chore: checklist", {_CHECKLIST: text})
    _assert_refused(root, f"{_CHECKLIST}: {cause}", summaries=summaries)


@pytest.mark.parametrize("summaries", [True, False], ids=["summary", "no-summary"])
def test_an_entry_open_on_disk_alone_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, summaries: bool
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=summaries)
    _write(root, _CHECKLIST, _checklist(a=True, b=True, c=False))
    cause = f"{_CHECKLIST}: the entry 'c · docs/c.md' is open on disk"
    _assert_refused(root, cause, summaries=summaries)


@pytest.mark.parametrize("summaries", [True, False], ids=["summary", "no-summary"])
def test_a_checklist_that_is_not_committed_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, summaries: bool
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=summaries)
    git(root, "rm", "-q", "--cached", "--", _CHECKLIST)
    git(root, "commit", "-q", "-m", "chore: untrack")
    _assert_refused(root, f"{_CHECKLIST}: not committed at HEAD", summaries=summaries)


@pytest.mark.parametrize(
    "argv", [("write-docs",), ("write-docs", ""), ("write-docs", _BRANCH, "2")]
)
def test_write_docs_without_exactly_one_branch_is_refused(
    tmp_path: Path, argv: tuple[str, ...]
) -> None:
    assert _call(tmp_path, *argv) == _Result(1, "", _USAGE_LINE)
