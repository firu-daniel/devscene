"""Reads the facts behind a task run summary's review and hand-off sections, and the commit counts
on its Outcome line.

The rule: `read_task_run_review` fills each `TaskRunReview` field from its own sources only, and a
field whose source raises a `RecordError` or an `OSError` is `task_run_phases.Unreadable` carrying
that error's text, so one bad source never blanks another field. Each line form read, and its
writer:
- an assumption is a per-task file's line whose content, after optional leading whitespace and an
  optional `- ` or `* ` marker, opens with `**Assumption:**`: the text after it, trimmed, in file
  order, tasks in ascending number, a task with none left out. `plugin/agents/layer-implementer.md`
  → **Ask or assume.** writes it. A line carrying the marker anywhere else is skipped.
- a disposition is a branch commit whose body has a line `record disposition of <Task K|Finding K>
  — <cause>`, the leading word in any case, which `cli/templates/scripts/lib/unit-commit-lib.sh` →
  `ucl_body_record` writes; its unit label is the subject between its first `: ` and its first ` — `
  (or the end), `ucl_subject`'s `<unit label>`. Commit order is kept.
- the dispatch additions are the `## ` headings of `<state_dir>/dispatch_additions/<branch>.md` when
  git tracks it, read at `HEAD` (the working tree when it is staged only), else `0` with no path:
  the two forms `plugin/instructions/dispatch_discipline_instructions.md` → `## The disclosure line`
  distinguishes.
- the manual setup is the list under the `Manual setup required:` line (bold or not) inside the
  story index's `## Context`, which `plugin/agents/task-plan-writer.md` → step 7 (a) writes: each
  unindented `- `, `* ` or `<n>. ` item with that marker and any `[ ]` / `[x]` removed, blank and
  indented lines skipped, ending at any other line; `()` when there is no such line.
- the delivery is the branch commits' count and base, and
  `git rev-list --count origin/<branch>..HEAD` run as one fixed argument vector with no shell,
  `None` when `refs/remotes/origin/<branch>` does not exist; a non-zero exit is a `RecordError`
  naming the command and git's first stderr line.
Every per-task and story path is composed from `records/branch_artifacts.py`'s names. No bash reader
of these forms exists. It reads values and decides no wording.

Deliberately not covered:
- Whose dispositions they are: the branch's, which for the task run, the branch's first run, are
  that run's.
- A per-task file's assumption inside a fenced block, which is listed like any other.
- A manual-setup item wrapped over several lines: only its first line is kept.
"""

import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeVar

from devscene_flow_host.records.branch_artifacts import STORY_PATH, TASK_PLAN_PATH
from devscene_flow_host.records.branch_commits import read_branch_commits
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text, is_tracked
from devscene_flow_host.records.task_run_phases import Unreadable

DISPATCH_ADDITIONS_DIRECTORY: Final = "dispatch_additions"
ASSUMPTION_MARKER: Final = "**Assumption:**"
CONTEXT_HEADING: Final = "## Context"
MANUAL_SETUP_LINE: Final = "Manual setup required:"
BLOCK_HEADING: Final = "## "
_REMOTE: Final = "origin"
_SUBJECT_PREFIX_END: Final = ": "
_LABEL_END: Final = " — "
_ASSUMPTION: Final = re.compile(r"\s*(?:[-*] )?" + re.escape(ASSUMPTION_MARKER) + r"(?P<text>.*)")
_DISPOSITION: Final = re.compile(
    r"(?i:record) disposition of (?:Task|Finding) [0-9]+ — (?P<cause>.*\S)\s*"
)
_TASK_FILE: Final = re.compile(r"task_(?P<k>[0-9]+)_plan\.md")
_ITEM: Final = re.compile(r"(?:[-*]|[0-9]+\.) (?:\[[ xX]\] ?)?(?P<text>.*)")

_Fact = TypeVar("_Fact")


@dataclass(frozen=True)
class TaskAssumptions:
    task: int
    lines: tuple[str, ...]


@dataclass(frozen=True)
class Disposition:
    unit_label: str
    cause: str


@dataclass(frozen=True)
class DispatchAdditions:
    """`path` is the repo-relative file, `None` when git does not track it."""

    count: int
    path: str | None


@dataclass(frozen=True)
class Delivery:
    """`unpushed` is `None` when no `origin/<branch>` ref exists."""

    ahead: int
    base: str
    unpushed: int | None


@dataclass(frozen=True)
class TaskRunReview:
    assumptions: tuple[TaskAssumptions, ...] | Unreadable
    dispositions: tuple[Disposition, ...] | Unreadable
    dispatch_additions: DispatchAdditions | Unreadable
    manual_setup: tuple[str, ...] | Unreadable
    delivery: Delivery | Unreadable


