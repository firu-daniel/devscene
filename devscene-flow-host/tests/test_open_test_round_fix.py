"""The rule this file exists to enforce: `unfinished_test_round_fix` tells a headless drive that a
fix of a user-review round's interactive tests was started and not put back, from the time it starts
until `clear_restored_test_round_fix` after the restore.
- With `R4` open in `HEAD` a started fix's record, or an uncommitted review file of the first open
  finding, is such a sign, and the second leaves the record behind.
- With `R4` marked in `HEAD` the record alone is one, or one that cannot be decoded.
- It is `False` with no sign, with `RG` resolved in `HEAD`, with a record of another test round once
  `R4` is marked, and when the list or the UI-test plan cannot be read.
- `clear_restored_test_round_fix` clears the record of such a fix, and one that cannot be decoded,
  and no other.

Every repository is planted under `tmp_path` with `git init`, with the machine's `git`
configuration shut out; every expected value is a literal written from the rules.

Deliberately not covered:
- Every shape of evidence `unfinished_fix` reads: `test_fix_item_entry.py`'s.
- Which test round is the last failed one: `test_ui_test_rounds.py`'s.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.open_test_round_fix import (
    clear_restored_test_round_fix,
    unfinished_test_round_fix,
)
from round_fixtures import PASS_BODY, commit, init_repo, plant_review

_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_LIST: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
_REVIEWS: Final = "state/qa_review_point_reviews/feat_x_qa_review/item_2"
_PLAN: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_RECORD: Final = "state/.flow_walker_state/open_fix/feat_x.json"
_READINESS: Final = "# Round 1\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
# Finding 1 has landed.
_FINDINGS: Final = (
    _READINESS + "1. [x] **Finding 1** — a _(layer: general)_\n"
    "2. [ ] **Finding 2** — b _(layer: general)_\n"
    "3. [ ] **Finding 3** — c _(layer: general)_\n"
)
_UNIT_2: Final = "Finding 2 of round 1 of the interactive tests of user-review round 2"
_UNIT_3: Final = "Finding 3 of round 1 of the interactive tests of user-review round 2"
_OTHER_TEST_ROUND: Final = "Finding 2 of round 2 of the interactive tests of user-review round 2"
_GATE_FIX: Final = "Finding 1 of gate round 1 of user-review round 2"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _ledger(r4: str, rg: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"
        f"## Fixes\n- [x] RU. UI tests\n- [{r4}] R4. QA passed\n- [{rg}] RG. Run gates\n"
    )


def _repo(
    tmp_path: Path, *, r4: str = " ", rg: str = " ", findings: str = _FINDINGS, unit: str = ""
) -> Path:
    """Round 2's ledger, then its first failed test round's list, both committed; the record names
    `unit` when it is given."""
    root = tmp_path / "repo"
    init_repo(root)
    commit(root, [_write(root, _LEDGER, _ledger(" ", " "))], "the ledger")
    paths = [_write(root, _LIST, findings), _write(root, _LEDGER, _ledger(r4, rg))]
    commit(root, paths, "a failed test round")
    if unit:
        OpenFixStore(root, "state", _BRANCH).write(unit)
    return root


def _unfinished(root: Path) -> bool:
    return unfinished_test_round_fix(root, "state", _BRANCH, 2)


def _clear(root: Path) -> None:
    clear_restored_test_round_fix(root, "state", _BRANCH)


def _recorded(root: Path) -> str | None:
    return OpenFixStore(root, "state", _BRANCH).read()


@pytest.mark.parametrize("unit", [_UNIT_2, _UNIT_3])
def test_a_started_fix_is_unfinished_and_its_record_stays(tmp_path: Path, unit: str) -> None:
    root = _repo(tmp_path, unit=unit)
    assert _unfinished(root) is True
    assert _recorded(root) == unit


@pytest.mark.parametrize("stale", ["", _GATE_FIX])
def test_a_review_file_with_no_record_of_the_fix_leaves_one_that_outlasts_the_mark(
    tmp_path: Path, stale: str
) -> None:
    root = _repo(tmp_path, unit=stale)
    plant_review(root / _REVIEWS, 0, PASS_BODY)
    assert _unfinished(root) is True
    assert _recorded(root) == _UNIT_2
    commit(root, [_write(root, _LEDGER, _ledger("-", " "))], "the mark")
    assert _unfinished(root) is True


def test_with_no_sign_nothing_is_unfinished_and_no_record_is_written(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    assert _unfinished(root) is False
    assert _recorded(root) is None


@pytest.mark.parametrize("mark", ["-", "x"])
def test_with_r4_marked_the_record_holds_until_it_is_cleared_after_the_restore(
    tmp_path: Path, mark: str
) -> None:
    root = _repo(tmp_path, r4=mark, unit=_UNIT_2)
    review = plant_review(root / _REVIEWS, 0, PASS_BODY)
    assert _unfinished(root) is True
    _clear(root)
    assert review.is_file()
    assert _recorded(root) is None
    assert _unfinished(root) is False


@pytest.mark.parametrize("r4", [" ", "-"])
def test_a_record_that_cannot_be_decoded_is_a_sign_until_it_is_cleared(
    tmp_path: Path, r4: str
) -> None:
    root = _repo(tmp_path, r4=r4)
    record = _write(root, _RECORD, "{")
    assert _unfinished(root) is True
    assert record.read_text(encoding="utf-8") == "{"
    _clear(root)
    assert not record.exists()
    assert _unfinished(root) is False


@pytest.mark.parametrize("mark", ["-", "x"])
def test_with_rg_resolved_nothing_is_unfinished(tmp_path: Path, mark: str) -> None:
    assert _unfinished(_repo(tmp_path, r4="-", rg=mark, unit=_UNIT_2)) is False


@pytest.mark.parametrize("r4", [" ", "-"])
def test_a_record_of_another_test_round_is_no_sign(tmp_path: Path, r4: str) -> None:
    root = _repo(tmp_path, r4=r4, unit=_OTHER_TEST_ROUND)
    assert _unfinished(root) is False
    assert _recorded(root) == _OTHER_TEST_ROUND


def test_a_list_with_no_open_finding_leaves_nothing_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, r4="-", findings=_FINDINGS.replace("[ ]", "[x]"), unit=_UNIT_2)
    assert _unfinished(root) is False


@pytest.mark.parametrize("r4", [" ", "-"])
def test_a_list_or_a_plan_that_cannot_be_read_leaves_nothing_unfinished(
    tmp_path: Path, r4: str
) -> None:
    unreadable = "# Round 1\n\nThe list is gone.\n"
    assert _unfinished(_repo(tmp_path / "a", r4=r4, findings=unreadable, unit=_UNIT_2)) is False
    root = _repo(tmp_path / "b", r4=r4, unit=_UNIT_2)
    _write(root, _PLAN, "# Plan\n\nThe list is gone.\n")
    assert _unfinished(root) is False


def test_the_record_of_a_fix_of_the_gates_is_not_cleared(tmp_path: Path) -> None:
    root = _repo(tmp_path, r4="-", unit=_GATE_FIX)
    _clear(root)
    assert _recorded(root) == _GATE_FIX
