"""Reads the facts behind a task run summary's review and hand-off sections, and the commit counts
on its Outcome line.

The rule: `read_task_run_review` fills each `TaskRunReview` field from its own sources only, and a
field whose source raises a `RecordError` or an `OSError` is `phase_ledger.Unreadable` carrying
that error's text, so one bad source never blanks another field. Each line form read, and its
writer:
- an assumption is a per-task file's line whose content, after optional leading whitespace and an
  optional `- ` or `* ` marker, opens with `**Assumption:**`: the text after it, trimmed, in file
  order, tasks in ascending number, a task with none left out. `plugin/agents/layer-implementer.md`
  → **Ask or assume.** writes it. A line carrying the marker anywhere else is skipped.
- a disposition is a unit commit `devscene_flow_host.records.unit_commits` → `read_unit_commits`
  reads, or an interactive-test finding's commit `test_finding_commits.finding_commits` keeps over
  the merged indices of the failed test rounds `devscene_flow_host.records.ui_test_rounds` →
  `read_test_round` counts, with a `disposition` that is not an `already passing` one: its `label`
  and that cause, all in the branch's commit order.
- the dispatch additions are the `## ` headings of `<state_dir>/dispatch_additions/<branch>.md` when
  git tracks it, read at `HEAD` (the working tree when it is staged only), else `0` with no path:
  the two forms `plugin/instructions/dispatch_discipline_instructions.md` → `## The disclosure line`
  distinguishes.
- the manual setup is the list under the `Manual setup required:` line (bold or not) inside the
  story index's `## Context`, which `plugin/agents/task-plan-writer.md` → step 7 (a) writes: each
  unindented `- `, `* ` or `<n>. ` item with that marker and any `[ ]` / `[x]` removed, blank and
  indented lines skipped, ending at any other line; `()` when there is no such line. An item is left
  out only when all four hold: it opens with `Workflow change (Task <K>): `, which
  `plugin/agents/task-plan-writer.md` → **Workflow edits:** has the planner write; Task `<K>` is
  `[x]` in the story index `HEAD` holds, and no commit of the branch records a disposition of it;
  `devscene_flow_host.records.workflow_change` → `read_workflow_change` finds the section in that
  task's file; and `refs/remotes/origin/<branch>` exists, with no path of
  `devscene_flow_host.records.git_tracked` → `unpushed_workflow_paths` in that section's text. A
  `RecordError` or an `OSError` while judging an item keeps it.
- the delivery is the count and base of `devscene_flow_host.records.unit_commits` →
  `read_branch_commits`, and `git rev-list --count origin/<branch>..HEAD` through that module's
  `checked_git`, `None` when `refs/remotes/origin/<branch>` does not exist; a non-zero exit is a
  `RecordError` naming the command and git's first stderr line.
Every per-task and story path is composed from `devscene_flow_host.records.branch_artifacts`'s
names. No bash reader of the assumption, dispatch-additions or manual-setup forms exists. It reads
values and decides no wording.

Deliberately not covered:
- Whose dispositions they are: the branch's, which for the task run, the branch's first run, are
  that run's.
- A per-task file's assumption inside a fenced block, which is listed like any other.
- A manual-setup item wrapped over several lines: only its first line is kept.
- A detached `HEAD`, where `unpushed_workflow_paths` is `()`, so an unpushed workflow change counts
  as pushed.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import STORY_PATH, TASK_PLAN_PATH
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    committed_text,
    is_tracked,
    unpushed_workflow_paths,
)
from devscene_flow_host.records.readiness import read_committed_readiness
from devscene_flow_host.records.ui_test_rounds import merged_index_path, read_test_round
from devscene_flow_host.records.unit_commits import (
    REMOTE,
    TASK_LABEL,
    UnitCommit,
    checked_git,
    read_branch_commits,
    read_unit_commits,
    run_git,
)
from devscene_flow_host.records.workflow_change import read_workflow_change

from devscene_run_report.records.phase_ledger import Unreadable, guarded
from devscene_run_report.records.test_finding_commits import finding_commits

DISPATCH_ADDITIONS_DIRECTORY: Final = "dispatch_additions"
ASSUMPTION_MARKER: Final = "**Assumption:**"
CONTEXT_HEADING: Final = "## Context"
MANUAL_SETUP_LINE: Final = "Manual setup required:"
WORKFLOW_CHANGE_ITEM: Final = re.compile(r"Workflow change \(Task (?P<k>[0-9]+)\): ")
BLOCK_HEADING: Final = "## "
_ASSUMPTION: Final = re.compile(r"\s*(?:[-*] )?" + re.escape(ASSUMPTION_MARKER) + r"(?P<text>.*)")
_TASK_FILE: Final = re.compile(r"task_(?P<k>[0-9]+)_plan\.md")
_ITEM: Final = re.compile(r"(?:[-*]|[0-9]+\.) (?:\[[ xX]\] ?)?(?P<text>.*)")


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
        assumptions=guarded(lambda: _assumptions(repo_root, config.state_dir, branch)),
        dispositions=guarded(lambda: _dispositions(repo_root, config, branch)),
        dispatch_additions=guarded(
            lambda: _dispatch_additions(repo_root, config.state_dir, branch)
        ),
        manual_setup=guarded(lambda: _manual_setup(repo_root, config, branch)),
        delivery=guarded(lambda: read_delivery(repo_root, config.default_branch, branch)),
    )


def _assumptions(repo_root: Path, state_dir: str, branch: str) -> tuple[TaskAssumptions, ...]:
    folder = (repo_root / TASK_PLAN_PATH.format(state_dir=state_dir, branch=branch, k=0)).parent
    numbered = sorted(
        (int(match["k"]), entry)
        for entry in folder.iterdir()
        if (match := _TASK_FILE.fullmatch(entry.name)) is not None
    )
    found = []
    for task, path in numbered:
        lines = assumption_lines(_text(path))
        if lines:
            found.append(TaskAssumptions(task=task, lines=lines))
    return tuple(found)


def assumption_lines(text: str) -> tuple[str, ...]:
    return tuple(
        match["text"].strip()
        for line in text.split("\n")
        if (match := _ASSUMPTION.fullmatch(line.removesuffix("\r"))) is not None
    )


def _dispositions(repo_root: Path, config: HarnessConfig, branch: str) -> tuple[Disposition, ...]:
    commits = read_branch_commits(repo_root, config.default_branch).commits
    failed = read_test_round(repo_root, config.state_dir, branch).failed
    indices = [merged_index_path(config.state_dir, branch, n) for n in range(1, failed + 1)]
    units = read_unit_commits(repo_root, config.default_branch) + finding_commits(commits, indices)
    position = {commit.sha: at for at, commit in enumerate(commits)}
    return _closed_unfixed(sorted(units, key=lambda unit: position[unit.sha]))


def _closed_unfixed(units: Iterable[UnitCommit]) -> tuple[Disposition, ...]:
    return tuple(
        Disposition(unit_label=unit.label, cause=unit.disposition)
        for unit in units
        if unit.disposition is not None and not unit.already_passing
    )


def _dispatch_additions(repo_root: Path, state_dir: str, branch: str) -> DispatchAdditions:
    rel = f"{state_dir}/{DISPATCH_ADDITIONS_DIRECTORY}/{branch}.md"
    if not is_tracked(repo_root, rel):
        return DispatchAdditions(count=0, path=None)
    text = committed_text(repo_root, rel)
    if text is None:
        text = _text(repo_root / rel)
    count = sum(1 for line in text.split("\n") if line.startswith(BLOCK_HEADING))
    return DispatchAdditions(count=count, path=rel)


def _manual_setup(repo_root: Path, config: HarnessConfig, branch: str) -> tuple[str, ...]:
    path = repo_root / STORY_PATH.format(state_dir=config.state_dir, branch=branch)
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
    return tuple(item for item in items if not _is_pushed_change(repo_root, config, branch, item))


def _is_pushed_change(repo_root: Path, config: HarnessConfig, branch: str, item: str) -> bool:
    """Whether `item` is a workflow change known to be on the pushed branch; what cannot be read
    is not known."""
    if (match := WORKFLOW_CHANGE_ITEM.match(item)) is None:
        return False
    try:
        return _is_on_origin(repo_root, config, branch, match["k"])
    except (RecordError, OSError):
        return False


def _is_on_origin(repo_root: Path, config: HarnessConfig, branch: str, task: str) -> bool:
    index = STORY_PATH.format(state_dir=config.state_dir, branch=branch)
    if not any(
        entry.word == TASK_LABEL and entry.id == task and not entry.open
        for entry in read_committed_readiness(repo_root, index)
    ):
        return False
    label = f"{TASK_LABEL} {task}"
    units = read_unit_commits(repo_root, config.default_branch)
    if any(d.unit_label == label for d in _closed_unfixed(units)):
        return False
    detail = TASK_PLAN_PATH.format(state_dir=config.state_dir, branch=branch, k=task)
    section = read_workflow_change(repo_root / detail)
    if section is None or not _has_origin_ref(repo_root, branch):
        return False
    return not any(path in section for path in unpushed_workflow_paths(repo_root))


def _has_origin_ref(repo_root: Path, branch: str) -> bool:
    ref = f"refs/remotes/{REMOTE}/{branch}"
    return run_git(repo_root, "rev-parse", "--verify", "--quiet", ref).returncode == 0


def read_delivery(repo_root: Path, default_branch: str, branch: str) -> Delivery:
    commits = read_branch_commits(repo_root, default_branch)
    if not _has_origin_ref(repo_root, branch):
        unpushed = None
    else:
        counted = checked_git(repo_root, "rev-list", "--count", f"{REMOTE}/{branch}..HEAD", "--")
        unpushed = int(counted.decode("ascii").strip())
    return Delivery(ahead=len(commits.commits), base=commits.base, unpushed=unpushed)


def _text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        raise RecordError(f"{path}: does not exist") from None
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
