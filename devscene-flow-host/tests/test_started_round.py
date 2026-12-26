"""The rule this file exists to enforce: branch `b`'s last typed gate round is kept in its own file,
`<stateDir>/.flow_walker_state/started_rounds/<quote(b, safe="")>.json`, and a missing or
undecodable one reads as `None`; `recorded_start` writes it before the start, under `RefusalStore`'s
lock, and removes it when the start fails; and `verdict_stands` is true only while an uncommitted
file exists outside the state directory and the label, the lane's verdict, the committed content and
the uncommitted files are those of the recorded start.

Every repository is planted under `tmp_path`, its lane holding a verdict and no `.commit`, as
`run-test-suite.sh` leaves it over uncommitted files; every expected value is a literal written from
the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- What the module's docstring says `verdict_stands` cannot see.
"""

import json
import os
import threading
from collections.abc import Callable
from pathlib import Path

import pytest

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.started_round import (
    StartedRound,
    StartedRoundStore,
    recorded_start,
    started_round_path,
    verdict_stands,
)
from round_fixtures import commit, git

_STATE = "harness-runs"
_BRANCH = "feat/x"
_LABEL = "task_round_1"
_NOW = 1_000_000.0
_HEAD = "a" * 40
_BOUNDED_WAIT_SECONDS = 0.5
_FINISH_WAIT_SECONDS = 10.0


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _file(root: Path) -> Path:
    return root / "harness-runs/.flow_walker_state/started_rounds/feat%2Fx.json"


def _verdict(root: Path, line: str = "pass") -> Path:
    path = root / "harness-runs/test_run_logs/feat-x/task_round_1.verdict"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{line}\n", encoding="utf-8")
    return path


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", _BRANCH)
    for name in ("app.py", "gone.py", "other.py"):
        (root / name).write_text("one\n", encoding="utf-8")
    commit(root, [root], "one")
    return root


def _edit(root: Path) -> None:
    (root / "app.py").write_text("two\n", encoding="utf-8")


def _add(root: Path) -> None:
    (root / "new é.py").write_text("new\n", encoding="utf-8")


def _delete(root: Path) -> None:
    (root / "gone.py").unlink()


def _finished(root: Path, line: str = "pass") -> None:
    with recorded_start(root, _STATE, _BRANCH, _LABEL):
        _verdict(root, line)


def _stands(root: Path, label: str = _LABEL) -> bool:
    return verdict_stands(root, _STATE, _BRANCH, label, now=_NOW)


@pytest.mark.parametrize("change", [_edit, _add, _delete])
@pytest.mark.parametrize("line", ["pass", "fail harness-runs/test_run_logs/feat-x/x.log"])
def test_the_verdict_stands_while_the_uncommitted_files_are_the_same(
    tmp_path: Path, change: Callable[[Path], None], line: str
) -> None:
    root = _repo(tmp_path)
    change(root)
    _finished(root, line)
    assert _stands(root) is True


