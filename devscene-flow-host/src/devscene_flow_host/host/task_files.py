"""Which uncommitted files are the user's and which the task's implementer changed, in a task run
typed in a terminal: `TaskFiles`, and the per-branch record it keeps between two calls.

The rule:
- Branch `b`'s record is
  `<repo_root>/<stateDir>/.flow_walker_state/task_files/<quote(b, safe="")>.json`. It has no bash
  reader. A missing file and one that does not decode are both `None`. The record and the list
  `leave_out_file` writes beside it, `<quote(b, safe="")>.leave-out`, are the only files written
  here, each whole and under `RefusalStore`'s lock, which `save` and `leave_out_file` take
  themselves: a caller never holds it around them.
- A change is a path of `uncommitted_changes`, and its fingerprint is that mapping's value. A path
  of `stored_as_committed` is nobody's change. The improvement observations file, the run reports
  record and the flow-progress ledger are the run's own records and are not judged.
- `TaskFiles` reads the record and the saved walk once, when it is built, so the caller builds it
  before it moves the walk:
  - *recorded*, the record's stamp is the saved walk's, or no walk is saved: the record holds. With
    a task open, `resumes` false and `runs` `None`, the session ended while the agent was out, so
    every change but those of `users` with their fingerprint is the run's.
  - *another route went on*, a saved walk and no matching record: at `implement`, `advance` or
    `commit` the task `HEAD`'s story index opens first is open, and every change but those of the
    record's `users` with their fingerprint is the run's. With none open there, at any other node,
    and with a walk that cannot be read, no task is open.
- With no task open, every change is the user's. With one open, in this order: the task prompt is
  the user's; a path of `users` with its fingerprint is the user's; a path of `asked` is the user's
  in `to_undo` and the run's in `for_commit`; a path of `users` with another fingerprint is shared;
  so is a file git ignored at the hand-out, which `users` holds as `IGNORED`, once it is a change;
  a path of `runs` is the run's with its fingerprint and shared with another one; any other is the
  user's. `asked` comes before `runs`, whose fingerprint `ask` refreshes: a file the user was asked
  about is never undone.
- `for_commit` counts the story index as shared, or as the run's once asked about, where it would be
  the user's: the commit takes it whole.
- `moved_the_walk_last` is whether a typed call, not a headless drive, wrote the saved walk last:
  the record's stamp is that walk's. With no walk saved, or no record, it is `False`.
- `save` with no task open first takes every present change as `users`, so a call killed after the
  walk moved to `implement` and before the hand-out was saved leaves a record that names them.

What cannot be told apart:
- An edit made while the implementer is out: it counts as the run's, or as shared in a file that was
  the user's at the hand-out.
- An edit made between a session that ended while an implementer was out, or a call killed after the
  task was picked and before its hand-out was saved, and the next typed command: it counts as the
  run's.
- An edit made before a session takes over from a headless run that stopped inside a task: it counts
  as the run's.
- An edit of the flow-progress ledger or of the run reports record, which are not judged: it goes
  into the run's next commit that takes the file, for the ledger a task's commit too.

Deliberately not covered:
- Putting files back, asking the user, and when each method is called: the caller's.
- A file git ignores under the state directory, which is the run's own.
- An unchanged file with a `filter` attribute, such as a Git LFS one, whose stored form differs from
  the disk's: `uncommitted_changes` always names it, so it is judged as a change.
- A `RecordError` of the committed story index or of git: it propagates.
"""

import json
import os
from collections.abc import Collection, Mapping
from contextlib import AbstractContextManager
from dataclasses import dataclass, fields
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final, Literal, TypeAlias
from urllib.parse import quote

from graphscene import Walker

from devscene_flow_host.host.entry_loop import first_open_unit, loop_path, unit_label
from devscene_flow_host.host.fix_loop import ADVANCE_NODE, COMMIT_NODE, IMPLEMENT_NODE
from devscene_flow_host.host.loop_rows import TASK_ROW
from devscene_flow_host.host.observations import observations_path
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY, saved_walk_stamp
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import TASK_PROMPT
from devscene_flow_host.records.git_tracked import (
    ignored_files,
    stored_as_committed,
    uncommittable_paths,
    uncommitted_changes,
)
from devscene_flow_host.records.ledger import ledger_path
from devscene_flow_host.records.readiness import read_committed_readiness
from devscene_flow_host.records.run_reports import run_reports_path

TASK_FILES_DIRECTORY: Final = "task_files"
# The fingerprint of a file git ignored when the user's files were recorded. No change has it.
IGNORED: Final = "ignored"
_RECORD_SUFFIX: Final = ".json"
_LEAVE_OUT_SUFFIX: Final = ".leave-out"
_VERSION: Final = 1
_VERSION_KEY: Final = "version"
_OPEN_TASK_NODES: Final = frozenset({IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE})

_Owner: TypeAlias = Literal["user", "run", "shared", "asked"]


