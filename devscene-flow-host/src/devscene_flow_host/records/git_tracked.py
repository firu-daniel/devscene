"""Reads whether git tracks a path, and what a path holds at `HEAD`.

The rule: each reader runs one fixed argument vector with no shell, `git -C <repo_root> …`, as
`records/worktree_status.py` → `modified_tracked_paths` does. `is_tracked` is true when
`git ls-files -- <rel>` prints any line, so a folder is tracked when any file under it is.
`committed_bytes` is `None` when `git ls-tree --name-only HEAD -- <rel>` prints nothing; otherwise
it is `git show HEAD:<rel>`'s stdout, unchanged. `committed_text` is `committed_bytes` decoded as
UTF-8, `None` where that is `None`. `committed_files` is the
repo-relative paths `git ls-tree -r -z --name-only HEAD -- <rel>` prints, in git's order: every file
`HEAD` holds at or under `<rel>`, `()` when it holds none. Both unreadable shapes
are a `RecordError` with a one-line message naming the cause: a non-zero git exit names the command
and git's first stderr line; bytes `committed_text` cannot decode read `<repo_root>/<rel>: not UTF-8
text`. An `OSError` launching `git` propagates unchanged. It returns values and decides nothing
with them.

Deliberately not covered:
- A path outside the repository.
- A `HEAD` that does not exist.
"""

import os
import subprocess
from pathlib import Path

from devscene_flow_host.records.errors import RecordError


def is_tracked(repo_root: Path, rel: str) -> bool:
    return bool(_git(repo_root, "ls-files", "--", rel).strip())


def committed_bytes(repo_root: Path, rel: str) -> bytes | None:
    if not _git(repo_root, "ls-tree", "--name-only", "HEAD", "--", rel).strip():
        return None
    return _git(repo_root, "show", f"HEAD:{rel}")


def committed_text(repo_root: Path, rel: str) -> str | None:
    raw = committed_bytes(repo_root, rel)
    if raw is None:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{repo_root / rel}: not UTF-8 text") from None


def committed_files(repo_root: Path, rel: str) -> tuple[str, ...]:
    raw = _git(repo_root, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", rel)
    return tuple(os.fsdecode(name) for name in raw.split(b"\0") if name)


def _git(repo_root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git {' '.join(args)} in {repo_root} exited {result.returncode} ({first})"
        )
    return result.stdout
