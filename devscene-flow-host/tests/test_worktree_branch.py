"""The rule this file exists to enforce: `read_current_branch` returns the branch a worktree has
checked out, as `git branch --show-current` reports it; a detached HEAD raises `RecordError`
reading `<root>: HEAD is detached; no current branch`, and a root that is not a git working tree
raises one reading `<root>: not a git working tree (<git's first stderr line>)`.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged: no portable way to remove `git` from a
  test's `PATH` while the fixtures still need it.
- The wording of git's own stderr line: it is git's, so only the message's prefix is asserted.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.worktree_branch import read_current_branch
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> None:
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "feat_x")
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    commit(root, [root / "a.txt"], "one")


def test_the_checked_out_branch_is_read(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert read_current_branch(root) == "feat_x"


def test_a_detached_head_is_a_record_error(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    git(root, "checkout", "-q", "--detach")
    with pytest.raises(RecordError) as raised:
        read_current_branch(root)
    assert str(raised.value) == f"{root}: HEAD is detached; no current branch"


def test_a_directory_outside_any_repository_is_a_record_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "not_a_repo"
    root.mkdir()
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    with pytest.raises(RecordError) as raised:
        read_current_branch(root)
    assert str(raised.value).startswith(f"{root}: not a git working tree (")
