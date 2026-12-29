"""Which uncommitted files are the user's and which the run's agents changed, in a task run or a
user-review round typed in a terminal: `TaskFiles`, for one row of the unit loop, a round's fixes
among them, or for the Run gates row, the per-branch record it keeps between two calls, and
`loop_units`, which names a loop row's open unit.

The rule:
- A unit is a task, one of a review's findings, a fix of a user-review round, or a review itself,
  from its reviewer's hand-out to the commit that resolves its generating ledger entry. A task, a
  finding or a fix is named by `park_unit`, which for a fix carries its round, a review by its
  generator's `label`. In a gate round it is the round's test fix plan or one of its fixes, named
  by `host/gate_units.py`, for a task run's gates and a user-review round's alike.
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
  - *recorded*, the record's flow is the walk's, and its stamp is the saved walk's or no walk is
    saved: the record holds. With a unit open, `resumes` false and `runs` `None`, the session ended
    while the agent was out, so every change but those of `users` with their fingerprint is the
    run's.
  - *another flow's record* and no walk saved: no unit is open.
  - *another route went on*, a saved walk and no matching record: the constructor's `open_unit`
    names the unit open at the walk's node, and every change but those of the record's `users`,
    whatever its flow, with their fingerprint is the run's. No unit is open with a walk that cannot
    be read.
- `fix_round` is the user-review round whose fixes or gates the caller runs, `None` for every other
  row. `own_unit` is the caller's test of which recorded unit counts. Without it, `fix_round` asks
  for a fix of that round in the `user_review_fixes` flow; with neither, every unit counts. A
  recorded unit that does not count is not open, though the record's `users` still count, so a later
  round neither undoes nor commits an older one's interrupted unit.
- `loop_units` is the `open_unit` of a row of the unit loop. No unit is open at a node not named
  here:
  - `generate`, `answer`, `revise`, `meta`, `commit_review`, `commit_questions`: the review, unless
    `HEAD`'s ledger has its generating entry resolved;
  - `limit`, `implement`, `review`, `advance`, `commit`: the first entry open in `HEAD`'s copy of
    the row's index;
  - `pick`, on a row with a review generator or with no ledger entry, the fixes of a round of
    interactive tests: the unit of a record of this flow, while it is still the first one open
    there. A call was killed right after it started the walk again;
  - `pick`, on a row with a findings folder: the first one open there, when `was_started` holds for
    it: a record of this flow or `OpenFixStore` names it, or that store cannot be decoded. A
    headless run that has started no fix leaves none open.
- With no unit open, every change is the user's. With one open, in this order: the task prompt is
  the user's, and with `fix_round` so is each of the branch's review files, of any round, present or
  deleted; a path of `users` with its fingerprint is the user's; a path of `asked` is the user's
  in `to_undo` and the run's in `for_commit`; a path of `users` with another fingerprint is shared;
  so is a file git ignored at the hand-out, which `users` holds as `IGNORED`, once it is a change;
  a path of `runs` is the run's with its fingerprint and shared with another one; any other is the
  user's. `asked` comes before `runs`, whose fingerprint `ask` refreshes: a file the user was asked
  about is never undone.
- `to_undo` with `within`, an interrupted test fix plan, names only the paths at or under those
  given. The plan's agents write nowhere else, so a change outside is the user's.
- `for_commit` counts the row's index as shared, or as the run's once asked about, where it would be
  the user's: the commit takes it whole. With `within`, a review's commit, it names as shared only
  the paths at or under those given, since that commit takes no other.
- `users_under` answers the user's changes at or under the given paths, a file asked about among
  them.
- `restarted` keeps the unit open for a review or a fix done again: the `kept` files stay the
  run's, the `shared` ones stay shared until the user is asked about them, and every other present
  change becomes one of `users`.
- `save` with no unit open first takes every present change as `users`, so a call killed after the
  walk moved to an agent's node and before the hand-out was saved leaves a record that names them.

What cannot be told apart:
- An edit made while an implementer or a reviewer is out, a fix's included: it counts as the run's,
  or as shared in a file that was the user's at the hand-out.
- An edit made between a session that ended while an implementer or a reviewer was out, or a call
  killed after the walk reached the agent's node and before the hand-out was saved, and the next
  typed command: it counts as the run's.
- An edit made before a session takes over from a headless run that stopped inside a task, a review,
  a finding or a fix: it counts as the run's.
- In a gate round, the same three for a test fix and its implementer, in a user-review round its
  reviewer too, and, inside the test fix plan's own files, for the plan and its writer or reviewer.
- An edit of the flow-progress ledger or of the run reports record, which are not judged: it goes
  into the run's next commit that takes the file, for the ledger a unit's commit too.

Deliberately not covered:
- Putting files back, asking the user, and when each method is called: the caller's.
- A file git ignores under the state directory, which is the run's own.
- An unchanged file with a `filter` attribute, such as a Git LFS one, whose stored form differs from
  the disk's: `uncommitted_changes` always names it, so it is judged as a change.
- A task, on a row with a ledger entry and neither a review generator nor a findings folder, whose
  call was killed right after the walk started again at `pick`: none is open, and what its agent
  changed counts as the user's.
- A `RecordError` of the committed index, of the committed ledger or of git: it propagates.
"""

