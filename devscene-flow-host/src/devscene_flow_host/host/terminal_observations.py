"""`end_call`: what a call of a task run or a user-review round typed in a terminal does with the
run's observations when it ends.

The rule:
- `HEAD`'s ledger decides, never the one on disk. The run's own step is `Do` on `task` and `R5o` on
  `user_review`. With it resolved there, the step has landed and `Observations.finish` commits what
  is left. With it open there, with no line for it, and with no ledger or one that cannot be read,
  `Observations.suspend` keeps the observations in their record and the branch's file as it is.
- On `user_review` that ledger must also be the active round's (`records/review_rounds.py` →
  `active_review_round`): an older round's step says nothing of this one, so `suspend` keeps them.
- It raises no error of its own, so a caller may await it while a fault is on its way out.

Deliberately not covered:
- Binding, starting and resuming the observations, and which agents are out: the caller's.
- What `finish` commits, and a file the user changed: `host/observations.py`.
"""

import asyncio
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import (
    OBSERVATIONS_ENTRY,
    RESOLVED_VALUES,
    REVIEW_OBSERVATIONS_ENTRY,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
    LedgerHeader,
    ledger_path,
    parse_ledger_header,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.review_rounds import active_review_round

_STEP_ENTRIES: Final[Mapping[str, str]] = MappingProxyType(
    {TASK_ENGINE: OBSERVATIONS_ENTRY, USER_REVIEW_ENGINE: REVIEW_OBSERVATIONS_ENTRY}
)


async def end_call(
    observations: Observations,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    engine: str = TASK_ENGINE,
) -> None:
    if await asyncio.to_thread(_step_landed, repo_root, state_dir, branch, engine):
        await observations.finish()
    else:
        observations.suspend()


def _step_landed(repo_root: Path, state_dir: str, branch: str, engine: str) -> bool:
    try:
        if engine == USER_REVIEW_ENGINE and not _is_active_rounds(repo_root, state_dir, branch):
            return False
        entries = read_committed_ledger_entries(repo_root, state_dir, branch)
        step = _STEP_ENTRIES[engine]
    except Exception:
        return False
    return any(entry.id == step and entry.mark in RESOLVED_VALUES for entry in entries)


def _is_active_rounds(repo_root: Path, state_dir: str, branch: str) -> bool:
    """Whether the ledger `HEAD` holds is the active round's."""
    active = active_review_round(repo_root, state_dir, branch)
    rel = ledger_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()
    text = committed_text(repo_root, rel)
    if active is None or text is None:
        return False
    return parse_ledger_header(text) == LedgerHeader(USER_REVIEW_ENGINE, active)
