"""Which uncommitted plan and review files are the user's own and which are the run's, in a task run
typed in a terminal: `users_planning_files`, `vouch`, the per-branch record between two calls, and
`GuardedPlanningFunctions`, which keeps a planning commit off the user's files.

The rule:
- `PLANNING_COMMIT_PATHS` is a copy of what each planning commit stages, as
  `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact` lists it. Only files under these
  paths are judged. `_NODE_PATHS` is what each dispatch node's agent writes.
- `read_planning_start` alone judges by the saved walk, so the caller calls it before the walk is
  started or continued and passes its answer on. What the call itself then does to the walk changes
  no judgement.
- The three situations:
  - `recorded`: a file in the record's `users` is the user's, whoever writes it since, here and in
    `other_route`. Any other is the run's when its digest is the recorded one, or when a node of
    the record's `out` or of `taken` writes it, and else the user's.
  - `other_route`: the walk moved with no record of it, by a headless run or a killed call, so every
    file is the run's but those the record's `users` names.
  - `unknown`: neither a record nor a saved walk, so every file is the user's.
- A file that is `HEAD`'s, in the form git stores it, is nobody's change and is never named.
- Branch `b`'s record is
  `<repo_root>/<stateDir>/.flow_walker_state/planning_files/<quote(b, safe="")>.json`. It has no
  bash reader. A missing file and one that does not decode are both `None`. `write` happens while
  the caller holds `RefusalStore`'s lock, which `vouch` takes; `read` takes none, because `write`
  replaces the file whole.
- `GuardedPlanningFunctions` answers `Failed("agent", …)` for a planning commit that would hold a
  file of the user's, or whose check raised, and does not run it. Every other function passes
  through.

What cannot be told apart, and counts as the run's:
- An edit of a file its agent is writing at that moment.
- An edit made between a killed call and the next.
- An edit made before a session takes over from a headless run, also one made after that run
  stopped.

Deliberately not covered:
- A hand edit of the flow-progress ledger: the ledger is the run's own record, and its documented
  repair is such an edit.
- The run's own drafts after a changed graph discarded the walk of a headless run: they are asked
  about once.
- A file of the user's that they committed while its agent was out and the agent then changed: it is
  asked about once more.
- A file the record names as the user's, which a headless run committed and then changed again: it
  is asked about once more.
- A changed mode alone on a file whose digest is recorded: the file stays the run's.
- Asking the user, and the commits made after a walk stopped: the caller's.
"""

import asyncio
import hashlib
import json
import os
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final, Literal
from urllib.parse import quote

from graphscene import Call, Failed, FunctionHost, NodeResult

from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.phases import PLANNING_PHASE
from devscene_flow_host.host.planning_entry import (
    PLAN_WRITER_ENTRY,
    UI_REVIEW_ENTRY,
    UI_WRITER_ENTRY,
)
from devscene_flow_host.host.planning_functions import (
    COMMIT_PLAN_ROUND,
    COMMIT_TASK_PLAN,
    COMMIT_UI_TEST_PLAN,
)
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY, walk_state_path
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import (
    ARCHITECTURE_PLAN_REVIEWS,
    PARITY_PLAN_REVIEWS,
    PLAN_REVISIONS_FOLDER,
    STORY_PATH,
    TASK_PLAN_REVIEWS,
    TASK_PLANS_FOLDER,
    UI_TEST_FILES_TEMPLATE,
    UI_TEST_INDEX,
    UI_TEST_PLAN_REVIEWS,
)
from devscene_flow_host.records.git_tracked import (
    ABSENT,
    stored_as_committed,
    uncommitted_changes,
)
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.text import encodable_line

PLANNING_FILES_DIRECTORY: Final = "planning_files"
USERS_FILES_CAUSE: Final = (
    "you have uncommitted changes in files this run would commit: {paths}. "
    "Commit them, then answer. A file that no commit holds yet can be moved away instead."
)
UNCHECKED_FILES_CAUSE: Final = "the plan files could not be checked for your changes: {cause}"

