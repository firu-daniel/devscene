"""Reads the flow-progress ledger's header, its `P1`-`P3` planning marks, its entries, its
screening records, and the graph hash the run driver records.

The rule: `read_planning_marks` reads the `P1`-`P3` marks as `pd_ledger_read` does
(`cli/templates/scripts/lib/planning-driver-lib.sh`): a line opening with a mark followed by
`<entry>.` sets that entry's mark, the last such line wins, and no such line is `None`. It decides
nothing about what a mark means. `read_ledger_entries` reads every line, trailing CR stripped,
opening with a mark and `<id>.` followed by whitespace — the entry form `tests/core_agreement.py` →
`_LEDGER_ENTRY` reads, with any mark — in order of first appearance, a repeated id taking its last
line's mark as `read_planning_marks` lets the last line win. It decides nothing about which entry is
next. `read_recorded_graph_hash` reads the last `GRAPH_HASH_PREFIX` line inside the section opened
by a line equal to `RUN_MODE_HEADING` and closed by the next `## ` line, a trailing CR stripped, its
value with trailing whitespace removed; no such line is `None`, and a value other than `sha256:`
plus 64 lowercase hex is a `RecordError`. The line has no bash reader. `read_recorded_run_mode`
reads the same section's last `PHASES_PREFIX` and last `REMOTE_SKIPPED_PREFIX` line, each value
taken up to its first `(` and trimmed, as `host/ledger_creation.py` → `render_ledger` writes them:
`phases` from `<name>=<true|false>` items joined by `,`, `{}` with no line; `remote_skipped` the ids
joined by `,`, `()` for `none` or no line. A value of any other shape is a `RecordError`. Neither
line has a bash reader. `read_ledger_entry_texts` maps each entry id `read_ledger_entries` reads to
its last line's text after `<id>.`, whitespace-trimmed. On a ledger written before the run mode was
removed the section also carries `Source:`, `- skipped:` and `- ignored:` lines, read for nobody.
`parse_ledger_header` reads the first line of a ledger's text as `hr_ledger_phases` does
(`cli/templates/scripts/lib/harness-run-lib.sh`): a line holding `(engine: task)` has no round, one
holding `(engine: user_review, round <n>)` has its all-digit round, and any other is `None`.
`read_ledger_header` is `parse_ledger_header` over the ledger on disk.
`read_screened_lines` returns every line that is exactly `  - screened: <path> sha256=<64 lowercase
hex>`, whatever section holds it, in file order, a repeated line once: the form
`prompt-injection-screen.sh plan` reads back, so a line with a trailing CR is not one.
`read_committed_ledger_entries` is `read_ledger_entries` over the ledger `HEAD` holds, whatever is
on disk, and `()` when `HEAD` holds none; it has no bash reader.
`read_ledger_at_commit` is the header and the entries, as `parse_ledger_header` and
`read_ledger_entries` read them, of the ledger a given commit holds, whatever `HEAD` and the disk
hold. It is `None` when that commit holds no ledger, and has `entries` `()` when the ledger there
has none; one that is not UTF-8 is a `RecordError`. It has no bash reader. A commit the repository
lacks is git's failure, so the caller asks `records/git_tracked.py` → `holds_commit` first.
`round_start_commit` is the commit that began a user-review round's ledger: of the commits of
`HEAD`'s history that change the ledger, newest first, the last one before the first whose ledger is
absent or names another round or engine. It is `None` when `HEAD`'s ledger is not that round's. It
has no bash reader. The round's review file does not mark its start: the next round's may be
committed while this round still runs.
`require_ledger` is the existence check a caller makes before acting on the ledger. It and every
on-disk reader that needs the ledger report a missing ledger with the one `_missing` message.

Deliberately not covered:
- The ledger's other blocks.
- A shallow clone whose history starts after the round's ledger commit: `round_start_commit` answers
  the clone's oldest commit.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, TypeAlias

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    commits_changing,
    committed_file,
    committed_text,
)

LEDGER_DIRECTORY: Final = "flow_progress"
RUN_MODE_HEADING: Final = "## Run mode"

TASK_ENGINE: Final = "task"
USER_REVIEW_ENGINE: Final = "user_review"
# This engine keeps no ledger, so no ledger header names it.
DOCS_ENGINE: Final = "docs"
_TASK_HEADER: Final = f"(engine: {TASK_ENGINE})"
_USER_REVIEW_HEADER: Final = f"(engine: {USER_REVIEW_ENGINE}, round "
_ROUND: Final = re.compile(r"[0-9]+")
SCREENED_LINE: Final = "  - screened: {path} sha256={sha}"
_SCREENED_PATTERN: Final = re.compile(
    re.escape(SCREENED_LINE)
    .replace(re.escape("{path}"), ".+")
    .replace(re.escape("{sha}"), "[0-9a-f]{64}")
)

PLANNING_ENTRIES: Final = ("P1", "P2", "P3")
# The fix-planning entries' ids in the user-review template
# (`host/ledger_templates/user_review.md`): the converged plan, then its commit.
FIX_PLANNING_ENTRIES: Final = ("R1", "R2")
# The fix-implementation entry's id in the same template.
FIX_IMPLEMENTATION_ENTRY: Final = "R3"
# The UI-test plan update entry's id in the same template.
UI_TEST_PLAN_ENTRY: Final = "RU"
# The Run gates entry's id in the same template.
USER_REVIEW_RUN_GATES_ENTRY: Final = "RG"
# The round's QA entry's id in the same template: "- [ ] R4. QA passed …".
REVIEW_QA_ENTRY: Final = "R4"
# The round's docs entry's id in the same template: "- [ ] R5d. Docs phase resolved …".
REVIEW_DOCS_ENTRY: Final = "R5d"
# The round's post-user-review statistics entry's id in the same template:
# "- [ ] R5s. Post-user-review statistics resolved …".
REVIEW_STATISTICS_ENTRY: Final = "R5s"
# The round's improvement-observations entry's id in the same template:
# "- [ ] R5o. Improvement observations resolved …".
REVIEW_OBSERVATIONS_ENTRY: Final = "R5o"
# The round's clarification-digest entry's id in the same template:
# "- [ ] R5c. Clarification digest resolved …".
REVIEW_DIGEST_ENTRY: Final = "R5c"
# The round-complete entry's id, the same template's last: "- [ ] R5. Round complete …".
ROUND_COMPLETE_ENTRY: Final = "R5"
IMPLEMENTATION_ENTRY: Final = "A"
# Phase A1.5's and Phase A2's ids in `plugin/instructions/autonomous_pause_and_ledger.md` →
# `### 1.3 Templates`, each the generating entry then the fix entry.
PARITY_REVIEW_ENTRIES: Final = ("A1.5g", "A1.5f")
ARCHITECTURE_REVIEW_ENTRIES: Final = ("A2g", "A2f")
# The branch review's ids in the same templates, the generating entry then the meta-review entry.
BRANCH_REVIEW_ENTRIES: Final = ("Bg", "Bm")
# The code-review fix entry's id in the same templates.
CODE_REVIEW_ENTRY: Final = "C"
# Phase C2's ids in the same templates, the generating entry, the meta-review entry, then the fix
# entry.
SKEPTIC_REVIEW_ENTRIES: Final = ("C2g", "C2m", "C2f")
# The Run gates entry's id in the same templates: "- [ ] G.      Run gates passed …".
RUN_GATES_ENTRY: Final = "G"
# The QA and docs entries' ids in the task-engine template (`host/ledger_templates/task.md`).
QA_ENTRY: Final = "E"
DOCS_ENTRY: Final = "Dd"
# The branch-statistics entry's id in the task-engine template: "- [ ] Ds.     Branch statistics
# resolved …".
STATISTICS_ENTRY: Final = "Ds"
# The improvement-observations entry's id in the same template: "- [ ] Do.     Improvement
# observations resolved …".
OBSERVATIONS_ENTRY: Final = "Do"
# The clarification-digest entry's id in the same template: "- [ ] Dc.     Clarification digest
# resolved …".
CLARIFICATION_DIGEST_ENTRY: Final = "Dc"
# The task engine's run-complete entry's id, the template's last: "- [ ] D.      Run complete …".
RUN_COMPLETE_ENTRY: Final = "D"
OPEN_MARK: Final = "- [ ] "
DONE_MARK: Final = "- [x] "
SKIPPED_MARK: Final = "- [-] "
OPEN_VALUE: Final = " "
DONE_VALUE: Final = "x"
SKIPPED_VALUE: Final = "-"
RESOLVED_VALUES: Final = (DONE_VALUE, SKIPPED_VALUE)

GRAPH_HASH_PREFIX: Final = "- graph-hash: "
PHASES_PREFIX: Final = "- phases:"
REMOTE_SKIPPED_PREFIX: Final = "- remote-skipped:"
NO_REMOTE_SKIP: Final = "none"
_COMMENT_OPENER: Final = "("
_PHASE_ITEM: Final = re.compile(r"([A-Za-z0-9_-]+)=(true|false)")
_REMOTE_ID: Final = re.compile(r"[A-Za-z0-9.]+")
_GRAPH_HASH_VALUE: Final = re.compile(r"sha256:[0-9a-f]{64}")
_LEDGER_ENTRY: Final = re.compile(r"^- \[( |x|-)\] ([A-Za-z0-9.]+)\.\s(.*)")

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
class LedgerHeader:
    """`round_number` is `None` for the task engine, which has no rounds."""

    engine: str
    round_number: int | None


@dataclass(frozen=True)
class PlanningMarks:
    p1: PlanningMark
    p2: PlanningMark
    p3: PlanningMark


@dataclass(frozen=True)
class LedgerEntry:
    id: str
    mark: LedgerMark


@dataclass(frozen=True)
class CommittedLedger:
    """`header` is `None` when the first line names no engine `parse_ledger_header` reads."""

    header: LedgerHeader | None
    entries: tuple[LedgerEntry, ...]


@dataclass(frozen=True)
class RecordedRunMode:
    """`phases` is read-only, in the line's order."""

    phases: Mapping[str, bool]
    remote_skipped: tuple[str, ...]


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
        if line == RUN_MODE_HEADING:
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


