"""The `devscene-run-summary` command: an engine session's call that writes the run summary.

The rule: the command answers by `devscene-flow-walker`'s scheme
(`devscene_flow_host.commands.flow_walker`):
- `write <branch>` reads the task run's phases, its review facts and the run reports record, renders
  the task-run section and appends it once through `render/run_summary.py`, with `machine_needles`
  over the root, `DEVSCENE_MAIN_REPO` (else the root) and `HOME`. A reports record that cannot be
  read renders as `Unreadable`, as the two other readers' unreadable sources already do, so an
  unreadable source never fails the command. It prints `written: <path>` or `unchanged: <path>`,
  the summary's repo-relative path, then the section verbatim.
- `0`: that output. `1`: a refusal — any command line other than `write <branch>`, `report …`
  included. `2`: a fault — not inside a git repository, a `RecordError` from `read_config`, any
  other `OSError`, and every unanticipated exception as `internal error: <type>: <message>`.
Every non-zero exit writes exactly one `run-summary: <cause>` line to stderr, a newline in the cause
flattened, and nothing to stdout; no exception but `KeyboardInterrupt` and `SystemExit` escapes
`main`. The checks run in this order: the command line; the root, from a bare
`git rev-parse --show-toplevel`; the configuration's `stateDir`; then the verb.

Deliberately not covered:
- Committing the summary: the engine session, or the run driver's run-complete step together with
  the `D` tick, commits it through `--artifact run-summary`.
- The launch route and `uv`: `run-summary.sh` → `harness-run-lib.sh` → `hr_flow_host_exec`.
- A dropped machine needle: its log is discarded, because `scrub_absolute_paths` still runs after.
- Recording a report: `devscene-flow-host`'s `devscene-run-reports`.
"""

import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Final, TextIO

from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.machine_paths import Needle, machine_needles
from devscene_flow_host.records.run_reports import RunReports, read_run_reports, run_summary_path

from devscene_run_report.records.task_run_phases import Unreadable, read_task_run_phases
from devscene_run_report.records.task_run_review import read_task_run_review
from devscene_run_report.render.run_summary import (
    append_task_run_section,
    render_task_run_section,
)

PREFIX: Final = "run-summary: "
NOT_IN_REPOSITORY: Final = "not inside a git repository"
MAIN_REPO_VARIABLE: Final = "DEVSCENE_MAIN_REPO"
HOME_VARIABLE: Final = "HOME"
WRITE_VERB: Final = "write"
USAGE: Final = "usage: devscene-run-summary write <branch>"


class _Exit(Exception):
    """An exit `main` decided on, carrying its status and its one stderr cause."""

    def __init__(self, status: int, cause: str) -> None:
        super().__init__(cause)
        self.status = status
        self.cause = cause


def main(
    argv: Sequence[str] | None = None,
    *,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
    cwd: Path | None = None,
) -> int:
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    arguments = list(sys.argv[1:] if argv is None else argv)
    try:
        text = _run(arguments, Path.cwd() if cwd is None else cwd)
    except _Exit as stop:
        status, cause = stop.status, stop.cause
    except Exception as error:
        status, cause = failure(error)
    else:
        out.write(text)
        return 0
    err.write(PREFIX + " ".join(cause.splitlines()) + "\n")
    return status


def failure(error: BaseException) -> tuple[int, str]:
    if isinstance(error, (RecordError, OSError)):
        return 2, str(error)
    return 2, f"internal error: {type(error).__name__}: {error}"


def _run(argv: list[str], cwd: Path) -> str:
    verb = argv[0] if argv else ""
    if verb == WRITE_VERB and len(argv) == 2 and argv[1]:
        repo_root = _repo_root(cwd)
        return _write(repo_root, argv[1])
    raise _Exit(1, USAGE)


def _write(repo_root: Path, branch: str) -> str:
    config = read_config(repo_root)
    state_dir = config.state_dir
    reports: RunReports | Unreadable
    try:
        reports = read_run_reports(repo_root, state_dir, branch)
    except (RecordError, OSError) as error:
        reports = Unreadable(str(error))
    section = render_task_run_section(
        read_task_run_phases(repo_root, config, branch),
        read_task_run_review(repo_root, config, branch),
        reports,
        branch=branch,
        state_dir=state_dir,
    )
    result = append_task_run_section(repo_root, state_dir, branch, section, _needles(repo_root))
    rel = run_summary_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()
    return f"{result.status}: {rel}\n{result.section}"


def _needles(repo_root: Path) -> tuple[Needle, ...]:
    return machine_needles(
        worktree=str(repo_root),
        main_repo=os.environ.get(MAIN_REPO_VARIABLE) or str(repo_root),
        home=os.environ.get(HOME_VARIABLE),
        log=lambda _line: None,
    )


def _repo_root(cwd: Path) -> Path:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        raise _Exit(2, NOT_IN_REPOSITORY) from None
    top = result.stdout.rstrip("\n")
    if result.returncode != 0 or not top:
        raise _Exit(2, NOT_IN_REPOSITORY)
    return Path(top)


if __name__ == "__main__":
    raise SystemExit(main())