@dataclass(frozen=True)
class TaskFilesRecord:
    """`unit` is the task whose agent went out and whose commit has not landed, `None` when no task
    is open. `users` maps each path that was uncommitted at that hand-out, or at the save with no
    task open, to its fingerprint. A file git ignored then is in it too, as `IGNORED`. `runs` is
    the same for what the task changed, `None` while its agent is out. `asked` is the paths the
    user was asked about. `walk` is `saved_walk_stamp`'s answer at the save."""

    unit: str | None
    users: Mapping[str, str]
    runs: Mapping[str, str] | None
    asked: tuple[str, ...]
    walk: str | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "users", MappingProxyType(dict(self.users)))
        if self.runs is not None:
            object.__setattr__(self, "runs", MappingProxyType(dict(self.runs)))


@dataclass(frozen=True)
class UndoFiles:
    """Sorted repo-relative paths: what the open task alone changed, and what holds changes of
    both."""

    runs: tuple[str, ...]
    shared: tuple[str, ...]


@dataclass(frozen=True)
class CommitFiles:
    """As `UndoFiles`. `asked_is_committed` is whether a path the user was asked about is no longer
    uncommitted."""

    runs: tuple[str, ...]
    shared: tuple[str, ...]
    asked_is_committed: bool


def task_files_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return _file(repo_root, state_dir, branch, _RECORD_SUFFIX)


def moved_the_walk_last(repo_root: Path, state_dir: str, branch: str, flow: str) -> bool:
    stamp = saved_walk_stamp(repo_root, state_dir, branch, flow)
    record = TaskFilesStore(repo_root, state_dir, branch).read()
    return stamp is not None and record is not None and record.walk == stamp


