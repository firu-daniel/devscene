"""The rule this file exists to enforce: `read_test_round` takes the open tests from the UI-test
plan index on disk and the rounds from `HEAD`, where a round has failed when its merged index is
committed, the rounds run from 1 without a gap, and the last one is being fixed while `HEAD`'s copy
of its index has an open entry; `fixes_started` is whether `HEAD`'s copy has a ticked entry; the
path functions name a round's files, round 1's folder without a number; `is_test_file` compares a
test's number whole; and an index with no readiness section, a test whose id is no number, or a
missing plan index given to `read_open_tests`, is a `RecordError` with one exact message.
`read_review_test_round` and `failed_review_test_rounds` take only the folders numbered above every
folder in the tree of the commit that began the user-review round's ledger, gaps allowed. The first
goes on in the highest one while it has no merged index, the second returns the numbers of the
failed ones, ascending; with another ledger in `HEAD` the first is a `RecordError` with one exact
message and the second is empty. `merged_indices` returns the merged indices `HEAD` holds, newest
round first, from the folders spelled as the harness spells them alone.

Every repository is planted under `tmp_path`; every expected value is a literal written from the
rule, never taken from the output of the code under test.

Deliberately not covered:
- The readiness line grammar and text that is not UTF-8: `test_readiness.py` has them.
- A `git` call that fails: `test_git_tracked.py` has it.
"""

import os
from pathlib import Path

import pytest

# The module, not its names: pytest would collect an imported `test_round_folder` as a test.
from devscene_flow_host.records import ui_test_rounds
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git, init_repo

_HEADING = "## Phase 2 Readiness — Ordered Fix List\n\n"
_PLAN = "runs/ui_test_plans/feat_x_ui_test_plan.md"
_ROUND_1 = "runs/qa_reviews/feat_x_qa_review/qa_review_0.md"
_ROUND_2 = "runs/qa_reviews/feat_x_qa_review_2/qa_review_0.md"
_ROUND_3 = "runs/qa_reviews/feat_x_qa_review_3/qa_review_0.md"
_ROUND_5 = "runs/qa_reviews/feat_x_qa_review_5/qa_review_0.md"
_ROUND_2_PASS = "runs/qa_reviews/feat_x_qa_review_2/qa_review_0_t1.md"
_LEDGER = "runs/flow_progress/feat_x_progress.md"
_OPEN = _HEADING + "1. [ ] **Finding 1** — One\n2. [ ] **Finding 2** — Two\n"
_HALF_FIXED = _HEADING + "1. [x] **Finding 1** — One\n2. [ ] **Finding 2** — Two\n"
_FIXED = _HEADING + "1. [x] **Finding 1** — One\n2. [x] **Finding 2** — Two\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    init_repo(repo)
    git(repo, "commit", "-q", "--allow-empty", "-m", "one")
    return repo


