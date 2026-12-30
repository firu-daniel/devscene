"""What the testers of the interactive-test round at work answered, kept between two calls.

Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/test_results/<quote(b, safe="")>.json` for the task run,
and `test_results/user_review_<n>/<quote(b, safe="")>.json` there for user-review round `n`. It has
no bash reader. This module stores, reads and says which results still count; which step follows is
the caller's.

The rule:
- Each user-review round has a file of its own, because a test round's number does not tell a stale
  result of another run from its own, and a blocked result has no file whose bytes could.
- No file, and one that does not decode, both read as `None`, so the round's open tests run again.
- `write` and `clear` take `RefusalStore`'s lock themselves, so a caller never holds that lock
  around them: it is not re-entrant. `read` takes none, because `write` replaces the file whole.
- The store writes only its file and its temporary files, all inside `test_results/`, and the
  lock's own file.
- `standing_results` counts a result only for the round it was recorded in, while its test is open
  and each of its files has the recorded bytes. A `PASS` whose test is no longer open counts as
  committed instead, whatever its files hold. A committed pass whose test is open again does not
  count. It writes nothing.

Deliberately not covered:
- A test that left the plan index: with its `PASS` recorded, it reads as ticked.
- A tick on disk that no commit holds, which also reads as ticked.
- Removing a finished branch's file, beyond the caller's `clear`.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.loop_prompts import FAIL_OUTCOME, PASS_OUTCOME
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.ui_test_rounds import TestRound

TEST_RESULTS_DIRECTORY: Final = "test_results"
REVIEW_RESULTS_DIRECTORY: Final = "user_review_{number}"
BLOCKED_OUTCOME: Final = "blocked"
_OUTCOMES: Final = (PASS_OUTCOME, FAIL_OUTCOME, BLOCKED_OUTCOME)
_VERSION: Final = 1
_DOCUMENT_KEYS: Final = frozenset({"version", "round", "results", "passed", "current"})
_RESULT_KEYS: Final = frozenset({"outcome", "files", "cause"})


@dataclass(frozen=True)
class TestResult:
    """`outcome` is `PASS_OUTCOME`, `FAIL_OUTCOME` or `BLOCKED_OUTCOME`. `files` maps the
    repo-relative path of the test's index, and for a `FAIL` of every finding file that index points
    to, to the SHA-256 of its bytes. `cause` is a blocked test's, else `None`."""

    outcome: str
    files: Mapping[str, str]
    cause: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "files", MappingProxyType(dict(self.files)))


@dataclass(frozen=True)
class RoundResults:
    """`results` is by test id; `passed` holds the tests whose pass this round committed; `current`
    is the test whose tester is out or due."""

    round: int
    results: Mapping[int, TestResult]
    passed: tuple[int, ...]
    current: int | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "results", MappingProxyType(dict(self.results)))


def test_results_path(
    repo_root: Path, state_dir: str, branch: str, review_round: int | None = None
) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    directory = repo_root / state_dir / STATE_DIRECTORY / TEST_RESULTS_DIRECTORY
    if review_round is not None:
        directory /= REVIEW_RESULTS_DIRECTORY.format(number=review_round)
    return directory / (quote(branch, safe="") + ".json")


class RoundResultsStore:
    """Branch `branch`'s results of the interactive-test round at work, the task run's or those of
    user-review round `review_round`."""

    def __init__(
        self, repo_root: Path, state_dir: str, branch: str, review_round: int | None = None
    ) -> None:
        self._path = test_results_path(repo_root, state_dir, branch, review_round)
        self._lock = RefusalStore(repo_root, state_dir, branch).lock

    def read(self) -> RoundResults | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        return _decode(raw)

    def write(self, held: RoundResults) -> None:
        document = {
            "version": _VERSION,
            "round": held.round,
            "results": {
                str(test): {
                    "outcome": result.outcome,
                    "files": dict(result.files),
                    "cause": result.cause,
                }
                for test, result in held.results.items()
            },
            "passed": list(held.passed),
            "current": held.current,
        }
        with self._lock():
            replace_file(self._path, json.dumps(document).encode("ascii"))

    def clear(self) -> None:
        with self._lock():
            self._path.unlink(missing_ok=True)


def standing_results(
    repo_root: Path, held: RoundResults | None, test_round: TestRound
) -> RoundResults:
    if held is None or held.round != test_round.number:
        return RoundResults(test_round.number, results={}, passed=(), current=None)
    still_open = test_round.open_tests
    results = {
        test: result
        for test, result in held.results.items()
        if test in still_open and _files_unchanged(repo_root, result)
    }
    committed = [test for test in held.passed if test not in still_open]
    for test, result in held.results.items():
        if result.outcome == PASS_OUTCOME and test not in still_open and test not in committed:
            committed.append(test)
    due = held.current in still_open and held.current not in results
    return RoundResults(
        held.round,
        results=results,
        passed=tuple(committed),
        current=held.current if due else None,
    )


def _files_unchanged(repo_root: Path, result: TestResult) -> bool:
    return all(document_digest(repo_root / rel) == sha for rel, sha in result.files.items())


def _decode(raw: bytes) -> RoundResults | None:
    try:
        document = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None
    if not isinstance(document, dict) or document.keys() != _DOCUMENT_KEYS:
        return None
    number, entries = document["round"], document["results"]
    passed, current = document["passed"], document["current"]
    if document["version"] != _VERSION or not _is_id(number) or not isinstance(entries, dict):
        return None
    if not isinstance(passed, list) or not all(_is_id(test) for test in passed):
        return None
    if current is not None and not _is_id(current):
        return None
    results: dict[int, TestResult] = {}
    for key, entry in entries.items():
        result = _decode_result(entry)
        if result is None or not (key.isascii() and key.isdigit()):
            return None
        results[int(key)] = result
    return RoundResults(number, results, tuple(passed), current)


def _decode_result(entry: object) -> TestResult | None:
    if not isinstance(entry, dict) or entry.keys() != _RESULT_KEYS:
        return None
    outcome, files, cause = entry["outcome"], entry["files"], entry["cause"]
    if outcome not in _OUTCOMES:
        return None
    if not isinstance(files, dict) or not all(isinstance(sha, str) for sha in files.values()):
        return None
    if not (isinstance(cause, str) if outcome == BLOCKED_OUTCOME else cause is None):
        return None
    return TestResult(outcome, files, cause)


def _is_id(value: object) -> bool:
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    return isinstance(value, int) and not isinstance(value, bool)
