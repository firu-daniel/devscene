"""Reads the branch a worktree has checked out.

The rule: `read_current_branch` reads the branch as the engine command's step 3 does
(`plugin/commands/branch-start-plan-autonomous.md` → step 3, `git branch --show-current`), running
`git -C <repo_root> branch --show-current` as a fixed argument vector and returning its trimmed
stdout. An empty answer is a detached HEAD and a non-zero exit is a root `git` cannot answer in,
each a `RecordError`; an `OSError` launching `git` propagates unchanged. It returns the branch and
decides nothing with it.

Deliberately not covered:
- Comparing the branch with the one a run was started for, and failing the run on a mismatch: the
  caller's (`host/engine_run.py`).
"""

import subprocess
from pathlib import Path

from devscene_flow_host.records.errors import RecordError


def read_current_branch(repo_root: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo_root), "branch", "--show-current"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        lines = result.stderr.splitlines()
        first = lines[0] if lines else ""
        raise RecordError(f"{repo_root}: not a git working tree ({first})")
    branch = result.stdout.strip()
    if not branch:
        raise RecordError(f"{repo_root}: HEAD is detached; no current branch")
    return branch
