"""What an interrupted fix of a user-review round left behind, and whether the round's fixes have
begun or are finished.

The rule: what is finished is read from `HEAD`, never from the disk, since a killed drive can leave
a tick that no commit holds.
- `unfinished_fix` reads no walk and answers, in this order:
  - `False` when the row's index in `HEAD` is absent or has no open entry;
  - `True` when `OpenFixStore`'s record cannot be decoded, or is the `park_unit` of an entry open in
    that index. A record of a landed fix, or of another round, matches none and reads on;
  - `True` on evidence a fix left without its record: an uncommitted review file of the first entry
    open in `HEAD`, or an entry open in `HEAD` and ticked on disk. An index on disk that cannot be
    read ticks nothing;
  - otherwise `False`, so a person's edit parks.
- `reopen_uncommitted_tick` rewrites to `[ ]` the mark of each given ledger entry that is one of
  `marks` on disk and open in `HEAD`'s ledger, each judged alone, and answers whether it rewrote
  any. The default entries are a user-review round's: `R3`, `RU`, `RG`, `R5d`, `R5c` and `R5`. The
  default marks are `[x]` and `[-]`. Every other byte of the ledger stays. With none to rewrite it
  writes nothing.
- `restore_fix_files` returns to `HEAD` every modified tracked file under the state directory, less
  the branch's improvement observations file and its run reports record, which a drive writes for
  itself, and returns the paths it changed. A file `HEAD` does not hold is left alone even when it
  is staged: a commit killed after its staging leaves the fix's review files so, and they still
  count.
- `fixes_begun` holds when `R3` is resolved in `HEAD`'s ledger, whose round the caller passes as
  `number`; or when that round's fix plan index in `HEAD` has a ticked entry, which is a landed fix
  since the plan's writer leaves every entry open; or when `OpenFixStore`'s record is the
  `park_unit` of an entry of that index, or cannot be decoded. With no entry in `HEAD`'s index, or
  an index there that cannot be read, no fix has begun and the record is not read: a person can
  commit such an index while the plan is still reviewed. A tick on disk alone, or a record of
  another round, is no sign.
- `fixes_resolved` holds when `R3` is resolved in `HEAD`'s ledger and `loop_resolved` holds.
Any other `RecordError` propagates.

**What cannot be told apart:** while a started fix has not landed, a person's uncommitted edit is
taken for the fix's own and dropped with it.

Deliberately not covered:
- Edits outside the state directory: `host/drive_start.py` → `restore_run_copy`.
- Git's staging area, and file modes.
- Writing and clearing the record, and when any of these runs: the callers'.
"""

import re
from collections.abc import Collection, Sequence
from pathlib import Path
from typing import Final

from graphscene import Walker

from devscene_flow_host.host.entry_loop import LoopRow, first_open_unit, loop_path, park_unit
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.loop_entry import loop_resolved
from devscene_flow_host.host.observations import observations_path
from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.stale_review import restore_to_head
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_files, modified_tracked_files
from devscene_flow_host.records.item_reviews import uncommitted_reviews
from devscene_flow_host.records.ledger import (
    FIX_IMPLEMENTATION_ENTRY,
    OPEN_MARK,
    OPEN_VALUE,
    RESOLVED_VALUES,
    REVIEW_DIGEST_ENTRY,
    REVIEW_DOCS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    LedgerEntry,
    LedgerMark,
    ledger_path,
    read_committed_ledger_entries,
    read_ledger_entries,
)
from devscene_flow_host.records.readiness import read_committed_readiness, read_readiness
from devscene_flow_host.records.run_reports import run_reports_path

_ROUND_ENTRIES: Final = (
    FIX_IMPLEMENTATION_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_DIGEST_ENTRY,
    ROUND_COMPLETE_ENTRY,
)


