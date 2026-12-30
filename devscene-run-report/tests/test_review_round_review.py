"""The rule this file exists to enforce: `read_review_round_review` reads a user-review round's
assumptions, dispositions, reviewer observations, dispatch additions and delivery, each from its own
sources; nothing of the task run or of an earlier round is listed; and one unreadable source makes
only its own field `Unreadable`.

Every case reads round 2 of a branch that also has a task run and a round 1, whose records hold the
same finding numbers and different texts. Every repository is planted under `tmp_path` through
`repo_fixtures`, with the machine's `git` configuration shut out; every expected value is a literal
written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The dispositions broken alone: they are read from the round's commits, which the reviewer
  observations and the dispatch additions need too.
"""

import os
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig

from devscene_run_report.records.phase_ledger import Unreadable
from devscene_run_report.records.review_round_review import (
    ReviewRoundReview,
    UnitAssumptions,
    read_review_round_review,
)
from devscene_run_report.records.review_round_scope import RoundScope
from devscene_run_report.records.task_run_review import (
    Delivery,
    DispatchAdditions,
    Disposition,
)
from repo_fixtures import git

_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_PLAN_1: Final = "state/user_reviews/feat_x_fix_plan"
_PLAN_2: Final = "state/user_reviews/feat_x_fix_plan_2"
_GATES: Final = "state/test_fix_plans/feat_x"
_REVIEWS: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan"
_ADDITIONS: Final = "state/dispatch_additions/feat_x.md"
_ONE_FINDING: Final = f"# Index\n\n{_HEADING}\n\n1. [x] **Finding 1** — t _(layer: cli)_\n"
_NO_FINDING: Final = f"# Index\n\n{_HEADING}\n\nNo findings.\n"

