"""The rule this file exists to enforce: branch `b`'s terminal run is kept in its own file,
`<stateDir>/.flow_walker_state/terminal_runs/<quote(b, safe="")>.json`, with a `version`; every
field reads back as written, a GraphScene result included; a missing file and one that does not
decode are both `None`; `write` and `clear` take `RefusalStore`'s lock and change nothing without
it; a second `lock()` is refused at once; and nothing is written outside `terminal_runs/` but
`RefusalStore`'s own lock file. `refusal_of` answers `None` for the current hand-out and one literal
line for each cause, and changes no file; a walk written again with the same bytes is a cause. A
record that hands no agent out is judged by the same rules.

Every file is planted under `tmp_path`; every expected value is a literal written from the rules.

Deliberately not covered: an `OSError` other than a missing file, which propagates.
"""

import json
import os
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed, Failed

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.terminal_record import (
    HandOut,
    StoredResult,
    TerminalBusyError,
    TerminalRecord,
    TerminalRecordStore,
    forget_return,
    new_step,
    place_digests,
    refusal_of,
    return_file,
    terminal_record_path,
)

_STATE: Final = "state/.flow_walker_state"
_FILE: Final = f"{_STATE}/terminal_runs/feat%2Fx.json"
_CALL_LOCK: Final = f"{_STATE}/terminal_runs/feat%2Fx.json.lock"
_REFUSAL_LOCK: Final = f"{_STATE}/round_refusals/feat%2Fx.json.lock"
_WALK: Final = f"{_STATE}/docs_catalog_documents/feat%2Fx.json"
_PROGRESS: Final = f"{_STATE}/docs_progress/feat%2Fx.json"
_WRITER_RETURN: Final = "state/scratch/flow-walker-feat_x/writer.md"
_REVIEWER_RETURN: Final = "state/scratch/flow-walker-feat_x/reviewer.md"
_COMMAND: Final = "/devscene:branch-start-docs-autonomous feat/x"
# The stamp of a walk of the bytes `abc`, last written at 5000 ns.
_WALK_STAMP: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad:5000"
# The SHA-256 of no bytes.
_EMPTY: Final = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

_RECORD: Final = TerminalRecord(
    step="0a1b2c3d",
    flow="docs_catalog_documents",
    handed_out=(
        HandOut(
            node="writer",
            agent="docs-writer",
            results=(StoredResult("failed", None, None, "infra", "no return object — 'α'"),),
            waiting=True,
        ),
        HandOut(
            node="reviewer",
            agent="docs-reviewer",
            results=(StoredResult("completed", "PASS", "one line", None, None),),
            waiting=False,
        ),
    ),
    row_state={"entry": "walk-store", "counts": [1, 2], "nested": {"on": True, "off": None}},
    checklist="c1",
    users_paths=("notes.md", "docs/\udcff.md"),
    walk=_WALK_STAMP,
    progress=_EMPTY,
)
_DOCUMENT: Final[dict[str, object]] = {
    "version": 1,
    "step": "0a1b2c3d",
    "flow": "docs_catalog_documents",
    "handed_out": [
        {
            "node": "writer",
            "agent": "docs-writer",
            "results": [
                {
                    "kind": "failed",
                    "outcome": None,
                    "detail": None,
                    "failure": "infra",
                    "reason": "no return object — 'α'",
                }
            ],
            "waiting": True,
        },
        {
            "node": "reviewer",
            "agent": "docs-reviewer",
            "results": [
                {
                    "kind": "completed",
                    "outcome": "PASS",
                    "detail": "one line",
                    "failure": None,
                    "reason": None,
                }
            ],
            "waiting": False,
        },
    ],
    "row_state": {"entry": "walk-store", "counts": [1, 2], "nested": {"on": True, "off": None}},
    "checklist": "c1",
    "users_paths": ["notes.md", "docs/\udcff.md"],
    "walk": _WALK_STAMP,
    "progress": _EMPTY,
}
_COMPLETED: Final[dict[str, object]] = {
    "kind": "completed",
    "outcome": "PASS",
    "detail": None,
    "failure": None,
    "reason": None,
}


def _store(
    tmp_path: Path, branch: str = "feat/x", *, lock_timeout: float = 120.0
) -> TerminalRecordStore:
    return TerminalRecordStore(tmp_path, "state", branch, lock_timeout=lock_timeout)


def _plant(tmp_path: Path, name: str, data: bytes) -> None:
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _files(tmp_path: Path) -> dict[str, bytes]:
    return {
        path.relative_to(tmp_path).as_posix(): path.read_bytes()
        for path in tmp_path.rglob("*")
        if path.is_file()
    }