def read_ledger_header(repo_root: Path, state_dir: str, branch: str) -> LedgerHeader | None:
    return parse_ledger_header(_ledger_text(ledger_path(repo_root, state_dir, branch)))


def parse_ledger_header(text: str) -> LedgerHeader | None:
    line = text.partition("\n")[0]
    if _TASK_HEADER in line:
        return LedgerHeader(engine=TASK_ENGINE, round_number=None)
    _, _, rest = line.partition(_USER_REVIEW_HEADER)
    number, closed, _ = rest.partition(")")
    if not closed or not _ROUND.fullmatch(number):
        return None
    return LedgerHeader(engine=USER_REVIEW_ENGINE, round_number=int(number))


def read_screened_lines(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    lines = _ledger_text(ledger_path(repo_root, state_dir, branch)).split("\n")
    return tuple(dict.fromkeys(line for line in lines if _SCREENED_PATTERN.fullmatch(line)))


def read_planning_marks(repo_root: Path, state_dir: str, branch: str) -> PlanningMarks:
    text = _ledger_text(ledger_path(repo_root, state_dir, branch))
    marks: dict[str, PlanningMark] = dict.fromkeys(PLANNING_ENTRIES)
    for line in text.split("\n"):
        for entry in PLANNING_ENTRIES:
            for prefix, value in _MARK_VALUES:
                if line.startswith(prefix + f"{entry}."):
                    marks[entry] = value
    return PlanningMarks(p1=marks["P1"], p2=marks["P2"], p3=marks["P3"])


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
    return _entries(_ledger_text(ledger_path(repo_root, state_dir, branch)))


def read_committed_ledger_entries(
    repo_root: Path, state_dir: str, branch: str
) -> tuple[LedgerEntry, ...]:
    rel = ledger_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()
    text = committed_text(repo_root, rel)
    return () if text is None else _entries(text)


def read_ledger_at_commit(
    repo_root: Path, state_dir: str, branch: str, commit: str
) -> CommittedLedger | None:
    path = ledger_path(repo_root, state_dir, branch)
    held = committed_file(repo_root, path.relative_to(repo_root).as_posix(), commit=commit)
    if held is None:
        return None
    try:
        text = held.data.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path} at {commit}: not UTF-8 text") from None
    return CommittedLedger(header=parse_ledger_header(text), entries=_entries(text))