def unfinished_fix(repo_root: Path, state_dir: str, branch: str, row: LoopRow) -> bool:
    index = loop_path(row.index, state_dir=state_dir, branch=branch)
    committed = read_committed_readiness(repo_root, index)
    first = first_open_unit(committed)
    if first is None:
        return False
    try:
        started = OpenFixStore(repo_root, state_dir, branch).read()
    except ValueError:
        return True
    open_entries = [entry for entry in committed if entry.open]
    if started in [park_unit(row, entry) for entry in open_entries]:
        return True
    if row.findings_folder is not None:
        folder = loop_path(
            row.findings_folder,
            state_dir=state_dir,
            branch=branch,
            k=first.id,
            n=str(first.position),
        )
        if uncommitted_reviews(repo_root, folder):
            return True
    ticked = _ticked_on_disk(repo_root / index)
    return any((entry.word, entry.id) in ticked for entry in open_entries)


def fixes_begun(repo_root: Path, state_dir: str, branch: str, number: int) -> bool:
    ledger = read_committed_ledger_entries(repo_root, state_dir, branch)
    if _mark(ledger, FIX_IMPLEMENTATION_ENTRY) in RESOLVED_VALUES:
        return True
    row = fix_item_row(number)
    index = loop_path(row.index, state_dir=state_dir, branch=branch)
    try:
        entries = read_committed_readiness(repo_root, index)
    except RecordError:
        return False
    if not entries:
        return False
    if any(not entry.open for entry in entries):
        return True
    try:
        started = OpenFixStore(repo_root, state_dir, branch).read()
    except ValueError:
        return True
    return started in [park_unit(row, entry) for entry in entries]


def reopen_uncommitted_tick(
    repo_root: Path,
    state_dir: str,
    branch: str,
    entries: Sequence[str] = _ROUND_ENTRIES,
    *,
    marks: Collection[str] = RESOLVED_VALUES,
) -> bool:
    on_disk = read_ledger_entries(repo_root, state_dir, branch)
    resolved = [entry for entry in entries if _mark(on_disk, entry) in marks]
    if not resolved:
        return False
    committed = read_committed_ledger_entries(repo_root, state_dir, branch)
    reopened = [entry for entry in resolved if _mark(committed, entry) == OPEN_VALUE]
    if not reopened:
        return False
    path = ledger_path(repo_root, state_dir, branch)
    text = path.read_bytes().decode("utf-8")
    for entry in reopened:
        # The last line is the one whose mark `read_ledger_entries` gives.
        mark = list(_resolved_mark(entry).finditer(text))[-1]
        text = text[: mark.start()] + OPEN_MARK + text[mark.end() :]
    replace_file(path, text.encode("utf-8"))
    return True


def restore_fix_files(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    kept = [
        path.relative_to(repo_root).as_posix()
        for path in (
            observations_path(repo_root, state_dir, branch),
            run_reports_path(repo_root, state_dir, branch),
        )
    ]
    held = frozenset(committed_files(repo_root, f"{state_dir}/"))
    return restore_to_head(
        repo_root,
        [rel for rel in modified_tracked_files(repo_root) if rel in held and rel not in kept],
    )


def fixes_resolved(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, row: LoopRow
) -> bool:
    committed = read_committed_ledger_entries(repo_root, state_dir, branch)
    return _mark(committed, FIX_IMPLEMENTATION_ENTRY) in RESOLVED_VALUES and loop_resolved(
        walker, repo_root, state_dir, branch, row
    )


def _resolved_mark(entry: str) -> re.Pattern[str]:
    return re.compile(rf"^- \[[x-]\] (?={re.escape(entry)}\.[^\S\r\n])", re.MULTILINE)


def _mark(entries: tuple[LedgerEntry, ...], entry_id: str) -> LedgerMark | None:
    return next((entry.mark for entry in entries if entry.id == entry_id), None)


def _ticked_on_disk(index: Path) -> frozenset[tuple[str, str]]:
    try:
        entries = read_readiness(index)
    except RecordError:
        return frozenset()
    return frozenset((entry.word, entry.id) for entry in entries if not entry.open)
