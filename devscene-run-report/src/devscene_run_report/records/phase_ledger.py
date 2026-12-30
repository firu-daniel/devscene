"""Reads what a run's flow-progress ledger says of a phase, whichever engine wrote it, and holds the
forms and source reads every run's readers share.

The rule: `PhaseLedger` reads each of the ledger's records once. `gate` answers for a phase from its
ledger entries, in this order:
- an id the ledger does not hold is a `RecordError` naming the file and the id;
- any `[ ]` is `Unresolved`, carrying the open ids in the entries' order;
- every entry `[-]` is a skip: `NotEnabled(<phase>)` when the recorded `- phases:` line has the
  phase `false`; for QA, else `HeadlessSkipped` when the recorded `- remote-skipped:` line names
  `qa` and the `- phases:` line has `qa=true`; else `SeededSkipped`;
- otherwise `None`: the phase's artifact decides.
`outcome` is `LedgerOutcome` over every ledger entry but the terminal one it is given, since the
summary is written as part of ticking that entry. `devscene_flow_host.records.ledger` owns the line
forms both read.

`gates_passed` reads a gate key's test fix plan indices: one is complete when it is tracked and has
no open entry, the round is 1 + the complete count, the fixes their `[x]` entries, and
`typecheck_run` is false exactly when `commands.typecheck` trimmed is `<none>`.

`success_rate` is the value of the `` - `success_rate`: **`<value>`** `` line under `## Summary`,
which `plugin/agents/statistics-plan-writer.md` writes; no such line is a `RecordError`. No bash
reader of it exists.

`guarded` turns a source's `RecordError` or `OSError` into an `Unreadable` carrying its text.
`read_text` reads a UTF-8 file: other bytes are a `RecordError`, an absent file its `OSError`.
`ENTRY_HEADING` opens an observation entry and `EVIDENCE_PREFIX` its evidence line.

It reads values and decides no wording.

Deliberately not covered:
- A Run gates index pending an answer: a gates entry marked `[x]` means the gates passed, so none
  is.
- An entry mixing `[x]` and `[-]` marks, which reads the artifact as an `[x]` would.
"""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Final, TypeAlias, TypeVar

from devscene_flow_host.records.config import TYPECHECK_NONE, HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import is_tracked
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    RESOLVED_VALUES,
    SKIPPED_VALUE,
    LedgerMark,
    RecordedRunMode,
    ledger_path,
    read_ledger_entries,
    read_ledger_entry_texts,
    read_recorded_run_mode,
)
from devscene_flow_host.records.test_fix_plans import (
    done_entry_count,
    has_open_entry,
    list_fix_plan_indices,
    read_index_text,
)

QA_PHASE: Final = "qa"
SUMMARY_HEADING: Final = "## Summary"
ENTRY_HEADING: Final = "## "
EVIDENCE_PREFIX: Final = "- **evidence:** "
_SUCCESS_RATE: Final = re.compile(r"- `success_rate`: \*\*`(?P<value>[^`]+)`\*\*.*")

_Fact = TypeVar("_Fact")


@dataclass(frozen=True)
class Unreadable:
    cause: str


@dataclass(frozen=True)
class Unresolved:
    ids: tuple[str, ...]


@dataclass(frozen=True)
class NotEnabled:
    phase: str


@dataclass(frozen=True)
class SeededSkipped:
    pass


@dataclass(frozen=True)
class HeadlessSkipped:
    pass


Skip: TypeAlias = NotEnabled | SeededSkipped | HeadlessSkipped


@dataclass(frozen=True)
class LedgerOutcome:
    ready: bool
    unresolved: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class GatesPassed:
    round: int
    fixes: int
    typecheck_run: bool


def guarded(read: Callable[[], _Fact]) -> _Fact | Unreadable:
    try:
        return read()
    except (RecordError, OSError) as error:
        return Unreadable(str(error))


class PhaseLedger:
    def __init__(self, repo_root: Path, config: HarnessConfig, branch: str) -> None:
        self._root = repo_root
        self._state_dir = config.state_dir
        self._branch = branch

    @cached_property
    def _marks(self) -> Mapping[str, LedgerMark]:
        entries = read_ledger_entries(self._root, self._state_dir, self._branch)
        return {entry.id: entry.mark for entry in entries}

    @cached_property
    def _texts(self) -> Mapping[str, str]:
        return read_ledger_entry_texts(self._root, self._state_dir, self._branch)

    @cached_property
    def _run_mode(self) -> RecordedRunMode:
        return read_recorded_run_mode(self._root, self._state_dir, self._branch)

    def gate(self, ids: tuple[str, ...], phase: str | None) -> Unresolved | Skip | None:
        """`phase` is the `- phases:` name that can switch the entries off, `None` when none can."""
        marks = self._marks
        for entry in ids:
            if entry not in marks:
                path = ledger_path(self._root, self._state_dir, self._branch)
                raise RecordError(f"{path}: no '{entry}.' entry")
        open_ids = tuple(entry for entry in ids if marks[entry] == OPEN_VALUE)
        if open_ids:
            return Unresolved(open_ids)
        if any(marks[entry] != SKIPPED_VALUE for entry in ids):
            return None
        if phase is None:
            return SeededSkipped()
        recorded = self._run_mode
        if recorded.phases.get(phase) is False:
            return NotEnabled(phase)
        if (
            phase == QA_PHASE
            and QA_PHASE in recorded.remote_skipped
            and recorded.phases.get(QA_PHASE) is True
        ):
            return HeadlessSkipped()
        return SeededSkipped()

    def outcome(self, terminal: str) -> LedgerOutcome:
        unresolved = tuple(
            (entry, self._texts[entry])
            for entry, mark in self._marks.items()
            if entry != terminal and mark not in RESOLVED_VALUES
        )
        return LedgerOutcome(ready=not unresolved, unresolved=unresolved)


def gates_passed(repo_root: Path, config: HarnessConfig, branch: str, gate_key: str) -> GatesPassed:
    complete = 0
    fixes = 0
    for index in list_fix_plan_indices(repo_root, config.state_dir, branch, gate_key):
        if not is_tracked(repo_root, index.rel):
            continue
        text = read_index_text(repo_root, index.rel)
        if has_open_entry(text):
            continue
        complete += 1
        fixes += done_entry_count(text)
    command = config.typecheck_command
    typecheck_run = command is None or command.strip() != TYPECHECK_NONE
    return GatesPassed(round=1 + complete, fixes=fixes, typecheck_run=typecheck_run)


def read_text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def success_rate(path: Path, text: str) -> str:
    """`path` only names the file in the error."""
    in_summary = False
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith("## "):
            in_summary = line == SUMMARY_HEADING
            continue
        if in_summary and (match := _SUCCESS_RATE.fullmatch(line)):
            return match["value"]
    raise RecordError(
        f"{path}: no '- `success_rate`: **`<value>`**' line under '{SUMMARY_HEADING}'"
    )
