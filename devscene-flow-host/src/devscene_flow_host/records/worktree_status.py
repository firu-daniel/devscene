"""Reads which of a set of paths are modified tracked files in a worktree.

The rule: `modified_tracked_paths` picks the paths committed after a re-screen: a person's edit to
a tracked file, never an untracked file. It is one
`git -C <repo_root> status --porcelain -- <path>…` run as a fixed argument vector with no shell,
and a path whose status line does not begin `UNTRACKED_PREFIX` is a modified tracked file. It
returns those paths in the order given; a path with no status line is unchanged and is not
returned. An empty `paths` runs nothing and returns `()`. A non-zero exit is a `RecordError` naming
the command and git's first stderr line; an `OSError` launching `git` propagates unchanged. It
returns the paths and decides nothing with them.

Deliberately not covered:
- A path git quotes or reports as a rename (`old -> new`): the screened paths are plain
  repository-relative file names, matched against the status line verbatim.
- Committing the paths: the caller's, through `host/commit_points.py` → `commit_artifact`.
"""

import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

UNTRACKED_PREFIX: Final = "??"
_STATUS_WIDTH: Final = 3


def modified_tracked_paths(repo_root: Path, paths: Sequence[str]) -> tuple[str, ...]:
    if not paths:
        return ()
    result = subprocess.run(
        ["git", "-C", str(repo_root), "status", "--porcelain", "--", *paths],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        lines = result.stderr.splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git status --porcelain in {repo_root} exited {result.returncode} ({first})"
        )
    modified = {
        line[_STATUS_WIDTH:]
        for line in result.stdout.splitlines()
        if not line.startswith(UNTRACKED_PREFIX)
    }
    return tuple(path for path in paths if path in modified)
