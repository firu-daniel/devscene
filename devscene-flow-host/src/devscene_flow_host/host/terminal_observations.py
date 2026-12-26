"""`end_call`: what a call of a task run typed in a terminal does with the run's observations when
it ends.

The rule:
- `HEAD`'s ledger decides, never the one on disk. With `Do` resolved there, the run's own step has
  landed and `Observations.finish` commits what is left. With `Do` open there, with no line for it,
  and with no ledger or one that cannot be read, `Observations.suspend` keeps the observations in
  their record and the branch's file as it is.
- It raises no error of its own, so a caller may await it while a fault is on its way out.

Deliberately not covered:
- Binding, starting and resuming the observations, and which agents are out: the caller's.
- What `finish` commits, and a file the user changed: `host/observations.py`.
"""

import asyncio
from pathlib import Path

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.ledger import (
    OBSERVATIONS_ENTRY,
    RESOLVED_VALUES,
    read_committed_ledger_entries,
)


async def end_call(
    observations: Observations, *, repo_root: Path, state_dir: str, branch: str
) -> None:
    if await asyncio.to_thread(_step_landed, repo_root, state_dir, branch):
        await observations.finish()
    else:
        observations.suspend()


def _step_landed(repo_root: Path, state_dir: str, branch: str) -> bool:
    try:
        entries = read_committed_ledger_entries(repo_root, state_dir, branch)
    except Exception:
        return False
    return any(
        entry.id == OBSERVATIONS_ENTRY and entry.mark in RESOLVED_VALUES for entry in entries
    )