_PLAN_ROUND_PATHS: Final = (
    STORY_PATH,
    TASK_PLANS_FOLDER,
    TASK_PLAN_REVIEWS,
    PARITY_PLAN_REVIEWS,
    ARCHITECTURE_PLAN_REVIEWS,
    PLAN_REVISIONS_FOLDER,
)
PLANNING_COMMIT_PATHS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        "plan-round": _PLAN_ROUND_PATHS,
        "plan-round-partial": _PLAN_ROUND_PATHS,
        "task-plan": (*_PLAN_ROUND_PATHS, UI_TEST_PLAN_REVIEWS),
        "ui-test-plan": (UI_TEST_INDEX, UI_TEST_FILES_TEMPLATE),
    }
)
_NODE_PATHS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        PLAN_WRITER_ENTRY: (STORY_PATH, TASK_PLANS_FOLDER, PLAN_REVISIONS_FOLDER),
        "business_parity_review": (PARITY_PLAN_REVIEWS,),
        "architecture_review": (ARCHITECTURE_PLAN_REVIEWS,),
        "plan_review": (TASK_PLAN_REVIEWS,),
        UI_WRITER_ENTRY: (UI_TEST_INDEX, UI_TEST_FILES_TEMPLATE),
        UI_REVIEW_ENTRY: (UI_TEST_PLAN_REVIEWS,),
    }
)
_GUARDED_KINDS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_PLAN_ROUND: "plan-round",
        COMMIT_UI_TEST_PLAN: "ui-test-plan",
        COMMIT_TASK_PLAN: "task-plan",
    }
)
_VERSION: Final = 1
_DOCUMENT_KEYS: Final = frozenset({"version", "files", "users", "out", "walk"})


@dataclass(frozen=True)
class PlanningFiles:
    """`files` maps each uncommitted planning file the run vouches for to its SHA-256, or to
    `ABSENT` for one that is deleted. `out` is the nodes whose agents were handed out last. `walk`
    is the saved planning walk's SHA-256, `None` when none was saved."""

    files: Mapping[str, str]
    users: tuple[str, ...]
    out: tuple[str, ...]
    walk: str | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))


@dataclass(frozen=True)
class PlanningStart:
    """What the record and the saved walk said before the call moved the walk."""

    situation: Literal["recorded", "other_route", "unknown"]
    record: PlanningFiles | None


def planning_files_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / PLANNING_FILES_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


class PlanningFilesStore:
    """Branch `branch`'s planning files record."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = planning_files_path(repo_root, state_dir, branch)

    def read(self) -> PlanningFiles | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError:
            return None

    def write(self, record: PlanningFiles) -> None:
        document = {
            "version": _VERSION,
            "files": dict(record.files),
            "users": list(record.users),
            "out": list(record.out),
            "walk": record.walk,
        }
        replace_file(self._path, json.dumps(document).encode("utf-8"))


def read_planning_start(repo_root: Path, state_dir: str, branch: str) -> PlanningStart:
    record = PlanningFilesStore(repo_root, state_dir, branch).read()
    walk = _walk_digest(repo_root, state_dir, branch)
    if record is not None and walk in (None, record.walk):
        return PlanningStart("recorded", record)
    return PlanningStart("unknown" if walk is None else "other_route", record)


def users_planning_files(
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: PlanningStart,
    *,
    kind: str,
    taken: Collection[str],
) -> tuple[str, ...]:
    """`taken` is the nodes whose agents' returns this call took."""
    paths = _filled(PLANNING_COMMIT_PATHS[kind], state_dir, branch)
    return _judged(repo_root, state_dir, branch, start, paths, taken)[0]


def vouch(
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: PlanningStart,
    *,
    out: Collection[str],
    taken: Collection[str],
) -> None:
    templates = (path for paths in PLANNING_COMMIT_PATHS.values() for path in paths)
    paths = _filled(templates, state_dir, branch)
    users, files = _judged(repo_root, state_dir, branch, start, paths, taken)
    # Every write of the walk happens under this lock, so the digest is of a whole step.
    with RefusalStore(repo_root, state_dir, branch).lock():
        walk = _walk_digest(repo_root, state_dir, branch)
        record = PlanningFiles(files=files, users=users, out=tuple(out), walk=walk)
        PlanningFilesStore(repo_root, state_dir, branch).write(record)