def read_task_run_review(repo_root: Path, config: HarnessConfig, branch: str) -> TaskRunReview:
    return TaskRunReview(
        assumptions=_guarded(lambda: _assumptions(repo_root, config.state_dir, branch)),
        dispositions=_guarded(lambda: _dispositions(repo_root, config.default_branch)),
        dispatch_additions=_guarded(
            lambda: _dispatch_additions(repo_root, config.state_dir, branch)
        ),
        manual_setup=_guarded(lambda: _manual_setup(repo_root, config.state_dir, branch)),
        delivery=_guarded(lambda: _delivery(repo_root, config.default_branch, branch)),
    )


def _guarded(read: Callable[[], _Fact]) -> _Fact | Unreadable:
    try:
        return read()
    except (RecordError, OSError) as error:
        return Unreadable(str(error))


def _assumptions(repo_root: Path, state_dir: str, branch: str) -> tuple[TaskAssumptions, ...]:
    folder = (repo_root / TASK_PLAN_PATH.format(state_dir=state_dir, branch=branch, k=0)).parent
    numbered = sorted(
        (int(match["k"]), entry)
        for entry in folder.iterdir()
        if (match := _TASK_FILE.fullmatch(entry.name)) is not None
    )
    found = []
    for task, path in numbered:
        lines = tuple(
            match["text"].strip()
            for line in _text(path).split("\n")
            if (match := _ASSUMPTION.fullmatch(line.removesuffix("\r"))) is not None
        )
        if lines:
            found.append(TaskAssumptions(task=task, lines=lines))
    return tuple(found)


def _dispositions(repo_root: Path, default_branch: str) -> tuple[Disposition, ...]:
    found = []
    for commit in read_branch_commits(repo_root, default_branch).commits:
        for line in commit.body.split("\n"):
            if (match := _DISPOSITION.fullmatch(line.removesuffix("\r"))) is not None:
                found.append(
                    Disposition(unit_label=_unit_label(commit.subject), cause=match["cause"])
                )
                break
    return tuple(found)


def _unit_label(subject: str) -> str:
    _, separator, rest = subject.partition(_SUBJECT_PREFIX_END)
    label = rest if separator else subject
    return label.partition(_LABEL_END)[0]


def _dispatch_additions(repo_root: Path, state_dir: str, branch: str) -> DispatchAdditions:
    rel = f"{state_dir}/{DISPATCH_ADDITIONS_DIRECTORY}/{branch}.md"
    if not is_tracked(repo_root, rel):
        return DispatchAdditions(count=0, path=None)
    text = committed_text(repo_root, rel)
    if text is None:
        text = _text(repo_root / rel)
    count = sum(1 for line in text.split("\n") if line.startswith(BLOCK_HEADING))
    return DispatchAdditions(count=count, path=rel)


def _manual_setup(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    path = repo_root / STORY_PATH.format(state_dir=state_dir, branch=branch)
    in_context = False
    listing = False
    items: list[str] = []
    for raw_line in _text(path).split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith(BLOCK_HEADING):
            if listing:
                break
            in_context = line.rstrip() == CONTEXT_HEADING
            continue
        if not in_context:
            continue
        if not listing:
            listing = line.strip().strip("*").strip() == MANUAL_SETUP_LINE
            continue
        if not line.strip() or line[0].isspace():
            continue
        if (match := _ITEM.fullmatch(line)) is None:
            break
        items.append(match["text"].strip())
    return tuple(items)


def _delivery(repo_root: Path, default_branch: str, branch: str) -> Delivery:
    commits = read_branch_commits(repo_root, default_branch)
    ref = f"refs/remotes/{_REMOTE}/{branch}"
    if _git(repo_root, "rev-parse", "--verify", "--quiet", ref).returncode != 0:
        unpushed = None
    else:
        args = ("rev-list", "--count", f"{_REMOTE}/{branch}..HEAD", "--")
        result = _git(repo_root, *args)
        if result.returncode != 0:
            lines = result.stderr.decode("utf-8", errors="replace").splitlines()
            first = lines[0] if lines else "no message"
            raise RecordError(
                f"git {' '.join(args)} in {repo_root} exited {result.returncode} ({first})"
            )
        unpushed = int(result.stdout.decode("ascii").strip())
    return Delivery(ahead=len(commits.commits), base=commits.base, unpushed=unpushed)


def _text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        raise RecordError(f"{path}: does not exist") from None
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def _git(repo_root: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        check=False,
    )