def _one_result(**changes: object) -> dict[str, object]:
    """The document with one hand-out holding one `completed` result, changed."""
    result = {**_COMPLETED, **changes}
    item = {"node": "writer", "agent": "docs-writer", "results": [result], "waiting": True}
    return {**_DOCUMENT, "handed_out": [item]}


@pytest.mark.parametrize(
    "result",
    [
        Completed("PASS"),
        Completed("FAIL", "two claims have no source"),
        Failed("infra", "no return object"),
        Failed("agent", "blocked"),
        Failed("undelivered", "overloaded"),
    ],
)
def test_a_result_is_carried_there_and_back(result: Completed | Failed) -> None:
    assert StoredResult.from_result(result).to_result() == result


@pytest.mark.parametrize(
    "stored",
    [
        StoredResult("completed", None, None, "infra", "why"),
        StoredResult("failed", "PASS", None, None, "why"),
        StoredResult("failed", "PASS", None, "infra", None),
    ],
)
def test_a_result_without_its_own_fields_is_refused(stored: StoredResult) -> None:
    with pytest.raises(ValueError):
        stored.to_result()


def test_a_step_is_a_new_token_of_eight_hex_digits() -> None:
    first, second = new_step(), new_step()
    assert first != second
    assert len(first) == 8
    assert set(first) <= set("0123456789abcdef")


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        terminal_record_path(tmp_path, "state", "")
    assert str(raised.value) == "a walk's branch is empty"


def test_every_field_reads_back(tmp_path: Path) -> None:
    _store(tmp_path).write(_RECORD)
    read = _store(tmp_path).read()
    assert read == _RECORD
    assert read is not None
    assert [result.to_result() for item in read.handed_out for result in item.results] == [
        Failed("infra", "no return object — 'α'"),
        Completed("PASS", "one line"),
    ]


def test_a_record_with_nothing_optional_reads_back(tmp_path: Path) -> None:
    bare = TerminalRecord("0a1b2c3d", "f", (), {}, None, (), None, None)
    _store(tmp_path).write(bare)
    assert _store(tmp_path).read() == bare


def test_the_row_state_cannot_be_assigned() -> None:
    with pytest.raises(TypeError):
        _RECORD.row_state["entry"] = "other"  # type: ignore[index]


def test_the_written_document_has_the_stated_shape(tmp_path: Path) -> None:
    _store(tmp_path).write(_RECORD)
    assert json.loads((tmp_path / _FILE).read_bytes()) == _DOCUMENT


def test_a_missing_file_is_none(tmp_path: Path) -> None:
    assert _store(tmp_path).read() is None


def test_the_planted_document_decodes(tmp_path: Path) -> None:
    _plant(tmp_path, _FILE, json.dumps(_DOCUMENT).encode())
    assert _store(tmp_path).read() == _RECORD


@pytest.mark.parametrize(
    "data",
    [json.dumps(_DOCUMENT).encode()[:-1], b"", b"\xff\xfe", b"[]"],
    ids=["truncated", "empty", "not-utf-8", "not-an-object"],
)
def test_a_file_that_does_not_decode_is_none(tmp_path: Path, data: bytes) -> None:
    _plant(tmp_path, _FILE, data)
    assert _store(tmp_path).read() is None


@pytest.mark.parametrize("key", list(_DOCUMENT))
def test_a_document_without_one_of_its_keys_is_none(tmp_path: Path, key: str) -> None:
    document = {k: v for k, v in _DOCUMENT.items() if k != key}
    _plant(tmp_path, _FILE, json.dumps(document).encode())
    assert _store(tmp_path).read() is None


@pytest.mark.parametrize(
    "document",
    [
        {**_DOCUMENT, "version": 2},
        {**_DOCUMENT, "version": "1"},
        {**_DOCUMENT, "version": True},
        {**_DOCUMENT, "extra": 0},
        {**_DOCUMENT, "step": None},
        {**_DOCUMENT, "flow": 1},
        {**_DOCUMENT, "handed_out": {}},
        {**_DOCUMENT, "handed_out": ["writer"]},
        {**_DOCUMENT, "handed_out": [{"node": "writer"}]},
        {
            **_DOCUMENT,
            "handed_out": [{"node": "n", "agent": "a", "results": [], "waiting": 1}],
        },
        {**_DOCUMENT, "row_state": []},
        {**_DOCUMENT, "checklist": 1},
        {**_DOCUMENT, "users_paths": "notes.md"},
        {**_DOCUMENT, "users_paths": [1]},
        {**_DOCUMENT, "walk": 1},
        {**_DOCUMENT, "progress": 1},
        _one_result(kind="done"),
        _one_result(outcome=None),
        _one_result(reason="why"),
        _one_result(extra=0),
        _one_result(kind="failed", outcome=None, failure="other", reason="why"),
        _one_result(kind="failed", outcome=None, failure="infra", reason=None),
        _one_result(kind="failed", failure="infra", reason="why"),
    ],
)
def test_a_wrong_version_key_or_type_is_none(tmp_path: Path, document: dict[str, object]) -> None:
    _plant(tmp_path, _FILE, json.dumps(document).encode())
    assert _store(tmp_path).read() is None


