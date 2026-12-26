"""The rule this file exists to enforce: `modified_tracked_paths` returns, in the order given, each
path `git status --porcelain` reports with a status line not beginning `??` — a modified tracked
file — and never an untracked or an unchanged one; an empty path list returns `()`; a root that is
not a git working tree raises `RecordError` reading
`git status --porcelain in <root> exited <n> (<git's first stderr line>)`.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged: no portable way to remove `git` from a
  test's `PATH` while the fixtures still need it.
- The exit status and wording of git's own stderr line: they are git's, so only the message's
  prefix is asserted.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.worktree_status import modified_tracked_paths
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> None:
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "feat_x")
    (root / "docs").mkdir()
    for name in ("docs/edited.md", "docs/same.md", "other.md"):
        (root / name).write_text("a\n", encoding="utf-8")
    commit(root, [root / "docs/edited.md", root / "docs/same.md", root / "other.md"], "one")


def test_only_modified_tracked_paths_are_returned_in_the_order_given(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/edited.md").write_text("b\n", encoding="utf-8")
    (root / "other.md").write_text("b\n", encoding="utf-8")
    (root / "docs/new.md").write_text("n\n", encoding="utf-8")
    assert modified_tracked_paths(
        root, ["other.md", "docs/new.md", "docs/same.md", "docs/edited.md"]
    ) == ("other.md", "docs/edited.md")


def test_an_untracked_and_an_unchanged_path_are_not_returned(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("n\n", encoding="utf-8")
    assert modified_tracked_paths(root, ["docs/new.md", "docs/same.md"]) == ()


def test_an_empty_path_list_returns_nothing(tmp_path: Path) -> None:
    root = tmp_path / "not_a_repo"
    root.mkdir()
    assert modified_tracked_paths(root, []) == ()


def test_a_directory_outside_any_repository_is_a_record_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "not_a_repo"
    root.mkdir()
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    with pytest.raises(RecordError) as raised:
        modified_tracked_paths(root, ["a.md"])
    assert str(raised.value).startswith(f"git status --porcelain in {root} exited ")
