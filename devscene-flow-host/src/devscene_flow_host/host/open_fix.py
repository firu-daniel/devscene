"""The fix a user-review round's drive has started and not landed: the host's own per-branch file.

Branch `b`'s file is `<repo_root>/<stateDir>/.flow_walker_state/open_fix/<quote(b, safe="")>.json`.
This module stores and reads, and `open_fix_callbacks` is the one place the fix loop's writing rule
is held; which drive passes those callbacks is the caller's.

The rule:
- The record is one text, the started fix's `host/entry_loop.py` → `park_unit`, kept as
  `{"version": 1, "unit": <text>}`. `read` is `None` with no file, and a `ValueError` naming the
  file for a document of any other shape.
- It is apart from the saved walk, which cannot say whether a fix was started: a commit with no work
  leads the walk back to `pick`. `host/graph_change.py` → `discard_walk` does not touch it.
- `open_fix_callbacks` returns the fix loop's `on_picked`, which writes the picked fix, and
  `on_committed`, which clears it. A park, a restore and a commit that answers `no_work` keep it,
  with one exception, a fix of the round's interactive tests that a headless drive takes over:
  `host/open_test_round_fix.py` writes its record when there is none and clears it once the run
  copy is restored. Nothing else writes or clears it.
- Every write and clear happens while `RefusalStore`'s lock is held: `open_fix_callbacks` takes it,
  and `OpenFixStore` takes none, so a direct caller of `write` or `clear` holds it. `read` takes
  none, because `write` replaces the file whole.
- The store writes only its file and its temporary files, all inside `open_fix/`.

Deliberately not covered:
- Whether the fix named is still open: `host/fix_item_entry.py` → `unfinished_fix`.
- Removing a finished branch's file.
"""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file

OPEN_FIX_DIRECTORY: Final = "open_fix"
_VERSION: Final = 1
_DOCUMENT_KEYS: Final = ("version", "unit")


def open_fix_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / OPEN_FIX_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


class OpenFixStore:
    """Branch `branch`'s started fix."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = open_fix_path(repo_root, state_dir, branch)

    def read(self) -> str | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError as error:
            raise ValueError(f"{self._path}: {error}") from None

    def write(self, unit: str) -> None:
        document = {"version": _VERSION, "unit": unit}
        replace_file(self._path, json.dumps(document).encode("utf-8"))

    def clear(self) -> None:
        self._path.unlink(missing_ok=True)


def open_fix_callbacks(
    repo_root: Path, state_dir: str, branch: str
) -> tuple[Callable[[str], None], Callable[[str], None]]:
    """The fix loop's `(on_picked, on_committed)` over branch `branch`'s record."""
    store = OpenFixStore(repo_root, state_dir, branch)
    refusals = RefusalStore(repo_root, state_dir, branch)

    def on_picked(label: str) -> None:
        with refusals.lock():
            store.write(label)

    def on_committed(label: str) -> None:
        with refusals.lock():
            store.clear()

    return on_picked, on_committed


def _decode(raw: bytes) -> str:
    try:
        document = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("not valid JSON") from None
    if not isinstance(document, dict):
        raise ValueError("the document is not an object")
    for key in _DOCUMENT_KEYS:
        if key not in document:
            raise ValueError(f"the document has no {key}")
    for key in document:
        if key not in _DOCUMENT_KEYS:
            raise ValueError(f"the document has an unexpected key {json.dumps(key)}")
    version = document["version"]
    if type(version) is not int or version != _VERSION:
        raise ValueError(f"version {json.dumps(version)} is not {_VERSION}")
    unit = document["unit"]
    if not isinstance(unit, str):
        raise ValueError("unit is not a string")
    return unit
