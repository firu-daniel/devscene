"""Reads which of a branch's commits are its docs catalog run's own, and which lines those commits
added to a file every branch shares.

The rule: a commit is the run's own when its paths name the branch's checklist,
`devscene_flow_host.records.branch_artifacts` → `DOCS_CHECKLIST`. Two writers commit it, each with
every entry: the driver's `docs-catalog-document` commit
(`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`), and the engine session
(`plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Per-entry loop`, step 6).
The docs phase of a task run or a round commits `DOCS_TARGETS` instead, and another branch's run its
own checklist. No bash reader of this boundary exists.

`CatalogScope` reads nothing until a fact is asked for, then reads each fact once. A branch with no
own commit is a `RecordError`. A file's text is `""` where the commit does not hold it, and a
`RecordError` where it is not UTF-8.

`added_lines` counts a line as added when an own commit holds it and that commit's first parent does
not. A blank line and a line starting with `#` never count. With `sectioned`, the same text under
two `## ` headings is two lines. With `starting`, only a line starting with one of its texts counts,
in `held` and in `gone` alike.

It returns values and decides no wording.

Deliberately not covered:
- A line another branch had already recorded, which the run does not add again.
- A merge commit, whose paths `git log` does not list.
- Uncommitted work: every fact is read from commits.
"""

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_file
from devscene_flow_host.records.unit_commits import BranchCommit, read_branch_commits

SECTION_HEADING: Final = "## "
_HEADING_MARK: Final = "#"
_HEAD: Final = "HEAD"


@dataclass(frozen=True)
class AddedLines:
    """`held` is the added lines `HEAD`'s file still holds, in the order they were added and each
    once; `gone` is how many added lines it no longer holds."""

    held: tuple[str, ...]
    gone: int


class CatalogScope:
    def __init__(self, repo_root: Path, config: HarnessConfig, branch: str) -> None:
        self.repo_root = repo_root
        self.branch = branch
        self._state_dir = config.state_dir
        self._default_branch = config.default_branch
        self._texts: dict[tuple[str, str], str] = {}

    @cached_property
    def commits(self) -> tuple[BranchCommit, ...]:
        """Oldest first."""
        found = read_branch_commits(self.repo_root, self._default_branch)
        checklist = DOCS_CHECKLIST.format(state_dir=self._state_dir, branch=self.branch)
        own = tuple(commit for commit in found.commits if checklist in commit.paths)
        if not own:
            raise RecordError(f"no commit in {found.base}..HEAD changes '{checklist}'")
        return own

    def text_after(self, commit: BranchCommit, rel: str) -> str:
        return self._text(commit.sha, rel)

    def text_before(self, commit: BranchCommit, rel: str) -> str:
        return self._text(f"{commit.sha}~1", rel)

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


def added_lines(
    scope: CatalogScope, rel: str, *, sectioned: bool = False, starting: tuple[str, ...] = ("",)
) -> AddedLines:
    added: dict[tuple[str, str], None] = {}
    for commit in scope.commits:
        if rel in commit.paths:
            before = _lines(scope.text_before(commit, rel), sectioned)
            after = _lines(scope.text_after(commit, rel), sectioned)
            added.update(
                (line, None)
                for line in after
                if line not in before and line[1].startswith(starting)
            )
    if not added:
        return AddedLines(held=(), gone=0)
    now = _lines(scope.text_now(rel), sectioned)
    held = tuple(text for section, text in added if (section, text) in now)
    return AddedLines(held=held, gone=len(added) - len(held))


def _lines(text: str, sectioned: bool) -> dict[tuple[str, str], None]:
    """Each countable line once, in the file's order, as its section's heading and its text; the
    heading is `""` above the first one and when `sectioned` is off."""
    found: dict[tuple[str, str], None] = {}
    section = ""
    for line in text.split("\n"):
        if sectioned and line.startswith(SECTION_HEADING):
            section = line.rstrip()
        if line.strip() and not line.startswith(_HEADING_MARK):
            found[section, line] = None
    return found
