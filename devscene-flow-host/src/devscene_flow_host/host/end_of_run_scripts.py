"""One end-of-run check or fix script, run from the main checkout over the run copy.

The rule:
- `run_script` runs `bash <main_repo>/<script>` as one fixed argument vector with no shell string
  and no argument, its working directory the run copy, its environment exactly `environ`, its stdin
  empty. The script is always the main checkout's, never the run copy's file at the same path.
- `ScriptRun.output` is stdout and stderr in the order written. `passed` is exit `0`; any other
  exit not named below is an ordinary answer.
- A script that could not be run is a one-line `ScriptNotRunError` naming its repo-relative path and
  the cause: no readable regular file there, tested before anything starts; `bash` not started; exit
  `126` or `127`, bash's own answers for a command it could not run; a signal.
- On `asyncio.CancelledError` the child is killed and awaited, and the cancellation re-raised.

Deliberately not covered:
- When a script runs and what its failure means: the end-of-run step's.
- A script that never ends: the watcher's stall watchdog stops the run.
- A process the script started itself, which a cancellation leaves running.
"""

import asyncio
import contextlib
import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.text import one_line

_SUCCESS_EXIT: Final = 0
_NOT_RUN_EXITS: Final = (126, 127)
_NO_MESSAGE: Final = "no message"


class ScriptNotRunError(Exception):
    """The script could not be run, so it gave no answer; the message is one line."""


@dataclass(frozen=True)
class ScriptRun:
    passed: bool
    exit_code: int
    output: str


async def run_script(
    main_repo: Path, script: str, worktree: Path, environ: Mapping[str, str]
) -> ScriptRun:
    path = main_repo / script
    # `os.path.isfile` is false, not an error, below a folder that cannot be searched.
    if not os.path.isfile(path) or not os.access(path, os.R_OK):
        raise _not_run(script, "no readable regular file at that path in the main checkout")
    try:
        process = await asyncio.create_subprocess_exec(
            "bash",
            str(path),
            cwd=worktree,
            env=dict(environ),
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
    except OSError as error:
        raise _not_run(script, f"bash could not be started: {error}") from error
    try:
        raw, _ = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    output = raw.decode("utf-8", errors="replace")
    rc = await process.wait()
    if rc < 0:
        raise _not_run(script, f"ended by signal {-rc}")
    if rc in _NOT_RUN_EXITS:
        said = [line for line in output.splitlines() if line.strip()]
        last = said[-1].replace(f"{main_repo}/", "") if said else _NO_MESSAGE
        raise _not_run(script, f"exited {rc}: {last}")
    return ScriptRun(passed=rc == _SUCCESS_EXIT, exit_code=rc, output=output)


def _not_run(script: str, cause: str) -> ScriptNotRunError:
    return ScriptNotRunError(one_line(f"{script}: {cause}"))
