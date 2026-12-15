"""The rule this file exists to enforce: `read_branch_commits` returns every commit the branch holds
beyond `origin/<default>`, oldest first, each with its subject and its body, trailing newlines
removed, and reports `origin/<default>` as the base; with no `origin/<default>` ref it reads
`<default>..HEAD` and reports `<default>`; any other failure is a `RecordError` naming the command.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged: no portable way to remove `git` from a
  test's `PATH` while the fixtures still need it.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.records.branch_commits import (
    BranchCommit,
    BranchCommits,
    read_branch_commits,
)
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # Git's own error line is part of an asserted message.
    monkeypatch.setenv("LC_ALL", "C")


def _commit(root: Path, name: str, message: str) -> None:
    path = root / name
    path.write_text(name, encoding="utf-8")
    commit(root, [path], message)


def _repo(root: Path) -> None:
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "base.md", "feat: Task 99 — On the default branch")
    git(root, "checkout", "-q", "-b", "feat_x")
    _commit(root, "a.md", "feat: Task 1 — Add x")
    _commit(
        root,
        "b.md",
        "chore: Task 2 — Close it\n\nrecord disposition of Task 2 — tool-layer guard refused it\n",
    )
    _commit(root, "c.md", "docs: describe x")


_THREE: tuple[BranchCommit, ...] = (
    BranchCommit(subject="feat: Task 1 — Add x", body=""),
    BranchCommit(
        subject="chore: Task 2 — Close it",
        body="record disposition of Task 2 — tool-layer guard refused it",
    ),
    BranchCommit(subject="docs: describe x", body=""),
)


def test_the_commits_beyond_the_remote_default_branch_are_read(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "dev")
    assert read_branch_commits(tmp_path, "dev") == BranchCommits(base="origin/dev", commits=_THREE)


def test_the_remote_ref_bounds_the_range_where_it_differs(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "HEAD~1")
    assert read_branch_commits(tmp_path, "dev") == BranchCommits(
        base="origin/dev", commits=(BranchCommit(subject="docs: describe x", body=""),)
    )


def test_without_the_remote_ref_the_local_default_branch_is_the_base(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert read_branch_commits(tmp_path, "dev") == BranchCommits(base="dev", commits=_THREE)


def test_a_branch_with_no_commit_of_its_own_has_none(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "dev")
    _commit(tmp_path, "base.md", "feat: base")
    assert read_branch_commits(tmp_path, "dev") == BranchCommits(base="dev", commits=())


def test_a_default_branch_git_does_not_know_is_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    with pytest.raises(RecordError) as raised:
        read_branch_commits(tmp_path, "main")
    assert str(raised.value) == (
        f"git log main..HEAD in {tmp_path} exited 128 (fatal: bad revision 'main..HEAD')"
    )


def test_a_failure_with_the_remote_ref_present_does_not_fall_back(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "dev")
    # An unborn `HEAD` fails both ranges; the remote ref exists, so the remote range is reported.
    git(tmp_path, "checkout", "-q", "--orphan", "unborn")
    with pytest.raises(RecordError) as raised:
        read_branch_commits(tmp_path, "dev")
    assert str(raised.value).startswith(f"git log origin/dev..HEAD in {tmp_path} exited ")
