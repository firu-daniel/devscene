"""Reads the commits a branch holds beyond its default branch, each as its subject and body.

The rule: `read_branch_commits` runs `git log` over `origin/<default_branch>..HEAD`, oldest first,
in one fixed argument vector with no shell, as `records/unit_commits.py` → `read_unit_commits`
does. When that exits non-zero and `refs/remotes/origin/<default_branch>` does not exist, it runs
once more over `<default_branch>..HEAD` and reports `<default_branch>` as the base: the fallback
`plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary` →
**Branch delivery** uses. Any other non-zero exit is a `RecordError` naming the command and git's
first stderr line, and output that is not UTF-8 is a `RecordError` naming the range. Each commit
is printed as its subject and body separated by NUL, which no commit message can hold, and ended
by NUL; `body` has its trailing newlines removed. An `OSError` launching `git` propagates
unchanged. It returns values and decides nothing with them.

Deliberately not covered:
- Which commits are unit commits, and their body records: `records/unit_commits.py`.
- A message git stored in an encoding it cannot convert, which reads as not UTF-8.
"""

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

_REMOTE: Final = "origin"
_LOG_FORMAT: Final = "--format=%s%x00%b"
# The machine's git configuration can change each of these.
_LOG_OPTIONS: Final = ("-z", "--reverse", "--no-show-signature", "--encoding=UTF-8", _LOG_FORMAT)


@dataclass(frozen=True)
class BranchCommit:
    subject: str
    body: str


@dataclass(frozen=True)
class BranchCommits:
    """`base` is the ref the range was read from, `origin/<default_branch>` or
    `<default_branch>`."""

    base: str
    commits: tuple[BranchCommit, ...]


def read_branch_commits(repo_root: Path, default_branch: str) -> BranchCommits:
    base = f"{_REMOTE}/{default_branch}"
    result = _git(repo_root, "log", *_LOG_OPTIONS, f"{base}..HEAD", "--")
    if result.returncode != 0 and not _remote_ref_exists(repo_root, default_branch):
        base = default_branch
        result = _git(repo_root, "log", *_LOG_OPTIONS, f"{base}..HEAD", "--")
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git log {base}..HEAD in {repo_root} exited {result.returncode} ({first})"
        )
    try:
        text = result.stdout.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"git log {base}..HEAD in {repo_root}: not UTF-8 text") from None
    fields = text.split("\0")[:-1]
    commits = tuple(
        BranchCommit(subject=fields[at], body=fields[at + 1].rstrip("\n"))
        for at in range(0, len(fields) - 1, 2)
    )
    return BranchCommits(base=base, commits=commits)


def _remote_ref_exists(repo_root: Path, default_branch: str) -> bool:
    ref = f"refs/remotes/{_REMOTE}/{default_branch}"
    return _git(repo_root, "rev-parse", "--verify", "--quiet", ref).returncode == 0


def _git(repo_root: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        check=False,
    )
