"""The UI-test plan update a user-review round's drive has started and not landed: the host's own
per-branch file, and the plan's files it speaks of.

Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/open_ui_test_update/<quote(b, safe="")>.json`. This
module stores, reads and compares; when the record is written or cleared is the caller's.

The rule:
- The document is `{"version": 1, "round": <n>, "written": null | {<path>: <state>}}`: `written` is
  `null` while the writer runs, and once it returned what it left, as `plan_changes` gives it.
  `read` is `None` with no file, and a `ValueError` naming the file for a document of any other
  shape.
- It is apart from the saved walk, which the graph-change gate discards, and from the disk, which a
  job's state bundle can leave holding a mix of two plan versions.
- Every write and clear happens while the caller holds `RefusalStore`'s lock; this module takes
  no lock of its own. `read` takes none, because `write` replaces the file whole.
- The store writes only its file and its temporary files, all inside `open_ui_test_update/`.
- `plan_paths` is the plan's index, then its per-test folder, ending in `/`. `plan_changes` is the
  entries of `uncommitted_changes` at or under either, so a new, a changed and a deleted file all
  count.
- `unfinished_update_paths` is `plan_paths` while `RU` is open in `HEAD`'s ledger and the record
  names the round given or cannot be decoded, and `()` otherwise, so with no record a person's edit
  of the plan stays a person's. A `RecordError` propagates.
- `users_plan_changes` is the paths of `plan_changes` that are the user's, sorted, less those
  `stored_as_committed` names. With no record, or one of another round, that is every one of them.
  With `written` holding states, it is each whose state is not its entry there. While `written` is
  `null`, and for a record that cannot be decoded, it is `()`, since nothing tells them apart. A
  `RecordError` propagates.

**What cannot be told apart:** to `unfinished_update_paths`, a person's uncommitted edit of the plan
is the update's own while an update is unfinished. To `users_plan_changes`, it is only while
`written` is `null` or the record cannot be decoded: an edit made while the writer is out, or after
a session or a run ended with it out.

Deliberately not covered:
- Restoring the plan's files, and committing them: the callers'.
- Removing a finished branch's file.
- A plan file a git filter applies to: `stored_as_committed` never names it, so `users_plan_changes`
  can name one that nobody changed.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import UI_TEST_FILES_TEMPLATE, UI_TEST_INDEX
from devscene_flow_host.records.git_tracked import stored_as_committed, uncommitted_changes
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    UI_TEST_PLAN_ENTRY,
    read_committed_ledger_entries,
)

OPEN_UI_TEST_UPDATE_DIRECTORY: Final = "open_ui_test_update"
_VERSION: Final = 1
_DOCUMENT_KEYS: Final = ("version", "round", "written")


@dataclass(frozen=True)
class UiTestUpdate:
    """`written` is read-only, and `None` while the writer has not returned."""

    round: int
    written: Mapping[str, str] | None


def open_ui_test_update_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / OPEN_UI_TEST_UPDATE_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


class UiTestUpdateStore:
    """Branch `branch`'s started update."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = open_ui_test_update_path(repo_root, state_dir, branch)

    def read(self) -> UiTestUpdate | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError as error:
            raise ValueError(f"{self._path}: {error}") from None

    def write(self, number: int, written: Mapping[str, str] | None) -> None:
        document = {
            "version": _VERSION,
            "round": number,
            "written": None if written is None else dict(written),
        }
        replace_file(self._path, json.dumps(document).encode("utf-8"))

    def clear(self) -> None:
        self._path.unlink(missing_ok=True)


def plan_paths(state_dir: str, branch: str) -> tuple[str, ...]:
    return tuple(
        template.format(state_dir=state_dir, branch=branch)
        for template in (UI_TEST_INDEX, UI_TEST_FILES_TEMPLATE)
    )


def plan_changes(repo_root: Path, state_dir: str, branch: str) -> Mapping[str, str]:
    plan = [path.rstrip("/") for path in plan_paths(state_dir, branch)]
    return MappingProxyType(
        {
            rel: state
            for rel, state in uncommitted_changes(repo_root).items()
            if any(rel == path or rel.startswith(path + "/") for path in plan)
        }
    )


def unfinished_update_paths(
    repo_root: Path, state_dir: str, branch: str, number: int
) -> tuple[str, ...]:
    committed = read_committed_ledger_entries(repo_root, state_dir, branch)
    if not any(entry.id == UI_TEST_PLAN_ENTRY and entry.mark == OPEN_VALUE for entry in committed):
        return ()
    try:
        started = UiTestUpdateStore(repo_root, state_dir, branch).read()
    except ValueError:
        return plan_paths(state_dir, branch)
    if started is None or started.round != number:
        return ()
    return plan_paths(state_dir, branch)


def users_plan_changes(
    repo_root: Path, state_dir: str, branch: str, number: int
) -> tuple[str, ...]:
    try:
        started = UiTestUpdateStore(repo_root, state_dir, branch).read()
    except ValueError:
        return ()
    written: Mapping[str, str] | None = {}
    if started is not None and started.round == number:
        written = started.written
    if written is None:
        return ()
    changes = plan_changes(repo_root, state_dir, branch)
    users = [rel for rel, state in changes.items() if written.get(rel) != state]
    return tuple(sorted(set(users) - stored_as_committed(repo_root, users)))


def _decode(raw: bytes) -> UiTestUpdate:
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
    number = document["round"]
    if type(number) is not int or number < 1:
        raise ValueError(f"round {json.dumps(number)} is not a positive integer")
    written = document["written"]
    if written is None:
        return UiTestUpdate(round=number, written=None)
    if not isinstance(written, dict):
        raise ValueError("written is neither null nor an object")
    for path, state in written.items():
        if not isinstance(state, str):
            raise ValueError(f"written's state of {json.dumps(path)} is not a string")
    return UiTestUpdate(round=number, written=MappingProxyType(written))
