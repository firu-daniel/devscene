"""Reads the commits a branch holds beyond its default branch, and the unit commits among them, each
with its body record. It is the flow host's one reader of that range and of those records.

The rule: `read_branch_commits` reads `git log` over `origin/<default_branch>..HEAD`, or over
`<default_branch>..HEAD` when git refuses the first, oldest first, and reports the ref it read as
`base`; each commit's `body` has its trailing newlines removed. `read_unit_commits` keeps the unit
commits among them. It reads the subjects and body records
`cli/templates/scripts/lib/unit-commit-lib.sh` writes: a subject is `<prefix>: <label>`, then
` — <title>` when one fits (`ucl_unit_label`, `ucl_subject`), and a body holds at most one record
line naming the unit's token (`ucl_body_record`), whose first word matches in any case and the rest
exactly. `disposition` is the cause of a `record disposition of` or an `already passing` record, and
`already_passing` says the second matched; `index_only` is the staged set of a `done` record. Only
the labels in `_TOKEN_WORDS` are kept. Every git call goes through `run_git`: one fixed argument
vector with no shell. The log's fields are separated by NUL, which no commit message and no path can
hold. Both ranges refused, and output that is not UTF-8, are each a `RecordError` with a one-line
message. An `OSError` launching `git` propagates unchanged. It returns values and decides nothing
with them. `commits_from` keeps the commits from the oldest one that changes a given path, that
one included, and raises a `RecordError` when none does. `round_unit_commits` keeps, among the
commits it is given, the ones whose label is a `User review finding`, a `QA finding` or a
`Test fix`, as a user-review round commits its units, each record read as `read_unit_commits` reads
it. `qa_fix_commits` keeps only the `QA finding` ones, read the same way. `checked_git` returns a
git call's stdout, and a non-zero exit is a `RecordError` naming the command, the exit status and
git's first stderr line.

Deliberately not covered:
- A `User review finding` and a `QA finding` in `read_unit_commits`: `round_unit_commits` keeps
  both, `qa_fix_commits` the second.
- Whether a label's id is in one of this run's indices: that is the caller's.
- The paths of a merge commit, which `git log --name-only` does not list.
"""

import re
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

# The words each unit commit's label opens with (`unit-commit-lib.sh` → `ucl_unit_label`).
TASK_LABEL: Final = "Task"
PARITY_FINDING_LABEL: Final = "Parity review finding"
ARCHITECTURE_FINDING_LABEL: Final = "Architecture review finding"
CODE_FINDING_LABEL: Final = "Code review finding"
SKEPTIC_FINDING_LABEL: Final = "Skeptic review finding"
TEST_FIX_LABEL: Final = "Test fix"
USER_REVIEW_FINDING_LABEL: Final = "User review finding"
QA_FINDING_LABEL: Final = "QA finding"

# Each label's words, and the word its record token carries in place of them.
_TOKEN_WORDS: Final = {
    TASK_LABEL: "Task",
    PARITY_FINDING_LABEL: "Finding",
    ARCHITECTURE_FINDING_LABEL: "Finding",
    CODE_FINDING_LABEL: "Finding",
    SKEPTIC_FINDING_LABEL: "Finding",
    TEST_FIX_LABEL: "Finding",
}
# The labels a user-review round commits its units with. A round's QA fixes are committed by its
# session, and only in a round typed in a terminal.
_ROUND_TOKEN_WORDS: Final = {
    USER_REVIEW_FINDING_LABEL: "Finding",
    QA_FINDING_LABEL: "Finding",
    TEST_FIX_LABEL: "Finding",
}
_QA_TOKEN_WORDS: Final = {QA_FINDING_LABEL: "Finding"}
REMOTE: Final = "origin"
_LOG_FORMAT: Final = "--format=%x00%h%x00%s%x00%b"


@dataclass(frozen=True)
class BranchCommit:
    """`sha` is git's short id; `paths` are the changed files, a rename giving both its names."""

    sha: str
    subject: str
    body: str
    paths: tuple[str, ...]


@dataclass(frozen=True)
class BranchCommits:
    """`base` is the ref the range was read from, `origin/<default_branch>` or
    `<default_branch>`."""

    base: str
    commits: tuple[BranchCommit, ...]


@dataclass(frozen=True)
class UnitCommit:
    """`sha` is git's short id; `paths` are the changed files, a rename giving both its names."""

    sha: str
    label: str
    disposition: str | None
    index_only: str | None
    paths: tuple[str, ...]
    already_passing: bool = False


