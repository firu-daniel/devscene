"""The rule this file exists to enforce: `put_back_to_head` returns a file to its bytes at `HEAD`
and answers `True`, whether or not it had to write; bytes already equal are not written again; a
missing or unreadable file is written; a directory that takes no new file still gets the bytes, in
place; a path `HEAD` does not hold is left as it is and answers `False`. A failure of the in-place
write, and a `RecordError` of git, propagate.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- Git's staging area and file modes, about which the module promises nothing.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.host.put_back import put_back_to_head
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git

_REL = "docs/summary.md"
_not_as_root = pytest.mark.skipif(
    os.geteuid() == 0, reason="root ignores a file's and a directory's permission bits"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> Path:
    """The committed file, whose bytes at `HEAD` are not UTF-8."""
    git(root, "init", "-q", "-b", "feat_x")
    file = root / _REL
    file.parent.mkdir()
    file.write_bytes(b"committed \xff\n")
    commit(root, [file], "one")
    return file


def test_a_modified_file_goes_back(tmp_path: Path) -> None:
    file = _repo(tmp_path)
    file.write_bytes(b"changed\n")
    assert put_back_to_head(tmp_path, _REL) is True
    assert file.read_bytes() == b"committed \xff\n"


@_not_as_root
def test_bytes_already_at_head_are_not_written(tmp_path: Path) -> None:
    file = _repo(tmp_path)
    file.chmod(0o444)
    file.parent.chmod(0o555)
    try:
        # Any write, whole-file or in place, would raise here.
        assert put_back_to_head(tmp_path, _REL) is True
    finally:
        file.parent.chmod(0o755)
    assert file.read_bytes() == b"committed \xff\n"


@_not_as_root
def test_a_directory_that_takes_no_new_file_still_gets_the_bytes(tmp_path: Path) -> None:
    file = _repo(tmp_path)
    file.write_bytes(b"changed, and longer than the committed bytes\n")
    file.parent.chmod(0o555)
    try:
        assert put_back_to_head(tmp_path, _REL) is True
    finally:
        file.parent.chmod(0o755)
    assert file.read_bytes() == b"committed \xff\n"


def test_a_missing_file_is_written(tmp_path: Path) -> None:
    file = _repo(tmp_path)
    file.unlink()
    assert put_back_to_head(tmp_path, _REL) is True
    assert file.read_bytes() == b"committed \xff\n"


@_not_as_root
def test_an_unreadable_file_is_written(tmp_path: Path) -> None:
    file = _repo(tmp_path)
    file.write_bytes(b"changed\n")
    file.chmod(0o000)
    assert put_back_to_head(tmp_path, _REL) is True
    assert file.read_bytes() == b"committed \xff\n"


def test_a_path_head_does_not_hold_is_left_as_it_is(tmp_path: Path) -> None:
    _repo(tmp_path)
    new = tmp_path / "docs/new.md"
    new.write_bytes(b"new\n")
    assert put_back_to_head(tmp_path, "docs/new.md") is False
    assert new.read_bytes() == b"new\n"


@_not_as_root
def test_a_refused_in_place_write_propagates(tmp_path: Path) -> None:
    file = _repo(tmp_path)
    file.write_bytes(b"changed\n")
    file.chmod(0o444)
    file.parent.chmod(0o555)
    try:
        with pytest.raises(PermissionError) as refused:
            put_back_to_head(tmp_path, _REL)
    finally:
        file.parent.chmod(0o755)
    assert refused.value.filename == str(file)
    assert file.read_bytes() == b"changed\n"


def test_a_git_failure_propagates(tmp_path: Path) -> None:
    with pytest.raises(RecordError):
        put_back_to_head(tmp_path / "absent", _REL)
