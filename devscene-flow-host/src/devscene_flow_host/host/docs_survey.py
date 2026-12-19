"""Decides from a branch's changed paths whether it needs a docs survey, and reads the range that
survey covers.

The rule: this is `plugin/instructions/docs_phase_instructions.md` → `## What to survey`, kept equal
to it by `tests/test_docs_survey_agreement.py`.
- `needs_survey` is true when any name is neither under a directory of `NO_SURVEY_DIRECTORIES` nor
  has a file name of `NO_SURVEY_FILE_NAMES`, so a path it cannot place is surveyed. A directory
  whose configured value is unset, empty or `.` covers nothing.
- `read_survey_range` reads the whole-branch pair's names, from the merge base with
  `origin/<default_branch>`, or with `<default_branch>` where git does not know the first, up to
  `HEAD`. A renamed file gives both its names. `names` is read with `-z`, so no path is quoted;
  `names_command` is the same command without it.
- A git call that is refused, and neither base existing, is a `RecordError` with a one-line message.
  An `OSError` launching `git` propagates unchanged.

Deliberately not covered:
- The since-last-survey pair, which only a run after an earlier survey uses.
- Writing the target list, dispatching the survey and committing.
"""

import os
import shlex
from collections.abc import Sequence
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path
from subprocess import CompletedProcess
from typing import Final

from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.unit_commits import REMOTE, run_git

_STATE_DIR_ENTRY: Final = "<state_dir>/"
_DOCS_ROOT_ENTRY: Final = "<docs_root>/"
_SCRIPTS_DIR_ENTRY: Final = "<scripts_dir>/"
NO_SURVEY_DIRECTORIES: Final = (
    _STATE_DIR_ENTRY,
    _DOCS_ROOT_ENTRY,
    _SCRIPTS_DIR_ENTRY,
    ".claude/",
    ".github/workflows/",
)
NO_SURVEY_FILE_NAMES: Final = (
    "*.test.*",
    "devscene.config.json",
    "package-lock.json",
    "npm-shrinkwrap.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lock",
    "bun.lockb",
    "uv.lock",
    "poetry.lock",
    "Pipfile.lock",
    "Cargo.lock",
    "Gemfile.lock",
    "composer.lock",
    "go.sum",
)


@dataclass(frozen=True)
class SurveyRange:
    """`surveyed` is the full commit id the range ends at; `names` are its changed paths,
    repo-relative; the two commands are what the survey agent runs to read the range."""

    surveyed: str
    names: tuple[str, ...]
    names_command: str
    diff_command: str


def needs_survey(names: Sequence[str], config: HarnessConfig) -> bool:
    directories = _covering_directories(config)
    return any(not name.startswith(directories) and not _has_listed_name(name) for name in names)


def read_survey_range(repo_root: Path, config: HarnessConfig, branch: str) -> SurveyRange:
    surveyed = os.fsdecode(_read(repo_root, "rev-parse", "HEAD")).strip()
    commits = f"{_base(repo_root, config.default_branch)}...{surveyed}"
    paths = (
        "--",
        f":(top,exclude){config.state_dir}/*{branch}*",
        f":(top,exclude){config.state_dir}/docs_catalog/reviews/*",
    )
    names_options = ("diff", "--name-only", "--no-renames")
    listed = os.fsdecode(_read(repo_root, *names_options, "-z", commits, *paths))
    return SurveyRange(
        surveyed=surveyed,
        names=tuple(name for name in listed.split("\0") if name),
        names_command=_command(*names_options, commits, *paths),
        diff_command=_command("diff", commits, *paths),
    )


def _covering_directories(config: HarnessConfig) -> tuple[str, ...]:
    configured = {
        _STATE_DIR_ENTRY: config.state_dir,
        _DOCS_ROOT_ENTRY: config.docs_root,
        _SCRIPTS_DIR_ENTRY: config.scripts_dir,
    }
    values = ((configured.get(entry, entry) or "").rstrip("/") for entry in NO_SURVEY_DIRECTORIES)
    return tuple(f"{value}/" for value in values if value not in ("", "."))


def _has_listed_name(name: str) -> bool:
    file_name = name.rsplit("/", 1)[-1]
    return any(fnmatchcase(file_name, pattern) for pattern in NO_SURVEY_FILE_NAMES)


def _base(repo_root: Path, default_branch: str) -> str:
    remote = f"{REMOTE}/{default_branch}"
    if run_git(repo_root, *_verify(remote)).returncode == 0:
        return remote
    args = _verify(default_branch)
    result = run_git(repo_root, *args)
    if result.returncode != 0:
        raise RecordError(
            f"{_command(*args)} in {repo_root} was refused, as it was for {remote}"
            f" ({_first_error_line(result)})"
        )
    return default_branch


def _verify(ref: str) -> tuple[str, ...]:
    return ("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")


def _read(repo_root: Path, *args: str) -> bytes:
    result = run_git(repo_root, *args)
    if result.returncode != 0:
        raise RecordError(
            f"{_command(*args)} in {repo_root} was refused ({_first_error_line(result)})"
        )
    return result.stdout


def _command(*args: str) -> str:
    return shlex.join(("git", *args))


def _first_error_line(result: CompletedProcess[bytes]) -> str:
    lines = result.stderr.decode("utf-8", errors="replace").splitlines()
    return lines[0] if lines else "no message"
