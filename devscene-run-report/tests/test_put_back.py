"""The rule this file exists to enforce: `render/put_back.py` → `put_back_summary` leaves a run
summary neither modified nor staged: a committed one gets its `HEAD` bytes back, a new one stays on
disk untracked, one with nothing to put back is `unchanged`, and a failed git call is a
`RecordError`, raised after the bytes are back when it is the unstage that failed.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- What the command prints and its exit status: `tests/test_review_round_command.py`.
"""

import os
from pathlib import Path
from typing import Final

import pytest
from devscene_flow_host.records.errors import RecordError

from devscene_run_report.render.put_back import PutBackResult, put_back_summary
from repo_fixtures import git

_SUMMARY: Final = "harness-runs/run_summaries/feat_x.md"
_COMMITTED: Final = b"# Run summary\n\n## Task run\n\n- caf\xc3\xa9 \xff\n"
_ADDED: Final = _COMMITTED + b"\n## User-review round 1\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, data: bytes) -> None:
    path = root / _SUMMARY
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _repo(root: Path, *, committed: bool) -> None:
    git(root, "init", "-q", "-b", "feat_x")
    git(root, "commit", "-q", "--allow-empty", "-m", "feat: base")
    if committed:
        _write(root, _COMMITTED)
        git(root, "add", "--", _SUMMARY)
        git(root, "commit", "-q", "-m", "chore: summary")


def _put_back(root: Path) -> PutBackResult:
    return put_back_summary(root, "harness-runs", "feat_x")


def _status(root: Path) -> str:
    return git(root, "status", "--porcelain", "--untracked-files=all")


@pytest.mark.parametrize("change", ["modified", "staged", "modified-after-staging"])
def test_a_committed_summary_gets_its_head_bytes_back(tmp_path: Path, change: str) -> None:
    _repo(tmp_path, committed=True)
    _write(tmp_path, _ADDED)
    if change != "modified":
        git(tmp_path, "add", "--", _SUMMARY)
    if change == "modified-after-staging":
        _write(tmp_path, _ADDED + b"more\n")
    assert _put_back(tmp_path) == PutBackResult("put back")
    assert (tmp_path / _SUMMARY).read_bytes() == _COMMITTED
    assert _status(tmp_path) == ""


def test_a_new_staged_summary_keeps_its_bytes_and_becomes_untracked(tmp_path: Path) -> None:
    _repo(tmp_path, committed=False)
    _write(tmp_path, _ADDED)
    git(tmp_path, "add", "--", _SUMMARY)
    assert _put_back(tmp_path) == PutBackResult("put back")
    assert (tmp_path / _SUMMARY).read_bytes() == _ADDED
    assert _status(tmp_path) == f"?? {_SUMMARY}\n"


def test_another_staged_file_stays_staged(tmp_path: Path) -> None:
    _repo(tmp_path, committed=True)
    _write(tmp_path, _ADDED)
    (tmp_path / "other.md").write_text("other\n", encoding="utf-8")
    git(tmp_path, "add", "--", _SUMMARY, "other.md")
    assert _put_back(tmp_path) == PutBackResult("put back")
    assert _status(tmp_path) == "A  other.md\n"


def test_an_untracked_summary_is_unchanged(tmp_path: Path) -> None:
    _repo(tmp_path, committed=False)
    _write(tmp_path, _ADDED)
    assert _put_back(tmp_path) == PutBackResult("unchanged")
    assert (tmp_path / _SUMMARY).read_bytes() == _ADDED
    assert _status(tmp_path) == f"?? {_SUMMARY}\n"


def test_an_absent_summary_is_unchanged(tmp_path: Path) -> None:
    _repo(tmp_path, committed=False)
    assert _put_back(tmp_path) == PutBackResult("unchanged")
    assert not (tmp_path / _SUMMARY).exists()


def test_an_unmodified_summary_is_unchanged(tmp_path: Path) -> None:
    _repo(tmp_path, committed=True)
    assert _put_back(tmp_path) == PutBackResult("unchanged")
    assert (tmp_path / _SUMMARY).read_bytes() == _COMMITTED


def test_a_locked_index_fails_after_the_bytes_are_back(tmp_path: Path) -> None:
    _repo(tmp_path, committed=True)
    _write(tmp_path, _ADDED)
    git(tmp_path, "add", "--", _SUMMARY)
    (tmp_path / ".git" / "index.lock").touch()
    with pytest.raises(RecordError) as caught:
        _put_back(tmp_path)
    assert str(caught.value).startswith(
        f"git reset -q HEAD -- {_SUMMARY} in {tmp_path} exited 128 (fatal: "
    )
    assert "\n" not in str(caught.value)
    assert (tmp_path / _SUMMARY).read_bytes() == _COMMITTED


def test_a_failed_git_call_is_a_record_error(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as caught:
        _put_back(tmp_path)
    assert str(caught.value).startswith(
        f"git status --porcelain -- {_SUMMARY} in {tmp_path} exited 128 (fatal: "
    )
