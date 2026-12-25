"""What a task run repairs before it does an interrupted task or finding again: `set_aside`, in a
run typed in a terminal, returns its files to `HEAD` and keeps a copy, and `reopen_index_ticks`, on
both routes, takes back a tick of a readiness index that no commit holds.

The rule:
- `set_aside` takes repo-relative paths and copies each one that is a file or a symbolic link on
  disk to `<stateDir>/scratch/set-aside-<folded branch>/<token>/<rel>`, a file with its mode and a
  link as a link. It then returns each path to the type, mode and raw bytes `HEAD` holds, or removes
  it when `HEAD` holds no file there. It returns the copies' repo-relative folder, a new one on
  every call, or `None` when nothing was on disk to copy.
- Every copy is made, and all that `HEAD` holds is read, before the first path is changed.
- A path of `filtered_paths` refuses the whole call with a `ValueError` naming it, before anything
  is copied: its committed form cannot be written without running a filter.
- Only the given paths change, one file at a time, and an emptied folder stays, except one that
  stands where `HEAD` holds a file. A path below a symbolic link is neither copied nor changed; one
  whose link is itself given, and removed, is then put back.
- `reopen_index_ticks` writes `HEAD`'s index back when the one on disk differs from it only in
  readiness entries that are `[x]` on disk and `[ ]` in `HEAD`, and answers whether it did. Any
  other difference changes nothing.

Deliberately not covered:
- Which paths are the task's, and when either function runs: the caller's.
- Git's staging area: a staged change stays staged.
- Line-ending conversion: a file is written as `HEAD` stores it.
- A filter named only by a `.gitattributes` that is itself among the paths to put back.
- A folder that stands where `HEAD` holds a file and still holds a file that was not given: the
  `OSError` propagates, as does any other. The copies stay.
- Removing old copies.
"""

import os
import secrets
import shutil
from collections.abc import Sequence
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.screen_calls import branch_fold
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import SCRATCH_DIRECTORY
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    EXECUTABLE_MODE,
    LINK_MODE,
    CommittedFile,
    committed_file,
    filtered_paths,
)
from devscene_flow_host.records.readiness import read_committed_readiness, read_readiness

SET_ASIDE_PREFIX: Final = "set-aside-"
_TOKEN_BYTES: Final = 4


def set_aside(repo_root: Path, state_dir: str, branch: str, rels: Sequence[str]) -> str | None:
    filtered = filtered_paths(repo_root, rels)
    if filtered:
        raise ValueError(
            f"cannot put back {', '.join(sorted(filtered))}: "
            "a git filter applies, so the committed form cannot be written"
        )
    committed = {rel: committed_file(repo_root, rel) for rel in rels}
    folder = _copies(repo_root, state_dir, branch, tuple(committed))
    # Removals first: a new file or link may stand where a held path needs a folder.
    for rel, held in committed.items():
        if held is None and _on_disk(repo_root, rel):
            (repo_root / rel).unlink()
    for rel, held in committed.items():
        if held is not None and not _behind_link(repo_root, rel):
            _write(repo_root / rel, held)
    return folder


def reopen_index_ticks(repo_root: Path, index: str) -> bool:
    """`index` is repo-relative."""
    held = committed_file(repo_root, index)
    path = repo_root / index
    if held is None or path.is_symlink() or not _on_disk(repo_root, index):
        return False
    before = held.data.split(b"\n")
    after = path.read_bytes().split(b"\n")
    if len(before) != len(after):
        return False
    changed = [(old, new) for old, new in zip(before, after, strict=True) if old != new]
    if not changed or any(new != old.replace(b"[ ]", b"[x]", 1) for old, new in changed):
        return False
    try:
        on_disk = read_readiness(path)
    except RecordError:
        return False
    at_head = read_committed_readiness(repo_root, index)
    ticked = [new for old, new in zip(at_head, on_disk, strict=True) if old.open and not new.open]
    # A changed line that is no entry of the section, or whose box is not its mark, is no tick.
    if len(ticked) != len(changed):
        return False
    _write(path, held)
    return True


def _copies(repo_root: Path, state_dir: str, branch: str, rels: Sequence[str]) -> str | None:
    present = [rel for rel in rels if _on_disk(repo_root, rel)]
    if not present:
        return None
    token = secrets.token_hex(_TOKEN_BYTES)
    folder = f"{state_dir}/{SCRATCH_DIRECTORY}/{SET_ASIDE_PREFIX}{branch_fold(branch)}/{token}"
    # A folder that exists is an error, so no two calls share one.
    (repo_root / folder).mkdir(parents=True)
    for rel in present:
        copy = repo_root / folder / rel
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(repo_root / rel, copy, follow_symlinks=False)
    return folder


def _write(path: Path, held: CommittedFile) -> None:
    if path.is_dir() and not path.is_symlink():
        for folder, _, _ in os.walk(path, topdown=False):
            os.rmdir(folder)
    if held.mode == LINK_MODE:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.unlink(missing_ok=True)
        path.symlink_to(os.fsdecode(held.data))
        return
    replace_file(path, held.data)
    if held.mode == EXECUTABLE_MODE:
        path.chmod(0o755)


def _on_disk(repo_root: Path, rel: str) -> bool:
    path = repo_root / rel
    return not _behind_link(repo_root, rel) and (path.is_symlink() or path.is_file())


def _behind_link(repo_root: Path, rel: str) -> bool:
    # The last parent is `.`, the repository itself.
    return any((repo_root / parent).is_symlink() for parent in PurePosixPath(rel).parents[:-1])