def _plant(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _commit(root: Path, rel: str, text: str) -> None:
    commit(root, [_plant(root, rel, text)], rel)


def _read(root: Path) -> ui_test_rounds.TestRound:
    return ui_test_rounds.read_test_round(root, "runs", "feat_x")


def _round(failed: int, fixing: str | None, number: int) -> ui_test_rounds.TestRound:
    return _own(failed, failed, fixing, number)


def _commit_ledger(root: Path, header: str, mark: str = " ") -> None:
    _commit(root, _LEDGER, f"# Flow progress — feat_x   ({header})\n\n- [{mark}] R3. Fixes\n")


def _read_own(root: Path, review_round: int) -> ui_test_rounds.TestRound:
    return ui_test_rounds.read_review_test_round(root, "runs", "feat_x", review_round)


def _failed_own(root: Path, review_round: int) -> tuple[int, ...]:
    return ui_test_rounds.failed_review_test_rounds(root, "runs", "feat_x", review_round)


def _own(
    failed: int, last_failed: int, fixing: str | None, number: int
) -> ui_test_rounds.TestRound:
    return ui_test_rounds.TestRound(
        open_tests=(), failed=failed, last_failed=last_failed, fixing=fixing, number=number
    )


def test_a_branch_with_no_plan_and_no_round_is_in_round_1(root: Path) -> None:
    assert _read(root) == _round(0, None, 1)


def test_the_open_tests_are_the_disks_in_index_order(root: Path) -> None:
    entries = "1. [ ] **Test 12** — Late\n2. [ ] **Test 1** — First\n3. [ ] **Test 3** — Third\n"
    _commit(root, _PLAN, _HEADING + entries)
    _plant(root, _PLAN, _HEADING + entries.replace("3. [ ]", "3. [x]"))
    assert _read(root) == ui_test_rounds.TestRound(
        open_tests=(12, 1), failed=0, last_failed=0, fixing=None, number=1
    )


def test_a_merged_index_only_on_disk_is_no_round(root: Path) -> None:
    _plant(root, _ROUND_1, _OPEN)
    assert _read(root) == _round(0, None, 1)


def test_a_failed_round_with_an_open_finding_is_the_round_being_fixed(root: Path) -> None:
    _commit(root, _ROUND_1, _OPEN)
    assert _read(root) == _round(1, _ROUND_1, 1)
    assert ui_test_rounds.fixes_started(root, _ROUND_1) is False


def test_a_round_with_one_of_two_findings_fixed_is_still_being_fixed(root: Path) -> None:
    _commit(root, _ROUND_1, _HALF_FIXED)
    assert _read(root) == _round(1, _ROUND_1, 1)
    assert ui_test_rounds.fixes_started(root, _ROUND_1) is True


def test_a_tick_no_commit_holds_neither_ends_nor_starts_the_fixes(root: Path) -> None:
    _commit(root, _ROUND_1, _OPEN)
    _plant(root, _ROUND_1, _FIXED)
    assert _read(root) == _round(1, _ROUND_1, 1)
    assert ui_test_rounds.fixes_started(root, _ROUND_1) is False


def test_a_failed_round_whose_findings_are_fixed_opens_the_next(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    assert _read(root) == _round(1, None, 2)


def test_two_fixed_rounds_open_the_third_which_then_fails(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    _commit(root, _ROUND_2, _FIXED)
    assert _read(root) == _round(2, None, 3)
    _commit(root, _ROUND_3, _OPEN)
    assert _read(root) == _round(3, _ROUND_3, 3)


def test_a_round_after_a_gap_is_not_counted(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    _commit(root, _ROUND_3, _OPEN)
    assert _read(root) == _round(1, None, 2)


def test_older_failed_rounds_are_not_a_review_rounds_own(root: Path) -> None:
    _commit_ledger(root, "engine: task")
    _commit(root, _ROUND_1, _FIXED)
    _commit_ledger(root, "engine: user_review, round 1")
    _commit(root, _ROUND_2, _FIXED)
    _commit_ledger(root, "engine: user_review, round 2")
    assert _read_own(root, 2) == _own(0, 0, None, 3)
    assert _failed_own(root, 2) == ()

    _commit(root, _ROUND_3, _OPEN)
    _commit_ledger(root, "engine: user_review, round 2", "x")
    assert _read_own(root, 2) == _own(1, 3, _ROUND_3, 3)
    assert _failed_own(root, 2) == (3,)

    _commit(root, _ROUND_3, _FIXED)
    assert _read_own(root, 2) == _own(1, 3, None, 4)


def test_the_folder_of_an_older_last_round_that_passed_is_not_used_again(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    _commit(root, _ROUND_2_PASS, "PASS\n")
    _commit_ledger(root, "engine: user_review, round 1")
    assert _read_own(root, 1) == _own(0, 0, None, 3)


def test_an_older_list_with_an_open_finding_is_not_the_one_being_fixed(root: Path) -> None:
    _commit(root, _ROUND_1, _OPEN)
    _commit_ledger(root, "engine: user_review, round 1")
    assert _read_own(root, 1) == _own(0, 0, None, 2)


def test_an_own_round_with_committed_passes_and_no_list_goes_on(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    _commit(root, _PLAN, _HEADING + "1. [ ] **Test 1** — One\n2. [ ] **Test 2** — Two\n")
    _commit_ledger(root, "engine: user_review, round 1")
    _commit(root, _ROUND_2_PASS, "PASS\n")
    _plant(root, _PLAN, _HEADING + "1. [x] **Test 1** — One\n2. [ ] **Test 2** — Two\n")
    assert _read_own(root, 1) == ui_test_rounds.TestRound(
        open_tests=(2,), failed=0, last_failed=0, fixing=None, number=2
    )


def test_own_rounds_are_counted_across_a_gap(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    _commit_ledger(root, "engine: user_review, round 1")
    _commit(root, _ROUND_3, _FIXED)
    _commit(root, _ROUND_5, _OPEN)
    assert _read_own(root, 1) == _own(2, 5, _ROUND_5, 5)
    assert _failed_own(root, 1) == (3, 5)


def test_the_next_rounds_review_file_does_not_end_the_older_round(root: Path) -> None:
    _commit_ledger(root, "engine: user_review, round 1")
    _commit(root, _ROUND_1, _FIXED)
    _commit(root, "runs/user_reviews/feat_x_review_2.md", "# Review\n")
    _commit(root, _ROUND_2, _OPEN)
    assert _read_own(root, 1) == _own(2, 2, _ROUND_2, 2)


def test_a_folders_number_is_compared_as_a_number_and_only_as_the_harness_spells_it(
    root: Path,
) -> None:
    for suffix in ("_9", "_10", "_011", "_12b"):
        _commit(root, f"runs/qa_reviews/feat_x_qa_review{suffix}/qa_review_0_t1.md", "PASS\n")
    _commit_ledger(root, "engine: user_review, round 1")
    assert _read_own(root, 1) == _own(0, 0, None, 11)


def test_a_branch_whose_ledger_is_another_rounds_has_no_own_rounds(root: Path) -> None:
    _commit_ledger(root, "engine: user_review, round 1")
    _commit(root, _ROUND_1, _OPEN)
    _commit_ledger(root, "engine: user_review, round 2")
    with pytest.raises(RecordError) as caught:
        _read_own(root, 1)
    assert str(caught.value) == (
        f"{root}/runs/flow_progress/feat_x_progress.md: the ledger HEAD holds is not "
        "user-review round 1's"
    )
    assert _failed_own(root, 1) == ()


def test_the_merged_indices_are_listed_newest_round_first(root: Path) -> None:
    for suffix in ("", "_2", "_10"):
        _commit(root, f"runs/qa_reviews/feat_x_qa_review{suffix}/qa_review_0.md", _FIXED)
    assert ui_test_rounds.merged_indices(root, "runs", "feat_x") == (
        "runs/qa_reviews/feat_x_qa_review_10/qa_review_0.md",
        "runs/qa_reviews/feat_x_qa_review_2/qa_review_0.md",
        "runs/qa_reviews/feat_x_qa_review/qa_review_0.md",
    )


def test_a_folder_with_no_committed_merged_index_is_not_listed(root: Path) -> None:
    _commit(root, _ROUND_1, _FIXED)
    _commit(root, _ROUND_2_PASS, "PASS\n")
    _plant(root, _ROUND_3, _OPEN)
    assert ui_test_rounds.merged_indices(root, "runs", "feat_x") == (
        "runs/qa_reviews/feat_x_qa_review/qa_review_0.md",
    )


def test_a_folder_the_harness_does_not_spell_is_not_listed(root: Path) -> None:
    for suffix in ("_1", "_02", "_3"):
        _commit(root, f"runs/qa_reviews/feat_x_qa_review{suffix}/qa_review_0.md", _FIXED)
    assert ui_test_rounds.merged_indices(root, "runs", "feat_x") == (
        "runs/qa_reviews/feat_x_qa_review_3/qa_review_0.md",
    )


def test_a_branch_with_no_merged_index_lists_none(root: Path) -> None:
    assert ui_test_rounds.merged_indices(root, "runs", "feat_x") == ()


def test_fixes_have_not_started_on_an_index_head_does_not_hold(root: Path) -> None:
    assert ui_test_rounds.fixes_started(root, _ROUND_1) is False


def test_the_paths_carry_the_rounds_number_from_2_on() -> None:
    assert (
        ui_test_rounds.test_round_folder("runs", "feat_x", 1),
        ui_test_rounds.test_round_folder("runs", "feat_x", 2),
        ui_test_rounds.merged_index_path("runs", "feat_x", 1),
        ui_test_rounds.merged_index_path("runs", "feat_x", 2),
        ui_test_rounds.test_index_path("runs", "feat_x", 1, 4),
        ui_test_rounds.test_index_path("runs", "feat_x", 3, 12),
        ui_test_rounds.test_fix_reviews_folder("runs", "feat_x", 1),
        ui_test_rounds.test_fix_reviews_folder("runs", "feat_x", 2),
    ) == (
        "runs/qa_reviews/feat_x_qa_review",
        "runs/qa_reviews/feat_x_qa_review_2",
        "runs/qa_reviews/feat_x_qa_review/qa_review_0.md",
        "runs/qa_reviews/feat_x_qa_review_2/qa_review_0.md",
        "runs/qa_reviews/feat_x_qa_review/qa_review_0_t4.md",
        "runs/qa_reviews/feat_x_qa_review_3/qa_review_0_t12.md",
        "runs/qa_review_point_reviews/feat_x_qa_review/",
        "runs/qa_review_point_reviews/feat_x_qa_review_2/",
    )


@pytest.mark.parametrize(
    ("name", "owned"),
    [
        ("qa_review_0_t1.md", True),
        ("finding_t1_1.md", True),
        ("finding_t1_12.md", True),
        ("qa_review_0_t12.md", False),
        ("finding_t12_1.md", False),
        ("qa_review_0.md", False),
        ("finding_t1_.md", False),
        ("finding_t1_1.md.bak", False),
    ],
)
def test_test_1_owns_its_index_and_its_findings_alone(name: str, owned: bool) -> None:
    assert ui_test_rounds.is_test_file(name, 1) is owned


def test_a_plan_index_with_no_readiness_section_is_a_record_error(root: Path) -> None:
    path = _plant(root, _PLAN, "# Plan\n")
    with pytest.raises(RecordError) as caught:
        _read(root)
    assert str(caught.value) == f"{path}: no '## Phase 2 Readiness — Ordered Fix List' section"


def test_the_open_tests_of_a_missing_plan_index_are_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "plan.md"
    with pytest.raises(RecordError) as caught:
        ui_test_rounds.read_open_tests(path)
    assert str(caught.value) == f"the readiness index '{path}' does not exist"


def test_a_merged_index_with_no_readiness_section_is_a_record_error(root: Path) -> None:
    _commit(root, _ROUND_1, "# Review\n")
    message = f"{root / _ROUND_1}: no '## Phase 2 Readiness — Ordered Fix List' section"
    with pytest.raises(RecordError) as caught:
        _read(root)
    assert str(caught.value) == message
    with pytest.raises(RecordError) as caught:
        ui_test_rounds.fixes_started(root, _ROUND_1)
    assert str(caught.value) == message


@pytest.mark.parametrize("mark", [" ", "x"])
def test_a_test_whose_id_is_no_number_is_a_record_error(root: Path, mark: str) -> None:
    path = _plant(root, _PLAN, _HEADING + f"1. [{mark}] **Test 1.2** — Half\n")
    with pytest.raises(RecordError) as caught:
        _read(root)
    assert str(caught.value) == f"{path}: the id of 'Test 1.2' is not a number"
