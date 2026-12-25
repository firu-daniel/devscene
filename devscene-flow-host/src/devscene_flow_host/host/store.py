"""Where a branch's walk is saved: GraphScene's own `FileStateStore`, one file per flow and branch.

The rule: branch `b`'s walk of flow `f` is the file
`<repo_root>/<stateDir>/.flow_walker_state/<quote(f, safe="")>/<quote(b, safe="")>.json`. Flow and
branch are percent-encoded with no safe character, so the encoding is injective and a `/` never
makes a subdirectory. Everything the store writes — the state file, its `.lock` sibling and
`FileStateStore`'s temporary files — stays inside `<stateDir>/.flow_walker_state/`.
`saved_walk_stamp` tells whether the file was written again, also with the same bytes: two walks
that stand at the same node have the same bytes, so a digest alone cannot show that another run went
on.

Deliberately not covered:
- Two branch names that differ only in case, on a case-insensitive filesystem: they share a file.
- Removing a finished branch's file.
- A flat file already at `<stateDir>/.flow_walker_state`, the retired bash walker's: the first
  write or lock raises an `OSError`, which propagates unchanged. `flow-walker.sh` removes such a
  file before this command runs.
- A walk in the old per-branch layout, `legacy_walk_state_path`: never read, so that walk is
  rebuilt; it is removed only by the graph-change gate's discard (`host/graph_change.py`).
"""

import hashlib
import os
from pathlib import Path
from typing import Final
from urllib.parse import quote

from graphscene import FileStateStore

STATE_DIRECTORY: Final = ".flow_walker_state"


def walk_state_path(repo_root: Path, state_dir: str, branch: str, flow: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    if not flow:
        raise ValueError("a walk's flow is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / quote(flow, safe="")
        / (quote(branch, safe="") + ".json")
    )


def saved_walk_stamp(repo_root: Path, state_dir: str, branch: str, flow: str) -> str | None:
    """The walk file's SHA-256 and its `st_mtime_ns`, joined by `:`, or `None` with no file."""
    try:
        # One open file gives both parts, so they describe the same write.
        with walk_state_path(repo_root, state_dir, branch, flow).open("rb") as handle:
            written = os.fstat(handle.fileno()).st_mtime_ns
            digest = hashlib.sha256(handle.read()).hexdigest()
    except FileNotFoundError:
        return None
    return f"{digest}:{written}"


def legacy_walk_state_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return repo_root / state_dir / STATE_DIRECTORY / (quote(branch, safe="") + ".json")


def walk_store(
    repo_root: Path, state_dir: str, branch: str, flow: str, *, lock_timeout: float = 120.0
) -> FileStateStore:
    return FileStateStore(
        walk_state_path(repo_root, state_dir, branch, flow), lock_timeout=lock_timeout
    )
