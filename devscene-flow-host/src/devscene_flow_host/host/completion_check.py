"""The completion check the run-complete step makes before it flips `D`.

The rule: `check_completion` is `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8`'s
predicate over the ledger on disk and the live `devscene.config.json`. `unresolved` is every ledger
entry whose mark is not in `records/ledger.py` → `RESOLVED_VALUES`, `RUN_COMPLETE_ENTRY` excluded,
in ledger order with its text. `disagreements` is every `records/config.py` → `PHASES` name, in that
order, whose recorded `- phases:` value (`None` when the line lacks the name) differs from the live
one (`None` when unresolvable), naming the entries `host/ledger_creation.py` →
`SEEDED_BY_PHASE["task"]` says that flag gates. `passed` is true exactly when both are empty. A
`RecordError` propagates. `completion_detail` renders a failed check one line per unresolved entry,
then one per disagreement.

Deliberately not covered:
- Parking on a failed check, and the park's wording: the run-complete step's.
- The tick of `D`.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.host.ledger_creation import SEEDED_BY_PHASE
from devscene_flow_host.records.config import PHASES, read_config
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    RUN_COMPLETE_ENTRY,
    TASK_ENGINE,
    read_ledger_entries,
    read_ledger_entry_texts,
    read_recorded_run_mode,
)

# The only engine the run-complete step runs under.
CHECKED_ENGINE: Final = TASK_ENGINE
UNRESOLVED_LINE: Final = "- {id} — {text}"
DISAGREEMENT_LINE: Final = "- phases.{name}: recorded {recorded}, live {live} — gates {entries}"
ENTRY_SEPARATOR: Final = ", "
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


def check_completion(repo_root: Path, state_dir: str, branch: str) -> CompletionCheck:
    entries = read_ledger_entries(repo_root, state_dir, branch)
    texts = read_ledger_entry_texts(repo_root, state_dir, branch)
    recorded = read_recorded_run_mode(repo_root, state_dir, branch).phases
    live = read_config(repo_root).phases
    unresolved = tuple(
        (entry.id, texts[entry.id])
        for entry in entries
        if entry.id != RUN_COMPLETE_ENTRY and entry.mark not in RESOLVED_VALUES
    )
    gated = SEEDED_BY_PHASE[CHECKED_ENGINE]
    disagreements = tuple(
        PhaseDisagreement(
            phase=name,
            recorded=recorded.get(name),
            live=live.get(name),
            entries=gated[name],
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
            entries=ENTRY_SEPARATOR.join(disagreement.entries),
        )
        for disagreement in check.disagreements
    )
    return DETAIL_SEPARATOR.join(lines)
