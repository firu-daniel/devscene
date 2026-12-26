"""The tree a typed run's gate round was started over, and whether its verdict still counts.

Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/started_rounds/<quote(b, safe="")>.json`. It has no
bash reader. It holds a `StartedRound`: the round's label, the commit `HEAD` named at the start, and
the fingerprint of each uncommitted path outside the state directory. `host/gate_round.py` uses it
for a round started with a `TerminalRound`, never for a headless one.

The rule:
- An uncommitted path is one of `records/git_tracked.py` → `uncommitted_changes` outside the state
  directory, less those `stored_as_committed` names, which differ from `HEAD` only by a line-ending
  conversion.
- `verdict_stands` is true when an uncommitted path exists now, the record names the label, the lane
  holds a `pass` or `fail`, the recorded commit and `HEAD` hold the same files outside the state
  directory, and the fingerprints now equal the recorded ones. It never reads the lane's `.commit`.
- With nothing uncommitted it is false, and `run-test-suite.sh`'s own `ONE RUN PER LABEL` decides,
  so a user who deleted `.commit` to have the round run again gets that run.
- `recorded_start` wraps the script's start: it writes the record first, and removes it when the
  start fails, since the script may then have left an older run's verdict in the lane.
- No file, and one that cannot be decoded, both read as `None`, so the round runs again.
- Every write and clear happens while `RefusalStore`'s lock is held: `recorded_start` takes it, and
  `StartedRoundStore` takes none. `read` takes none, because `write` replaces the file whole.
- A path that is not UTF-8 keeps its bytes: JSON's ASCII escapes carry `os.fsdecode`'s surrogates.

**What it cannot see**, so the verdict stands although the gates may have read something else:
- A file changed and changed back while the round ran.
- A file git ignores.
- A change inside a submodule or an untracked embedded repository, which `uncommitted_changes`
  leaves out.
- A round of the same label started by anything but a typed run since the record was written.

Deliberately not covered:
- A file with a `filter` attribute, which `uncommitted_changes` may list although nothing changed:
  it counts as uncommitted.
- A driver killed between the record's write and the script's start.
- Removing a finished branch's file.
"""

import contextlib
import json
import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.gate_lane import read_gate_lane
from devscene_flow_host.records.git_tracked import (
    head_commit,
    same_content_outside,
    stored_as_committed,
    uncommitted_changes,
)

STARTED_ROUNDS_DIRECTORY: Final = "started_rounds"
_VERSION: Final = 1
_DOCUMENT_KEYS: Final = frozenset({"version", "label", "head", "changes"})
_COMMIT_ID: Final = re.compile("[0-9a-f]{40}|[0-9a-f]{64}")


def started_round_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / STARTED_ROUNDS_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


@dataclass(frozen=True)
class StartedRound:
    label: str
    head: str
    changes: Mapping[str, str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "changes", MappingProxyType(dict(self.changes)))


class StartedRoundStore:
    """Branch `branch`'s last gate round started by a typed run."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = started_round_path(repo_root, state_dir, branch)

    def read(self) -> StartedRound | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        return _decode(raw)

    def write(self, started: StartedRound) -> None:
        document = {
            "version": _VERSION,
            "label": started.label,
            "head": started.head,
            "changes": dict(started.changes),
        }
        replace_file(self._path, json.dumps(document).encode("ascii"))

    def clear(self) -> None:
        self._path.unlink(missing_ok=True)


def verdict_stands(repo_root: Path, state_dir: str, branch: str, label: str, *, now: float) -> bool:
    started = StartedRoundStore(repo_root, state_dir, branch).read()
    if started is None or started.label != label:
        return False
    try:
        lane = read_gate_lane(repo_root, state_dir, branch, label, now=now)
    except RecordError:
        return False
    if lane.kind not in ("pass", "fail"):
        return False
    changes = _changes_outside(repo_root, state_dir)
    return (
        bool(changes)
        and changes == started.changes
        and same_content_outside(repo_root, started.head, state_dir)
    )


@contextlib.contextmanager
def recorded_start(repo_root: Path, state_dir: str, branch: str, label: str) -> Iterator[None]:
    store = StartedRoundStore(repo_root, state_dir, branch)
    lock = RefusalStore(repo_root, state_dir, branch).lock
    started = StartedRound(label, head_commit(repo_root), _changes_outside(repo_root, state_dir))
    with lock():
        store.write(started)
    try:
        yield
    except BaseException:
        with lock():
            store.clear()
        raise


def _changes_outside(repo_root: Path, state_dir: str) -> dict[str, str]:
    outside = {
        rel: state
        for rel, state in uncommitted_changes(repo_root).items()
        if not PurePosixPath(rel).is_relative_to(state_dir)
    }
    unchanged = stored_as_committed(repo_root, tuple(outside))
    return {rel: state for rel, state in outside.items() if rel not in unchanged}


def _decode(raw: bytes) -> StartedRound | None:
    try:
        document = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None
    if not isinstance(document, dict) or document.keys() != _DOCUMENT_KEYS:
        return None
    label, head, changes = document["label"], document["head"], document["changes"]
    if document["version"] != _VERSION or not isinstance(label, str):
        return None
    if not isinstance(head, str) or _COMMIT_ID.fullmatch(head) is None:
        return None
    if not isinstance(changes, dict) or not all(isinstance(v, str) for v in changes.values()):
        return None
    return StartedRound(label, head, changes)
