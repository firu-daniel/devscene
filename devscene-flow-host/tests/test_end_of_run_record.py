"""The rule this file exists to enforce: branch `b`'s record of what was uncommitted before the
first end-of-run fix, and of the commit `HEAD` named then, is kept in its own file,
`<stateDir>/.flow_walker_state/end_of_run_checks/<quote(b, safe="")>.json`; no file is `None`, an
empty mapping is a record, a file that cannot be decoded is no commit and an empty mapping, one
without the `parked` key is not parked, and a path that is not UTF-8 survives the round trip.
`unfinished_end_of_run` is true only while the
ledger `HEAD` holds has `R5` resolved, done or skipped, and the branch has a record, an undecodable
one included; an `R5` tick on disk alone and a `HEAD` with no ledger make it false.
`unfinished_docs_end_of_run` is true only while the checklist `HEAD` holds has an entry and no open
one, whatever the one on disk holds, and the branch has a record, an undecodable one included; a
`HEAD` with no checklist makes it false, a finished ledger there included, and a checklist there
that is not UTF-8 is a `RecordError`.
`left_by_an_older_run` is true when the commit the record names holds no ledger, a ledger with
another header than `HEAD`'s, or one with `R5` open or absent; it is false for the round's own
record, with no record, with one that cannot be decoded and with one whose commit the repository
lacks, and a ledger that is not UTF-8 is a `RecordError`.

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
    left_by_an_older_run,
    unfinished_docs_end_of_run,
    unfinished_end_of_run,
)
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git, init_repo

_DIRECTORY = ("state", ".flow_walker_state", "end_of_run_checks")
_HEAD: Final = "0a1b" * 10
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_TICKED: Final = "- [x] A document\n- [x] Another document\n"
_OPEN: Final = "- [x] A document\n- [ ] Another document\n"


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


def test_a_parked_record_reads_back_parked(tmp_path: Path) -> None:
    _record(tmp_path).write(RecordedTree(_HEAD, {"a.md": "absent"}, parked=True))
    assert _record(tmp_path).read() == RecordedTree(_HEAD, {"a.md": "absent"}, parked=True)


def test_a_file_without_the_parked_key_is_not_parked(tmp_path: Path) -> None:
    path = tmp_path.joinpath(*_DIRECTORY, "feat%2Fx.json")
    path.parent.mkdir(parents=True)
    path.write_bytes(b'{"version": 1, "head": "0a1b", "changes": {"a.md": "absent"}}')
    assert _record(tmp_path).read() == RecordedTree("0a1b", {"a.md": "absent"}, parked=False)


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


@pytest.mark.parametrize(
    ("checklist", "recorded", "expected"),
    [
        (_TICKED, True, True),
        (_TICKED, False, False),
        (_OPEN, True, False),
        ("# No entry\n", True, False),
    ],
    ids=["all-ticked", "no-record", "one-open", "no-entry"],
)
def test_a_docs_run_is_unfinished_only_with_every_box_ticked_and_a_record(
    tmp_path: Path, checklist: str, recorded: bool, expected: bool
) -> None:
    root = _repo(tmp_path, _CHECKLIST, checklist)
    if recorded:
        _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert unfinished_docs_end_of_run(root, "state", "feat_x") is expected


def test_an_undecodable_record_leaves_a_docs_run_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, _CHECKLIST, _TICKED)
    _write(root, "state/.flow_walker_state/end_of_run_checks/feat_x.json", "not json")
    assert unfinished_docs_end_of_run(root, "state", "feat_x") is True


@pytest.mark.parametrize(
    ("at_head", "on_disk", "expected"), [(_OPEN, _TICKED, False), (_TICKED, _OPEN, True)]
)
def test_only_the_checklist_at_head_is_read(
    tmp_path: Path, at_head: str, on_disk: str, expected: bool
) -> None:
    root = _repo(tmp_path, _CHECKLIST, at_head)
    _write(root, _CHECKLIST, on_disk)
    _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert unfinished_docs_end_of_run(root, "state", "feat_x") is expected


def test_a_finished_ledger_does_not_stand_in_for_a_checklist_head_lacks(tmp_path: Path) -> None:
    root = _repo(tmp_path, _LEDGER, _round_ledger("x"))
    _write(root, _CHECKLIST, _TICKED)
    _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert unfinished_docs_end_of_run(root, "state", "feat_x") is False


def test_a_checklist_that_is_not_utf_8_is_a_record_error(tmp_path: Path) -> None:
    root = _repo(tmp_path, "a.md", "a\n")
    path = _write(root, _CHECKLIST, "")
    path.write_bytes(b"- [x] caf\xe9\n")
    commit(root, [path], "two")
    with pytest.raises(RecordError) as raised:
        unfinished_docs_end_of_run(root, "state", "feat_x")
    assert str(raised.value) == f"{path}: not UTF-8 text"


_ROUND_2: Final = "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"


def _repo_after_a_record(tmp_path: Path, then: str | None) -> Path:
    """A repository whose record names a commit holding the ledger `then`, and whose `HEAD`, a later
    commit, holds round 2's with `R5` done."""
    root = _repo(tmp_path, "a.md", "a\n")
    if then is not None:
        commit(root, [_write(root, _LEDGER, then)], "two")
    head = git(root, "rev-parse", "HEAD").strip()
    _record(root, "feat_x").write(RecordedTree(head, {}))
    ended = _write(root, _LEDGER, f"{_ROUND_2}- [x] R5. Round complete\n")
    commit(root, [ended, _write(root, "a.md", "b\n")], "three")
    return root


