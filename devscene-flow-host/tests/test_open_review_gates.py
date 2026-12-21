"""The rule this file exists to enforce: `unfinished_gate_paths` names the test fix plan index, its
findings folder and its review folder of the gate round `resolve_gate_round` gives under
`review_<n>`, while `RG` is open in `HEAD`'s ledger, and `()` otherwise; the mark on disk decides
nothing, and the task engine's indices change nothing.

Every repository is planted under `tmp_path` with `git init`, with the machine's `git`
configuration shut out; every expected value is a literal written from the rules.

Deliberately not covered:
- How a round and its arm are resolved: `test_gate_rounds.py`'s.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.open_review_gates import unfinished_gate_paths
from round_fixtures import commit, git, init_repo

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
_OPEN: Final = "# Index\n\nEach entry opens `[ ]`.\n\n1. [ ] **Finding 1** — a\n"
_DONE: Final = "# Index\n\nEach entry opens `[ ]`.\n\n1. [x] **Finding 1** — a\n"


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
