"""Where a run typed in a terminal stands between two calls: the host's own per-branch file.

No process outlives a call, so the agents handed out, what they have answered so far and the facts a
headless drive holds in memory are kept here. Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/terminal_runs/<quote(b, safe="")>.json`. It has no bash
reader. This module stores, reads and says whether a stored hand-out is still the current one; what
a value means to the walk, which call writes when and the exit status of a refusal are the caller's.

The rule:
- The record is an aid, never the truth: the checklist, the documents and the docs progress record
  are. A missing file and one that does not decode are both `None`, and the caller then starts the
  run again from the files on disk.
- Two locks, always in this order. `lock()` is the call lock, `<file>.lock`, held by a caller for
  its whole call; it does not wait, and one already held is a `TerminalBusyError`. `RefusalStore`'s
  lock comes second and only around one file operation: `write` and `clear` take it themselves, so
  a caller never holds it around them, around a row or around another store's `write`, because it is
  not re-entrant. `read` takes none, because `write` replaces the file whole.
- `refusal_of` alone decides whether a hand-out is still the current one, and changes nothing. The
  record's `walk` and `progress` are always `place_digests`' answer.
- The store writes only its file, `<file>.lock` and its temporary files, all inside
  `terminal_runs/`, and `RefusalStore`'s own lock file.

Deliberately not covered:
- An `OSError` other than a missing file, and `RefusalStore`'s `TimeoutError`: both propagate.
- A headless run started while a call is running: it does not take the call lock. What it changed is
  seen by `place_digests` at the next call.
- Removing a finished branch's file, beyond the caller's `clear`, and its `.lock`, which stays.
"""

import contextlib
import fcntl
import json
import os
import secrets
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, get_args
from urllib.parse import quote

from graphscene import Completed, Failed, FailureClass

from devscene_flow_host.host.docs_progress import docs_progress_path, document_digest
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.screen_calls import branch_fold
from devscene_flow_host.host.store import STATE_DIRECTORY, saved_walk_stamp
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import SCRATCH_DIRECTORY

TERMINAL_RUNS_DIRECTORY: Final = "terminal_runs"
# What a row raises, as a `ValueError`, for a `row_state` it cannot read back.
BAD_ROW_STATE: Final = "the terminal record's state of '{flow}' does not decode: {cause}"
_VERSION: Final = 1
_VERSION_KEY: Final = "version"
_STEP_BYTES: Final = 4
_FAILURES: Final[tuple[FailureClass, ...]] = get_args(FailureClass)


class TerminalBusyError(Exception):
    """Another call for the branch holds the call lock; the message is one line."""


@dataclass(frozen=True)
class StoredResult:
    """`outcome` and `detail` are a `Completed`'s, `failure` and `reason` a `Failed`'s; the other
    pair is `None`."""

    kind: Literal["completed", "failed"]
    outcome: str | None
    detail: str | None
    failure: FailureClass | None
    reason: str | None

    @classmethod
    def from_result(cls, result: Completed | Failed) -> "StoredResult":
        if isinstance(result, Completed):
            return cls("completed", result.outcome, result.detail, None, None)
        return cls("failed", None, None, result.failure, result.reason)

    def to_result(self) -> Completed | Failed:
        if self.kind == "completed" and self.outcome is not None:
            return Completed(self.outcome, self.detail)
        if self.kind == "failed" and self.failure is not None and self.reason is not None:
            return Failed(self.failure, self.reason)
        raise ValueError(f"a stored {self.kind} result lacks its own fields")


@dataclass(frozen=True)
class HandOut:
    """One node's agent. `results` are its earlier answers in order; `waiting` is true while its
    return is still owed."""

    node: str
    agent: str
    results: tuple[StoredResult, ...]
    waiting: bool


@dataclass(frozen=True)
class TerminalRecord:
    """`step` is `new_step`'s token, one per hand-out. `row_state` holds JSON values only.

    `checklist` is the SHA-256 of the checklist bytes the run may commit. `users_paths` are the
    paths that were uncommitted when the agents went out. `walk` and `progress` are `place_digests`'
    answer at that moment: `walk` is the saved walk's `saved_walk_stamp`, `progress` the docs
    progress file's SHA-256.
    """

    step: str
    flow: str
    handed_out: tuple[HandOut, ...]
    row_state: Mapping[str, object]
    checklist: str | None
    users_paths: tuple[str, ...]
    walk: str | None
    progress: str | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "row_state", MappingProxyType(dict(self.row_state)))


def new_step() -> str:
    return secrets.token_hex(_STEP_BYTES)


def terminal_record_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / TERMINAL_RUNS_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


def return_file(repo_root: Path, state_dir: str, branch: str, node: str) -> Path:
    """Where the session writes what `node`'s agent returned. Git ignores the directory."""
    folder = f"flow-walker-{branch_fold(branch)}"
    return repo_root / state_dir / SCRATCH_DIRECTORY / folder / f"{node}.md"


def forget_return(path: Path) -> None:
    path.unlink(missing_ok=True)


def place_digests(
    repo_root: Path, state_dir: str, branch: str, flow: str
) -> tuple[str | None, str | None]:
    """The `saved_walk_stamp` of the flow's walk and the SHA-256 of the docs progress file, `None`
    for an absent one."""
    return (
        saved_walk_stamp(repo_root, state_dir, branch, flow),
        document_digest(docs_progress_path(repo_root, state_dir, branch)),
    )


