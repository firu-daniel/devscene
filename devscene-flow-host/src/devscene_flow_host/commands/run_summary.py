"""The `devscene-run-summary` command: an engine session's two calls over the run summary.

The rule: the command answers by `devscene-flow-walker`'s scheme (`commands/flow_walker.py`):
- `write <branch>` reads the task run's phases, its review facts and the run reports record, renders
  the task-run section and appends it once through `host/run_summary.py`, with `machine_needles`
  over the root, `DEVSCENE_MAIN_REPO` (else the root) and `HOME`. A reports record that cannot be
  read renders as `Unreadable`, as the two other readers' unreadable sources already do, so an
  unreadable source never fails the command. It prints `written: <path>` or `unchanged: <path>`,
  the summary's repo-relative path, then the section verbatim.
- `report <branch> <agent> <return-file>` takes `<agent>` from `REPORTERS` and `<return-file>` as a
  repo-relative path whose parts open with `<stateDir>/scratch/` and which resolves inside that
  directory. The file is one JSON object, the agent's return object: its `outcome` one of
  `REPORTING_OUTCOMES[<agent>]`, its `corpus_staleness` absent (recorded as no entry) or an array of
  non-empty strings. It records them with `record_report` and prints `recorded: <agent> <count>`.
- `0`: one of those outputs. `1`: a refusal — a usage error, an unknown agent, a return-file path
  outside the scratch directory, a malformed return object, an outcome that carries no report.
  `2`: a fault — not inside a git repository, a `RecordError` from `read_config` or `record_report`,
  any other `OSError` (an absent return file among them), and every unanticipated exception as
  `internal error: <type>: <message>`.
Every non-zero exit writes exactly one `run-summary: <cause>` line to stderr, a newline in the cause
flattened, and nothing to stdout; no exception but `KeyboardInterrupt` and `SystemExit` escapes
`main`. The checks run in this order: the command line, the agent included; the root, from a bare
`git rev-parse --show-toplevel`; the configuration's `stateDir`; then the verb.

Deliberately not covered:
- Committing the summary or the record: the engine session commits through `--artifact run-summary`
  and `--artifact run-reports`.
- The launch route and `uv`: Task 10's wrapper, through `harness-run-lib.sh` → `hr_flow_host_exec`.
- A dropped machine needle: its log is discarded, because `scrub_absolute_paths` still runs after.
- Two writers of the reports record at once: a session runs `report` while no drive runs.
"""

import json
import os
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final, TextIO

from devscene_flow_host.host.machine_paths import Needle, machine_needles
from devscene_flow_host.host.run_reports import record_report
from devscene_flow_host.host.run_summary import append_task_run_section, render_task_run_section
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.run_reports import (
    BRANCH_REVIEWER,
    CORPUS_STALENESS_KEY,
    PLAN_WRITER,
    REPORTERS,
    SKEPTIC_REVIEWER,
    RunReports,
    read_run_reports,
    run_summary_path,
)
from devscene_flow_host.records.task_run_phases import Unreadable, read_task_run_phases
from devscene_flow_host.records.task_run_review import read_task_run_review

PREFIX: Final = "run-summary: "
NOT_IN_REPOSITORY: Final = "not inside a git repository"
SCRATCH_DIRECTORY: Final = "scratch"
MAIN_REPO_VARIABLE: Final = "DEVSCENE_MAIN_REPO"
HOME_VARIABLE: Final = "HOME"
OUTCOME_KEY: Final = "outcome"
WRITE_VERB: Final = "write"
REPORT_VERB: Final = "report"
USAGE: Final = (
    "usage: devscene-run-summary write <branch> | "
    "devscene-run-summary report <branch> <agent> <return-file>"
)
REPORTING_OUTCOMES: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        PLAN_WRITER: ("returned",),
        BRANCH_REVIEWER: ("returned",),
        SKEPTIC_REVIEWER: ("PASS", "FAIL"),
    }
)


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
    if verb == REPORT_VERB and len(argv) == 4 and all(argv[1:]):
        _, branch, agent, return_file = argv
        if agent not in REPORTERS:
            raise _Exit(1, f"unknown agent '{agent}' (known: {', '.join(REPORTERS)})")
        repo_root = _repo_root(cwd)
        return _report(repo_root, branch, agent, return_file)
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


def _report(repo_root: Path, branch: str, agent: str, return_file: str) -> str:
    state_dir = read_config(repo_root).state_dir
    path = _scratch_file(repo_root, state_dir, return_file)
    entries = _entries(return_file, agent, path.read_bytes())
    record_report(repo_root, state_dir, branch, agent, entries, _needles(repo_root))
    return f"recorded: {agent} {len(entries)}\n"


def _scratch_file(repo_root: Path, state_dir: str, return_file: str) -> Path:
    refused = _Exit(1, f"'{return_file}' is not a file under {state_dir}/{SCRATCH_DIRECTORY}/")
    given = PurePosixPath(return_file)
    prefix = (*PurePosixPath(state_dir).parts, SCRATCH_DIRECTORY)
    if given.is_absolute() or given.parts[: len(prefix)] != prefix:
        raise refused
    scratch = (repo_root / state_dir / SCRATCH_DIRECTORY).resolve()
    path = (repo_root / return_file).resolve()
    if path == scratch or not path.is_relative_to(scratch):
        raise refused
    return path


def _entries(return_file: str, agent: str, raw: bytes) -> tuple[str, ...]:
    try:
        document = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise _Exit(1, f"{return_file}: not valid JSON") from None
    if not isinstance(document, dict):
        raise _Exit(1, f"{return_file}: not a JSON object")
    outcome = document.get(OUTCOME_KEY)
    if not isinstance(outcome, str) or outcome not in REPORTING_OUTCOMES[agent]:
        raise _Exit(1, f"{return_file}: {agent} outcome {json.dumps(outcome)} carries no report")
    if CORPUS_STALENESS_KEY not in document:
        return ()
    entries = document[CORPUS_STALENESS_KEY]
    if not isinstance(entries, list):
        raise _Exit(1, f"{return_file}: {CORPUS_STALENESS_KEY} is not an array")
    if not all(isinstance(entry, str) and entry for entry in entries):
        raise _Exit(1, f"{return_file}: {CORPUS_STALENESS_KEY} holds a non-string or empty entry")
    return tuple(entries)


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
