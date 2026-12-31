"""Which uncommitted files under a row's commit paths are the user's own and which are the run's, in
a run typed in a terminal: `users_files`, `users_files_under`, `vouch`, the per-branch record
between two calls, and `users_files_refusal`, the text a guard refuses a commit with.

The rule:
- A row describes itself as one `RunFiles`. `users_files` judges the files under one kind's paths,
  `vouch` those under every kind's, and `users_files_under` those under the paths it is given.
- `read_start` alone judges by the saved walk, so the caller calls it before the walk is started or
  continued and passes its answer on. What the call itself then does to the walk changes no
  judgement.
- The three situations:
  - `recorded`: a file in the record's `users` is the user's, whoever writes it since, here and in
    `other_route`. Any other is the run's when its digest is the recorded one, or when a node of
    the record's `out` or of `taken` writes it, and else the user's.
  - `other_route`: the walk moved with no record of it, by a headless run or a killed call, so every
    file is the run's but those the record's `users` names.
  - `unknown`: neither a record nor a saved walk, so every file is the user's.
- A file that is `HEAD`'s, in the form git stores it, is nobody's change and is never named.
- Branch `b`'s record is
  `<repo_root>/<stateDir>/.flow_walker_state/<directory>/<quote(b, safe="")>.json`. It has no
  bash reader. A missing file and one that does not decode are both `None`. `write` happens while
  the caller holds `RefusalStore`'s lock, which `vouch` takes; `read` takes none, because `write`
  replaces the file whole.

What cannot be told apart, and counts as the run's:
- An edit of a file its agent is writing at that moment.
- An edit made between a killed call and the next.
- An edit made before a session takes over from a headless run, also one made after that run
  stopped.

Deliberately not covered:
- The run's own drafts after a changed graph discarded the walk of a headless run: they are asked
  about once.
- A file of the user's that they committed while its agent was out and the agent then changed: it is
  asked about once more.
- A file the record names as the user's, which a headless run committed and then changed again: it
  is asked about once more.
- A changed mode alone on a file whose digest is recorded: the file stays the run's.
- A file under no kind's paths: `vouch` records nothing of it, so `users_files_under` names it as
  the user's once the node that writes it is neither out nor taken.
- Asking the user, and the commits made after a walk stopped: the caller's.
"""

import asyncio
import hashlib
import json
import os
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final, Literal
from urllib.parse import quote

from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY, walk_state_path
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.git_tracked import (
    ABSENT,
    stored_as_committed,
    uncommitted_changes,
)
from devscene_flow_host.records.text import encodable_line

USERS_FILES_CAUSE: Final = (
    "you have uncommitted changes in files this run would commit: {paths}. "
    "Commit them, then answer. A file that no commit holds yet can be moved away instead."
)

_VERSION: Final = 1
_DOCUMENT_KEYS: Final = frozenset({"version", "files", "users", "out", "walk"})


@dataclass(frozen=True)
class RunFiles:
    """One row's files on one branch. `directory` is the record's, under `.flow_walker_state/`.
    `commit_paths` maps each commit kind to the paths it stages, `node_paths` each dispatch node to
    the paths its agent writes. Every path is repo-relative and names a file or a folder."""

    flow: str
    directory: str
    commit_paths: Mapping[str, tuple[str, ...]]
    node_paths: Mapping[str, tuple[str, ...]]

    def __post_init__(self) -> None:
        object.__setattr__(self, "commit_paths", MappingProxyType(dict(self.commit_paths)))
        object.__setattr__(self, "node_paths", MappingProxyType(dict(self.node_paths)))


@dataclass(frozen=True)
class RunFilesRecord:
    """`files` maps each uncommitted file the run vouches for to its SHA-256, or to `ABSENT` for one
    that is deleted. `out` is the nodes whose agents were handed out last. `walk` is the saved
    walk's SHA-256, `None` when none was saved."""

    files: Mapping[str, str]
    users: tuple[str, ...]
    out: tuple[str, ...]
    walk: str | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))


@dataclass(frozen=True)
class RunStart:
    """What the record and the saved walk said before the call moved the walk."""

    situation: Literal["recorded", "other_route", "unknown"]
    record: RunFilesRecord | None


def run_files_path(files: RunFiles, repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / files.directory
        / (quote(branch, safe="") + ".json")
    )


