"""The rule this file exists to enforce: `read_task_run_review` reads a task run's assumptions — the
per-task lines whose content opens with `**Assumption:**`, by task — its dispositioned units from
the unit commits' `record disposition of …` body records, an interactive-test finding's among them,
never an `already passing` one, its tracked dispatch-additions count, the story index's
`Manual setup required:` list and its delivery counts, each field on its own, so one unreadable
source makes only its own field `Unreadable`. A manual-setup item for a planned workflow change is
left out only once that change is known to be on the pushed branch.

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

from devscene_run_report.records.phase_ledger import Unreadable
from devscene_run_report.records.task_run_review import (
    DISPATCH_ADDITIONS_DIRECTORY,
    WORKFLOW_CHANGE_ITEM,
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
_PLAN_WRITER: Final = (
    Path(__file__).resolve().parents[2] / "plugin" / "agents" / "task-plan-writer.md"
)
_WORKFLOW: Final = ".github/workflows/ci.yml"
_WORKFLOW_ITEM: Final = f"Workflow change (Task 5): apply {_WORKFLOW} by hand, commit and push it."
_ORDINARY_ITEM: Final = f"Add the secret Task 5's {_WORKFLOW} reads."
_PARK_POINT: Final = (
    "### Task 5 — Apply the workflow change\n\n"
    f"### Workflow change (applied by hand)\n\n`{_WORKFLOW}`, the whole file:\n\n"
    "```yaml\non: push\n```\n\n### Targets\n\nnone — this task changes no file\n"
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


def test_an_unfixed_test_finding_is_a_disposition_in_commit_order(tmp_path: Path) -> None:
    _repo(tmp_path)
    folder = "state/qa_reviews/feat_x_qa_review"
    heading = "## Phase 2 Readiness — Ordered Fix List"
    _commit(tmp_path, "feat: Task 3 — Add x\n\nrecord disposition of Task 3 — guard refused")
    _commit(
        tmp_path,
        "fix: QA finding 1 — a",
        {f"{folder}/qa_review_0.md": f"{heading}\n1. [x] **Finding 1** — a\n"},
    )
    _commit(
        tmp_path,
        "fix: QA finding 1 — b\n\nrecord disposition of Finding 1 — needs a device",
        {f"{folder}_2/qa_review_0.md": f"{heading}\n1. [x] **Finding 1** — b\n"},
    )
    _commit(
        tmp_path,
        "fix: QA finding 2 — c\n\nmark Finding 2 already passing — fixed by 1",
        {f"{folder}_2/qa_review_0.md": f"{heading}\n1. [x] **Finding 2** — c\n"},
    )
    _commit(tmp_path, "fix: Test fix 5 — d\n\nrecord disposition of Finding 5 — gate waits on D")
    assert _read(tmp_path).dispositions == (
        Disposition(unit_label="Task 3", cause="guard refused"),
        Disposition(unit_label="QA finding 1", cause="needs a device"),
        Disposition(unit_label="Test fix 5", cause="gate waits on D"),
    )


def test_an_unreadable_ui_test_plan_leaves_the_dispositions_whole(tmp_path: Path) -> None:
    _repo(tmp_path)
    heading = "## Phase 2 Readiness — Ordered Fix List"
    _commit(tmp_path, "feat: Task 3 — Add x\n\nrecord disposition of Task 3 — guard refused")
    _commit(
        tmp_path,
        "fix: QA finding 1 — a\n\nrecord disposition of Finding 1 — needs a device",
        {
            "state/qa_reviews/feat_x_qa_review/qa_review_0.md": (
                f"{heading}\n1. [x] **Finding 1** — a\n"
            ),
            "state/ui_test_plans/feat_x_ui_test_plan.md": "# plan\n",
        },
    )
    assert _read(tmp_path).dispositions == (
        Disposition(unit_label="Task 3", cause="guard refused"),
        Disposition(unit_label="QA finding 1", cause="needs a device"),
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


def _workflow_story(mark: str) -> str:
    return (
        "# Story: x\n\n## Context\n\n**Manual setup required:**\n\n"
        f"- {_WORKFLOW_ITEM}\n- {_ORDINARY_ITEM}\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{mark}] **Task 5** — Apply the workflow change _(layer: general)_\n"
    )


def _workflow_repo(
    root: Path,
    *,
    mark: str = "x",
    park_point: str | None = _PARK_POINT,
    tick: str = "feat: Task 5 — Apply the workflow change\n\nmark Task 5 done — index",
) -> None:
    """The workflow file committed by the user, then Task 5's commit, neither one pushed."""
    _repo(root, _workflow_story(" "))
    _commit(root, "ci: workflow", {_WORKFLOW: "on: push\n"})
    files = {_STORY: _workflow_story(mark), "note.md": "tick\n"}
    if park_point is not None:
        files[f"{_TASKS}/task_5_plan.md"] = park_point
    _commit(root, tick, files)


