"""The rule this file exists to enforce: `is_tracked` is true when `git ls-files -- <rel>` prints
any line, so a folder is tracked when any file under it is; `committed_text` is `None` for a path
`HEAD` does not hold, and otherwise the path's text at `HEAD`, never the working copy's;
`committed_bytes` is the same read with the bytes unchanged, UTF-8 or not;
`committed_files` is every file `HEAD` holds at or under a path, `()` when it holds none. A non-zero
git exit raises `RecordError` reading `git <args> in <root> exited <n> (<git's first stderr line>)`,
and bytes `committed_text` cannot decode raise `RecordError` reading `<root>/<rel>: not UTF-8 text`.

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
from devscene_flow_host.records.git_tracked import (
    committed_bytes,
    committed_files,
    committed_text,
    is_tracked,
)
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "feat_x")
    (root / "docs").mkdir()
    (root / "docs/index.md").write_text("committed\n", encoding="utf-8")
    commit(root, [root / "docs/index.md"], "one")


def test_a_committed_file_is_tracked_and_its_committed_text_returned(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert is_tracked(root, "docs/index.md") is True
    assert committed_text(root, "docs/index.md") == "committed\n"


def test_an_untracked_file_is_not_tracked_and_has_no_committed_text(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert is_tracked(root, "docs/new.md") is False
    assert committed_text(root, "docs/new.md") is None


def test_a_folder_holding_one_tracked_file_is_tracked(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert is_tracked(root, "docs") is True


def test_a_modified_tracked_file_returns_the_committed_text(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").write_text("working copy\n", encoding="utf-8")
    assert committed_text(root, "docs/index.md") == "committed\n"


def test_the_committed_files_of_a_folder_leave_out_an_untracked_one(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/sub").mkdir()
    (root / "docs/sub/é one.md").write_text("two\n", encoding="utf-8")
    commit(root, [root / "docs/sub/é one.md"], "two")
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert committed_files(root, "docs/") == ("docs/index.md", "docs/sub/é one.md")
    assert committed_files(root, "docs/index.md") == ("docs/index.md",)


def test_a_path_head_does_not_hold_has_no_committed_files(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert committed_files(root, "absent/") == ()


def test_a_directory_outside_any_repository_is_a_record_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "not_a_repo"
    root.mkdir()
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    with pytest.raises(RecordError) as raised:
        is_tracked(root, "a.md")
    assert str(raised.value).startswith(f"git ls-files -- a.md in {root} exited ")
    with pytest.raises(RecordError) as raised:
        committed_text(root, "a.md")
    assert str(raised.value).startswith(f"git ls-tree --name-only HEAD -- a.md in {root} exited ")


def test_the_committed_bytes_of_a_tracked_file_are_what_head_holds(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").write_text("working copy\n", encoding="utf-8")
    assert committed_bytes(root, "docs/index.md") == b"committed\n"


def test_committed_bytes_returns_bytes_that_are_not_utf8_unchanged(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/binary.md").write_bytes(b"\xff\xfe\n")
    commit(root, [root / "docs/binary.md"], "two")
    assert committed_bytes(root, "docs/binary.md") == b"\xff\xfe\n"


def test_an_untracked_file_has_no_committed_bytes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert committed_bytes(root, "docs/new.md") is None


def test_committed_bytes_that_are_not_utf8_are_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    (tmp_path / "docs/binary.md").write_bytes(b"\xff\xfe")
    commit(tmp_path, [tmp_path / "docs/binary.md"], "two")
    with pytest.raises(RecordError) as raised:
        committed_text(tmp_path, "docs/binary.md")
    assert str(raised.value) == f"{tmp_path / 'docs/binary.md'}: not UTF-8 text"