def read_branch_commits(repo_root: Path, default_branch: str) -> BranchCommits:
    base, text = _log_text(repo_root, default_branch)
    # `git log -z` prints each commit as an empty field, the sha, the subject and the body, then its
    # paths, the first one opening with a newline. A path is never empty, so an empty field always
    # opens the next commit.
    fields = text.split("\0")[:-1]
    commits: list[BranchCommit] = []
    at = 0
    while at < len(fields):
        sha, subject, body = fields[at + 1 : at + 4]
        at += 4
        first_path = at
        while at < len(fields) and fields[at]:
            at += 1
        paths = fields[first_path:at]
        if paths:
            paths[0] = paths[0].removeprefix("\n")
        commits.append(
            BranchCommit(sha=sha, subject=subject, body=body.rstrip("\n"), paths=tuple(paths))
        )
    return BranchCommits(base=base, commits=tuple(commits))


def read_unit_commits(repo_root: Path, default_branch: str) -> tuple[UnitCommit, ...]:
    return _units(read_branch_commits(repo_root, default_branch).commits, _TOKEN_WORDS)


def commits_from(commits: BranchCommits, rel: str) -> tuple[BranchCommit, ...]:
    for at, commit in enumerate(commits.commits):
        if rel in commit.paths:
            return commits.commits[at:]
    raise RecordError(f"no commit in {commits.base}..HEAD changes '{rel}'")


def round_unit_commits(commits: Sequence[BranchCommit]) -> tuple[UnitCommit, ...]:
    return _units(commits, _ROUND_TOKEN_WORDS)


def qa_fix_commits(commits: Sequence[BranchCommit]) -> tuple[UnitCommit, ...]:
    return _units(commits, _QA_TOKEN_WORDS)


def run_git(repo_root: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        check=False,
    )


def checked_git(repo_root: Path, *args: str) -> bytes:
    """`run_git`'s stdout; a non-zero exit is a `RecordError` with git's first stderr line."""
    result = run_git(repo_root, *args)
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git {' '.join(args)} in {repo_root} exited {result.returncode} ({first})"
        )
    return result.stdout


def _units(
    commits: Sequence[BranchCommit], token_words: Mapping[str, str]
) -> tuple[UnitCommit, ...]:
    """The commits whose subject carries one of `token_words`' labels, each with its record."""
    subject = re.compile(
        "[a-z]+: (?P<words>" + "|".join(token_words) + ") (?P<id>[A-Za-z0-9.]+)(?: — .*)?"
    )
    units: list[UnitCommit] = []
    for commit in commits:
        match = subject.fullmatch(commit.subject)
        if match is None:
            continue
        disposition, index_only, already_passing = _record(
            f"{token_words[match['words']]} {match['id']}", commit.body
        )
        units.append(
            UnitCommit(
                sha=commit.sha,
                label=f"{match['words']} {match['id']}",
                disposition=disposition,
                index_only=index_only,
                paths=commit.paths,
                already_passing=already_passing,
            )
        )
    return tuple(units)


def _record(token: str, body: str) -> tuple[str | None, str | None, bool]:
    """The cause, the staged set, and whether the cause is an `already passing` record's; at most
    one of the first two is set."""
    named = re.escape(token)
    disposed = re.compile(f"(?i:record) disposition of {named} — (.+)")
    passing = re.compile(f"(?i:mark) {named} already passing — (.+)")
    done = re.compile(f"(?i:mark) {named} done — (.+)")
    for line in body.split("\n"):
        if match := disposed.fullmatch(line):
            return match[1], None, False
        if match := passing.fullmatch(line):
            return match[1], None, True
        if match := done.fullmatch(line):
            return None, match[1], False
    return None, None, False


def _log_text(repo_root: Path, default_branch: str) -> tuple[str, str]:
    """The ref the range was read from, and the log's text."""
    remote, local = f"{REMOTE}/{default_branch}", default_branch
    base, result = remote, _git_log(repo_root, f"{remote}..HEAD")
    if result.returncode != 0:
        base, result = local, _git_log(repo_root, f"{local}..HEAD")
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git log in {repo_root} read neither {remote}..HEAD nor {local}..HEAD ({first})"
        )
    try:
        return base, result.stdout.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"git log {base}..HEAD in {repo_root}: not UTF-8 text") from None


def _git_log(repo_root: Path, commit_range: str) -> subprocess.CompletedProcess[bytes]:
    return run_git(
        repo_root,
        "log",
        "-z",
        "--reverse",
        "--name-only",
        # The machine's git configuration can change each of these three.
        "--no-renames",
        "--no-show-signature",
        "--encoding=UTF-8",
        _LOG_FORMAT,
        commit_range,
        "--",
    )