def _push(root: Path, commit: str = "HEAD") -> None:
    git(root, "update-ref", f"refs/remotes/origin/{_BRANCH}", commit)


def test_a_landed_and_pushed_workflow_change_is_left_out(tmp_path: Path) -> None:
    _workflow_repo(tmp_path)
    _push(tmp_path)
    assert _read(tmp_path).manual_setup == (_ORDINARY_ITEM,)


def test_the_only_item_left_out_leaves_an_empty_list(tmp_path: Path) -> None:
    _workflow_repo(tmp_path)
    _push(tmp_path)
    _write(tmp_path, _STORY, _workflow_story("x").replace(f"- {_ORDINARY_ITEM}\n", ""))
    assert _read(tmp_path).manual_setup == ()


def test_an_unpushed_commit_of_another_workflow_does_not_keep_the_item(tmp_path: Path) -> None:
    _workflow_repo(tmp_path)
    _push(tmp_path)
    _commit(tmp_path, "ci: other", {".github/workflows/other.yml": "on: push\n"})
    assert _read(tmp_path).manual_setup == (_ORDINARY_ITEM,)


def test_a_workflow_change_whose_task_is_open_stays(tmp_path: Path) -> None:
    _workflow_repo(tmp_path, mark=" ")
    _push(tmp_path)
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_a_workflow_change_ticked_only_on_disk_stays(tmp_path: Path) -> None:
    _workflow_repo(tmp_path, mark=" ")
    _push(tmp_path)
    _write(tmp_path, _STORY, _workflow_story("x"))
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_a_workflow_change_whose_task_was_dispositioned_stays(tmp_path: Path) -> None:
    _workflow_repo(
        tmp_path,
        tick="feat: Task 5 — Apply\n\nrecord disposition of Task 5 — guard refused",
    )
    _push(tmp_path)
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_a_workflow_change_not_on_the_origin_branch_stays(tmp_path: Path) -> None:
    _workflow_repo(tmp_path)
    _push(tmp_path, "HEAD~2")
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_a_workflow_change_with_no_origin_branch_ref_stays(tmp_path: Path) -> None:
    _workflow_repo(tmp_path)
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_a_workflow_change_whose_task_file_has_no_section_stays(tmp_path: Path) -> None:
    _workflow_repo(tmp_path, park_point=f"### Task 5 — Apply {_WORKFLOW}\n")
    _push(tmp_path)
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_a_workflow_change_with_no_task_file_stays(tmp_path: Path) -> None:
    _workflow_repo(tmp_path, park_point=None)
    _push(tmp_path)
    assert _read(tmp_path).manual_setup == (_WORKFLOW_ITEM, _ORDINARY_ITEM)


def test_the_workflow_change_opening_is_the_plan_writers() -> None:
    assert "`Workflow change (Task <K>): `" in _PLAN_WRITER.read_text(encoding="utf-8")
    match = WORKFLOW_CHANGE_ITEM.fullmatch("Workflow change (Task 12): ")
    assert match is not None
    assert match["k"] == "12"


def test_delivery_counts_the_commits_not_on_origin(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "update-ref", f"refs/remotes/origin/{_BRANCH}", "HEAD")
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "dev")
    _commit(tmp_path, "feat: Task 1 — a")
    assert _read(tmp_path).delivery == Delivery(ahead=2, base="origin/dev", unpushed=1)


def test_delivery_with_no_origin_branch_ref_is_unknown(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _read(tmp_path).delivery == Delivery(ahead=1, base="dev", unpushed=None)
