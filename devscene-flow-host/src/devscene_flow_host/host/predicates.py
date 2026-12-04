"""Answers the harness graph's phase and ledger predicates: its `PredicateHost`.

The rule: a predicate is answered only by two name patterns — `phase_<p>_off` from
`phases.<p>`, as `hr_phase_enabled` / `fw_phase_on` read it; and `ledger_<entry>_skipped` from
the ledger's planning marks, as `read_planning_marks` reads them, true only for a `[-]` mark and
false when no ledger exists. Every other name and an unresolvable phase are `None`, which the walk
refuses rather than guesses, as `flow-walker.sh` → `eval_skip` does. Both records are re-read on
every call, so a mark written mid-walk is seen at the next arrival. A `RecordError` propagates.
`last_refusal` holds the reason of the latest `answer` that returned `None`, and is reset by one
that returned a boolean, so after the walk's `Refused` it names the cause.

Deliberately not covered:
- Rendering a refusal for the walker's output, which stays the `commands` layer's; it reads
  `last_refusal`.
"""

import re
from pathlib import Path
from typing import Final

from devscene_flow_host.records.config import CONFIG_FILENAME, PHASES, read_config
from devscene_flow_host.records.ledger import (
    PLANNING_ENTRIES,
    SKIPPED_VALUE,
    PlanningMark,
    ledger_path,
    read_planning_marks,
)

PHASE_PREDICATE: Final = re.compile(rf"^phase_({'|'.join(PHASES)})_off$")
LEDGER_SKIPPED_PREDICATE: Final = re.compile(
    rf"^ledger_({'|'.join(entry.lower() for entry in PLANNING_ENTRIES)})_skipped$"
)


class HarnessPredicateHost:
    def __init__(self, repo_root: Path, branch: str) -> None:
        self._repo_root = repo_root
        self._branch = branch
        self._last_refusal: str | None = None

    @property
    def last_refusal(self) -> str | None:
        return self._last_refusal

    def answer(self, predicate: str, node: str) -> bool | None:
        resolved = self._resolve(predicate)
        if isinstance(resolved, bool):
            self._last_refusal = None
            return resolved
        self._last_refusal = resolved
        return None

    def refusal_reason(self, predicate: str) -> str | None:
        resolved = self._resolve(predicate)
        return None if isinstance(resolved, bool) else resolved

    def _resolve(self, predicate: str) -> bool | str:
        """A boolean answer, or the reason there is none."""
        phase = PHASE_PREDICATE.match(predicate)
        if phase:
            name = phase.group(1)
            enabled = read_config(self._repo_root).phases[name]
            if enabled is None:
                return f"cannot resolve phases.{name} in {self._repo_root}/{CONFIG_FILENAME}"
            return not enabled
        ledger_entry = LEDGER_SKIPPED_PREDICATE.match(predicate)
        if ledger_entry:
            state_dir = read_config(self._repo_root).state_dir
            if not ledger_path(self._repo_root, state_dir, self._branch).is_file():
                return False
            marks = read_planning_marks(self._repo_root, state_dir, self._branch)
            mark: PlanningMark = getattr(marks, ledger_entry.group(1))
            return mark == SKIPPED_VALUE
        return f"'{predicate}' is not a predicate the harness answers"