def round_start_commit(
    repo_root: Path, state_dir: str, branch: str, review_round: int
) -> str | None:
    rel = ledger_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()
    of_round = LedgerHeader(engine=USER_REVIEW_ENGINE, round_number=review_round)
    start: str | None = None
    for commit in commits_changing(repo_root, rel):
        held = read_ledger_at_commit(repo_root, state_dir, branch, commit)
        if held is None or held.header != of_round:
            break
        start = commit
    return start


def _entries(text: str) -> tuple[LedgerEntry, ...]:
    marks: dict[str, LedgerMark] = {}
    for raw_line in text.split("\n"):
        match = _LEDGER_ENTRY.match(raw_line.removesuffix("\r"))
        if match:
            marks[match.group(2)] = _LEDGER_MARKS[match.group(1)]
    return tuple(LedgerEntry(id=entry, mark=mark) for entry, mark in marks.items())


def read_ledger_entry_texts(repo_root: Path, state_dir: str, branch: str) -> Mapping[str, str]:
    texts: dict[str, str] = {}
    for raw_line in _ledger_text(ledger_path(repo_root, state_dir, branch)).split("\n"):
        match = _LEDGER_ENTRY.match(raw_line.removesuffix("\r"))
        if match:
            texts[match.group(2)] = match.group(3).strip()
    return MappingProxyType(texts)


