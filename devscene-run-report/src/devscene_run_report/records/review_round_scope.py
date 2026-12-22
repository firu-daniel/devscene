"""Reads which user-review round a branch is on, and which of its commits and file additions are
that round's own.

The rule: a round starts at the newest commit of the branch whose subject is exactly
`LEDGER_SUBJECT`, the write of that round's ledger, and owns every commit after it. The subject's
writer is `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`; no bash reader of this
boundary exists. `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override I,
**D.2 Done summary.**, counts from the same commit.

`read_round_number` is the round of the ledger on disk. A missing ledger, a task run's ledger and an
unreadable header are each a `RecordError` naming the file.

`RoundScope` reads nothing until a fact is asked for, then reads each fact once. A branch with no
such commit, and a start commit whose own ledger is not round `number`'s, are each a `RecordError`.
A file's text at the start commit or at `HEAD` is `""` where that commit does not hold it, and a
`RecordError` where it is not UTF-8.

What a round added to a file is what `HEAD` holds beyond the start commit:
- `added_headings`, the lines opening with a prefix, never below 0;
- `added_entries`, the text from the first `## ` line past as many as the start commit holds;
- `added_digest_keys`, the keys `devscene_flow_host.records.digest_keys` → `digested_indices` reads,
  bare or followed by text.

It returns values and decides no wording.

Deliberately not covered:
- An entry a round removed or reworded: the two files read are append-only, so only their growth is
  read.
- Uncommitted work: every fact but `read_round_number` is read from commits.
"""

from functools import cached_property
from pathlib import Path
from typing import Final

from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.digest_keys import digested_indices
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_file
from devscene_flow_host.records.ledger import (
    TASK_ENGINE,
    LedgerHeader,
    ledger_path,
    parse_ledger_header,
    read_ledger_header,
)
from devscene_flow_host.records.unit_commits import BranchCommit, read_branch_commits

LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for {branch}"
ENTRY_HEADING: Final = "## "
_HEAD: Final = "HEAD"


def read_round_number(repo_root: Path, state_dir: str, branch: str) -> int:
    header = read_ledger_header(repo_root, state_dir, branch)
    if header is None or header.round_number is None:
        path = ledger_path(repo_root, state_dir, branch)
        raise RecordError(f"{path}: {_described(header)}, not a user-review round's")
    return header.round_number


class RoundScope:
    def __init__(self, repo_root: Path, config: HarnessConfig, branch: str, number: int) -> None:
        self.repo_root = repo_root
        self.branch = branch
        self.number = number
        self._state_dir = config.state_dir
        self._default_branch = config.default_branch
        self._texts: dict[tuple[str, str], str] = {}

    @cached_property
    def _range(self) -> tuple[str, tuple[BranchCommit, ...]]:
        """The start commit's id, and the commits after it."""
        found = read_branch_commits(self.repo_root, self._default_branch)
        subject = LEDGER_SUBJECT.format(branch=self.branch)
        starts = [at for at, commit in enumerate(found.commits) if commit.subject == subject]
        if not starts:
            raise RecordError(f"no commit in {found.base}..HEAD has the subject '{subject}'")
        start = found.commits[starts[-1]].sha
        path = ledger_path(self.repo_root, self._state_dir, self.branch)
        rel = path.relative_to(self.repo_root).as_posix()
        header = parse_ledger_header(self._text(start, rel))
        if header is None or header.round_number != self.number:
            raise RecordError(
                f"the newest ledger write, {start}, is not round {self.number}'s: "
                f"{rel} there is {_described(header)}"
            )
        return start, found.commits[starts[-1] + 1 :]

    @property
    def commits(self) -> tuple[BranchCommit, ...]:
        """Oldest first."""
        return self._range[1]

    @cached_property
    def paths(self) -> frozenset[str]:
        return frozenset(path for commit in self.commits for path in commit.paths)

    def has_subject(self, subject: str) -> bool:
        return any(commit.subject == subject for commit in self.commits)

    def text_at_start(self, rel: str) -> str:
        return self._text(self._range[0], rel)

    def text_now(self, rel: str) -> str:
        return self._text(_HEAD, rel)

    def _text(self, commit: str, rel: str) -> str:
        key = (commit, rel)
        if key not in self._texts:
            held = committed_file(self.repo_root, rel, commit=commit)
            try:
                self._texts[key] = "" if held is None else held.data.decode("utf-8")
            except UnicodeDecodeError:
                raise RecordError(f"{self.repo_root / rel} at {commit}: not UTF-8 text") from None
        return self._texts[key]


def added_headings(scope: RoundScope, rel: str, prefix: str) -> int:
    before = _opening(scope.text_at_start(rel), prefix)
    return max(0, len(_opening(scope.text_now(rel), prefix)) - len(before))


def added_entries(scope: RoundScope, rel: str) -> str:
    before = _opening(scope.text_at_start(rel), ENTRY_HEADING)
    text = scope.text_now(rel)
    added = _opening(text, ENTRY_HEADING)[len(before) :]
    return "\n".join(text.split("\n")[added[0] :]) if added else ""


def added_digest_keys(scope: RoundScope, rel: str) -> int:
    return len(digested_indices(scope.text_now(rel)) - digested_indices(scope.text_at_start(rel)))


def _opening(text: str, prefix: str) -> list[int]:
    """The positions of the lines opening with `prefix`."""
    return [at for at, line in enumerate(text.split("\n")) if line.startswith(prefix)]


def _described(header: LedgerHeader | None) -> str:
    if header is None:
        return "a ledger with an unreadable header"
    if header.engine == TASK_ENGINE:
        return "the task run's ledger"
    return f"round {header.round_number}'s ledger"
