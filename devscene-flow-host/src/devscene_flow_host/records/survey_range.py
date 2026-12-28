"""Reads the range a docs survey of a branch covers.

The rule: no bash reader of this range exists; this module owns the two pairs of commands, names
then diff, and which of them is used when.
- `read_survey_range` reads one of the pairs, up to `HEAD` or the commit `end` names. The base
  of both is `origin/<default_branch>`, or `<default_branch>` where git does not know the first, and
  both leave out the branch's own run artifacts and the docs reviews.
  - The since-last-survey pair, when `since` names a commit that is `end` or an ancestor of it: what
    the commits after `since` changed, the base's own commits left out, a merge giving only the
    paths it changed against every parent.
  - The whole-branch pair, for every other `since`, never an error: what changed from the merge base
    with the base.
- A renamed file gives both its names, and a path is named once. `names` is read with `-z`, so no
  path is quoted; `names_command` is the same command without it.
- A git call that is refused, neither base existing, and an `end` that names no commit git knows,
  are each a `RecordError` with a one-line message. An `OSError` launching `git` propagates
  unchanged.

Deliberately not covered:
- Which commit an earlier survey ended at: the caller passes it as `since`.
- Whether the names need a survey: `host/docs_survey.py` → `needs_survey`.
"""

import os
import shlex
from dataclasses import dataclass
from pathlib import Path
from subprocess import CompletedProcess

from devscene_flow_host.records.branch_artifacts import DOCS_REVIEWS
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.unit_commits import REMOTE, run_git


@dataclass(frozen=True)
class SurveyRange:
    """`surveyed` is the full commit id the range ends at; `names` are its changed paths,
    repo-relative; the two commands are what the survey agent runs to read the range."""

    surveyed: str
    names: tuple[str, ...]
    names_command: str
    diff_command: str


def read_survey_range(
    repo_root: Path,
    config: HarnessConfig,
    branch: str,
    *,
    end: str | None = None,
    since: str | None = None,
) -> SurveyRange:
    surveyed = _head(repo_root) if end is None else _commit(repo_root, end)
    base = _base(repo_root, config.default_branch)
    earlier = _ancestor(repo_root, since, surveyed) if since else None
    names_options: tuple[str, ...]
    diff_options: tuple[str, ...]
    commits: tuple[str, ...]
    if earlier is None:
        names_options = ("diff", "--name-only", "--no-renames")
        diff_options = ("diff",)
        commits = (f"{base}...{surveyed}",)
    else:
        names_options = ("log", "-c", "--name-only", "--no-renames", "--format=")
        diff_options = ("log", "-c", "-p", "--format=%h")
        commits = (f"{earlier}..{surveyed}", "--not", base)
    paths = (
        "--",
        f":(top,exclude){config.state_dir}/*{branch}*",
        f":(top,exclude){DOCS_REVIEWS.format(state_dir=config.state_dir)}/*",
    )
    listed = os.fsdecode(_read(repo_root, *names_options, "-z", *commits, *paths))
    return SurveyRange(
        surveyed=surveyed,
        # `git log` names a path once per commit that changed it.
        names=tuple(dict.fromkeys(name for name in listed.split("\0") if name)),
        names_command=_command(*names_options, *commits, *paths),
        diff_command=_command(*diff_options, *commits, *paths),
    )


def _ancestor(repo_root: Path, name: str, end: str) -> str | None:
    """The full id of the commit `name` names, or `None` when it names none or one that is not in
    `end`'s history. `name` comes from a file, so only its resolved id reaches another command."""
    result = run_git(repo_root, *_verify(name))
    if result.returncode != 0:
        return None
    commit = os.fsdecode(result.stdout).strip()
    contained = run_git(repo_root, "merge-base", "--is-ancestor", commit, end)
    return commit if contained.returncode == 0 else None


def _head(repo_root: Path) -> str:
    return os.fsdecode(_read(repo_root, "rev-parse", "HEAD")).strip()


def _commit(repo_root: Path, name: str) -> str:
    result = run_git(repo_root, *_verify(name))
    if result.returncode != 0:
        raise RecordError(f"git knows no commit {name!r} in {repo_root}")
    return os.fsdecode(result.stdout).strip()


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
