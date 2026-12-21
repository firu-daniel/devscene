"""The rule this file exists to enforce: `unfinished_gate_paths` names the test fix plan index, its
findings folder and its review folder of the gate round `resolve_gate_round` gives under
`review_<n>`, while `RG` is open in `HEAD`'s ledger, and `()` otherwise; the mark on disk decides
nothing, and the task engine's indices change nothing. `unfinished_gate_fix` is `True` only while
`RG` is open in `HEAD` and the highest `review_<n>` index `HEAD` holds has a started fix: its
open-fix record, an uncommitted review file of its first open entry, or an entry ticked on disk
alone.

Every repository is planted under `tmp_path` with `git init`, with the machine's `git`
configuration shut out; every expected value is a literal written from the rules.

Deliberately not covered:
- How a round and its arm are resolved: `test_gate_rounds.py`'s.
- Every shape of evidence `unfinished_fix` reads: `test_fix_item_entry.py`'s.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.open_review_gates import unfinished_gate_fix, unfinished_gate_paths
from round_fixtures import PASS_BODY, commit, git, init_repo, plant_review

_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_INDEX_1: Final = "state/test_fix_plans/feat_x_review_2_round_1.md"
_ROUND_1: Final = (
    _INDEX_1,
    "state/test_fix_plans/feat_x_review_2_round_1/",
    "state/test_fix_plan_reviews/feat_x_review_2_round_1/",
)
_ROUND_2: Final = (
    "state/test_fix_plans/feat_x_review_2_round_2.md",
    "state/test_fix_plans/feat_x_review_2_round_2/",
    "state/test_fix_plan_reviews/feat_x_review_2_round_2/",
)
_REVIEW_1_INDEX: Final = "state/test_fix_plans/feat_x_review_1_round_1.md"
_TASK_INDEX: Final = "state/test_fix_plans/feat_x_task_round_1.md"
_OPEN: Final = "# Index\n\nEach entry opens `[ ]`.\n\n1. [ ] **Finding 1** — a\n"
_DONE: Final = "# Index\n\nEach entry opens `[ ]`.\n\n1. [x] **Finding 1** — a\n"
_READINESS: Final = "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
_FIX_OPEN: Final = _READINESS + "1. [ ] **Finding 1** — a _(layer: general)_\n"
_FIX_DONE: Final = _READINESS + "1. [x] **Finding 1** — a _(layer: general)_\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _ledger(mark: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"
        f"## Fixes\n- [x] R3. Fixes\n- [x] RU. UI tests\n- [{mark}] RG. Run gates\n"
    )


def _repo(tmp_path: Path, *, mark: str = " ", indices: dict[str, str] | None = None) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    files = {_LEDGER: _ledger(mark)} | (indices or {})
    commit(root, [_write(root, rel, text) for rel, text in files.items()], "one")
    return root


def _unfinished(root: Path) -> tuple[str, ...]:
    return unfinished_gate_paths(root, "state", _BRANCH, 2)


def test_with_no_index_the_paths_are_round_ones(tmp_path: Path) -> None:
    assert _unfinished(_repo(tmp_path)) == _ROUND_1


def test_a_committed_index_with_an_open_entry_keeps_its_round(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_INDEX_1: _OPEN})
    assert _unfinished(root) == _ROUND_1


def test_a_complete_round_one_gives_round_twos_paths(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_INDEX_1: _DONE})
    assert _unfinished(root) == _ROUND_2


@pytest.mark.parametrize("mark", ["x", "-"])
def test_rg_resolved_in_head_and_on_disk_names_nothing(tmp_path: Path, mark: str) -> None:
    assert _unfinished(_repo(tmp_path, mark=mark)) == ()


def test_rg_resolved_in_head_only_names_nothing(tmp_path: Path) -> None:
    root = _repo(tmp_path, mark="x")
    _write(root, _LEDGER, _ledger(" "))
    assert _unfinished(root) == ()


def test_rg_ticked_on_disk_only_still_names_the_paths(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _LEDGER, _ledger("x"))
    assert _unfinished(root) == _ROUND_1


def test_a_task_index_on_the_same_branch_changes_nothing(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={"state/test_fix_plans/feat_x_task_round_1.md": _DONE})
    assert _unfinished(root) == _ROUND_1


def test_nothing_is_named_when_head_holds_no_ledger(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    git(root, "rm", "-q", "--cached", "--", _LEDGER)
    git(root, "commit", "-q", "-m", "two")
    assert _unfinished(root) == ()


def _started(root: Path, unit: str) -> None:
    OpenFixStore(root, "state", _BRANCH).write(unit)


def _fix_unfinished(root: Path) -> bool:
    return unfinished_gate_fix(root, "state", _BRANCH, 1)


def test_a_record_of_the_rounds_open_finding_is_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_REVIEW_1_INDEX: _FIX_OPEN})
    _started(root, "Finding 1 of gate round 1 of user-review round 1")
    assert _fix_unfinished(root) is True


def test_with_no_record_and_no_evidence_nothing_is_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_REVIEW_1_INDEX: _FIX_OPEN})
    assert _fix_unfinished(root) is False


def test_an_untracked_review_file_of_the_first_open_entry_is_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_REVIEW_1_INDEX: _FIX_OPEN})
    plant_review(root / "state/test_fix_point_reviews/feat_x_review_1_round_1/item_1", 1, PASS_BODY)
    assert _fix_unfinished(root) is True


def test_an_entry_ticked_on_disk_alone_is_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_REVIEW_1_INDEX: _FIX_OPEN})
    _write(root, _REVIEW_1_INDEX, _FIX_DONE)
    assert _fix_unfinished(root) is True


def test_rg_resolved_in_head_is_not_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, mark="x", indices={_REVIEW_1_INDEX: _FIX_OPEN})
    _started(root, "Finding 1 of gate round 1 of user-review round 1")
    assert _fix_unfinished(root) is False


@pytest.mark.parametrize(
    "unit",
    ["Finding 1 of gate round 1", "Finding 1 of gate round 2 of user-review round 1"],
)
def test_a_record_of_another_rounds_fix_is_not_unfinished(tmp_path: Path, unit: str) -> None:
    root = _repo(tmp_path, indices={_REVIEW_1_INDEX: _FIX_OPEN})
    _started(root, unit)
    assert _fix_unfinished(root) is False


def test_a_task_index_alone_is_not_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, indices={_TASK_INDEX: _FIX_OPEN})
    _started(root, "Finding 1 of gate round 1")
    assert _fix_unfinished(root) is False


def test_a_later_task_index_does_not_move_the_review_round(tmp_path: Path) -> None:
    task_index = "state/test_fix_plans/feat_x_task_round_2.md"
    root = _repo(tmp_path, indices={_REVIEW_1_INDEX: _FIX_OPEN, task_index: _FIX_OPEN})
    _started(root, "Finding 1 of gate round 1 of user-review round 1")
    assert _fix_unfinished(root) is True
