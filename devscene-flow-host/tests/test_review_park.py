"""The rule this file exists to enforce: `pending_review_answers` returns, ascending by `<n>`, every
complete pair — a `question_<n>.md` with its `answer_<n>.md` in the same directory, at the top level
of `<state_dir>/clarifications/<branch>/` or under its `answered/` archive — whose question file has
the line `Review park: <index path>`, less every pair whose `answer_<n>.md` file name ends a path on
a `Park answer consumed: ` line of the index's committed version, matched by name and never by
path. A working-copy consumed line excludes nothing, and so does a missing committed index. A
question file that is not UTF-8 raises `RecordError` reading `<root>/<rel>: not UTF-8 text`.
`pairs_naming_index` returns, ascending by `<n>`, one pair per complete pair whose question file
contains the index path, at the top level or under `answered/`, its answer the question's sibling;
a missing directory yields `()`.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- A non-zero git exit reading the committed index: `committed_text`'s, asserted in
  `tests/test_git_tracked.py`.
- `pairs_naming_index`'s `RecordError` for a question path not named `question_<n>.md`:
  `pairs_naming` yields only such names, so no planted tree reaches it.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.review_park import (
    ReviewParkPair,
    consumed_answer_names,
    pairs_naming_index,
    pending_review_answers,
)
from round_fixtures import commit, git

_STATE = "harness-runs"
_BRANCH = "feat_x"
_REL = "harness-runs/clarifications/feat_x"
_INDEX = "harness-runs/reviews/feat_x/review_index.md"
_OTHER_INDEX = "harness-runs/reviews/feat_x/other_index.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> None:
    git(root, "init", "-q", "-b", "feat_x")
    (root / "README.md").write_text("r\n", encoding="utf-8")
    commit(root, [root / "README.md"], "one")


def _plant(root: Path, rel: str, data: bytes) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _pair(root: Path, folder: str, n: int, index: str = _INDEX) -> None:
    _plant(root, f"{folder}/question_{n}.md", f"# Q\r\nReview park: {index}\r\nbody\n".encode())
    _plant(root, f"{folder}/answer_{n}.md", b"yes\n")


def _commit_index(root: Path, text: str) -> None:
    path = _plant(root, _INDEX, text.encode())
    commit(root, [path], "index")


def test_a_top_level_and_an_answered_pair_naming_the_index_are_both_pending(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _pair(tmp_path, _REL, 1)
    _pair(tmp_path, f"{_REL}/answered", 2)
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == (
        ReviewParkPair(1, f"{_REL}/question_1.md", f"{_REL}/answer_1.md"),
        ReviewParkPair(2, f"{_REL}/answered/question_2.md", f"{_REL}/answered/answer_2.md"),
    )


def test_a_question_naming_another_index_is_excluded(tmp_path: Path) -> None:
    _repo(tmp_path)
    _pair(tmp_path, _REL, 1, _OTHER_INDEX)
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == ()


def test_a_question_with_no_answer_is_excluded(tmp_path: Path) -> None:
    _repo(tmp_path)
    _plant(tmp_path, f"{_REL}/question_1.md", f"Review park: {_INDEX}\n".encode())
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == ()


def test_an_answer_named_on_the_committed_consumed_line_under_another_directory_is_excluded(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _pair(tmp_path, f"{_REL}/answered", 1)
    _pair(tmp_path, _REL, 2)
    _commit_index(
        tmp_path, f"## Review\nPark answer consumed: {_REL}/answer_1.md, elsewhere/answer_9.md\n"
    )
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == (
        ReviewParkPair(2, f"{_REL}/question_2.md", f"{_REL}/answer_2.md"),
    )


def test_a_consumed_line_only_in_the_working_copy_excludes_nothing(tmp_path: Path) -> None:
    _repo(tmp_path)
    _pair(tmp_path, _REL, 1)
    _commit_index(tmp_path, "## Review\n")
    _plant(tmp_path, _INDEX, f"## Review\nPark answer consumed: {_REL}/answer_1.md\n".encode())
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == (
        ReviewParkPair(1, f"{_REL}/question_1.md", f"{_REL}/answer_1.md"),
    )


def test_no_committed_index_excludes_nothing(tmp_path: Path) -> None:
    _repo(tmp_path)
    _pair(tmp_path, _REL, 1)
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == (
        ReviewParkPair(1, f"{_REL}/question_1.md", f"{_REL}/answer_1.md"),
    )


def test_pairs_come_in_ascending_numeric_order(tmp_path: Path) -> None:
    _repo(tmp_path)
    _pair(tmp_path, _REL, 10)
    _pair(tmp_path, f"{_REL}/answered", 9)
    _pair(tmp_path, _REL, 2)
    assert pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX) == (
        ReviewParkPair(2, f"{_REL}/question_2.md", f"{_REL}/answer_2.md"),
        ReviewParkPair(9, f"{_REL}/answered/question_9.md", f"{_REL}/answered/answer_9.md"),
        ReviewParkPair(10, f"{_REL}/question_10.md", f"{_REL}/answer_10.md"),
    )


def test_consumed_names_are_the_basenames_of_every_item_on_every_consumed_line() -> None:
    text = (
        "Park answer consumed: a/answer_1.md ,answer_2.md\r\n"
        "x\n"
        "Park answer consumed: b/answer_3.md\n"
    )
    assert consumed_answer_names(text) == frozenset({"answer_1.md", "answer_2.md", "answer_3.md"})
    assert consumed_answer_names(None) == frozenset()


def test_a_question_file_that_is_not_utf8_is_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    _plant(tmp_path, f"{_REL}/question_1.md", b"\xff\xfe")
    _plant(tmp_path, f"{_REL}/answer_1.md", b"yes\n")
    with pytest.raises(RecordError) as raised:
        pending_review_answers(tmp_path, _STATE, _BRANCH, _INDEX)
    assert str(raised.value) == f"{tmp_path / f'{_REL}/question_1.md'}: not UTF-8 text"


_FIX_INDEX = "harness-runs/test_fix_plans/feat_x_task_round_1.md"


def _naming_pair(root: Path, folder: str, n: int) -> None:
    question = f"Raised by: Phase G gates\n\n{_FIX_INDEX}\n"
    _plant(root, f"{folder}/question_{n}.md", question.encode())
    _plant(root, f"{folder}/answer_{n}.md", b"Ship it.\n")


def test_pairs_naming_index_reads_a_top_level_pair(tmp_path: Path) -> None:
    _naming_pair(tmp_path, _REL, 1)
    assert pairs_naming_index(tmp_path, _STATE, _BRANCH, _FIX_INDEX) == (
        ReviewParkPair(
            1,
            "harness-runs/clarifications/feat_x/question_1.md",
            "harness-runs/clarifications/feat_x/answer_1.md",
        ),
    )


def test_pairs_naming_index_reads_an_answered_pair(tmp_path: Path) -> None:
    _naming_pair(tmp_path, f"{_REL}/answered", 4)
    assert pairs_naming_index(tmp_path, _STATE, _BRANCH, _FIX_INDEX) == (
        ReviewParkPair(
            4,
            "harness-runs/clarifications/feat_x/answered/question_4.md",
            "harness-runs/clarifications/feat_x/answered/answer_4.md",
        ),
    )


def test_pairs_naming_index_returns_pairs_in_ascending_numeric_order(tmp_path: Path) -> None:
    _naming_pair(tmp_path, _REL, 10)
    _naming_pair(tmp_path, _REL, 2)
    assert pairs_naming_index(tmp_path, _STATE, _BRANCH, _FIX_INDEX) == (
        ReviewParkPair(
            2,
            "harness-runs/clarifications/feat_x/question_2.md",
            "harness-runs/clarifications/feat_x/answer_2.md",
        ),
        ReviewParkPair(
            10,
            "harness-runs/clarifications/feat_x/question_10.md",
            "harness-runs/clarifications/feat_x/answer_10.md",
        ),
    )


def test_pairs_naming_index_leaves_out_a_question_with_no_answer(tmp_path: Path) -> None:
    _plant(tmp_path, f"{_REL}/question_1.md", f"{_FIX_INDEX}\n".encode())
    assert pairs_naming_index(tmp_path, _STATE, _BRANCH, _FIX_INDEX) == ()


def test_pairs_naming_index_with_no_directory_is_empty(tmp_path: Path) -> None:
    assert pairs_naming_index(tmp_path, _STATE, _BRANCH, _FIX_INDEX) == ()
