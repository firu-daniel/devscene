"""Reads which interactive-test round a branch is in, and names the files of a round.

The rule: ticks of the UI-test plan index come from the file on disk, and rounds come from `HEAD`.
A round has failed when `HEAD` holds its merged index, so one that is only on disk is no round, and
the failed rounds are counted from 1 up to the first number without one. The last failed round is
still being fixed while `HEAD`'s copy of its merged index has an open entry. No bash reader of these
files exists; both indexes are read as `records/readiness.py` reads a readiness section, and an
unreadable one is that module's `RecordError`. A `Test` entry of the plan index, open or ticked,
whose id is no number is a `RecordError` too. `is_test_file` compares the test's number whole, so
test 1 does not own test 12's files. The names of a test's own files are the ones
`plugin/agents/qa-tester.md` gives them, and this module is their one owner. It returns values and
decides nothing with them.

Deliberately not covered:
- A tick on disk that no commit holds: `open_tests` leaves that test out, and taking the tick back
  is the caller's.
- A round's folder with no merged index in `HEAD`, whatever else it holds.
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
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.readiness import read_committed_readiness, read_readiness
from devscene_flow_host.records.review_rounds import round_suffix

_TEST_WORD: Final = "Test"
_TEST_INDEX_FILENAME: Final = "qa_review_0_t{test}.md"
_TEST_FINDING_PREFIX: Final = "finding_t{test}_"


@dataclass(frozen=True)
class TestRound:
    """`open_tests` is in index order; `failed` counts the failed rounds; `fixing` is the
    repo-relative merged index whose findings still wait, `None` when none do; `number` is the
    round the run is in."""

    has_plan: bool
    open_tests: tuple[int, ...]
    failed: int
    fixing: str | None
    number: int


def test_round_folder(state_dir: str, branch: str, number: int) -> str:
    return QA_REVIEW_FOLDER.format(state_dir=state_dir, branch=branch) + round_suffix(number)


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
    plan = repo_root / UI_TEST_INDEX.format(state_dir=state_dir, branch=branch)
    has_plan = plan.is_file()
    failed = 0
    while committed_bytes(repo_root, merged_index_path(state_dir, branch, failed + 1)) is not None:
        failed += 1
    fixing = None
    if failed:
        last = merged_index_path(state_dir, branch, failed)
        if any(entry.open for entry in read_committed_readiness(repo_root, last)):
            fixing = last
    return TestRound(
        has_plan=has_plan,
        open_tests=_open_tests(plan) if has_plan else (),
        failed=failed,
        fixing=fixing,
        number=failed if fixing is not None else failed + 1,
    )


def fixes_started(repo_root: Path, index: str) -> bool:
    return any(not entry.open for entry in read_committed_readiness(repo_root, index))


def _open_tests(plan: Path) -> tuple[int, ...]:
    tests: list[int] = []
    for entry in read_readiness(plan):
        if entry.word != _TEST_WORD:
            continue
        if not entry.id.isdigit():
            raise RecordError(f"{plan}: the id of 'Test {entry.id}' is not a number")
        if entry.open:
            tests.append(int(entry.id))
    return tuple(tests)