class GuardedPlanningFunctions:
    """`taken` is read at each call, so the caller may pass a set it still adds to."""

    def __init__(
        self,
        inner: FunctionHost,
        start: PlanningStart,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        taken: Collection[str],
    ) -> None:
        self._inner = inner
        self._start = start
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._taken = taken
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        kind = _GUARDED_KINDS.get(call.function)
        if kind is not None:
            try:
                refusal = await asyncio.to_thread(self._refusal, kind)
            except Exception as error:
                cause = self._take_out_paths(encodable_line(str(error))).strip()
                refusal = UNCHECKED_FILES_CAUSE.format(cause=cause or type(error).__name__)
            if refusal is not None:
                return Failed("agent", refusal)
        return await self._inner.run(call)

    def _refusal(self, kind: str) -> str | None:
        paths = users_planning_files(
            self._repo_root,
            self._state_dir,
            self._branch,
            self._start,
            kind=kind,
            taken=self._taken,
        )
        if not paths:
            return None
        return USERS_FILES_CAUSE.format(paths=", ".join(encodable_line(rel) for rel in paths))


def _judged(
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: PlanningStart,
    paths: Collection[PurePosixPath],
    taken: Collection[str],
) -> tuple[tuple[str, ...], dict[str, str]]:
    """The user's changed files at or under `paths`, and the digest of each of the run's."""
    changes = {
        rel: state for rel, state in uncommitted_changes(repo_root).items() if _is_under(rel, paths)
    }
    unchanged = stored_as_committed(repo_root, tuple(changes))
    record = start.record
    written: Collection[PurePosixPath] = ()
    if record is not None:
        nodes = {*record.out, *taken}
        templates = (path for node in nodes for path in _NODE_PATHS.get(node, ()))
        written = _filled(templates, state_dir, branch)
    users: list[str] = []
    files: dict[str, str] = {}
    for rel, state in changes.items():
        if rel in unchanged:
            continue
        # Read once, so the digest recorded is the one that was judged.
        digest = _digest(repo_root / rel, state)
        if record is not None and rel in record.users:
            is_runs = False
        elif start.situation == "other_route":
            is_runs = True
        elif start.situation == "unknown" or record is None:
            is_runs = False
        else:
            is_runs = record.files.get(rel) == digest or _is_under(rel, written)
        if is_runs:
            files[rel] = digest
        else:
            users.append(rel)
    return tuple(users), files


def _filled(templates: Iterable[str], state_dir: str, branch: str) -> frozenset[PurePosixPath]:
    return frozenset(
        PurePosixPath(template.format(state_dir=state_dir, branch=branch)) for template in templates
    )


def _is_under(rel: str, paths: Collection[PurePosixPath]) -> bool:
    return any(PurePosixPath(rel).is_relative_to(path) for path in paths)


def _digest(path: Path, state: str) -> str:
    """`state` is `uncommitted_changes`' value for the path. A symbolic link's text is hashed."""
    if state == ABSENT:
        return ABSENT
    data = os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes()
    return hashlib.sha256(data).hexdigest()


def _walk_digest(repo_root: Path, state_dir: str, branch: str) -> str | None:
    return document_digest(walk_state_path(repo_root, state_dir, branch, PLANNING_PHASE.flow))


def _decode(raw: bytes) -> PlanningFiles:
    document = json.loads(raw.decode("utf-8"))
    if not isinstance(document, dict) or document.keys() != _DOCUMENT_KEYS:
        raise ValueError("the document's keys are not the record's")
    version = document["version"]
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if type(version) is not int or version != _VERSION:
        raise ValueError(f"the version is not {_VERSION}")
    files = document["files"]
    if not isinstance(files, dict):
        raise ValueError("files is not an object")
    walk = document["walk"]
    return PlanningFiles(
        files={rel: _string(digest) for rel, digest in files.items()},
        users=_strings(document["users"]),
        out=_strings(document["out"]),
        walk=None if walk is None else _string(walk),
    )


def _strings(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ValueError("a value is not a list")
    return tuple(_string(item) for item in value)


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("a value is not a string")
    return value
