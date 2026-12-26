"""The rule this file exists to enforce: a file's text at a commit is what that commit holds, `""`
where it does not hold the file, and a `RecordError` naming the file and the commit where it is not
UTF-8; each file is read once per commit.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal, never taken from the output of the code
under test.

Deliberately not covered:
- A failed `git` call: `devscene-flow-host`'s own suite covers `committed_file`.
"""

import os
from pathlib import Path

import pytest
from devscene_flow_host.records.errors import RecordError

from devscene_run_report.records.commit_texts import HEAD, CommitTexts
from repo_fixtures import git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path, content: bytes) -> None:
    git(root, "init", "-q", "-b", "dev")
    _commit(root, content)


def _commit(root: Path, content: bytes) -> None:
    (root / "a.md").write_bytes(content)
    git(root, "add", "--", "a.md")
    git(root, "commit", "-q", "-m", "chore: a")


def test_a_held_file_is_its_text_at_that_commit(tmp_path: Path) -> None:
    _repo(tmp_path, "one é\n".encode())
    _commit(tmp_path, b"two\n")
    (tmp_path / "a.md").write_bytes(b"not committed\n")

    texts = CommitTexts(tmp_path)
    assert texts.at("HEAD~1", "a.md") == "one é\n"
    assert texts.at(HEAD, "a.md") == "two\n"


def test_a_file_the_commit_does_not_hold_is_empty(tmp_path: Path) -> None:
    _repo(tmp_path, b"one\n")
    (tmp_path / "b.md").write_bytes(b"not committed\n")
    assert CommitTexts(tmp_path).at(HEAD, "b.md") == ""


def test_a_file_that_is_not_utf_8_is_an_error_naming_the_file_and_the_commit(
    tmp_path: Path,
) -> None:
    _repo(tmp_path, b"\xff\n")
    with pytest.raises(RecordError) as caught:
        CommitTexts(tmp_path).at(HEAD, "a.md")
    assert str(caught.value) == f"{tmp_path / 'a.md'} at HEAD: not UTF-8 text"


def test_a_file_is_read_once_per_commit(tmp_path: Path) -> None:
    _repo(tmp_path, b"one\n")
    texts = CommitTexts(tmp_path)
    assert texts.at(HEAD, "a.md") == "one\n"
    _commit(tmp_path, b"two\n")
    assert texts.at(HEAD, "a.md") == "one\n"