class RunFilesStore:
    """Branch `branch`'s record in `files.directory`."""

    def __init__(self, files: RunFiles, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = run_files_path(files, repo_root, state_dir, branch)

    def read(self) -> RunFilesRecord | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError:
            return None

    def write(self, record: RunFilesRecord) -> None:
        document = {
            "version": _VERSION,
            "files": dict(record.files),
            "users": list(record.users),
            "out": list(record.out),
            "walk": record.walk,
        }
        replace_file(self._path, json.dumps(document).encode("utf-8"))


def read_start(files: RunFiles, repo_root: Path, state_dir: str, branch: str) -> RunStart:
    record = RunFilesStore(files, repo_root, state_dir, branch).read()
    walk = _walk_digest(files, repo_root, state_dir, branch)
    if record is not None and walk in (None, record.walk):
        return RunStart("recorded", record)
    return RunStart("unknown" if walk is None else "other_route", record)


def users_files(
    files: RunFiles,
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: RunStart,
    *,
    kind: str,
    taken: Collection[str],
) -> tuple[str, ...]:
    """`taken` is the nodes whose agents' returns this call took."""
    paths = files.commit_paths[kind]
    return users_files_under(files, repo_root, state_dir, branch, start, paths=paths, taken=taken)


def users_files_under(
    files: RunFiles,
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: RunStart,
    *,
    paths: Collection[str],
    taken: Collection[str],
) -> tuple[str, ...]:
    """`paths` are repo-relative, each a file or a folder. `state_dir` and `branch` are taken for
    the one signature the module's functions share: `start` already holds what they locate."""
    return _judged(files, repo_root, start, paths, taken)[0]


def vouch(
    files: RunFiles,
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: RunStart,
    *,
    out: Collection[str],
    taken: Collection[str],
) -> None:
    paths = [path for kind_paths in files.commit_paths.values() for path in kind_paths]
    users, digests = _judged(files, repo_root, start, paths, taken)
    # Every write of the walk happens under this lock, so the digest is of a whole step.
    with RefusalStore(repo_root, state_dir, branch).lock():
        walk = _walk_digest(files, repo_root, state_dir, branch)
        record = RunFilesRecord(files=digests, users=users, out=tuple(out), walk=walk)
        RunFilesStore(files, repo_root, state_dir, branch).write(record)


async def users_files_refusal(
    ask: Callable[[], tuple[str, ...]],
    *,
    unchecked_cause: str,
    take_out_paths: Callable[[str], str],
) -> str | None:
    """Why a commit may not run, or `None`. `ask` gives the user's files and runs in a thread. When
    it raises, the text is `unchecked_cause` with its `{cause}` filled."""
    try:
        paths = await asyncio.to_thread(ask)
    except Exception as error:
        cause = take_out_paths(encodable_line(str(error))).strip()
        return unchecked_cause.format(cause=cause or type(error).__name__)
    if not paths:
        return None
    return USERS_FILES_CAUSE.format(paths=", ".join(encodable_line(rel) for rel in paths))


def _judged(
    files: RunFiles,
    repo_root: Path,
    start: RunStart,
    paths: Collection[str],
    taken: Collection[str],
) -> tuple[tuple[str, ...], dict[str, str]]:
    """The user's changed files at or under `paths`, and the digest of each of the run's."""
    judged = _pure(paths)
    changes = {
        rel: state
        for rel, state in uncommitted_changes(repo_root).items()
        if _is_under(rel, judged)
    }
    unchanged = stored_as_committed(repo_root, tuple(changes))
    record = start.record
    written: Collection[PurePosixPath] = ()
    if record is not None:
        nodes = {*record.out, *taken}
        written = _pure([path for node in nodes for path in files.node_paths.get(node, ())])
    users: list[str] = []
    digests: dict[str, str] = {}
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
            digests[rel] = digest
        else:
            users.append(rel)
    return tuple(users), digests


def _pure(paths: Collection[str]) -> frozenset[PurePosixPath]:
    return frozenset(PurePosixPath(path) for path in paths)


def _is_under(rel: str, paths: Collection[PurePosixPath]) -> bool:
    return any(PurePosixPath(rel).is_relative_to(path) for path in paths)


def _digest(path: Path, state: str) -> str:
    """`state` is `uncommitted_changes`' value for the path. A symbolic link's text is hashed."""
    if state == ABSENT:
        return ABSENT
    data = os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes()
    return hashlib.sha256(data).hexdigest()


def _walk_digest(files: RunFiles, repo_root: Path, state_dir: str, branch: str) -> str | None:
    return document_digest(walk_state_path(repo_root, state_dir, branch, files.flow))


def _decode(raw: bytes) -> RunFilesRecord:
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
    return RunFilesRecord(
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
