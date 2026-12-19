"""The rule this file exists to enforce: `read_task_run_review` reads a task run's assumptions — the
per-task lines whose content opens with `**Assumption:**`, by task — its dispositioned units from
the unit commits' `record disposition of …` body records, never an `already passing` one, its
tracked dispatch-additions count, the story index's `Manual setup required:` list and its delivery
counts, each field on its own, so one unreadable source makes only its own field `Unreadable`.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- An `OSError` launching `git`: no portable way to remove `git` from a test's `PATH` while the
  fixtures still need it.
- A per-task directory made unreadable by its mode: a process running as root reads it anyway, so a
  file planted where the directory belongs stands for it.
"""

import os
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig

from devscene_run_report.records.task_run_phases import Unreadable
from devscene_run_report.records.task_run_review import (
    DISPATCH_ADDITIONS_DIRECTORY,
    Delivery,
    DispatchAdditions,
    Disposition,
    TaskAssumptions,
    TaskRunReview,
    read_task_run_review,
)
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "state"
_TASKS: Final = "state/task_plans/feat_x"
_STORY: Final = "state/story_plans/feat_x_story_plan.md"
_ADDITIONS: Final = "state/dispatch_additions/feat_x.md"
_STORY_WITHOUT_SETUP: Final = (
    "# Story: x\n\n## Context\n\nProse.\n\nTop risks: none.\n\n"
    "## Phase 2 Readiness — Ordered Fix List\n\n- [x] Task 1 — a\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _config() -> HarnessConfig:
    return HarnessConfig(
        state_dir=_STATE,
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=None,
    )


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, message: str, files: Mapping[str, str] | None = None) -> None:
    for rel, text in (files or {}).items():
        _write(root, rel, text)
    if files:
        git(root, "add", "--", *files)
    git(root, "commit", "-q", "--allow-empty", "-m", message)


def _repo(root: Path, story: str = _STORY_WITHOUT_SETUP) -> None:
    """A repository on `feat_x` one commit ahead of `dev`, with the story index and an empty
    per-task file 1 committed."""
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n"})
    git(root, "checkout", "-q", "-b", _BRANCH)
    _commit(root, "chore: plans", {_STORY: story, f"{_TASKS}/task_1_plan.md": "### Task 1\n"})


def _read(root: Path) -> TaskRunReview:
    return read_task_run_review(root, _config(), _BRANCH)


def test_the_dispatch_additions_directory_name() -> None:
    assert DISPATCH_ADDITIONS_DIRECTORY == "dispatch_additions"


def test_assumptions_are_listed_by_task_skipping_a_task_with_none(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, f"{_TASKS}/task_1_plan.md", "**Assumption:** one\n**Assumption:**  two  \n")
    _write(tmp_path, f"{_TASKS}/task_2_plan.md", "### Task 2\n\nNo assumption here.\n")
    _write(tmp_path, f"{_TASKS}/task_3_plan.md", "x\n**Assumption:** three\n")
    assert _read(tmp_path).assumptions == (
        TaskAssumptions(task=1, lines=("one", "two")),
        TaskAssumptions(task=3, lines=("three",)),
    )


def test_tasks_are_ordered_by_number_not_by_name(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, f"{_TASKS}/task_10_plan.md", "**Assumption:** ten\n")
    _write(tmp_path, f"{_TASKS}/task_2_plan.md", "**Assumption:** two\n")
    assert _read(tmp_path).assumptions == (
        TaskAssumptions(task=2, lines=("two",)),
        TaskAssumptions(task=10, lines=("ten",)),
    )


def test_no_assumption_anywhere_is_empty(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, f"{_TASKS}/task_2_plan.md", "### Task 2\n")
    assert _read(tmp_path).assumptions == ()


def test_only_a_line_opening_with_the_marker_is_an_assumption(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(
        tmp_path,
        f"{_TASKS}/task_1_plan.md",
        "- [ ] Work.\n"
        "  - **Deviations from plan:** none of substance.\n"
        "    **Assumption:** the real one, reversible.\n"
        "- The reader lists each `**Assumption:**` line it finds.\n"
        "Prose naming **Assumption:** mid-line.\n",
    )
    assert _read(tmp_path).assumptions == (
        TaskAssumptions(task=1, lines=("the real one, reversible.",)),
    )


def test_a_list_item_assumption_is_listed(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, f"{_TASKS}/task_1_plan.md", "- **Assumption:** a\n* **Assumption:** b\n")
    assert _read(tmp_path).assumptions == (TaskAssumptions(task=1, lines=("a", "b")),)


def test_an_unreadable_task_directory_blanks_only_the_assumptions(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "dev")
    _commit(tmp_path, "feat: base", {"base.md": "base\n"})
    git(tmp_path, "checkout", "-q", "-b", _BRANCH)
    _commit(tmp_path, "chore: plans", {_STORY: _STORY_WITHOUT_SETUP, _TASKS: "not a directory\n"})
    review = _read(tmp_path)
    assert isinstance(review.assumptions, Unreadable)
    assert review.dispositions == ()
    assert review.dispatch_additions == DispatchAdditions(count=0, path=None)
    assert review.manual_setup == ()
    assert review.delivery == Delivery(ahead=1, base="dev", unpushed=None)


def test_dispositions_keep_commit_order_and_match_the_leading_word_in_any_case(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "feat: Task 3 — Add x\n\nrecord disposition of Task 3 — guard refused")
    _commit(tmp_path, "feat: Task 4 — Add y\n\nmark Task 4 done — index")
    _commit(tmp_path, "fix: Test fix 5 — Fix z\n\nmark Finding 5 already passing — fixed by 4")
    _commit(
        tmp_path,
        "fix: Code review finding 2\n\nnote\nRecord disposition of Finding 2 — gate waits on D",
    )
    assert _read(tmp_path).dispositions == (
        Disposition(unit_label="Task 3", cause="guard refused"),
        Disposition(unit_label="Code review finding 2", cause="gate waits on D"),
    )


def test_a_tracked_dispatch_additions_file_counts_its_blocks(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "chore: additions",
        {_ADDITIONS: "## [A · Task 1] → layer-implementer\nx\n\n## [A · Task 2] → b\ny\n"},
    )
    assert _read(tmp_path).dispatch_additions == DispatchAdditions(count=2, path=_ADDITIONS)


def test_an_untracked_dispatch_additions_file_is_none(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _ADDITIONS, "## [A · Task 1] → layer-implementer\n")
    assert _read(tmp_path).dispatch_additions == DispatchAdditions(count=0, path=None)


def test_the_manual_setup_list_is_read_from_the_context(tmp_path: Path) -> None:
    story = (
        "# Story: x\n\n## Context\n\nProse.\n\n**Manual setup required:**\n\n"
        "- After merge, re-render.\n- [ ] Provision the host.\n- Delete the old graph.\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n- [ ] Task 1 — a\n"
    )
    _repo(tmp_path, story)
    assert _read(tmp_path).manual_setup == (
        "After merge, re-render.",
        "Provision the host.",
        "Delete the old graph.",
    )


def test_no_manual_setup_line_is_empty(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _read(tmp_path).manual_setup == ()


def test_delivery_counts_the_commits_not_on_origin(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "update-ref", f"refs/remotes/origin/{_BRANCH}", "HEAD")
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "dev")
    _commit(tmp_path, "feat: Task 1 — a")
    assert _read(tmp_path).delivery == Delivery(ahead=2, base="origin/dev", unpushed=1)


def test_delivery_with_no_origin_branch_ref_is_unknown(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _read(tmp_path).delivery == Delivery(ahead=1, base="dev", unpushed=None)