def test_the_changed_result_cases_start_from_a_document_that_decodes(tmp_path: Path) -> None:
    _plant(tmp_path, _FILE, json.dumps(_one_result()).encode())
    read = _store(tmp_path).read()
    assert read is not None
    assert read.handed_out[0].results == (StoredResult("completed", "PASS", None, None, None),)


def test_another_branchs_record_is_never_read_or_cleared(tmp_path: Path) -> None:
    _store(tmp_path, "feat/y").write(_RECORD)
    assert _store(tmp_path).read() is None
    _store(tmp_path).clear()
    assert _store(tmp_path, "feat/y").read() == _RECORD


def test_a_slash_stays_one_file_and_nothing_else_is_written_but_the_locks(tmp_path: Path) -> None:
    store = _store(tmp_path)
    with store.lock():
        store.write(_RECORD)
        store.write(replace(_RECORD, step="ffffffff"))
        store.read()
    assert set(_files(tmp_path)) == {_FILE, _CALL_LOCK, _REFUSAL_LOCK}
    store.clear()
    store.clear()
    assert set(_files(tmp_path)) == {_CALL_LOCK, _REFUSAL_LOCK}


def test_a_second_call_is_refused_while_the_first_runs(tmp_path: Path) -> None:
    with _store(tmp_path).lock():
        with pytest.raises(TerminalBusyError) as raised:
            with _store(tmp_path).lock():
                pytest.fail("the second call took the lock")
        assert str(raised.value) == "another call for branch feat/x is still running"
        with _store(tmp_path, "feat/y").lock():
            pass
    with _store(tmp_path).lock():
        pass


@pytest.mark.parametrize(
    ("change", "after"),
    [
        (lambda store: store.write(replace(_RECORD, step="ffffffff")), "ffffffff"),
        (lambda store: store.clear(), None),
    ],
    ids=["write", "clear"],
)
def test_a_change_needs_the_refusal_lock_and_not_the_call_lock(
    tmp_path: Path, change: Callable[[TerminalRecordStore], None], after: str | None
) -> None:
    store = _store(tmp_path, lock_timeout=0)
    store.write(_RECORD)
    before = (tmp_path / _FILE).read_bytes()
    with store.lock():
        with RefusalStore(tmp_path, "state", "feat/x").lock():
            with pytest.raises(TimeoutError):
                change(store)
            assert (tmp_path / _FILE).read_bytes() == before
        change(store)
    read = store.read()
    assert (None if read is None else read.step) == after


def test_a_return_file_is_in_the_branchs_scratch_directory(tmp_path: Path) -> None:
    assert return_file(tmp_path, "state", "feat/x", "writer") == tmp_path / _WRITER_RETURN


def test_forgetting_a_return_removes_that_file_alone(tmp_path: Path) -> None:
    _plant(tmp_path, _WRITER_RETURN, b"a")
    _plant(tmp_path, _REVIEWER_RETURN, b"b")
    forget_return(tmp_path / _WRITER_RETURN)
    forget_return(tmp_path / _WRITER_RETURN)
    assert _files(tmp_path) == {_REVIEWER_RETURN: b"b"}


def _plant_walk(tmp_path: Path) -> None:
    _plant(tmp_path, _WALK, b"abc")
    os.utime(tmp_path / _WALK, ns=(5000, 5000))


def test_the_place_is_the_walks_stamp_and_the_progress_files_digest(tmp_path: Path) -> None:
    def digests() -> tuple[str | None, str | None]:
        return place_digests(tmp_path, "state", "feat/x", "docs_catalog_documents")

    assert digests() == (None, None)
    _plant_walk(tmp_path)
    assert digests() == (_WALK_STAMP, None)
    _plant(tmp_path, _PROGRESS, b"")
    assert digests() == (_WALK_STAMP, _EMPTY)


