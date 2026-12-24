"""Marks a flow-progress ledger's entry skipped and records why under `## Run mode`, for a phase
this run will not do.

The rule:
- `skip_interactive_tests` is for a headless run, which every drive is. When the engine's
  interactive-test entry (`host/ledger_creation.py` → `SEEDED_BY_REMOTE`) is open, it rewrites its
  mark to `[-]` and makes the last `- remote-skipped:` line name `qa`: `none` becomes `qa`, a list
  without it gains `,qa`. With no such line it adds one, after the last `- phases:` line or else the
  heading; with no `## Run mode` heading it changes the mark alone.
- `skip_docs_phase` rewrites the open docs entry it is given to `[-]`, and `docs=true` to
  `docs=false` on the last `- phases:` line.
- An entry already resolved, or absent, changes nothing. Each function returns whether it changed
  the file, so a second call is safe.
- Entries and the section are found as `records/ledger.py` reads them: a repeated entry's last line
  is the one that counts, and a line's value ends at its first `(`. Every other byte is kept, a
  trailing comment and CRLF line ends included.
- Each writes at most once, through `records/atomic_file.py` → `replace_file`. A missing or
  non-UTF-8 ledger is the `RecordError` the ledger readers raise.

Deliberately not covered:
- Committing the ledger: the caller's.
- The UI-test plan entries `P2` and `RU`, which a headless run does itself.
- Refusing a malformed `## Run mode` value: `records/ledger.py` → `read_recorded_run_mode`'s.
"""

import re
from collections.abc import Callable
from pathlib import Path
from typing import Final

from devscene_flow_host.host.ledger_creation import SEEDED_BY_REMOTE
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    NO_REMOTE_SKIP,
    OPEN_MARK,
    PHASES_PREFIX,
    REMOTE_SKIPPED_PREFIX,
    RUN_MODE_HEADING,
    SKIPPED_MARK,
    ledger_path,
    require_ledger,
)

_QA: Final = "qa"
_DOCS_ON: Final = re.compile(r"(?<![^\s,])docs=true(?![^\s,])")
_DOCS_OFF: Final = "docs=false"


def skip_interactive_tests(repo_root: Path, state_dir: str, branch: str, engine: str) -> bool:
    path, lines = _read_lines(repo_root, state_dir, branch)
    skipped = [_skip_entry(lines, entry) for entry in SEEDED_BY_REMOTE[engine][_QA]]
    if not any(skipped):
        return False
    _record_remote_skip(lines)
    _write_lines(path, lines)
    return True


def skip_docs_phase(repo_root: Path, state_dir: str, branch: str, entry: str) -> bool:
    path, lines = _read_lines(repo_root, state_dir, branch)
    if not _skip_entry(lines, entry):
        return False
    phases = _last_run_mode_line(lines, PHASES_PREFIX)
    if phases is not None:
        lines[phases] = _with_value(
            lines[phases], PHASES_PREFIX, lambda value: _DOCS_ON.sub(_DOCS_OFF, value)
        )
    _write_lines(path, lines)
    return True


def _read_lines(repo_root: Path, state_dir: str, branch: str) -> tuple[Path, list[str]]:
    require_ledger(repo_root, state_dir, branch)
    path = ledger_path(repo_root, state_dir, branch)
    try:
        return path, path.read_bytes().decode("utf-8").split("\n")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def _write_lines(path: Path, lines: list[str]) -> None:
    replace_file(path, "\n".join(lines).encode("utf-8"))


def _skip_entry(lines: list[str], entry: str) -> bool:
    form = re.compile(rf"- \[[ x-]\] {re.escape(entry)}\.\s")
    found = [i for i, line in enumerate(lines) if form.match(line.removesuffix("\r"))]
    if not found or not lines[found[-1]].startswith(OPEN_MARK):
        return False
    lines[found[-1]] = SKIPPED_MARK + lines[found[-1]][len(OPEN_MARK) :]
    return True


def _record_remote_skip(lines: list[str]) -> None:
    recorded = _last_run_mode_line(lines, REMOTE_SKIPPED_PREFIX)
    if recorded is not None:
        lines[recorded] = _with_value(lines[recorded], REMOTE_SKIPPED_PREFIX, _with_qa)
        return
    anchor = _last_run_mode_line(lines, PHASES_PREFIX)
    if anchor is None:
        anchor = _run_mode_heading(lines)
    if anchor is None:
        return
    line_end = "\r" if lines[anchor].endswith("\r") else ""
    lines.insert(anchor + 1, f"{REMOTE_SKIPPED_PREFIX} {_QA}{line_end}")


def _with_qa(value: str) -> str:
    if value in ("", NO_REMOTE_SKIP):
        return _QA
    if _QA in [item.strip() for item in value.split(",")]:
        return value
    return f"{value},{_QA}"


def _with_value(line: str, prefix: str, change: Callable[[str], str]) -> str:
    """`line` with only its value changed: the spaces around it and any comment stay."""
    body, opener, comment = line[len(prefix) :].partition("(")
    value = body.strip()
    if value:
        before, _, after = body.partition(value)
    else:
        before, after = " ", body
    return prefix + before + change(value) + after + opener + comment


def _run_mode_heading(lines: list[str]) -> int | None:
    return next(
        (i for i, line in enumerate(lines) if line.removesuffix("\r") == RUN_MODE_HEADING), None
    )


def _last_run_mode_line(lines: list[str], prefix: str) -> int | None:
    heading = _run_mode_heading(lines)
    if heading is None:
        return None
    last: int | None = None
    for i in range(heading + 1, len(lines)):
        if lines[i].startswith("## ") and lines[i].removesuffix("\r") != RUN_MODE_HEADING:
            break
        if lines[i].startswith(prefix):
            last = i
    return last