def read_recorded_run_mode(repo_root: Path, state_dir: str, branch: str) -> RecordedRunMode:
    path = ledger_path(repo_root, state_dir, branch)
    phases_value: str | None = None
    remote_value: str | None = None
    for line in _run_mode_lines(_ledger_text(path)):
        if line.startswith(PHASES_PREFIX):
            phases_value = _uncommented(line[len(PHASES_PREFIX) :])
        elif line.startswith(REMOTE_SKIPPED_PREFIX):
            remote_value = _uncommented(line[len(REMOTE_SKIPPED_PREFIX) :])
    return RecordedRunMode(
        phases=_recorded_phases(path, phases_value),
        remote_skipped=_recorded_remote_skipped(path, remote_value),
    )


def _uncommented(value: str) -> str:
    return value.partition(_COMMENT_OPENER)[0].strip()


def _recorded_phases(path: Path, value: str | None) -> Mapping[str, bool]:
    phases: dict[str, bool] = {}
    if value is None:
        return MappingProxyType(phases)
    for item in value.split(","):
        match = _PHASE_ITEM.fullmatch(item.strip())
        if match is None:
            raise RecordError(
                f"{path}: the '{PHASES_PREFIX}' line under '{RUN_MODE_HEADING}' is not "
                f"'<name>=<true|false>, …': '{value}'"
            )
        phases[match.group(1)] = match.group(2) == "true"
    return MappingProxyType(phases)


def _recorded_remote_skipped(path: Path, value: str | None) -> tuple[str, ...]:
    if value is None or value == NO_REMOTE_SKIP:
        return ()
    ids = tuple(item.strip() for item in value.split(","))
    if not all(_REMOTE_ID.fullmatch(item) for item in ids):
        raise RecordError(
            f"{path}: the '{REMOTE_SKIPPED_PREFIX}' line under '{RUN_MODE_HEADING}' is not "
            f"'{NO_REMOTE_SKIP}' or comma-separated ids: '{value}'"
        )
    return ids