def test_the_verdict_stands_after_a_change_and_a_commit_in_the_state_directory(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    _edit(root)
    _finished(root)
    plan = root / _STATE / "plan.md"
    plan.write_text("plan\n", encoding="utf-8")
    assert _stands(root) is True
    commit(root, [plan], "a plan")
    assert _stands(root) is True


def _edit_again(root: Path) -> None:
    (root / "app.py").write_text("three\n", encoding="utf-8")


def _edit_other(root: Path) -> None:
    (root / "other.py").write_text("two\n", encoding="utf-8")


def _commit_other(root: Path) -> None:
    _edit_other(root)
    commit(root, [root / "other.py"], "other")


def _commit_the_edit(root: Path) -> None:
    commit(root, [root / "app.py"], "the edit")


def _undo(root: Path) -> None:
    (root / "app.py").write_text("one\n", encoding="utf-8")


def _delete_verdict(root: Path) -> None:
    _verdict(root).unlink()


def _malform_verdict(root: Path) -> None:
    _verdict(root, "nonsense")


def _delete_record(root: Path) -> None:
    _file(root).unlink()


def _break_record(root: Path) -> None:
    _file(root).write_text("{", encoding="utf-8")


@pytest.mark.parametrize(
    "after",
    [
        _edit_again,
        _edit_other,
        _add,
        _delete,
        _commit_other,
        _commit_the_edit,
        _undo,
        _delete_verdict,
        _malform_verdict,
        _delete_record,
        _break_record,
    ],
)
def test_the_verdict_does_not_stand_after(tmp_path: Path, after: Callable[[Path], None]) -> None:
    root = _repo(tmp_path)
    _edit(root)
    _finished(root)
    assert _stands(root) is True
    after(root)
    assert _stands(root) is False


def test_the_verdict_does_not_stand_for_another_label(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _edit(root)
    _finished(root)
    _verdict(root).with_name("task_round_2.verdict").write_text("pass\n", encoding="utf-8")
    assert _stands(root, "task_round_2") is False


def test_with_nothing_uncommitted_outside_the_state_directory_it_does_not_stand(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    _finished(root)
    assert (root / _STATE).is_dir()
    assert _stands(root) is False


def test_a_line_ending_only_difference_is_not_an_uncommitted_file(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / ".gitattributes").write_text("*.bat text eol=crlf\n", encoding="utf-8")
    (root / "run.bat").write_bytes(b"one\r\n")
    commit(root, [root / ".gitattributes", root / "run.bat"], "two")
    _finished(root)
    assert _stands(root) is False


def test_the_record_names_the_label_the_commit_and_the_files_outside_the_state_directory(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    _edit(root)
    _delete(root)
    _finished(root)
    assert json.loads(_file(root).read_text(encoding="utf-8")) == {
        "version": 1,
        "label": "task_round_1",
        "head": git(root, "rev-parse", "HEAD").strip(),
        "changes": {
            # `printf 'two\n' | git hash-object --stdin`
            "app.py": "100644 f719efd430d52bcfc8566a43b2eb655688d38871",
            "gone.py": "absent",
        },
    }


def test_the_record_is_written_before_the_start_and_removed_when_it_fails(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    with pytest.raises(KeyError), recorded_start(root, _STATE, _BRANCH, _LABEL):
        assert _file(root).is_file()
        raise KeyError
    assert not _file(root).exists()


def test_the_record_is_written_only_once_the_refusal_lock_is_free(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    entered = threading.Event()

    def start() -> None:
        with recorded_start(root, _STATE, _BRANCH, _LABEL):
            entered.set()

    thread = threading.Thread(target=start, daemon=True)
    with RefusalStore(root, _STATE, _BRANCH).lock():
        thread.start()
        assert not entered.wait(_BOUNDED_WAIT_SECONDS)
        assert not _file(root).exists()
    assert entered.wait(_FINISH_WAIT_SECONDS)
    thread.join(_FINISH_WAIT_SECONDS)
    assert _file(root).is_file()


def test_a_record_reads_back_a_path_that_is_not_utf8_included(tmp_path: Path) -> None:
    store = StartedRoundStore(tmp_path, _STATE, _BRANCH)
    assert store.read() is None
    started = StartedRound(_LABEL, _HEAD, {"é.py": "absent", os.fsdecode(b"\xff.py"): "absent"})
    store.write(started)
    assert store.read() == started
    assert [path for path in tmp_path.rglob("*") if path.is_file()] == [_file(tmp_path)]
    store.clear()
    store.clear()
    assert store.read() is None


def test_the_changes_of_a_record_read_back_cannot_be_assigned(tmp_path: Path) -> None:
    store = StartedRoundStore(tmp_path, _STATE, _BRANCH)
    store.write(StartedRound(_LABEL, _HEAD, {"app.py": "absent"}))
    started = store.read()
    assert started is not None
    with pytest.raises(TypeError):
        started.changes["other.py"] = "absent"  # type: ignore[index]


_VALID: dict[str, object] = {"version": 1, "label": _LABEL, "head": _HEAD, "changes": {}}


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"\xff",
        b"[]",
        b"{}",
        json.dumps({**_VALID, "version": 2}).encode(),
        json.dumps({**_VALID, "label": 1}).encode(),
        json.dumps({**_VALID, "head": None}).encode(),
        json.dumps({**_VALID, "head": "HEAD"}).encode(),
        json.dumps({**_VALID, "changes": []}).encode(),
        json.dumps({**_VALID, "changes": {"a": 1}}).encode(),
        json.dumps({**_VALID, "more": 1}).encode(),
    ],
)
def test_an_undecodable_record_reads_as_none(tmp_path: Path, raw: bytes) -> None:
    store = StartedRoundStore(tmp_path, _STATE, _BRANCH)
    store.write(StartedRound(_LABEL, _HEAD, {}))
    assert store.read() == StartedRound(_LABEL, _HEAD, {})
    _file(tmp_path).write_bytes(raw)
    assert store.read() is None


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        started_round_path(tmp_path, _STATE, "")
    assert str(raised.value) == "a walk's branch is empty"