import json
from collections.abc import Callable, Collection, Mapping
from contextlib import AbstractContextManager
from dataclasses import dataclass, fields
from functools import partial
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final, Literal, TypeAlias
from urllib.parse import quote

from graphscene import Walker

from devscene_flow_host.host.commit_points import LEAVE_OUT_SUFFIX, write_leave_out
from devscene_flow_host.host.entry_loop import (
    GENERATOR_NODES,
    LIMIT_NODE,
    PICK_NODE,
    REVIEW_COMMITS,
    REVIEW_NODE,
    LoopRow,
    first_open_unit,
    loop_path,
    park_unit,
)
from devscene_flow_host.host.fix_item_row import fix_item_row, names_fix
from devscene_flow_host.host.fix_loop import ADVANCE_NODE, COMMIT_NODE, IMPLEMENT_NODE
from devscene_flow_host.host.observations import observations_path
from devscene_flow_host.host.open_fix import OpenFixStore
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
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    ledger_path,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.readiness import read_committed_readiness
from devscene_flow_host.records.review_rounds import is_review_file
from devscene_flow_host.records.run_reports import run_reports_path

TASK_FILES_DIRECTORY: Final = "task_files"
# The fingerprint of a file git ignored when the user's files were recorded, and of a file of the
# unit's that the user had changed when `restarted` kept it. No change has it.
IGNORED: Final = "ignored"
_RECORD_SUFFIX: Final = ".json"
_VERSION: Final = 2
_VERSION_KEY: Final = "version"
# The two commit nodes carry their function's name.
_OPEN_REVIEW_NODES: Final = GENERATOR_NODES | REVIEW_COMMITS
_OPEN_ENTRY_NODES: Final = frozenset(
    {LIMIT_NODE, IMPLEMENT_NODE, REVIEW_NODE, ADVANCE_NODE, COMMIT_NODE}
)

_Owner: TypeAlias = Literal["user", "run", "shared", "asked"]
# Given a saved walk's node, and the unit a record of the same flow holds or `None`, the name of the
# unit open there, `None` when none is.
OpenUnit: TypeAlias = Callable[[str, str | None], str | None]


