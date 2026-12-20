"""What was uncommitted before the end-of-run step's first fix: the host's own per-branch file.

Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/end_of_run_checks/<quote(b, safe="")>.json`. It holds
a `RecordedTree`: the commit `HEAD` named when it was written, and `records/git_tracked.py` →
`uncommitted_changes`'s mapping, path to fingerprint, as given.

The rule:
- No file reads as `None`: no fix was started. An empty mapping is a record too: the tree was clean.
- A file that cannot be decoded, one whose `head` is not a string included, reads as no commit and
  an empty mapping, so every uncommitted change counts as the fix's and none is left uncommitted. An
  `OSError` other than a missing file propagates.
- A path that is not UTF-8 keeps its bytes: JSON's ASCII escapes carry `os.fsdecode`'s surrogates.
- Every write and clear happens while the caller holds `RefusalStore`'s lock; this module takes no
  lock of its own. `read` takes none, because `write` replaces the file whole.

Deliberately not covered:
- When the record is written or cleared, and which changes are a fix's: the end-of-run step's.
- Removing a finished branch's file.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file

END_OF_RUN_DIRECTORY: Final = "end_of_run_checks"
_VERSION: Final = 1


def end_of_run_record_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / END_OF_RUN_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


@dataclass(frozen=True)
class RecordedTree:
    """`head` is `None` only for a file that could not be decoded."""

    head: str | None
    changes: Mapping[str, str]


class EndOfRunRecord:
    """Branch `branch`'s record of the tree before the first fix."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = end_of_run_record_path(repo_root, state_dir, branch)

    def read(self) -> RecordedTree | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        return _decode(raw)

    def write(self, tree: RecordedTree) -> None:
        document = {"version": _VERSION, "head": tree.head, "changes": dict(tree.changes)}
        replace_file(self._path, json.dumps(document).encode("ascii"))

    def clear(self) -> None:
        self._path.unlink(missing_ok=True)


def _decode(raw: bytes) -> RecordedTree:
    undecodable = RecordedTree(None, {})
    try:
        document = json.loads(raw.decode("utf-8"))
    except ValueError:
        return undecodable
    if not isinstance(document, dict) or document.get("version") != _VERSION:
        return undecodable
    head, changes = document.get("head"), document.get("changes")
    if not isinstance(head, str) or not isinstance(changes, dict):
        return undecodable
    if not all(isinstance(value, str) for value in changes.values()):
        return undecodable
    return RecordedTree(head, changes)
