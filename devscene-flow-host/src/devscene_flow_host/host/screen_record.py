"""Writes the flow-progress ledger's screening record: one `SAFE` pair, or the screen entry's mark.

The rule:
- `SCREEN_ENTRIES` maps an engine to its screen entry's id, its text and the heading of the section
  it sits in, the texts copied from `plugin/instructions/autonomous_pause_and_ledger.md` →
  `### 1.3 Templates`. A `SAFE` pair is recorded under that entry and nowhere else. The docs engine
  has no row: it keeps no ledger, so it records nothing.
- The record line is §1.3's, a wire `prompt-injection-screen.sh plan` reads back, written from
  `records/ledger.py` → `SCREENED_LINE`, which owns its form.
- `append_screened_line` adds one pair to a ledger already written, checked before it acts: an
  engine with no row returns `False` and reads nothing; the exact line already among the entry's
  record lines returns `False` and leaves the file untouched; otherwise the line is inserted after
  the entry line and its existing record lines, and it returns `True`. With no entry line in the
  section, `- [x] <entry text>` is first inserted as the section's first line. The entry line is
  the first line in the section, the heading's line up to the next `## ` line, opening with any
  mark and `<id>.`; its record lines are the lines straight after it opening `_RECORD_PREFIX`.
- `mark_screened_entry` marks the entry `[x]`, checked before it acts: an engine with no row
  returns `False` and reads nothing; an entry line already `[x]` returns `False` and leaves the
  file untouched; an entry line `[ ]` becomes `[x]`, and with no entry line `- [x] <entry text>`
  is inserted as the section's first line, each returning `True`. An entry line `[-]` is a
  `RecordError`: §1.3 never skips the screen entry. The entry line is found as above.
- Both replace the file atomically, through a temporary file in its own directory and
  `os.replace`, with mode `0o644`, as `host/commit_points.py` → `flip_ledger_entry` replaces it.
  A missing ledger, a ledger that is not UTF-8 and a section heading the ledger lacks are each a
  `RecordError`.

Deliberately not covered:
- The entry's own mark, in `append_screened_line`: an entry line already present keeps it.
- The commit of the written ledger and which outcome a result routes to:
  `host/screen_functions.py`'s.
"""

import contextlib
import os
import tempfile
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    DONE_MARK,
    OPEN_MARK,
    SCREENED_LINE,
    SKIPPED_MARK,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
    ledger_path,
)

SCREEN_ENTRIES: Final[Mapping[str, tuple[str, str, str]]] = MappingProxyType(
    {
        TASK_ENGINE: (
            "P0",
            "P0. Untrusted input screened (prompt-injection-reviewer SAFE)",
            "## Planning",
        ),
        USER_REVIEW_ENGINE: (
            "R0",
            "R0. Untrusted input screened (prompt-injection-reviewer SAFE)",
            "## Fix planning",
        ),
    }
)
_RECORD_PREFIX: Final = SCREENED_LINE[: SCREENED_LINE.index("{path}")]
_SECTION_PREFIX: Final = "## "
_LEDGER_MODE: Final = 0o644


def append_screened_line(
    repo_root: Path, state_dir: str, branch: str, engine: str, *, path: str, sha: str
) -> bool:
    row = SCREEN_ENTRIES.get(engine)
    if row is None:
        return False
    ledger, lines, start, entry_index = _read_section(repo_root, state_dir, branch, row)
    record = SCREENED_LINE.format(path=path, sha=sha)
    if entry_index is None:
        lines.insert(start, DONE_MARK + row[1])
        entry_index = start
    insert_at = entry_index + 1
    while insert_at < len(lines) and lines[insert_at].startswith(_RECORD_PREFIX):
        if lines[insert_at].rstrip("\r") == record:
            return False
        insert_at += 1
    lines.insert(insert_at, record)
    _replace(ledger, "\n".join(lines))
    return True


def mark_screened_entry(repo_root: Path, state_dir: str, branch: str, engine: str) -> bool:
    row = SCREEN_ENTRIES.get(engine)
    if row is None:
        return False
    ledger, lines, start, entry_index = _read_section(repo_root, state_dir, branch, row)
    if entry_index is None:
        lines.insert(start, DONE_MARK + row[1])
    else:
        line = lines[entry_index]
        if line.startswith(DONE_MARK):
            return False
        if line.startswith(SKIPPED_MARK):
            rel = ledger.relative_to(repo_root).as_posix()
            raise RecordError(f"the ledger '{rel}' marks its screen entry '{row[0]}' skipped")
        lines[entry_index] = DONE_MARK + line[len(OPEN_MARK) :]
    _replace(ledger, "\n".join(lines))
    return True


def _read_section(
    repo_root: Path, state_dir: str, branch: str, row: tuple[str, str, str]
) -> tuple[Path, list[str], int, int | None]:
    entry_id, _, heading = row
    ledger = ledger_path(repo_root, state_dir, branch)
    rel = ledger.relative_to(repo_root).as_posix()
    try:
        raw = ledger.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the ledger '{rel}' does not exist") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{ledger}: not UTF-8 text") from None
    lines = text.split("\n")
    try:
        start = [line.rstrip("\r") for line in lines].index(heading) + 1
    except ValueError:
        raise RecordError(f"the ledger '{rel}' carries no '{heading}' heading") from None
    entry_openings = tuple(mark + f"{entry_id}." for mark in (OPEN_MARK, DONE_MARK, SKIPPED_MARK))
    for index in range(start, len(lines)):
        if lines[index].startswith(_SECTION_PREFIX):
            break
        if lines[index].startswith(entry_openings):
            return ledger, lines, start, index
    return ledger, lines, start, None


def _replace(path: Path, text: str) -> None:
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".progress.")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(text.encode("utf-8"))
        os.chmod(temporary, _LEDGER_MODE)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
