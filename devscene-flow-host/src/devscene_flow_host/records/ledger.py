"""Reads the run mode's skipped ids from the flow-progress ledger, or from the ids the caller
gives, and the ledger's `P1`-`P3` planning marks.

The rule: `read_run_mode` reads as the bash walker's `fw_run_mode_skipped` does
(`cli/templates/scripts/lib/flow-walker-gates.sh`), and `parse_skipped` reads a list as
`fw_id_in_list` does. The ledger's `## Run mode` block wins whenever the ledger exists; only when
no ledger exists are the caller's skipped ids used. When neither answers, the result is a
`RunModeUnresolved` carrying the reason, never a guess. It returns the skipped-id set and decides
nothing with it. `read_planning_marks` reads the `P1`-`P3` marks as `pd_ledger_read` does
(`cli/templates/scripts/lib/planning-driver-lib.sh`): a line opening with a mark followed by
`<entry>.` sets that entry's mark, the last such line wins, and no such line is `None`. It decides
nothing about what a mark means. `read_run_mode_entries` reads the `## Run mode` section's
`- skipped:` value and `- ignored:` entries as `pd_run_mode_line` did (the same library, now
deleted and readable in its history): a trailing CR stripped, the section opened by a line equal
to `_RUN_MODE_HEADING` and closed by the next `## ` line, the last `_SKIPPED_PREFIX` line's value
cut at its first `   (`, and each `IGNORED_PREFIX` line split at its last ` (` into text and reason.
`read_recorded_graph_hash` reads the last `GRAPH_HASH_PREFIX` line inside that same section, its
value with trailing whitespace removed; no such line is `None`, and a value other than `sha256:`
plus 64 lowercase hex is a `RecordError`. The line is new with this branch, so it has no bash
reader. `read_ledger_entries` reads every line, trailing CR stripped, opening with a mark and
`<id>.` followed by whitespace — the entry form `tests/core_agreement.py` → `_LEDGER_ENTRY` reads,
with any mark — in order of first appearance, a repeated id taking its last line's mark as
`read_planning_marks` lets the last line win. It decides nothing about which entry is next.
`require_ledger` is the existence check a caller makes before acting on the ledger. It and every
reader that needs the ledger report a missing ledger with the one `_missing` message.

Deliberately not covered:
- The ledger's other blocks.
- Formatting the `📌 Run mode:` line, which is the host's.
- Whether an id is in the run mode's closed directive set, which the run-mode instructions own.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, TypeAlias

from devscene_flow_host.records.errors import RecordError

LEDGER_DIRECTORY: Final = "flow_progress"
RUN_MODE_HEADING: Final = "## Run mode"
_RUN_MODE_HEADING: Final = RUN_MODE_HEADING
_SKIPPED_PREFIX: Final = "- skipped: "
IGNORED_PREFIX: Final = "- ignored: "
_SKIPPED_COMMENT: Final = "   ("
_IGNORED_REASON: Final = " ("
_TRAILING: Final = " \t\r"

PLANNING_ENTRIES: Final = ("P1", "P2", "P3")
OPEN_MARK: Final = "- [ ] "
DONE_MARK: Final = "- [x] "
SKIPPED_MARK: Final = "- [-] "
OPEN_VALUE: Final = " "
DONE_VALUE: Final = "x"
SKIPPED_VALUE: Final = "-"
RESOLVED_VALUES: Final = (DONE_VALUE, SKIPPED_VALUE)

GRAPH_HASH_PREFIX: Final = "- graph-hash: "
_GRAPH_HASH_VALUE: Final = re.compile(r"sha256:[0-9a-f]{64}")
_LEDGER_ENTRY: Final = re.compile(r"^- \[( |x|-)\] ([A-Za-z0-9.]+)\.\s")

PlanningMark: TypeAlias = Literal["x", "-", " "] | None
LedgerMark: TypeAlias = Literal["x", "-", " "]

_LEDGER_MARKS: Final[Mapping[str, LedgerMark]] = MappingProxyType(
    {DONE_VALUE: DONE_VALUE, SKIPPED_VALUE: SKIPPED_VALUE, OPEN_VALUE: OPEN_VALUE}
)

_MARK_VALUES: Final[tuple[tuple[str, PlanningMark], ...]] = (
    (DONE_MARK, DONE_VALUE),
    (SKIPPED_MARK, SKIPPED_VALUE),
    (OPEN_MARK, OPEN_VALUE),
)


@dataclass(frozen=True)
class RunMode:
    skipped: frozenset[str]
    source: Literal["ledger", "argument"]


@dataclass(frozen=True)
class RunModeUnresolved:
    reason: str


@dataclass(frozen=True)
class IgnoredEntry:
    """`reason` keeps its closing parenthesis; `None` when the entry carries no ` (`."""

    text: str
    reason: str | None


@dataclass(frozen=True)
class RunModeEntries:
    skipped: str
    ignored: tuple[IgnoredEntry, ...]


@dataclass(frozen=True)
class PlanningMarks:
    p1: PlanningMark
    p2: PlanningMark
    p3: PlanningMark


@dataclass(frozen=True)
class LedgerEntry:
    id: str
    mark: LedgerMark


def ledger_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / state_dir / LEDGER_DIRECTORY / f"{branch}_progress.md"


def _missing(path: Path) -> RecordError:
    return RecordError(f"the flow-progress ledger '{path}' does not exist")


def _ledger_text(path: Path) -> str:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise _missing(path) from None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def _run_mode_lines(text: str) -> list[str]:
    found: list[str] = []
    in_run_mode = False
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line == _RUN_MODE_HEADING:
            in_run_mode = True
            continue
        if line.startswith("## "):
            if in_run_mode:
                break
            continue
        if in_run_mode:
            found.append(line)
    return found


def require_ledger(repo_root: Path, state_dir: str, branch: str) -> None:
    path = ledger_path(repo_root, state_dir, branch)
    if not path.is_file():
        raise _missing(path)


def parse_skipped(value: str) -> frozenset[str]:
    members = (member.strip() for member in value.split(","))
    return frozenset(member for member in members if member and member != "none")


def read_run_mode(
    repo_root: Path, state_dir: str, branch: str, skipped: str | None
) -> RunMode | RunModeUnresolved:
    path = ledger_path(repo_root, state_dir, branch)
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        if skipped:
            return RunMode(parse_skipped(skipped), "argument")
        return RunModeUnresolved(
            f"no run-mode record: no flow-progress ledger for '{branch}' and no skipped ids given"
        )
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    value = _ledger_skipped(text)
    if value:
        return RunMode(parse_skipped(value), "ledger")
    return RunModeUnresolved(
        f"the flow-progress ledger for '{branch}' has no '- skipped:' line under '## Run mode'"
    )


def _ledger_skipped(text: str) -> str:
    in_run_mode = False
    for line in text.split("\n"):
        if line.startswith("## "):
            in_run_mode = line.rstrip(_TRAILING) == _RUN_MODE_HEADING
            continue
        if in_run_mode and line.startswith(_SKIPPED_PREFIX):
            return line[len(_SKIPPED_PREFIX) :].rstrip(_TRAILING)
    return ""


def read_planning_marks(repo_root: Path, state_dir: str, branch: str) -> PlanningMarks:
    text = _ledger_text(ledger_path(repo_root, state_dir, branch))
    marks: dict[str, PlanningMark] = dict.fromkeys(PLANNING_ENTRIES)
    for line in text.split("\n"):
        for entry in PLANNING_ENTRIES:
            for prefix, value in _MARK_VALUES:
                if line.startswith(prefix + f"{entry}."):
                    marks[entry] = value
    return PlanningMarks(p1=marks["P1"], p2=marks["P2"], p3=marks["P3"])


def read_run_mode_entries(repo_root: Path, state_dir: str, branch: str) -> RunModeEntries:
    text = _ledger_text(ledger_path(repo_root, state_dir, branch))
    skipped = ""
    ignored: list[IgnoredEntry] = []
    for line in _run_mode_lines(text):
        if line.startswith(_SKIPPED_PREFIX):
            skipped = line[len(_SKIPPED_PREFIX) :].split(_SKIPPED_COMMENT, 1)[0]
        elif line.startswith(IGNORED_PREFIX):
            rest = line[len(IGNORED_PREFIX) :]
            before, found, after = rest.rpartition(_IGNORED_REASON)
            if found:
                ignored.append(IgnoredEntry(text=before, reason=after))
            else:
                ignored.append(IgnoredEntry(text=rest, reason=None))
    return RunModeEntries(skipped=skipped, ignored=tuple(ignored))


def read_recorded_graph_hash(repo_root: Path, state_dir: str, branch: str) -> str | None:
    path = ledger_path(repo_root, state_dir, branch)
    value: str | None = None
    for line in _run_mode_lines(_ledger_text(path)):
        if line.startswith(GRAPH_HASH_PREFIX):
            value = line[len(GRAPH_HASH_PREFIX) :].rstrip()
    if value is not None and not _GRAPH_HASH_VALUE.fullmatch(value):
        raise RecordError(
            f"{path}: the '- graph-hash:' line under '## Run mode' is not 'sha256:<64 hex>': "
            f"'{value}'"
        )
    return value


def read_ledger_entries(repo_root: Path, state_dir: str, branch: str) -> tuple[LedgerEntry, ...]:
    """Deliberately not covered: the legacy rule that `G` comes before `D`, which no phase-table
    row owns yet."""
    marks: dict[str, LedgerMark] = {}
    for raw_line in _ledger_text(ledger_path(repo_root, state_dir, branch)).split("\n"):
        match = _LEDGER_ENTRY.match(raw_line.removesuffix("\r"))
        if match:
            marks[match.group(2)] = _LEDGER_MARKS[match.group(1)]
    return tuple(LedgerEntry(id=entry, mark=mark) for entry, mark in marks.items())
