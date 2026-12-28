"""`end_call`: what a call of a task run or a user-review round typed in a terminal does with the
run's observations when it ends; and `open_step_header`, what the caller of a round reads for it
before the drive.

The rule:
- `HEAD`'s ledger decides, never the one on disk. The run's own step is `Do` on `task` and `R5o` on
  `user_review`. With it resolved there, the step has landed and `Observations.finish` commits what
  is left. With it open there, with no line for it, and with no ledger or one that cannot be read,
  `Observations.suspend` keeps the observations in their record and the branch's file as it is.
- On `user_review`, `finish` is given the label and entries of the round that ledger names, derived
  again by `host/round_closing_observations.py` → `round_closing_block`, so a block that an earlier
  call's refused commit left on disk is the run's. When they cannot be derived, it is given none.
- On `user_review` that ledger must also be the active round's (`records/review_rounds.py` →
  `active_review_round`), or the step must have landed in this very call: the ledger's header is
  `open_before`, which `open_step_header` read before the drive. Any other older round's step says
  nothing of this one, so `suspend` keeps them.
- `open_step_header` is the header of `HEAD`'s ledger while `R5o` is open there, and `None`
  otherwise, with no ledger and with one that cannot be read included.
- Neither raises an error of its own, so a caller may await `end_call` while a fault is on its way
  out.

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
from devscene_flow_host.host.round_closing_observations import round_closing_block
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import (
    OBSERVATIONS_ENTRY,
    OPEN_VALUE,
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
    open_before: LedgerHeader | None = None,
) -> None:
    if await asyncio.to_thread(_step_landed, repo_root, state_dir, branch, engine, open_before):
        block = None
        if engine == USER_REVIEW_ENGINE:
            block = await asyncio.to_thread(_round_block, repo_root, state_dir, branch)
        if block is None:
            await observations.finish()
        else:
            await observations.finish(*block)
    else:
        observations.suspend()


def open_step_header(repo_root: Path, state_dir: str, branch: str) -> LedgerHeader | None:
    try:
        entries = read_committed_ledger_entries(repo_root, state_dir, branch)
        if not any(e.id == REVIEW_OBSERVATIONS_ENTRY and e.mark == OPEN_VALUE for e in entries):
            return None
        return _committed_header(repo_root, state_dir, branch)
    except Exception:
        return None


def _step_landed(
    repo_root: Path, state_dir: str, branch: str, engine: str, open_before: LedgerHeader | None
) -> bool:
    try:
        if engine == USER_REVIEW_ENGINE and not _is_this_calls_round(
            repo_root, state_dir, branch, open_before
        ):
            return False
        entries = read_committed_ledger_entries(repo_root, state_dir, branch)
        step = _STEP_ENTRIES[engine]
    except Exception:
        return False
    return any(entry.id == step and entry.mark in RESOLVED_VALUES for entry in entries)


def _is_this_calls_round(
    repo_root: Path, state_dir: str, branch: str, open_before: LedgerHeader | None
) -> bool:
    """Whether the ledger `HEAD` holds is the active round's, or the one whose step was open before
    the drive."""
    header = _committed_header(repo_root, state_dir, branch)
    if header is None or header.engine != USER_REVIEW_ENGINE:
        return False
    return header == open_before or header.round_number == active_review_round(
        repo_root, state_dir, branch
    )


def _round_block(
    repo_root: Path, state_dir: str, branch: str
) -> tuple[str, tuple[tuple[str, str, str, str], ...]] | None:
    try:
        header = _committed_header(repo_root, state_dir, branch)
        if header is None or header.round_number is None:
            return None
        return round_closing_block(repo_root, state_dir, branch, header.round_number)
    except Exception:
        return None


def _committed_header(repo_root: Path, state_dir: str, branch: str) -> LedgerHeader | None:
    rel = ledger_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()
    text = committed_text(repo_root, rel)
    return None if text is None else parse_ledger_header(text)