class TaskFilesStore:
    """Branch `branch`'s task files record. `write` is called with `RefusalStore`'s lock held;
    `read` needs none, because `write` replaces the file whole."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = task_files_path(repo_root, state_dir, branch)

    def read(self) -> TaskFilesRecord | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError:
            return None

    def write(self, record: TaskFilesRecord) -> None:
        document = {
            _VERSION_KEY: _VERSION,
            "unit": record.unit,
            "users": dict(record.users),
            "runs": None if record.runs is None else dict(record.runs),
            "asked": list(record.asked),
            "walk": record.walk,
        }
        replace_file(self._path, json.dumps(document).encode("utf-8"))


class TaskFiles:
    """`resumes` is whether this call brings the return of the agent an earlier call handed out."""

    def __init__(
        self, repo_root: Path, state_dir: str, branch: str, walker: Walker, *, resumes: bool
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._flow = walker.graph.flow
        self._store = TaskFilesStore(repo_root, state_dir, branch)
        self._prompt = _plain(TASK_PROMPT.format(state_dir=state_dir, branch=branch))
        self._not_judged = frozenset(
            path.relative_to(repo_root).as_posix()
            for path in (
                observations_path(repo_root, state_dir, branch),
                run_reports_path(repo_root, state_dir, branch),
                ledger_path(repo_root, state_dir, branch),
            )
        )
        self._unit: str | None = None
        self._users: Mapping[str, str] = {}
        self._runs: Mapping[str, str] | None = {}
        self._asked: frozenset[str] = frozenset()
        self._left_out: tuple[str, ...] = ()

        record = self._store.read()
        stamp = saved_walk_stamp(repo_root, state_dir, branch, self._flow)
        if record is not None and stamp in (None, record.walk):
            self._unit = record.unit
            self._users = record.users
            self._runs = record.runs
            self._asked = frozenset(record.asked)
            if record.unit is not None and record.runs is None and not resumes:
                self._runs = self._not_the_users()
        elif stamp is not None:
            self._unit = self._unit_of_walk(walker)
            if self._unit is not None:
                self._users = {} if record is None else record.users
                self._runs = self._not_the_users()

    @property
    def unit(self) -> str | None:
        """The open task's label, such as `Task 3`, or `None` when no task is open."""
        return self._unit

    def hand_out(self, unit: str) -> None:
        if unit != self._unit:
            self._unit = unit
            self._users = self._users_now()
            self._asked = frozenset()
        self._runs = None

    def returned(self) -> None:
        self._runs = self._not_the_users()

    def to_undo(self) -> UndoFiles:
        owners = {rel: self._owner(rel, state) for rel, state in self._changes().items()}
        return UndoFiles(runs=_owned(owners, "run"), shared=_owned(owners, "shared"))

    def for_commit(self, index: str) -> CommitFiles:
        """`index` is the repo-relative story index."""
        changes = self._changes()
        owners = {rel: self._owner(rel, state) for rel, state in changes.items()}
        index = _plain(index)
        if owners.get(index) == "user":
            owners[index] = "asked" if index in self._asked else "shared"
        # The commit wrapper stages none of these and would count each as the task's work.
        self._left_out = _owned(owners, "user") + uncommittable_paths(self._repo_root)
        return CommitFiles(
            runs=_owned(owners, "run", "asked"),
            shared=_owned(owners, "shared"),
            asked_is_committed=any(rel not in changes for rel in self._asked),
        )

    def ask(self, paths: Collection[str]) -> None:
        self._asked |= frozenset(paths)
        runs = self._runs or {}
        # Only an asked path takes its present fingerprint, so an edit of the user's in another file
        # of the task's is still found.
        self._runs = {
            rel: state if rel in self._asked else runs[rel]
            for rel, state in self._changes().items()
            if rel in self._asked or rel in runs
        }

    def closed(self) -> None:
        self._unit = None
        self._runs = {}
        self._asked = frozenset()

    def save(self) -> None:
        if self._unit is None:
            self._users = self._users_now()
        with self._lock():
            self._store.write(
                TaskFilesRecord(
                    unit=self._unit,
                    users=self._users,
                    runs=self._runs,
                    asked=tuple(sorted(self._asked)),
                    walk=saved_walk_stamp(
                        self._repo_root, self._state_dir, self._branch, self._flow
                    ),
                )
            )

    def leave_out_file(self) -> str | None:
        """The repo-relative list of the user's paths of the last `for_commit`, and of the
        submodules and embedded repositories, which no commit takes, or `None` when there are
        none."""
        if not self._left_out:
            return None
        path = _file(self._repo_root, self._state_dir, self._branch, _LEAVE_OUT_SUFFIX)
        with self._lock():
            replace_file(path, b"".join(os.fsencode(rel) + b"\0" for rel in self._left_out))
        return path.relative_to(self._repo_root).as_posix()

    def _lock(self) -> AbstractContextManager[None]:
        return RefusalStore(self._repo_root, self._state_dir, self._branch).lock()

    def _unit_of_walk(self, walker: Walker) -> str | None:
        try:
            walk = walker.store.read()
        except ValueError:
            return None
        if walk is None or walk.flow != self._flow or walk.node not in _OPEN_TASK_NODES:
            return None
        index = loop_path(TASK_ROW.index, state_dir=self._state_dir, branch=self._branch)
        entry = first_open_unit(read_committed_readiness(self._repo_root, index))
        return None if entry is None else unit_label(TASK_ROW, entry)

    def _changes(self) -> dict[str, str]:
        found = {
            rel: state
            for rel, state in uncommitted_changes(self._repo_root).items()
            if rel not in self._not_judged
        }
        unchanged = stored_as_committed(self._repo_root, tuple(found))
        return {rel: state for rel, state in found.items() if rel not in unchanged}

    def _users_now(self) -> dict[str, str]:
        own = f"{self._state_dir}/"
        ignored = (rel for rel in ignored_files(self._repo_root) if not rel.startswith(own))
        return {**dict.fromkeys(ignored, IGNORED), **self._changes()}

    def _not_the_users(self) -> dict[str, str]:
        return {
            rel: state
            for rel, state in self._changes().items()
            if rel != self._prompt and self._users.get(rel) != state
        }

    def _owner(self, rel: str, state: str) -> _Owner:
        if self._unit is None or rel == self._prompt or self._users.get(rel) == state:
            return "user"
        if rel in self._asked:
            return "asked"
        if rel in self._users:
            return "shared"
        if self._runs is None or rel not in self._runs:
            return "user"
        return "run" if self._runs[rel] == state else "shared"


def _file(repo_root: Path, state_dir: str, branch: str, suffix: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / TASK_FILES_DIRECTORY
        / (quote(branch, safe="") + suffix)
    )


def _owned(owners: Mapping[str, _Owner], *wanted: _Owner) -> tuple[str, ...]:
    return tuple(rel for rel, owner in owners.items() if owner in wanted)


def _plain(rel: str) -> str:
    return str(PurePosixPath(rel))


def _decode(raw: bytes) -> TaskFilesRecord:
    document = json.loads(raw.decode("utf-8"))
    keys = {_VERSION_KEY, *(field.name for field in fields(TaskFilesRecord))}
    if not isinstance(document, dict) or document.keys() != keys:
        raise ValueError("the document's keys are not the record's")
    version = document[_VERSION_KEY]
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if type(version) is not int or version != _VERSION:
        raise ValueError(f"the version is not {_VERSION}")
    asked = document["asked"]
    if not isinstance(asked, list):
        raise ValueError("asked is not a list")
    runs = document["runs"]
    return TaskFilesRecord(
        unit=_optional_string(document["unit"]),
        users=_fingerprints(document["users"]),
        runs=None if runs is None else _fingerprints(runs),
        asked=tuple(_string(rel) for rel in asked),
        walk=_optional_string(document["walk"]),
    )


def _fingerprints(value: object) -> dict[str, str]:
    if not isinstance(value, dict):
        raise ValueError("a value is not an object")
    return {rel: _string(state) for rel, state in value.items()}


def _optional_string(value: object) -> str | None:
    return None if value is None else _string(value)


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("a value is not a string")
    return value
