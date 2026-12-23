"""The rule this file exists to enforce: a docs catalog run owns exactly the commits that change its
branch's checklist, and only the lines those commits added to a register every branch shares are
returned, so no line of a task run or of another branch is counted, and a branch with no such commit
is a `RecordError`.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- A failed `git log` range: `devscene-flow-host`'s own suite covers `read_branch_commits`.
"""

import os
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError

from devscene_run_report.records.docs_catalog_scope import AddedLines, CatalogScope, added_lines
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_TARGETS: Final = "state/docs_catalog/feat_x_doc_targets.md"
_OTHER_CHECKLIST: Final = "state/docs_catalog/other_docs.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_GAPS: Final = "state/docs_catalog/parity_gaps.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _scope(root: Path) -> CatalogScope:
    config = HarnessConfig(
        state_dir="state",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=None,
    )
    return CatalogScope(root, config, _BRANCH)


def _commit(root: Path, message: str, files: Mapping[str, str | bytes]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", message)


def _repo(root: Path, files: Mapping[str, str | bytes] | None = None) -> None:
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n", **(files or {})})
    git(root, "checkout", "-q", "-b", _BRANCH)


def _subjects(scope: CatalogScope) -> list[str]:
    return [commit.subject for commit in scope.commits]


def test_only_this_runs_lines_are_returned_over_several_launches(tmp_path: Path) -> None:
    _repo(tmp_path, {_REGISTER: "# Needs review\n\n- base one\n- base two\n"})
    git(tmp_path, "checkout", "-q", "-b", "other")
    _commit(
        tmp_path,
        "docs: Theirs",
        {
            _OTHER_CHECKLIST: "- [x] theirs\n",
            _REGISTER: "# Needs review\n\n- theirs\n- base one\n- base two\n",
        },
    )
    git(tmp_path, "checkout", "-q", _BRANCH)
    _commit(
        tmp_path,
        "docs: Task run document",
        {
            _TARGETS: "- [x] task\n",
            _REGISTER: "# Needs review\n\n- base one\n- base two\n- task run\n",
        },
    )
    _commit(
        tmp_path,
        "docs: One",
        {
            _CHECKLIST: "- [x] one\n- [ ] two\n- [ ] three\n",
            _REGISTER: "# Needs review\n\n- base one\n- base two\n- task run\n- one\n",
        },
    )
    git(tmp_path, "merge", "-q", "--no-ff", "-m", "Merge other", "other")
    _commit(tmp_path, "chore: Record run reports for feat_x", {"state/reports.json": "{}\n"})
    _commit(tmp_path, "docs: Two", {_CHECKLIST: "- [x] one\n- [x] two\n- [ ] three\n"})
    _commit(
        tmp_path,
        "docs: Three",
        {
            _CHECKLIST: "- [x] one\n- [x] two\n- [x] three\n",
            _REGISTER: (
                "# Needs review\n\n- theirs\n- base one\n- base two\n- task run\n- one\n"
                "\n## Later\n- three a\n- three b\n"
            ),
        },
    )

    scope = _scope(tmp_path)
    assert _subjects(scope) == ["docs: One", "docs: Two", "docs: Three"]
    assert added_lines(scope, _REGISTER) == AddedLines(
        held=("- one", "- three a", "- three b"), gone=0
    )


def test_a_files_text_around_an_own_commit_and_now(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: One", {_CHECKLIST: "- [x] one\n", _REGISTER: "- one\n"})
    _commit(tmp_path, "docs: Two", {_CHECKLIST: "- [x] two\n", _REGISTER: "- two\n"})
    _commit(tmp_path, "chore: later", {_REGISTER: "- later\n"})
    (tmp_path / _REGISTER).write_text("- not committed\n", encoding="utf-8")

    scope = _scope(tmp_path)
    first, second = scope.commits
    assert scope.text_before(first, _REGISTER) == ""
    assert scope.text_after(first, _REGISTER) == "- one\n"
    assert scope.text_before(second, _REGISTER) == "- one\n"
    assert scope.text_after(second, _REGISTER) == "- two\n"
    assert scope.text_now(_REGISTER) == "- later\n"


def test_an_added_line_removed_later_is_gone(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: One", {_CHECKLIST: "- [ ] a\n", _REGISTER: "- one\n- two\n"})
    _commit(tmp_path, "chore: resolved", {_REGISTER: "- two\n"})
    assert added_lines(_scope(tmp_path), _REGISTER) == AddedLines(held=("- two",), gone=1)


def test_a_line_added_again_is_one_line(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: One", {_CHECKLIST: "- [ ] a\n", _REGISTER: "- one\n"})
    _commit(tmp_path, "chore: resolved", {_REGISTER: "- other\n"})
    _commit(tmp_path, "docs: Two", {_CHECKLIST: "- [x] a\n", _REGISTER: "- other\n- one\n"})
    assert added_lines(_scope(tmp_path), _REGISTER) == AddedLines(held=("- one",), gone=0)


def test_one_gap_under_two_headings_is_two_lines_when_sectioned(tmp_path: Path) -> None:
    _repo(tmp_path, {_GAPS: "## old\n- same gap\n"})
    _commit(
        tmp_path,
        "docs: One",
        {
            _CHECKLIST: "- [x] one\n",
            _GAPS: "## old\n- same gap\n\n## one\n- same gap\n\n## two\n- same gap\n",
        },
    )
    scope = _scope(tmp_path)
    assert added_lines(scope, _GAPS, sectioned=True) == AddedLines(
        held=("- same gap", "- same gap"), gone=0
    )
    assert added_lines(scope, _GAPS) == AddedLines(held=(), gone=0)

    _commit(tmp_path, "chore: resolved", {_GAPS: "## old\n- same gap\n\n## two\n- same gap\n"})
    assert added_lines(_scope(tmp_path), _GAPS, sectioned=True) == AddedLines(
        held=("- same gap",), gone=1
    )


def test_a_register_that_is_absent_adds_nothing(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: One", {_CHECKLIST: "- [x] one\n"})
    scope = _scope(tmp_path)
    assert scope.text_now(_REGISTER) == ""
    assert added_lines(scope, _REGISTER) == AddedLines(held=(), gone=0)


def test_a_register_deleted_later_holds_nothing(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: One", {_CHECKLIST: "- [x] one\n", _REGISTER: "- one\n- two\n"})
    git(tmp_path, "rm", "-q", "--", _REGISTER)
    git(tmp_path, "commit", "-q", "-m", "chore: delete")
    assert added_lines(_scope(tmp_path), _REGISTER) == AddedLines(held=(), gone=2)


def test_a_register_that_is_not_utf_8_is_an_error_naming_the_file_and_the_commit(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs: One", {_CHECKLIST: "- [x] one\n", _REGISTER: b"- \xff\n"})
    sha = git(tmp_path, "rev-parse", "--short", "HEAD").strip()
    with pytest.raises(RecordError) as caught:
        added_lines(_scope(tmp_path), _REGISTER)
    assert str(caught.value) == f"{tmp_path / _REGISTER} at {sha}: not UTF-8 text"


def test_a_branch_with_no_checklist_commit_is_an_error(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: "- [ ] one\n"})
    _commit(tmp_path, "docs: Task run document", {_TARGETS: "- [x] a\n", _REGISTER: "- a\n"})
    with pytest.raises(RecordError) as caught:
        added_lines(_scope(tmp_path), _REGISTER)
    assert str(caught.value) == f"no commit in dev..HEAD changes '{_CHECKLIST}'"
