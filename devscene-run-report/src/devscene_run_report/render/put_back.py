"""`put_back_summary`, which leaves a run summary that could not be committed neither modified nor
staged.

It exists because a user-review round's launch parks on any modified or staged tracked file, and
`commit-on-branch.sh` leaves its paths staged when it exits 4.

The rule: `put_back_summary` changes nothing and answers `unchanged` when
`git status --porcelain -- <summary>` prints nothing or only a `??` line. Otherwise it answers
`put back` after these steps, in this order:
1. where `HEAD` holds the file, its bytes there are written back through
   `devscene_flow_host.records.atomic_file` → `replace_file`; where `HEAD` does not, the file stays
   on disk, so the next round adds its section below this one and commits both;
2. the path is cleared from the index with `git reset`.
The bytes go back first because only the second step needs `.git/index.lock`, and a launch compares
the file on disk with `HEAD`: a restored file parks nothing even while it is still staged. A git
call that exits non-zero is a `RecordError` naming the command and git's first stderr line, so a
failed unstage is raised with the bytes already back.

Deliberately not covered:
- Committing the summary.
- Printing the answer and choosing an exit status: `commands/run_summary.py` does both.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.run_reports import run_summary_path
from devscene_flow_host.records.unit_commits import run_git

_UNTRACKED: Final = b"?? "

PutBackStatus = Literal["put back", "unchanged"]


@dataclass(frozen=True)
class PutBackResult:
    status: PutBackStatus


def put_back_summary(repo_root: Path, state_dir: str, branch: str) -> PutBackResult:
    path = run_summary_path(repo_root, state_dir, branch)
    rel = path.relative_to(repo_root).as_posix()
    changes = _git(repo_root, "status", "--porcelain", "--", rel).splitlines()
    if all(line.startswith(_UNTRACKED) for line in changes):
        return PutBackResult("unchanged")
    committed = committed_bytes(repo_root, rel)
    if committed is not None:
        replace_file(path, committed)
    _git(repo_root, "reset", "-q", "HEAD", "--", rel)
    return PutBackResult("put back")


def _git(repo_root: Path, *args: str) -> bytes:
    result = run_git(repo_root, *args)
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git {' '.join(args)} in {repo_root} exited {result.returncode} ({first})"
        )
    return result.stdout