# What `_full` leaves for round 2.
_FULL: Final = ReviewRoundReview(
    assumptions=(
        UnitAssumptions("Finding 2", ("two, first", "two, second")),
        UnitAssumptions("Finding 10", ("ten",)),
        UnitAssumptions("Gate round 1, Finding 2", ("gate one",)),
        UnitAssumptions("Gate round 2, Finding 1", ("gate two",)),
        UnitAssumptions("Gate round 10, Finding 1", ("gate ten",)),
    ),
    dispositions=(
        Disposition("User review finding 2", "guard refused"),
        Disposition("QA finding 1", "waits on phase D"),
        Disposition("Test fix 1", "no such host"),
    ),
    reviewer_observations=(
        f"{_REVIEWS}/item_1/review_1.md",
        f"{_REVIEWS}/item_2/review_0.md",
    ),
    dispatch_additions=DispatchAdditions(count=2, path=_ADDITIONS),
    delivery=Delivery(ahead=13, base="dev", unpushed=2),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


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


def _commit_bytes(root: Path, rel: str, data: bytes) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    git(root, "add", "--", rel)
    git(root, "commit", "-q", "-m", "chore: bytes")


def _started(root: Path) -> None:
    """Eight commits beyond `dev`: a task run's, a round 1's, and round 2's ledger and plan, which
    lists no finding."""
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n"})
    git(root, "checkout", "-q", "-b", "feat_x")
    _commit(root, _LEDGER_SUBJECT, {_LEDGER: "# Flow progress — feat_x   (engine: task)\n"})
    _commit(
        root,
        "feat: Task 1 — a\n\nrecord disposition of Task 1 — the task run's",
        {
            "state/task_plans/feat_x/task_1_plan.md": "**Assumption:** the task run's\n",
            f"{_GATES}_task_round_1.md": _ONE_FINDING,
            f"{_GATES}_task_round_1/finding_1.md": "**Assumption:** the task run's gate\n",
            _ADDITIONS: "## [A · Task 1] → layer-implementer\nx\n",
        },
    )
    _commit(root, "fix: Test fix 1 — a\n\nrecord disposition of Finding 1 — the task run's")
    _commit(
        root,
        _LEDGER_SUBJECT,
        {_LEDGER: "# Flow progress — feat_x   (engine: user_review, round 1)\n"},
    )
    _commit(
        root,
        "fix: User review finding 2 — b\n\nrecord disposition of Finding 2 — round 1's",
        {
            f"{_PLAN_1}.md": _ONE_FINDING,
            f"{_PLAN_1}/finding_2.md": "**Assumption:** round 1's\n",
            f"{_GATES}_review_1_round_1.md": _ONE_FINDING,
            f"{_GATES}_review_1_round_1/finding_2.md": "**Assumption:** round 1's gate\n",
            f"{_REVIEWS}/item_1/review_0.md": "## Should Fix\n\n### 1. round 1's\n",
            f"{_REVIEWS}/item_2/review_0.md": "## Should Fix\n\n### 1. round 1's\n",
            f"{_REVIEWS}/item_3/review_0.md": "## Nice to Have\n\n### 1. round 1's\n",
        },
    )
    _commit(
        root,
        "chore: Log dispatch additions for feat_x",
        {_ADDITIONS: "## [A · Task 1] → layer-implementer\nx\n\n## [A · Item 1] → b\nx\n"},
    )
    _commit(
        root,
        _LEDGER_SUBJECT,
        {_LEDGER: "# Flow progress — feat_x   (engine: user_review, round 2)\n"},
    )
    _commit(root, "chore: plan", {f"{_PLAN_2}.md": _NO_FINDING})


def _full(root: Path) -> None:
    """`_started`, then five commits, the first three of them pushed."""
    _started(root)
    _commit(
        root,
        "fix: User review finding 2 — c\n\nrecord disposition of Finding 2 — guard refused",
        {
            f"{_PLAN_2}.md": _ONE_FINDING,
            f"{_PLAN_2}/finding_1.md": "### 1. no assumption\n",
            f"{_PLAN_2}/finding_2.md": (
                "**Deviations from plan:**\n- **Assumption:** two, first\n"
                "**Assumption:** two, second\n"
            ),
            f"{_PLAN_2}/finding_10.md": "**Assumption:** ten\n",
            f"{_PLAN_2}/notes.md": "**Assumption:** not a finding's\n",
            f"{_REVIEWS}/item_2/review_0.md": "## Nice to Have\n\n### 1. round 2's\n",
            f"{_REVIEWS}/item_1/review_1.md": "## Should Fix\n\n### 1. round 2's\n",
            f"{_REVIEWS}/item_1/review_2.md": "# Review\n\nNo findings.\n",
            f"{_REVIEWS}/item_1/notes.md": "## Should Fix\n",
        },
    )
    _commit(
        root,
        "fix: QA finding 1 — d\n\nrecord disposition of Finding 1 — waits on phase D",
        {
            f"{_GATES}_review_2_round_1.md": _ONE_FINDING,
            f"{_GATES}_review_2_round_1/finding_2.md": "**Assumption:** gate one\n",
            f"{_GATES}_review_2_round_2.md": _ONE_FINDING,
            f"{_GATES}_review_2_round_2/finding_1.md": "**Assumption:** gate two\n",
            f"{_GATES}_review_2_round_10.md": _ONE_FINDING,
            f"{_GATES}_review_2_round_10/finding_1.md": "**Assumption:** gate ten\n",
        },
    )
    _commit(root, "fix: Test fix 1 — e\n\nrecord disposition of Finding 1 — no such host")
    git(root, "update-ref", "refs/remotes/origin/feat_x", "HEAD")
    _commit(root, "fix: Test fix 2 — f\n\nmark Finding 2 already passing — fixed by 1")
    _commit(
        root,
        "chore: Log dispatch additions for feat_x",
        {
            _ADDITIONS: (
                "## [A · Task 1] → layer-implementer\nx\n\n## [A · Item 1] → b\nx\n\n"
                "## [A · Item 2] → c\nx\n\n## [G · Item 1] → d\nx\n"
            )
        },
    )


def _read(root: Path) -> ReviewRoundReview:
    config = HarnessConfig(
        state_dir="state",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=None,
    )
    return read_review_round_review(RoundScope(root, config, "feat_x", 2), config)


def test_every_field_is_the_rounds_own(tmp_path: Path) -> None:
    _full(tmp_path)
    assert _read(tmp_path) == _FULL


def test_a_round_that_left_nothing_to_check(tmp_path: Path) -> None:
    _started(tmp_path)
    assert _read(tmp_path) == ReviewRoundReview(
        assumptions=(),
        dispositions=(),
        reviewer_observations=(),
        dispatch_additions=DispatchAdditions(count=0, path=None),
        delivery=Delivery(ahead=8, base="dev", unpushed=None),
    )


def test_a_review_file_the_round_deleted_is_left_out(tmp_path: Path) -> None:
    _started(tmp_path)
    git(tmp_path, "rm", "-q", "--", f"{_REVIEWS}/item_1/review_0.md")
    git(tmp_path, "commit", "-q", "-m", "chore: delete")
    assert _read(tmp_path).reviewer_observations == ()


def test_a_missing_fix_plan_folder_whose_index_lists_a_finding(tmp_path: Path) -> None:
    _full(tmp_path)
    (tmp_path / _PLAN_2).rename(tmp_path / "moved")
    assert _read(tmp_path) == replace(
        _FULL, assumptions=Unreadable(f"{tmp_path / _PLAN_2}: does not exist")
    )


def test_a_missing_fix_plan_folder_and_index(tmp_path: Path) -> None:
    _started(tmp_path)
    (tmp_path / f"{_PLAN_2}.md").unlink()
    assert _read(tmp_path).assumptions == Unreadable(
        f"the readiness index '{tmp_path / _PLAN_2}.md' does not exist"
    )


def test_a_missing_test_fix_folder(tmp_path: Path) -> None:
    _full(tmp_path)
    folder = tmp_path / f"{_GATES}_review_2_round_2"
    folder.rename(tmp_path / "moved")
    assert _read(tmp_path) == replace(_FULL, assumptions=Unreadable(f"{folder}: does not exist"))


def test_a_finding_file_that_is_not_utf_8(tmp_path: Path) -> None:
    _full(tmp_path)
    path = tmp_path / _PLAN_2 / "finding_10.md"
    path.write_bytes(b"\xff\n")
    assert _read(tmp_path) == replace(_FULL, assumptions=Unreadable(f"{path}: not UTF-8 text"))


def test_a_review_file_that_is_not_utf_8(tmp_path: Path) -> None:
    _full(tmp_path)
    rel = f"{_REVIEWS}/item_4/review_0.md"
    _commit_bytes(tmp_path, rel, b"\xff\n")
    assert _read(tmp_path) == replace(
        _FULL,
        reviewer_observations=Unreadable(f"{tmp_path / rel} at HEAD: not UTF-8 text"),
        delivery=Delivery(ahead=14, base="dev", unpushed=3),
    )


def test_a_dispatch_additions_record_that_is_not_utf_8(tmp_path: Path) -> None:
    _full(tmp_path)
    _commit_bytes(tmp_path, _ADDITIONS, b"\xff\n")
    assert _read(tmp_path) == replace(
        _FULL,
        dispatch_additions=Unreadable(f"{tmp_path / _ADDITIONS} at HEAD: not UTF-8 text"),
        delivery=Delivery(ahead=14, base="dev", unpushed=3),
    )


def test_an_origin_ref_naming_no_commit_blanks_only_the_delivery(tmp_path: Path) -> None:
    _full(tmp_path)
    _write(tmp_path, ".git/refs/remotes/origin/feat_x", f"{'1' * 40}\n")
    review = _read(tmp_path)
    assert isinstance(review.delivery, Unreadable)
    assert review.delivery.cause.startswith(
        f"git rev-list --count origin/feat_x..HEAD -- in {tmp_path} exited 128 ("
    )
    assert review == replace(_FULL, delivery=review.delivery)


def test_a_round_with_no_start_blanks_only_what_its_commits_give(tmp_path: Path) -> None:
    _full(tmp_path)
    _commit(
        tmp_path,
        _LEDGER_SUBJECT,
        {_LEDGER: "# Flow progress — feat_x   (engine: user_review, round 3)\n"},
    )
    sha = git(tmp_path, "rev-parse", "--short", "HEAD").strip()
    broken = Unreadable(
        f"the newest ledger write, {sha}, is not round 2's: {_LEDGER} there is round 3's ledger"
    )
    assert _read(tmp_path) == ReviewRoundReview(
        assumptions=_FULL.assumptions,
        dispositions=broken,
        reviewer_observations=broken,
        dispatch_additions=broken,
        delivery=Delivery(ahead=14, base="dev", unpushed=3),
    )
