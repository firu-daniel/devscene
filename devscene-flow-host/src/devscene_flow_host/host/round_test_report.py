"""What the user is told of a user-review round's interactive tests when the round ends: the tests
still blocked, and a dev server that could not be checked. It is kept on disk because another
session than the one that ran the tests may end the round.

Branch `b`'s file for round `n` is
`<repo_root>/<stateDir>/.flow_walker_state/test_reports/user_review_<n>/<quote(b, safe="")>.json`.
It has no bash reader.

The rule:
- The document names the commit that began the round (`records/ledger.py` → `round_start_commit`).
  No file, one that does not decode and one with another start all read as nothing to tell, so a
  branch created again under the same name shows no old report.
- `set_blocked` replaces the blocked tests, since every test round runs the open ones again;
  `set_unchecked_server` holds for the rest of the round. Neither changes the other's part.
- Both take `RefusalStore`'s lock themselves, so a caller never holds that lock around them: it is
  not re-entrant. `read` takes none, because the file is replaced whole.
- While the ledger `HEAD` holds is not the round's, there is no start to name: a writer writes
  nothing and `read` has nothing to tell.
- `report_lines` leaves out a blocked test that the UI-test plan index on disk no longer holds open.
  An index that cannot be read, a `RecordError` or an `OSError`, leaves out none.

Deliberately not covered:
- Machine paths in a cause: the caller cleans it.
- Removing a finished round's file.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.host.test_observations import UNCHECKED_SERVER_EVIDENCE
from devscene_flow_host.host.test_results import REVIEW_RESULTS_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import UI_TEST_INDEX
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import round_start_commit
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.text import encodable_line
from devscene_flow_host.records.ui_test_rounds import TEST_WORD

TEST_REPORTS_DIRECTORY: Final = "test_reports"
BLOCKED_LINE: Final = "interactive test {test} is still blocked: {cause}"
UNCHECKED_SERVER_LINE: Final = (
    f"the dev server of the interactive tests could not be checked: {UNCHECKED_SERVER_EVIDENCE}"
)
_VERSION: Final = 1
_DOCUMENT_KEYS: Final = frozenset({"version", "start", "blocked", "unchecked_server"})


@dataclass(frozen=True)
class RoundTestReport:
    """`blocked` maps a test's number to the cause."""

    blocked: Mapping[int, str]
    unchecked_server: bool

    def __post_init__(self) -> None:
        object.__setattr__(self, "blocked", MappingProxyType(dict(self.blocked)))


_NOTHING: Final = RoundTestReport(blocked={}, unchecked_server=False)


def round_test_report_path(repo_root: Path, state_dir: str, branch: str, review_round: int) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / TEST_REPORTS_DIRECTORY
        / REVIEW_RESULTS_DIRECTORY.format(number=review_round)
        / (quote(branch, safe="") + ".json")
    )


class RoundTestReportStore:
    def __init__(self, repo_root: Path, state_dir: str, branch: str, review_round: int) -> None:
        self._path = round_test_report_path(repo_root, state_dir, branch, review_round)
        self._lock = RefusalStore(repo_root, state_dir, branch).lock
        self._round = (repo_root, state_dir, branch, review_round)

    def read(self) -> RoundTestReport:
        return self._read(round_start_commit(*self._round))

    def set_blocked(self, causes: Mapping[int, str]) -> None:
        start = round_start_commit(*self._round)
        with self._lock():
            self._write(start, replace(self._read(start), blocked=causes))

    def set_unchecked_server(self) -> None:
        start = round_start_commit(*self._round)
        with self._lock():
            self._write(start, replace(self._read(start), unchecked_server=True))

    def _read(self, start: str | None) -> RoundTestReport:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return _NOTHING
        return _decode(raw, start) or _NOTHING

    def _write(self, start: str | None, report: RoundTestReport) -> None:
        if start is None:
            return
        document = {
            "version": _VERSION,
            "start": start,
            "blocked": {str(test): cause for test, cause in report.blocked.items()},
            "unchecked_server": report.unchecked_server,
        }
        replace_file(self._path, json.dumps(document).encode("ascii"))


def report_lines(
    repo_root: Path, state_dir: str, branch: str, review_round: int
) -> tuple[str, ...]:
    report = RoundTestReportStore(repo_root, state_dir, branch, review_round).read()
    still_open = _open_tests(repo_root / UI_TEST_INDEX.format(state_dir=state_dir, branch=branch))
    lines = [
        BLOCKED_LINE.format(test=test, cause=encodable_line(cause))
        for test, cause in sorted(report.blocked.items())
        if still_open is None or str(test) in still_open
    ]
    if report.unchecked_server:
        lines.append(UNCHECKED_SERVER_LINE)
    return tuple(lines)


def _open_tests(index: Path) -> frozenset[str] | None:
    """The ids of the index's open tests, `None` when it cannot be read."""
    try:
        entries = read_readiness(index)
    except (RecordError, OSError):
        return None
    return frozenset(entry.id for entry in entries if entry.word == TEST_WORD and entry.open)


def _decode(raw: bytes, start: str | None) -> RoundTestReport | None:
    try:
        document = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None
    if not isinstance(document, dict) or document.keys() != _DOCUMENT_KEYS:
        return None
    if document["version"] != _VERSION or start is None or document["start"] != start:
        return None
    blocked, unchecked_server = document["blocked"], document["unchecked_server"]
    if not isinstance(blocked, dict) or not isinstance(unchecked_server, bool):
        return None
    if not all(
        test.isascii() and test.isdigit() and isinstance(cause, str)
        for test, cause in blocked.items()
    ):
        return None
    return RoundTestReport({int(test): cause for test, cause in blocked.items()}, unchecked_server)