@dataclass(frozen=True)
class TaskFilesRecord:
    """`flow` is the flow of the walk the record was saved beside. `unit` is the unit whose agent
    went out and whose commit has not landed, `None` when none is open. `users` maps each path that
    was uncommitted at that hand-out, or at the save with no unit open, to its fingerprint. A file
    git ignored then is in it too, as `IGNORED`. `runs` is the same for what the unit's agents
    changed, `None` while one is out. `asked` is the paths the user was asked about. `walk` is
    `saved_walk_stamp`'s answer at the save."""

    flow: str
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
    """Sorted repo-relative paths: what the open unit alone changed, and what holds changes of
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
            "flow": record.flow,
            "unit": record.unit,
            "users": dict(record.users),
            "runs": None if record.runs is None else dict(record.runs),
            "asked": list(record.asked),
            "walk": record.walk,
        }
        replace_file(self._path, json.dumps(document).encode("utf-8"))


def was_started(
    repo_root: Path, state_dir: str, branch: str, fix: str, recorded: str | None
) -> bool:
    """Whether an agent may have gone out for `fix`, the first one open at `pick`. `recorded` is
    the unit of a record of the same flow."""
    if fix == recorded:
        return True
    try:
        return OpenFixStore(repo_root, state_dir, branch).read() == fix
    except ValueError:
        return True


def loop_units(repo_root: Path, state_dir: str, branch: str, row: LoopRow) -> OpenUnit:
    def open_review() -> str | None:
        generator = row.generator
        if generator is None:
            return None
        committed = read_committed_ledger_entries(repo_root, state_dir, branch)
        marks = {entry.id: entry.mark for entry in committed}
        return None if marks.get(generator.review_entry) in RESOLVED_VALUES else generator.label

    def first_open_entry() -> str | None:
        index = loop_path(row.index, state_dir=state_dir, branch=branch)
        entry = first_open_unit(read_committed_readiness(repo_root, index))
        return None if entry is None else park_unit(row, entry)

    def open_fix(recorded: str | None) -> str | None:
        first = first_open_entry()
        if first is None or not was_started(repo_root, state_dir, branch, first, recorded):
            return None
        return first

    def open_unit(node: str, recorded: str | None) -> str | None:
        if node in _OPEN_REVIEW_NODES:
            return open_review()
        if node in _OPEN_ENTRY_NODES:
            return first_open_entry()
        if (
            node == PICK_NODE
            and recorded is not None
            and (row.generator is not None or row.ledger_entry is None)
        ):
            return recorded if first_open_entry() == recorded else None
        if node == PICK_NODE and row.findings_folder is not None:
            return open_fix(recorded)
        return None

    return open_unit


class TaskFiles:
    """`open_unit` names the units of `walker`'s flow. `resumes` is whether this call brings the
    return of the agent an earlier call handed out. `fix_round` is the number of the user-review
    round whose fixes or gates the walk runs, `None` for any other walk. `own_unit` answers whether
    a recorded unit is one of the walk's own, `None` for the test `fix_round` implies."""

    def __init__(
        self,
        repo_root: Path,
        state_dir: str,
        branch: str,
        walker: Walker,
        open_unit: OpenUnit,
        *,
        resumes: bool,
        fix_round: int | None = None,
        own_unit: Callable[[str], bool] | None = None,
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._flow = walker.graph.flow
        self._fix_round = fix_round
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

        if own_unit is None and fix_round is not None:
            own_unit = partial(_is_fix_of, fix_round)
        record = self._store.read()
        stamp = saved_walk_stamp(repo_root, state_dir, branch, self._flow)
        of_this_flow = record is not None and record.flow == self._flow
        if record is not None and of_this_flow and stamp in (None, record.walk):
            self._unit = record.unit
            self._users = record.users
            self._runs = record.runs
            self._asked = frozenset(record.asked)
            if own_unit is not None and (record.unit is None or not own_unit(record.unit)):
                self.closed()
            elif record.unit is not None and record.runs is None and not resumes:
                self._runs = self._not_the_users()
        elif stamp is not None:
            recorded = record.unit if record is not None and of_this_flow else None
            node = self._node_of_walk(walker)
            self._unit = None if node is None else open_unit(node, recorded)
            if self._unit is not None:
                self._users = {} if record is None else record.users
                self._runs = self._not_the_users()

    @property
    def unit(self) -> str | None:
        """The open unit's name, such as `Task 3`, or `None` when none is open."""
        return self._unit

    def hand_out(self, unit: str) -> None:
        if unit != self._unit:
            self._unit = unit
            self._users = self._users_now()
            self._asked = frozenset()
        self._runs = None

    def returned(self) -> None:
        self._runs = self._not_the_users()

    def to_undo(self, within: Collection[str] | None = None) -> UndoFiles:
        """`within` is the files and folders the unit's agents write, `None` for any file."""
        owners = {
            rel: self._owner(rel, state)
            for rel, state in self._changes().items()
            if within is None or _at_or_under(rel, within)
        }
        return UndoFiles(runs=_owned(owners, "run"), shared=_owned(owners, "shared"))

    def users_under(self, paths: Collection[str]) -> tuple[str, ...]:
        """Sorted. `paths` are repo-relative files and folders."""
        return tuple(
            rel
            for rel, state in self._changes().items()
            if self._owner(rel, state) in ("user", "asked") and _at_or_under(rel, paths)
        )

    def restarted(self, kept: Collection[str], shared: Collection[str] = ()) -> None:
        """`kept` and `shared` are the repo-relative files of the interrupted unit that stay on
        disk, `shared` those that hold changes of the user's too."""
        present = self._users_now()
        # The next return makes every change outside `users` the run's, so a shared file is held
        # there, under a fingerprint it does not have.
        held = {rel: self._users.get(rel, IGNORED) for rel in shared}
        self._users = {rel: state for rel, state in present.items() if rel not in kept} | held
        self._runs = {rel: state for rel, state in present.items() if rel in kept}
        self._asked = frozenset()

    def for_commit(self, index: str, within: Collection[str] | None = None) -> CommitFiles:
        """`index` is the row's repo-relative index. `within` is the files and folders a review's
        commit takes, `None` for a commit that takes every changed file."""
        changes = self._changes()
        owners = {rel: self._owner(rel, state) for rel, state in changes.items()}
        index = _plain(index)
        if owners.get(index) == "user":
            owners[index] = "asked" if index in self._asked else "shared"
        # The commit wrapper stages none of these and would count each as the unit's work.
        self._left_out = _owned(owners, "user") + uncommittable_paths(self._repo_root)
        shared = _owned(owners, "shared")
        if within is not None:
            shared = tuple(rel for rel in shared if _at_or_under(rel, within))
        return CommitFiles(
            runs=_owned(owners, "run", "asked"),
            shared=shared,
            asked_is_committed=any(rel not in changes for rel in self._asked),
        )

    def ask(self, paths: Collection[str]) -> None:
        self._asked |= frozenset(paths)
        runs = self._runs or {}
        # Only an asked path takes its present fingerprint, so an edit of the user's in another file
        # of the unit's is still found.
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
                    flow=self._flow,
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
        path = _file(self._repo_root, self._state_dir, self._branch, LEAVE_OUT_SUFFIX)
        with self._lock():
            return write_leave_out(self._repo_root, path, self._left_out)

    def _lock(self) -> AbstractContextManager[None]:
        return RefusalStore(self._repo_root, self._state_dir, self._branch).lock()

    def _node_of_walk(self, walker: Walker) -> str | None:
        try:
            walk = walker.store.read()
        except ValueError:
            return None
        return None if walk is None or walk.flow != self._flow else walk.node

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
            if not self._is_input(rel) and self._users.get(rel) != state
        }

    def _is_input(self, rel: str) -> bool:
        return rel == self._prompt or (
            self._fix_round is not None and is_review_file(self._state_dir, self._branch, rel)
        )

    def _owner(self, rel: str, state: str) -> _Owner:
        if self._unit is None or self._is_input(rel) or self._users.get(rel) == state:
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


def _is_fix_of(number: int, unit: str) -> bool:
    ending = fix_item_row(number).park_label.partition("{k}")[2]
    return names_fix(unit) and unit.endswith(ending)


def _owned(owners: Mapping[str, _Owner], *wanted: _Owner) -> tuple[str, ...]:
    return tuple(rel for rel, owner in owners.items() if owner in wanted)


def _plain(rel: str) -> str:
    return str(PurePosixPath(rel))


def _at_or_under(rel: str, paths: Collection[str]) -> bool:
    return any(PurePosixPath(rel).is_relative_to(path) for path in paths)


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
        flow=_string(document["flow"]),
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
