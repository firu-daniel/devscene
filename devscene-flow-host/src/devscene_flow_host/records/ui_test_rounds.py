"""Reads which interactive-test round a branch is in, and names the files of a round.

The rule: ticks of the UI-test plan index come from the file on disk, and rounds come from `HEAD`.
A round has failed when `HEAD` holds its merged index, so one that is only on disk is no round, and
the failed rounds are counted from 1 up to the first number without one. The last failed round is
still being fixed while `HEAD`'s copy of its merged index has an open entry. No bash reader of these
files exists; both indexes are read as `records/readiness.py` reads a readiness section, and an
unreadable one is that module's `RecordError`. A `Test` entry of the plan index, open or ticked,
whose id is no number is a `RecordError` too. `read_open_tests` reads the plan index alone, and a
missing one is a `RecordError` there, while a round read has no open tests then. `is_test_file`
compares the test's number whole, so test 1 does not own test 12's files. The names of a test's own
files are the ones `plugin/agents/qa-tester.md` gives them, and this module is their one owner.
`test_fix_reviews_folder` is `<qa_fix_findings_root>` of
`plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup (once per session)`, with
the suffix `test_round_folder` gives the same round. It returns values and decides nothing with
them.

`read_test_round` counts the rounds of the whole branch. `read_review_test_round` counts one
user-review round's own: the folders `HEAD` holds a file in whose number is above the base,
the highest number among the folders in the tree of the commit that began the round's ledger
(`records/ledger.py` → `round_start_commit`), 0 with none. A folder's number is
spelled as `test_round_folder` spells it.
Own folders may have gaps, since a session numbers by what is on disk. The round the run is in is
the last failed one while its findings wait; otherwise the highest own folder while that has no
merged index, since passes are committed before a round ends; otherwise one past the highest own
folder, or past the base with none. A branch whose ledger in `HEAD` is not that round's is a
`RecordError` there, and `()` in `failed_review_test_rounds`, which returns the numbers of the same
failed rounds, ascending, from `HEAD` alone. Neither has a bash reader.

`merged_indices` returns the repo-relative merged index of every round folder of the branch that
has one in `HEAD`, newest round first, gaps allowed. It has no bash reader.

Deliberately not covered:
- A shallow clone whose history starts after the round's ledger commit: test rounds of the
  user-review round that the clone's oldest commit holds count as older ones.
- A tick on disk that no commit holds: `open_tests` leaves that test out, and taking the tick back
  is the caller's.
- For `read_test_round`, a round's folder with no merged index in `HEAD`, whatever else it holds.
- The content of a test's own index and of its findings.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import (
    QA_REVIEW_FOLDER,
    QA_REVIEW_INDEX_FILENAME,
    UI_TEST_INDEX,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes, committed_files
from devscene_flow_host.records.ledger import ledger_path, round_start_commit
from devscene_flow_host.records.readiness import read_committed_readiness, read_readiness
from devscene_flow_host.records.review_rounds import round_suffix

TEST_WORD: Final = "Test"
_TEST_INDEX_FILENAME: Final = "qa_review_0_t{test}.md"
_TEST_FINDING_PREFIX: Final = "finding_t{test}_"
_TEST_FIX_REVIEWS_FOLDER: Final = "{state_dir}/qa_review_point_reviews/{branch}_qa_review"


@dataclass(frozen=True)
class TestRound:
    """`open_tests` is in index order; `failed` counts the failed rounds; `last_failed` is the
    number of the last of them, 0 with none; `fixing` is the repo-relative merged index whose
    findings still wait, `None` when none do; `number` is the round the run is in."""

    open_tests: tuple[int, ...]
    failed: int
    last_failed: int
    fixing: str | None
    number: int


@dataclass(frozen=True)
class _OwnRounds:
    """`highest` is the highest own folder's number, the base with none; `unfinished` is whether
    that own folder has no merged index; `failed` ascends."""

    highest: int
    unfinished: bool
    failed: tuple[int, ...]


def test_round_folder(state_dir: str, branch: str, number: int) -> str:
    return QA_REVIEW_FOLDER.format(state_dir=state_dir, branch=branch) + round_suffix(number)


def test_fix_reviews_folder(state_dir: str, branch: str, number: int) -> str:
    folder = _TEST_FIX_REVIEWS_FOLDER.format(state_dir=state_dir, branch=branch)
    return f"{folder}{round_suffix(number)}/"


def merged_index_path(state_dir: str, branch: str, number: int) -> str:
    return f"{test_round_folder(state_dir, branch, number)}/{QA_REVIEW_INDEX_FILENAME}"


def test_index_path(state_dir: str, branch: str, number: int, test: int) -> str:
    folder = test_round_folder(state_dir, branch, number)
    return f"{folder}/{_TEST_INDEX_FILENAME.format(test=test)}"


def is_test_file(name: str, test: int) -> bool:
    if name == _TEST_INDEX_FILENAME.format(test=test):
        return True
    prefix = re.escape(_TEST_FINDING_PREFIX.format(test=test))
    return re.fullmatch(rf"{prefix}[0-9]+\.md", name) is not None


def read_test_round(repo_root: Path, state_dir: str, branch: str) -> TestRound:
    failed = 0
    while committed_bytes(repo_root, merged_index_path(state_dir, branch, failed + 1)) is not None:
        failed += 1
    fixing = _fixing(repo_root, state_dir, branch, failed)
    return TestRound(
        open_tests=_open_tests(repo_root, state_dir, branch),
        failed=failed,
        last_failed=failed,
        fixing=fixing,
        number=failed if fixing is not None else failed + 1,
    )


def read_review_test_round(
    repo_root: Path, state_dir: str, branch: str, review_round: int
) -> TestRound:
    own = _own_rounds(repo_root, state_dir, branch, review_round)
    if own is None:
        raise RecordError(
            f"{ledger_path(repo_root, state_dir, branch)}: the ledger HEAD holds is not "
            f"user-review round {review_round}'s"
        )
    last_failed = max(own.failed, default=0)
    fixing = _fixing(repo_root, state_dir, branch, last_failed)
    if fixing is not None:
        number = last_failed
    elif own.unfinished:
        number = own.highest
    else:
        number = own.highest + 1
    return TestRound(
        open_tests=_open_tests(repo_root, state_dir, branch),
        failed=len(own.failed),
        last_failed=last_failed,
        fixing=fixing,
        number=number,
    )


def failed_review_test_rounds(
    repo_root: Path, state_dir: str, branch: str, review_round: int
) -> tuple[int, ...]:
    own = _own_rounds(repo_root, state_dir, branch, review_round)
    return () if own is None else own.failed


def merged_indices(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    held = _round_files(repo_root, state_dir, branch, "HEAD")
    return tuple(
        merged_index_path(state_dir, branch, number)
        for number in sorted(held, reverse=True)
        if QA_REVIEW_INDEX_FILENAME in held[number]
    )


def read_open_tests(plan: Path) -> tuple[int, ...]:
    tests: list[int] = []
    for entry in read_readiness(plan):
        if entry.word != TEST_WORD:
            continue
        if not entry.id.isdigit():
            raise RecordError(f"{plan}: the id of 'Test {entry.id}' is not a number")
        if entry.open:
            tests.append(int(entry.id))
    return tuple(tests)


def fixes_started(repo_root: Path, index: str) -> bool:
    return any(not entry.open for entry in read_committed_readiness(repo_root, index))


def _own_rounds(
    repo_root: Path, state_dir: str, branch: str, review_round: int
) -> _OwnRounds | None:
    start = round_start_commit(repo_root, state_dir, branch, review_round)
    if start is None:
        return None
    base = max(_round_files(repo_root, state_dir, branch, start), default=0)
    held = _round_files(repo_root, state_dir, branch, "HEAD")
    own = sorted(number for number in held if number > base)
    failed = tuple(number for number in own if QA_REVIEW_INDEX_FILENAME in held[number])
    highest = own[-1] if own else base
    return _OwnRounds(
        highest=highest, unfinished=bool(own) and highest not in failed, failed=failed
    )


def _round_files(repo_root: Path, state_dir: str, branch: str, commit: str) -> dict[int, set[str]]:
    """The files `commit` holds in each round's folder, named from that folder, by round number."""
    first = test_round_folder(state_dir, branch, 1)
    pattern = re.compile(rf"{re.escape(first)}(?:_([2-9]|[1-9][0-9]+))?/(.+)", re.DOTALL)
    files: dict[int, set[str]] = {}
    for rel in committed_files(repo_root, f"{first.rpartition('/')[0]}/", commit=commit):
        match = pattern.fullmatch(rel)
        if match:
            files.setdefault(int(match.group(1) or 1), set()).add(match.group(2))
    return files


def _fixing(repo_root: Path, state_dir: str, branch: str, last_failed: int) -> str | None:
    if not last_failed:
        return None
    last = merged_index_path(state_dir, branch, last_failed)
    waits = any(entry.open for entry in read_committed_readiness(repo_root, last))
    return last if waits else None


def _open_tests(repo_root: Path, state_dir: str, branch: str) -> tuple[int, ...]:
    plan = repo_root / UI_TEST_INDEX.format(state_dir=state_dir, branch=branch)
    return read_open_tests(plan) if plan.is_file() else ()