def refusal_of(
    record: TerminalRecord | None,
    *,
    step: str,
    repo_root: Path,
    state_dir: str,
    branch: str,
    reentry_command: str,
) -> str | None:
    """Why the agents' returns for `step` cannot be taken, as one line, or `None` when they can."""
    again = f"type {reentry_command} again"
    if record is None:
        return f"no agents are handed out for this branch; {again}"
    if step != record.step:
        return f"step {step} is not the one handed out last; {again}"
    walk, progress = place_digests(repo_root, state_dir, branch, record.flow)
    if walk != record.walk:
        return f"another run went on in between: the saved walk has changed; {again}"
    if progress != record.progress:
        return f"another run went on in between: the docs progress file has changed; {again}"
    for item in record.handed_out:
        path = return_file(repo_root, state_dir, branch, item.node)
        if item.waiting and not path.is_file():
            return f"the return file of {item.node} is absent: {path}"
    return None


class TerminalRecordStore:
    """Branch `branch`'s terminal record, and the lock that keeps two calls for it apart."""

    def __init__(
        self, repo_root: Path, state_dir: str, branch: str, *, lock_timeout: float = 120.0
    ) -> None:
        self._branch = branch
        self._path = terminal_record_path(repo_root, state_dir, branch)
        self._lock_path = self._path.with_name(self._path.name + ".lock")
        self._refusals = RefusalStore(repo_root, state_dir, branch, lock_timeout=lock_timeout)

    def read(self) -> TerminalRecord | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError:
            return None

    def write(self, record: TerminalRecord) -> None:
        data = json.dumps(_document(record)).encode("utf-8")
        with self._refusals.lock():
            replace_file(self._path, data)

    def clear(self) -> None:
        with self._refusals.lock():
            self._path.unlink(missing_ok=True)

    @contextlib.contextmanager
    def lock(self) -> Iterator[None]:
        self._lock_path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(self._lock_path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise TerminalBusyError(
                    f"another call for branch {self._branch} is still running"
                ) from None
            try:
                yield
            finally:
                fcntl.flock(descriptor, fcntl.LOCK_UN)
        finally:
            os.close(descriptor)


def _document(record: TerminalRecord) -> dict[str, object]:
    # Not `asdict` on the whole record: it cannot copy the read-only `row_state`.
    return {
        _VERSION_KEY: _VERSION,
        "step": record.step,
        "flow": record.flow,
        "handed_out": [
            {
                "node": item.node,
                "agent": item.agent,
                "results": [vars(result) for result in item.results],
                "waiting": item.waiting,
            }
            for item in record.handed_out
        ],
        "row_state": dict(record.row_state),
        "checklist": record.checklist,
        "users_paths": list(record.users_paths),
        "walk": record.walk,
        "progress": record.progress,
    }


def _decode(raw: bytes) -> TerminalRecord:
    document = _object(
        json.loads(raw.decode("utf-8")),
        {_VERSION_KEY, *(field.name for field in fields(TerminalRecord))},
    )
    version = document[_VERSION_KEY]
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if type(version) is not int or version != _VERSION:
        raise ValueError(f"the version is not {_VERSION}")
    row_state = document["row_state"]
    if not isinstance(row_state, dict):
        raise ValueError("row_state is not an object")
    return TerminalRecord(
        step=_string(document["step"]),
        flow=_string(document["flow"]),
        handed_out=tuple(_hand_out(item) for item in _list(document["handed_out"])),
        row_state=row_state,
        checklist=_optional_string(document["checklist"]),
        users_paths=tuple(_string(item) for item in _list(document["users_paths"])),
        walk=_optional_string(document["walk"]),
        progress=_optional_string(document["progress"]),
    )


def _hand_out(value: object) -> HandOut:
    item = _object(value, {field.name for field in fields(HandOut)})
    waiting = item["waiting"]
    if not isinstance(waiting, bool):
        raise ValueError("waiting is not a boolean")
    return HandOut(
        node=_string(item["node"]),
        agent=_string(item["agent"]),
        results=tuple(_result(result) for result in _list(item["results"])),
        waiting=waiting,
    )


def _result(value: object) -> StoredResult:
    item = _object(value, {field.name for field in fields(StoredResult)})
    result: Completed | Failed
    if item["kind"] == "completed":
        result = Completed(_string(item["outcome"]), _optional_string(item["detail"]))
    elif item["kind"] == "failed":
        result = Failed(_failure(item["failure"]), _string(item["reason"]))
    else:
        raise ValueError("the kind is unknown")
    stored = StoredResult.from_result(result)
    if vars(stored) != item:
        raise ValueError("a result carries the other kind's fields")
    return stored


def _failure(value: object) -> FailureClass:
    for known in _FAILURES:
        if value == known:
            return known
    raise ValueError("the failure class is unknown")


def _object(value: object, keys: set[str]) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("a value is not an object")
    if set(value) != keys:
        raise ValueError("an object's keys are not the record's")
    return value


def _list(value: object) -> list[object]:
    if not isinstance(value, list):
        raise ValueError("a value is not a list")
    return value


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("a value is not a string")
    return value


def _optional_string(value: object) -> str | None:
    return None if value is None else _string(value)
