"""Adds an agent return's report to the run reports record, and commits the record.

The rule:
- `record_report` refuses an agent outside `REPORTERS` with `ValueError`. It reads the record
  through `records/run_reports.py` → `read_agent_reports`, a missing one starting empty and an
  unreadable one propagating its `RecordError`. It adds one return: the agent's `returns` plus 1,
  and its `corpus_staleness` the entries it held followed by each new one not already there,
  first-seen order kept. Each new entry is flattened to one line, then passes through
  `rewrite_machine_paths` with `needles` and then `scrub_absolute_paths`, the order
  `host/observations.py` applies them. An entry another agent carries stays in both. A return with
  no entries still records the agent. The record is written with sorted keys, a two-space indent,
  non-ASCII kept and a trailing newline, through `records/atomic_file.py` → `replace_file`, which
  creates `run_summaries/`. It returns whether the bytes changed.
- `commit_run_reports` calls `host/commit_points.py` → `commit_artifact` with `RUN_REPORTS_ARTIFACT`
  and the push only when the record differs from its bytes at `HEAD`
  (`records/git_tracked.py` → `committed_bytes`). A commit as asked, or the wrapper's exit 3, is
  `None`. A `CommitPointError`, a `RecordError`, an `OSError` or a `landed_wrong_reason` is one
  line, `NOT_COMMITTED_PREFIX` and the flattened cause, after the record goes back to its bytes at
  `HEAD`, because `refresh-branch.sh` refuses a dirty tracked file; an untracked record stays. After
  a ref lock, which leaves the refused bytes staged, one more wrapper call with no push stages the
  restored bytes. A failure to put the record back joins the line after `NOT_PUT_BACK_JOINER`. It
  never raises for any of those.
- `held_run_reports` is the record's bytes, or `None` when reading them raises any `OSError`, an
  absent file included; it never raises one. `commit_row_reports` reads it again and, when the
  bytes equal the `before` snapshot (`None` included), returns `None` with no git command and no
  wrapper call; otherwise it returns `commit_run_reports` unchanged. The comparison is with the
  snapshot, never with `HEAD`, so a record a row left unchanged is not committed even when it
  differs from `HEAD`.

Deliberately not covered:
- Which returns are recorded and when the commit runs: the drivers' and the `report` verb's.
- A dropped machine needle: whoever built `needles` has logged it.
- Two writers at once: a drive is the record's one writer while it runs.
"""

import asyncio
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    commit_artifact,
    landed_wrong_reason,
)
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.machine_paths import (
    Needle,
    rewrite_machine_paths,
    scrub_absolute_paths,
)
from devscene_flow_host.records.run_reports import (
    CORPUS_STALENESS_KEY,
    REPORTERS,
    REPORTS_KEY,
    RETURNS_KEY,
    AgentReport,
    read_agent_reports,
    run_reports_path,
)
from devscene_flow_host.records.text import one_line

RUN_REPORTS_ARTIFACT: Final = "run-reports"
NOT_COMMITTED_PREFIX: Final = "run-reports: not committed — "
NOT_PUT_BACK_JOINER: Final = "; not put back: "


def record_report(
    repo_root: Path,
    state_dir: str,
    branch: str,
    agent: str,
    entries: Sequence[str],
    needles: Sequence[Needle],
) -> bool:
    if agent not in REPORTERS:
        raise ValueError(f"record_report takes {', '.join(REPORTERS)}, not '{agent}'")
    path = run_reports_path(repo_root, state_dir, branch)
    reports = dict(read_agent_reports(repo_root, state_dir, branch))
    held = reports.get(agent, AgentReport(0, ()))
    merged = list(held.corpus_staleness)
    for entry in entries:
        cleaned = scrub_absolute_paths(rewrite_machine_paths(one_line(entry), needles))
        if cleaned not in merged:
            merged.append(cleaned)
    reports[agent] = AgentReport(held.returns + 1, tuple(merged))
    document = {
        REPORTS_KEY: {
            name: {RETURNS_KEY: report.returns, CORPUS_STALENESS_KEY: list(report.corpus_staleness)}
            for name, report in reports.items()
        }
    }
    data = (json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    try:
        before = path.read_bytes()
    except FileNotFoundError:
        before = None
    if data == before:
        return False
    replace_file(path, data)
    return True


async def commit_run_reports(
    wrapper: Path, worktree: Path, state_dir: str, branch: str
) -> str | None:
    path = run_reports_path(worktree, state_dir, branch)
    rel = path.relative_to(worktree).as_posix()
    try:
        committed = await asyncio.to_thread(committed_bytes, worktree, rel)
        try:
            held: bytes | None = await asyncio.to_thread(path.read_bytes)
        except FileNotFoundError:
            held = None
        if held == committed:
            return None
        result = await commit_artifact(wrapper, worktree, RUN_REPORTS_ARTIFACT, push=True)
    except (CommitPointError, RecordError, OSError) as error:
        return await _not_committed(
            str(error),
            wrapper=wrapper,
            worktree=worktree,
            rel=rel,
            left_staged=isinstance(error, CommitRefLockError),
        )
    wrong = landed_wrong_reason(result, flip=None)
    if wrong is None:
        return None
    return await _not_committed(wrong, wrapper=wrapper, worktree=worktree, rel=rel)


def held_run_reports(repo_root: Path, state_dir: str, branch: str) -> bytes | None:
    try:
        return run_reports_path(repo_root, state_dir, branch).read_bytes()
    except OSError:
        return None


async def commit_row_reports(
    wrapper: Path, worktree: Path, state_dir: str, branch: str, before: bytes | None
) -> str | None:
    held = await asyncio.to_thread(held_run_reports, worktree, state_dir, branch)
    if held == before:
        return None
    return await commit_run_reports(wrapper, worktree, state_dir, branch)


async def _not_committed(
    cause: str, *, wrapper: Path, worktree: Path, rel: str, left_staged: bool = False
) -> str:
    line = NOT_COMMITTED_PREFIX + one_line(cause)
    try:
        put_back = await asyncio.to_thread(_put_back_committed, worktree, rel)
        if put_back and left_staged:
            # Exit 4 left the refused bytes staged; this call exits 3 and syncs the index.
            await commit_artifact(wrapper, worktree, RUN_REPORTS_ARTIFACT, push=False)
    except Exception as error:
        line += NOT_PUT_BACK_JOINER + one_line(str(error))
    return line


def _put_back_committed(worktree: Path, rel: str) -> bool:
    """Whether `HEAD` holds the record, which is then put back."""
    committed = committed_bytes(worktree, rel)
    if committed is None:
        return False
    replace_file(worktree / rel, committed)
    return True