def _refusal(tmp_path: Path, record: TerminalRecord | None, step: str = "0a1b2c3d") -> str | None:
    before = _files(tmp_path)
    refusal = refusal_of(
        record,
        step=step,
        repo_root=tmp_path,
        state_dir="state",
        branch="feat/x",
        reentry_command=_COMMAND,
    )
    assert _files(tmp_path) == before
    return refusal


def _plant_current(tmp_path: Path) -> None:
    """The files `_RECORD` was handed out over, and the one return it waits for."""
    _plant_walk(tmp_path)
    _plant(tmp_path, _PROGRESS, b"")
    _plant(tmp_path, _WRITER_RETURN, b"the return")


def test_a_current_hand_out_is_not_refused(tmp_path: Path) -> None:
    _plant_current(tmp_path)
    assert _refusal(tmp_path, _RECORD) is None


def test_a_hand_out_over_no_walk_and_no_progress_is_current_while_both_stay_absent(
    tmp_path: Path,
) -> None:
    _plant(tmp_path, _WRITER_RETURN, b"the return")
    assert _refusal(tmp_path, replace(_RECORD, walk=None, progress=None)) is None


def test_no_record_is_refused(tmp_path: Path) -> None:
    _plant_current(tmp_path)
    assert _refusal(tmp_path, None) == (
        "no agents are handed out for this branch; "
        "type /devscene:branch-start-docs-autonomous feat/x again"
    )


def test_another_step_is_refused(tmp_path: Path) -> None:
    _plant_current(tmp_path)
    assert _refusal(tmp_path, _RECORD, step="deadbeef") == (
        "step deadbeef is not the one handed out last; "
        "type /devscene:branch-start-docs-autonomous feat/x again"
    )


@pytest.mark.parametrize("data", [b"abcd", None], ids=["changed", "removed"])
@pytest.mark.parametrize(
    ("name", "line"),
    [
        (
            _WALK,
            "another run went on in between: the saved walk has changed; "
            "type /devscene:branch-start-docs-autonomous feat/x again",
        ),
        (
            _PROGRESS,
            "another run went on in between: the docs progress file has changed; "
            "type /devscene:branch-start-docs-autonomous feat/x again",
        ),
    ],
    ids=["walk", "progress"],
)
def test_a_place_another_run_moved_is_refused(
    tmp_path: Path, name: str, line: str, data: bytes | None
) -> None:
    _plant_current(tmp_path)
    if data is None:
        (tmp_path / name).unlink()
    else:
        _plant(tmp_path, name, data)
    assert _refusal(tmp_path, _RECORD) == line


def test_a_walk_written_again_with_the_same_bytes_is_refused(tmp_path: Path) -> None:
    _plant_current(tmp_path)
    _plant(tmp_path, _WALK, b"abc")
    assert _refusal(tmp_path, _RECORD) == (
        "another run went on in between: the saved walk has changed; "
        "type /devscene:branch-start-docs-autonomous feat/x again"
    )


def test_an_absent_return_of_a_waiting_node_is_refused(tmp_path: Path) -> None:
    _plant_current(tmp_path)
    (tmp_path / _WRITER_RETURN).unlink()
    assert _refusal(tmp_path, _RECORD) == (
        "the return file of writer is absent: "
        f"{tmp_path}/state/scratch/flow-walker-feat_x/writer.md"
    )


def _waiting(tmp_path: Path) -> TerminalRecord | None:
    """A record that hands no agent out, written over the planted walk and read back."""
    _plant_walk(tmp_path)
    _store(tmp_path).write(replace(_RECORD, handed_out=(), progress=None))
    return _store(tmp_path).read()


def test_a_record_with_no_hand_out_is_current_with_its_own_step(tmp_path: Path) -> None:
    record = _waiting(tmp_path)
    assert record is not None
    assert record.handed_out == ()
    assert _refusal(tmp_path, record) is None


def test_a_record_with_no_hand_out_is_refused_with_another_step(tmp_path: Path) -> None:
    assert _refusal(tmp_path, _waiting(tmp_path), step="deadbeef") == (
        "step deadbeef is not the one handed out last; "
        "type /devscene:branch-start-docs-autonomous feat/x again"
    )


def test_a_record_with_no_hand_out_is_refused_once_the_walk_has_moved(tmp_path: Path) -> None:
    record = _waiting(tmp_path)
    _plant(tmp_path, _WALK, b"abcd")
    assert _refusal(tmp_path, record) == (
        "another run went on in between: the saved walk has changed; "
        "type /devscene:branch-start-docs-autonomous feat/x again"
    )