@pytest.mark.parametrize(
    ("then", "expected"),
    [
        (f"{_ROUND_2}- [x] R5. Round complete\n", False),
        (f"{_ROUND_2}- [-] R5. Round complete\n", False),
        ("# Flow progress — feat_x   (engine: task)\n\n- [x] D. Run complete\n", True),
        (
            "# Flow progress — feat_x   (engine: user_review, round 1)\n\n"
            "- [x] R5. Round complete\n",
            True,
        ),
        (f"{_ROUND_2}- [ ] R5. Round complete\n", True),
        (f"{_ROUND_2}- [x] R3. Fixes implemented\n", True),
        (None, True),
    ],
    ids=[
        "this-round",
        "this-round-r5-skipped",
        "task-run",
        "earlier-round",
        "r5-open",
        "no-r5",
        "no-ledger",
    ],
)
def test_a_record_is_an_older_runs_unless_its_commit_holds_this_rounds_end(
    tmp_path: Path, then: str | None, expected: bool
) -> None:
    root = _repo_after_a_record(tmp_path, then)
    assert left_by_an_older_run(root, "state", "feat_x") is expected


def test_a_record_nothing_can_be_shown_about_is_not_called_an_older_runs(tmp_path: Path) -> None:
    root = _repo_after_a_record(tmp_path, None)
    _record(root, "feat_x").write(RecordedTree(_HEAD, {}))
    assert left_by_an_older_run(root, "state", "feat_x") is False
    _write(root, "state/.flow_walker_state/end_of_run_checks/feat_x.json", "not json")
    assert left_by_an_older_run(root, "state", "feat_x") is False
    _record(root, "feat_x").clear()
    assert left_by_an_older_run(root, "state", "feat_x") is False


def test_a_ledger_at_the_records_commit_that_is_not_utf_8_is_a_record_error(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path, "a.md", "a\n")
    path = _write(root, _LEDGER, "")
    path.write_bytes(b"- [x] R5. caf\xe9\n")
    commit(root, [path], "two")
    head = git(root, "rev-parse", "HEAD").strip()
    _record(root, "feat_x").write(RecordedTree(head, {}))
    commit(root, [_write(root, _LEDGER, f"{_ROUND_2}- [x] R5. Round complete\n")], "three")
    with pytest.raises(RecordError) as raised:
        left_by_an_older_run(root, "state", "feat_x")
    assert str(raised.value) == f"{path} at {head}: not UTF-8 text"
