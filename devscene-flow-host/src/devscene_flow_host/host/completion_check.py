"""The completion check a run's last step makes before it flips the ledger's last entry.

The rule: a run is complete when every ledger entry but its last is resolved and the ledger's
recorded `- phases:` line matches the live `devscene.config.json`; `check_completion` reads both
from disk. `unresolved` is every ledger
entry whose mark is not in `records/ledger.py` → `RESOLVED_VALUES`, in ledger order with its text;
`TERMINAL_ENTRIES[engine]`, the entry the check guards (`D` for a task run, `R5` for a user-review
round), is left out. `disagreements` is every `records/config.py` → `PHASES` name, in that order,
whose recorded `- phases:` value (`None` when the line lacks the name) differs from the live one
(`None` when unresolvable), naming the entries `host/ledger_creation.py` →
`SEEDED_BY_PHASE[engine]` says that flag gates: `()` for a flag that gates none there, as `parity`
does in a round, which fails the check all the same. `passed` is true exactly when both are empty.
A `RecordError` propagates. `completion_detail` renders a failed check one line per unresolved
entry, then one per disagreement, empty `entries` as `NO_ENTRY`.

Deliberately not covered:
- Parking on a failed check, and the park's wording: `host/run_complete_park.py`.
- The tick of the last entry.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.ledger_creation import SEEDED_BY_PHASE
from devscene_flow_host.records.config import PHASES, read_config
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    ROUND_COMPLETE_ENTRY,
    RUN_COMPLETE_ENTRY,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
    read_ledger_entries,
    read_ledger_entry_texts,
    read_recorded_run_mode,
)

TERMINAL_ENTRIES: Final[Mapping[str, str]] = MappingProxyType(
    {TASK_ENGINE: RUN_COMPLETE_ENTRY, USER_REVIEW_ENGINE: ROUND_COMPLETE_ENTRY}
)
UNRESOLVED_LINE: Final = "- {id} — {text}"
DISAGREEMENT_LINE: Final = "- phases.{name}: recorded {recorded}, live {live} — gates {entries}"
ENTRY_SEPARATOR: Final = ", "
NO_ENTRY: Final = "no entry"
DETAIL_SEPARATOR: Final = "\n"
TRUE_WORD: Final = "true"
FALSE_WORD: Final = "false"
RECORDED_ABSENT: Final = "absent"
LIVE_UNRESOLVABLE: Final = "unresolvable"


@dataclass(frozen=True)
class PhaseDisagreement:
    phase: str
    recorded: bool | None
    live: bool | None
    entries: tuple[str, ...]


@dataclass(frozen=True)
class CompletionCheck:
    """`unresolved` holds (id, entry text) pairs."""

    unresolved: tuple[tuple[str, str], ...]
    disagreements: tuple[PhaseDisagreement, ...]

    @property
    def passed(self) -> bool:
        return not self.unresolved and not self.disagreements


def check_completion(
    repo_root: Path, state_dir: str, branch: str, *, engine: str = TASK_ENGINE
) -> CompletionCheck:
    entries = read_ledger_entries(repo_root, state_dir, branch)
    texts = read_ledger_entry_texts(repo_root, state_dir, branch)
    recorded = read_recorded_run_mode(repo_root, state_dir, branch).phases
    live = read_config(repo_root).phases
    terminal = TERMINAL_ENTRIES[engine]
    unresolved = tuple(
        (entry.id, texts[entry.id])
        for entry in entries
        if entry.id != terminal and entry.mark not in RESOLVED_VALUES
    )
    gated = SEEDED_BY_PHASE[engine]
    disagreements = tuple(
        PhaseDisagreement(
            phase=name,
            recorded=recorded.get(name),
            live=live.get(name),
            entries=gated.get(name, ()),
        )
        for name in PHASES
        if recorded.get(name) != live.get(name)
    )
    return CompletionCheck(unresolved=unresolved, disagreements=disagreements)


def _word(value: bool | None, none_word: str) -> str:
    if value is None:
        return none_word
    return TRUE_WORD if value else FALSE_WORD


def completion_detail(check: CompletionCheck) -> str:
    lines = [UNRESOLVED_LINE.format(id=entry, text=text) for entry, text in check.unresolved]
    lines.extend(
        DISAGREEMENT_LINE.format(
            name=disagreement.phase,
            recorded=_word(disagreement.recorded, RECORDED_ABSENT),
            live=_word(disagreement.live, LIVE_UNRESOLVABLE),
            entries=ENTRY_SEPARATOR.join(disagreement.entries) or NO_ENTRY,
        )
        for disagreement in check.disagreements
    )
    return DETAIL_SEPARATOR.join(lines)
