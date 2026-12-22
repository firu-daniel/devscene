"""The rule this file exists to enforce: branch `b`'s record of what was uncommitted before the
first end-of-run fix, and of the commit `HEAD` named then, is kept in its own file,
`<stateDir>/.flow_walker_state/end_of_run_checks/<quote(b, safe="")>.json`; no file is `None`, an
empty mapping is a record, a file that cannot be decoded is no commit and an empty mapping, and a
path that is not UTF-8 survives the round trip. `unfinished_end_of_run` is true only while the
ledger `HEAD` holds has `R5` resolved, done or skipped, and the branch has a record, an undecodable
one included; an `R5` tick on disk alone and a `HEAD` with no ledger make it false.

Every file is planted under `tmp_path`; every expected value is a literal written from the rules.

Deliberately not covered:
- `RefusalStore`'s lock, which the caller holds.
- The launch that leaves the whole tree out: `tests/test_engine_run.py`.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.end_of_run_record import (
    EndOfRunRecord,
    RecordedTree,
    end_of_run_record_path,
    unfinished_end_of_run,
)
from round_fixtures import commit, init_repo

_DIRECTORY = ("state", ".flow_walker_state", "end_of_run_checks")
_HEAD: Final = "0a1b" * 10
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _record(tmp_path: Path, branch: str = "feat/x") -> EndOfRunRecord:
    return EndOfRunRecord(tmp_path, "state", branch)


def test_a_slash_is_encoded_under_the_records_own_directory(tmp_path: Path) -> None:
    assert end_of_run_record_path(tmp_path, "state", "feat/x") == (
        tmp_path / "state" / ".flow_walker_state" / "end_of_run_checks" / "feat%2Fx.json"
    )


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        end_of_run_record_path(tmp_path, "state", "")
    assert str(raised.value) == "a walk's branch is empty"


def test_no_file_is_none(tmp_path: Path) -> None:
    assert _record(tmp_path).read() is None


def test_an_empty_mapping_is_a_record(tmp_path: Path) -> None:
    _record(tmp_path).write(RecordedTree(_HEAD, {}))
    assert _record(tmp_path).read() == RecordedTree(_HEAD, {})


def test_a_write_reads_back_and_replaces_the_one_before(tmp_path: Path) -> None:
    record = _record(tmp_path)
    record.write(RecordedTree("1" * 40, {"old.md": "absent"}))
    record.write(RecordedTree(_HEAD, {"a b.md": "100644 0a1b", "gone.md": "absent"}))
    assert _record(tmp_path).read() == RecordedTree(
        _HEAD, {"a b.md": "100644 0a1b", "gone.md": "absent"}
    )
    assert [path.name for path in tmp_path.joinpath(*_DIRECTORY).iterdir()] == ["feat%2Fx.json"]


def test_a_path_that_is_not_utf_8_keeps_its_bytes(tmp_path: Path) -> None:
    _record(tmp_path).write(RecordedTree(_HEAD, {os.fsdecode(b"caf\xe9/\xc3\xa9.md"): "absent"}))
    tree = _record(tmp_path).read()
    assert tree is not None
    assert [os.fsencode(path) for path in tree.changes] == [b"caf\xe9/\xc3\xa9.md"]


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"not json",
        b"\xff\xfe",
        b"[]",
        b'{"version": 1, "head": "0a1b"}',
        b'{"version": 2, "head": "0a1b", "changes": {"a.md": "absent"}}',
        b'{"version": 1, "head": "0a1b", "changes": ["a.md"]}',
        b'{"version": 1, "head": "0a1b", "changes": {"a.md": 1}}',
        b'{"version": 1, "changes": {"a.md": "absent"}}',
        b'{"version": 1, "head": null, "changes": {"a.md": "absent"}}',
    ],
)
def test_an_undecodable_file_is_no_commit_and_an_empty_mapping(tmp_path: Path, raw: bytes) -> None:
    path = tmp_path.joinpath(*_DIRECTORY, "feat%2Fx.json")
    path.parent.mkdir(parents=True)
    path.write_bytes(raw)
    assert _record(tmp_path).read() == RecordedTree(None, {})


def test_clear_removes_the_file_and_a_second_clear_is_harmless(tmp_path: Path) -> None:
    record = _record(tmp_path)
    record.write(RecordedTree(_HEAD, {"a.md": "absent"}))
    record.clear()
    assert record.read() is None
    record.clear()
    assert record.read() is None


def test_branches_that_differ_only_by_a_slash_are_kept_apart(tmp_path: Path) -> None:
    _record(tmp_path, "feat/x").write(RecordedTree(_HEAD, {"a.md": "absent"}))
    _record(tmp_path, "feat_x").write(RecordedTree(_HEAD, {"b.md": "absent"}))
    _record(tmp_path, "feat%2Fx").write(RecordedTree(_HEAD, {"c.md": "absent"}))
    assert _record(tmp_path, "feat/x").read() == RecordedTree(_HEAD, {"a.md": "absent"})
    assert _record(tmp_path, "feat_x").read() == RecordedTree(_HEAD, {"b.md": "absent"})
    _record(tmp_path, "feat/x").clear()
    assert _record(tmp_path, "feat%2Fx").read() == RecordedTree(_HEAD, {"c.md": "absent"})


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _round_ledger(complete: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 1)\n\n"
        f"- [x] R5c. Clarification digest resolved\n- [{complete}] R5. Round complete\n"
    )


def _repo(tmp_path: Path, rel: str, text: str) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    commit(root, [_write(root, rel, text)], "one")
    return root


@pytest.mark.parametrize(
    ("complete", "recorded", "expected"),
    [("x", True, True), ("-", True, True), ("x", False, False), (" ", True, False)],
    ids=["r5-done", "r5-skipped", "no-record", "r5-open"],
)
def test_the_step_is_unfinished_only_with_r5_resolved_and_a_record(
    tmp_path: Path, complete: str, recorded: bool, expected: bool
) -> None:
    root = _repo(tmp_path, _LEDGER, _round_ledger(complete))
    if recorded:
        _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert unfinished_end_of_run(root, "state", "feat_x") is expected


def test_an_undecodable_record_leaves_the_step_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, _LEDGER, _round_ledger("x"))
    _write(root, "state/.flow_walker_state/end_of_run_checks/feat_x.json", "not json")
    assert unfinished_end_of_run(root, "state", "feat_x") is True


def test_an_r5_tick_on_disk_alone_leaves_a_record_uncounted(tmp_path: Path) -> None:
    root = _repo(tmp_path, _LEDGER, _round_ledger(" "))
    _write(root, _LEDGER, _round_ledger("x"))
    _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert unfinished_end_of_run(root, "state", "feat_x") is False


def test_a_record_does_not_count_when_head_holds_no_ledger(tmp_path: Path) -> None:
    root = _repo(tmp_path, "a.md", "a\n")
    _write(root, _LEDGER, _round_ledger("x"))
    _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert unfinished_end_of_run(root, "state", "feat_x") is False
