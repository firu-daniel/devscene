"""The rule this file exists to enforce: branch `b`'s started fix is kept in its own file,
`<stateDir>/.flow_walker_state/open_fix/<quote(b, safe="")>.json`, as `{"version": 1, "unit": …}`;
an absent file reads as `None`; a document not in that shape is refused with a `ValueError` naming
the file; nothing the store writes lands outside `open_fix/`; the discard of a saved walk keeps
it; and `open_fix_callbacks`' pick writes the label and its commit clears it, each only once it
holds `RefusalStore`'s lock.

Every file is planted under `tmp_path`; every expected value is a literal written from the rules.
"""

import threading
from collections.abc import Callable
from pathlib import Path

import pytest

from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.open_fix import OpenFixStore, open_fix_callbacks, open_fix_path
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import walk_state_path

_UNIT = "Finding 1 of user-review round 2"
_DIRECTORY = ("state", ".flow_walker_state", "open_fix")
_FILE = "feat%2Fx.json"
_BOUNDED_WAIT_SECONDS = 0.5
_FINISH_WAIT_SECONDS = 10.0


def _store(tmp_path: Path) -> OpenFixStore:
    return OpenFixStore(tmp_path, "state", "feat/x")


def test_the_file_is_under_the_open_fix_directory(tmp_path: Path) -> None:
    assert open_fix_path(tmp_path, "state", "feat/x") == tmp_path.joinpath(*_DIRECTORY, _FILE)


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        open_fix_path(tmp_path, "state", "")
    assert str(raised.value) == "a walk's branch is empty"


def test_a_write_reads_back_and_the_next_replaces_it(tmp_path: Path) -> None:
    store = _store(tmp_path)
    assert store.read() is None
    store.write("Finding 1 of user-review round 1")
    store.write(_UNIT)
    assert store.read() == _UNIT
    written = [path for path in tmp_path.rglob("*") if path.is_file()]
    assert written == [tmp_path.joinpath(*_DIRECTORY, _FILE)]
    assert written[0].read_text(encoding="utf-8") == (
        '{"version": 1, "unit": "Finding 1 of user-review round 2"}'
    )


def test_clear_removes_the_record_and_a_second_clear_is_harmless(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(_UNIT)
    store.clear()
    assert store.read() is None
    store.clear()


def test_discarding_the_walk_keeps_the_record(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(_UNIT)
    walk = walk_state_path(tmp_path, "state", "feat/x", "user_review_fixes")
    walk.parent.mkdir(parents=True)
    walk.write_text("{}", encoding="utf-8")
    discard_walk(tmp_path, "state", "feat/x", ["user_review_fixes"])
    assert not walk.exists()
    assert store.read() == _UNIT


def test_a_pick_writes_the_label_and_a_commit_clears_it(tmp_path: Path) -> None:
    on_picked, on_committed = open_fix_callbacks(tmp_path, "state", "feat/x")
    on_picked(_UNIT)
    assert _store(tmp_path).read() == _UNIT
    on_committed(_UNIT)
    assert _store(tmp_path).read() is None


def _waits_for_the_lock(tmp_path: Path, call: Callable[[], None]) -> str | None:
    """Runs `call` under a held lock; returns the record as it was before the release."""
    with RefusalStore(tmp_path, "state", "feat/x").lock():
        worker = threading.Thread(target=call)
        worker.start()
        worker.join(_BOUNDED_WAIT_SECONDS)
        assert worker.is_alive()
        held = _store(tmp_path).read()
    worker.join(_FINISH_WAIT_SECONDS)
    assert not worker.is_alive()
    return held


def test_a_pick_writes_only_once_it_holds_the_lock(tmp_path: Path) -> None:
    on_picked, _ = open_fix_callbacks(tmp_path, "state", "feat/x")
    assert _waits_for_the_lock(tmp_path, lambda: on_picked(_UNIT)) is None
    assert _store(tmp_path).read() == _UNIT


def test_a_commit_clears_only_once_it_holds_the_lock(tmp_path: Path) -> None:
    _, on_committed = open_fix_callbacks(tmp_path, "state", "feat/x")
    _store(tmp_path).write(_UNIT)
    assert _waits_for_the_lock(tmp_path, lambda: on_committed(_UNIT)) == _UNIT
    assert _store(tmp_path).read() is None


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b"", "not valid JSON"),
        (b"\xff", "not valid JSON"),
        (b"[]", "the document is not an object"),
        (b'{"version": 2, "unit": "a"}', "version 2 is not 1"),
        (b'{"version": true, "unit": "a"}', "version true is not 1"),
        (b'{"version": 1}', "the document has no unit"),
        (b'{"unit": "a"}', "the document has no version"),
        (b'{"version": 1, "unit": "a", "b": 0}', 'the document has an unexpected key "b"'),
        (b'{"version": 1, "unit": null}', "unit is not a string"),
    ],
)
def test_a_malformed_record_is_refused_naming_the_file(
    tmp_path: Path, data: bytes, reason: str
) -> None:
    path = tmp_path.joinpath(*_DIRECTORY, _FILE)
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    with pytest.raises(ValueError) as raised:
        _store(tmp_path).read()
    assert str(raised.value) == f"{path}: {reason}"
