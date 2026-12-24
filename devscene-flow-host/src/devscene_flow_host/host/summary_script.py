"""The main checkout's `run-summary.sh write <branch>`, `run-summary.sh write-round <branch>` or
`run-summary.sh write-docs <branch>`, run in the run copy and read into a value.

The rule: the answer is read as `run-summary.sh`'s header states it (`cli/templates/scripts/
run-summary.sh` → USAGE, EXIT CODES; `devscene-run-report/README.md` → `## The command line`):
- `summary_script_path` is the main checkout's `<scriptsDir>/run-summary.sh`, `scriptsDir` read
  through `read_config`, never the run copy's.
- `write_summary` runs `bash <script> <verb> <branch>` as one fixed argument vector with no shell,
  its working directory the run copy, its environment exactly `environ`, stdout and stderr both
  captured. `verb` is `write` (`WRITE_VERB`, the default) for a task run, `write-round`
  (`WRITE_ROUND_VERB`) for a user-review round, whose number the script takes from the branch's
  ledger, or `write-docs` (`WRITE_DOCS_VERB`) for a docs catalog run. On `asyncio.CancelledError`
  the child is killed and awaited, and the cancellation re-raised. An `OSError` launching `bash`
  propagates.
- Exit `0` whose first stdout line is `written: <path>` or `unchanged: <path>` is a
  `SummaryAnswer`: the path after the prefix, `written` for the first prefix, and every later
  stdout line verbatim as that run's section.
- Exit `0` with neither prefix on the first line, and any non-zero exit (`1` a refusal, `2` a
  fault, each one `run-summary: <cause>` line on stderr), is a one-line `SummaryScriptError`;
  a non-zero exit's message carries stderr's first non-empty line, else `no message`.

Deliberately not covered:
- Committing the written file: the run-complete step's, or `host/catalog_summary.py`'s.
- What the summary says: `devscene-run-report`'s, which this package cannot import.
"""

import asyncio
import contextlib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.config import read_config

SUMMARY_SCRIPT: Final = "run-summary.sh"
WRITE_VERB: Final = "write"
WRITE_ROUND_VERB: Final = "write-round"
WRITE_DOCS_VERB: Final = "write-docs"
WRITTEN_PREFIX: Final = "written: "
UNCHANGED_PREFIX: Final = "unchanged: "

_SUCCESS_EXIT: Final = 0
_NO_MESSAGE: Final = "no message"


class SummaryScriptError(Exception):
    """`run-summary.sh` answered outside its success outcome; the message is one line."""


@dataclass(frozen=True)
class SummaryAnswer:
    path: str
    written: bool
    section: tuple[str, ...]


def summary_script_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / SUMMARY_SCRIPT


async def write_summary(
    main_repo: Path,
    worktree: Path,
    branch: str,
    environ: Mapping[str, str],
    *,
    verb: str = WRITE_VERB,
) -> SummaryAnswer:
    process = await asyncio.create_subprocess_exec(
        "bash",
        str(summary_script_path(main_repo)),
        verb,
        branch,
        cwd=worktree,
        env=dict(environ),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout_bytes, stderr_bytes = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    rc = process.returncode
    call = f"{SUMMARY_SCRIPT} {verb}"
    if rc != _SUCCESS_EXIT:
        cause = _NO_MESSAGE
        for line in stderr_bytes.decode("utf-8", errors="replace").splitlines():
            if line.strip():
                cause = line
                break
        raise SummaryScriptError(f"{call} exited {rc}: {cause}")
    lines = stdout_bytes.decode("utf-8", errors="replace").splitlines()
    first = lines[0] if lines else ""
    for prefix, written in ((WRITTEN_PREFIX, True), (UNCHANGED_PREFIX, False)):
        if first.startswith(prefix):
            return SummaryAnswer(
                path=first[len(prefix) :], written=written, section=tuple(lines[1:])
            )
    raise SummaryScriptError(
        f"{call} exited 0 with no {WRITTEN_PREFIX.rstrip()} or {UNCHANGED_PREFIX.rstrip()} line"
    )
