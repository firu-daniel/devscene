"""The rule this file exists to enforce: `read_answered_pairs` returns a branch's top-level
answered clarification pairs as `hr_top_level_answered_pairs` selects and orders them, each with the
`Raised by: ` origin `pd_raised_by` reads off its question, and never opens an answer file;
`read_archived_pairs` returns the pairs under `answered/` in the same way;
`read_open_questions` returns the top-level questions with no answer, in numeric order, each with
the same origin; `read_pair_text` returns one pair file's text unchanged; `max_question_index`
returns the highest question number at the top level and under `answered/` together, as
`hr_max_question_index` reads it; `pairs_naming` returns, sorted, the repo-relative path of every
top-level and archived question naming a string whose answer sits beside it, as the
`<park_answer_lookup>` row's `grep -rlF` selects them; `read_question_files` returns every question
at the top level and under `answered/` together, in numeric order, each with the answer beside it,
and keeps bytes that are not UTF-8; `read_screened_files` returns the files one screen park names,
each taken only with its hash line right after it, as `prompt-injection-screen.sh` →
`pis_park_pairs` takes them. In the other readers each unreadable shape raises `RecordError`
with one exact line.

Every case plants files under `tmp_path`. Every expected value is written from the task plan's
rules, never taken from the reader's output.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant one
  under `tmp_path`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    OpenQuestion,
    QuestionFile,
    max_question_index,
    pairs_naming,
    read_answered_pairs,
    read_archived_pairs,
    read_open_questions,
    read_pair_text,
    read_question_files,
    read_screened_files,
)
from devscene_flow_host.records.errors import RecordError

_STATE = "harness-runs"
_BRANCH = "feat_x"
_REL = "harness-runs/clarifications/feat_x"


def _plant(repo_root: Path, name: str, data: bytes) -> Path:
    path = repo_root / _REL / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _pair(index: int, raised_by: str | None) -> AnsweredPair:
    return AnsweredPair(
        index=index,
        question=f"{_REL}/question_{index}.md",
        answer=f"{_REL}/answer_{index}.md",
        raised_by=raised_by,
    )


def test_pairs_come_in_numeric_order_not_lexical(tmp_path: Path) -> None:
    for n in ("10", "2"):
        _plant(tmp_path, f"question_{n}.md", f"Raised by: Phase {n}\n\n## Question\n".encode())
        _plant(tmp_path, f"answer_{n}.md", b"yes\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == (
        _pair(2, "Phase 2"),
        _pair(10, "Phase 10"),
    )


def test_a_question_with_no_answer_is_left_out(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"Raised by: Phase A\n")
    _plant(tmp_path, "question_3.md", b"Raised by: Phase B\n")
    _plant(tmp_path, "answer_3.md", b"yes\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == (_pair(3, "Phase B"),)


def test_a_question_whose_number_is_not_all_digits_is_left_out(tmp_path: Path) -> None:
    _plant(tmp_path, "question_x.md", b"Raised by: Phase A\n")
    _plant(tmp_path, "answer_x.md", b"yes\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == ()


def test_a_pair_under_answered_is_left_out(tmp_path: Path) -> None:
    _plant(tmp_path, "answered/question_1.md", b"Raised by: Phase A\n")
    _plant(tmp_path, "answered/answer_1.md", b"yes\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == ()


def test_a_raised_by_line_after_the_first_heading_gives_none(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"# Q\n\n## Question\n\nRaised by: Phase A\n")
    _plant(tmp_path, "answer_1.md", b"yes\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == (_pair(1, None),)


def test_a_crlf_question_has_its_trailing_cr_stripped(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"# Q\r\nRaised by: Phase G\r\n\r\n## Question\r\n")
    _plant(tmp_path, "answer_1.md", b"yes\r\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == (_pair(1, "Phase G"),)


def test_a_missing_directory_gives_no_pairs(tmp_path: Path) -> None:
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == ()


def test_a_question_that_is_not_utf8_raises(tmp_path: Path) -> None:
    question = _plant(tmp_path, "question_1.md", b"Raised by: \xff\xfe\n")
    _plant(tmp_path, "answer_1.md", b"yes\n")
    with pytest.raises(RecordError) as caught:
        read_answered_pairs(tmp_path, _STATE, _BRANCH)
    assert str(caught.value) == f"{question}: not UTF-8 text"


def test_an_answer_with_unreadable_bytes_still_yields_its_pair(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"Raised by: Phase G\n")
    _plant(tmp_path, "answer_1.md", b"\xff\xfe\xfd\n")
    assert read_answered_pairs(tmp_path, _STATE, _BRANCH) == (_pair(1, "Phase G"),)


def test_archived_pairs_are_the_answered_ones_under_answered_in_numeric_order(
    tmp_path: Path,
) -> None:
    for n in ("10", "2"):
        _plant(tmp_path, f"answered/question_{n}.md", f"Raised by: Phase {n}\n".encode())
        _plant(tmp_path, f"answered/answer_{n}.md", b"\xff\n")
    _plant(tmp_path, "answered/question_3.md", b"Raised by: Phase A\n")
    _plant(tmp_path, "question_4.md", b"Raised by: Phase B\n")
    _plant(tmp_path, "answer_4.md", b"yes\n")
    assert read_archived_pairs(tmp_path, _STATE, _BRANCH) == (
        AnsweredPair(
            index=2,
            question="harness-runs/clarifications/feat_x/answered/question_2.md",
            answer="harness-runs/clarifications/feat_x/answered/answer_2.md",
            raised_by="Phase 2",
        ),
        AnsweredPair(
            index=10,
            question="harness-runs/clarifications/feat_x/answered/question_10.md",
            answer="harness-runs/clarifications/feat_x/answered/answer_10.md",
            raised_by="Phase 10",
        ),
    )


def test_a_branch_with_no_archive_gives_no_archived_pairs(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"Raised by: Phase A\n")
    _plant(tmp_path, "answer_1.md", b"yes\n")
    assert read_archived_pairs(tmp_path, _STATE, _BRANCH) == ()


def test_an_archived_question_that_is_not_utf8_raises(tmp_path: Path) -> None:
    question = _plant(tmp_path, "answered/question_1.md", b"Raised by: \xff\xfe\n")
    _plant(tmp_path, "answered/answer_1.md", b"yes\n")
    with pytest.raises(RecordError) as caught:
        read_archived_pairs(tmp_path, _STATE, _BRANCH)
    assert str(caught.value) == f"{question}: not UTF-8 text"


def _open(index: int, raised_by: str | None) -> OpenQuestion:
    return OpenQuestion(index=index, question=f"{_REL}/question_{index}.md", raised_by=raised_by)


def test_open_questions_are_the_unanswered_ones_in_numeric_order(tmp_path: Path) -> None:
    for n in ("10", "2", "5"):
        _plant(tmp_path, f"question_{n}.md", f"Raised by: Phase {n}\n\n## Question\n".encode())
    _plant(tmp_path, "answer_5.md", b"yes\n")
    _plant(tmp_path, "question_3.md", b"Raised by: setup.preflight\n")
    _plant(tmp_path, "answer_3.md", b"no\n")
    assert read_open_questions(tmp_path, _STATE, _BRANCH) == (
        _open(2, "Phase 2"),
        _open(10, "Phase 10"),
    )


def test_an_open_question_with_no_raised_by_line_gives_none(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"# Q\n\n## Question\n")
    assert read_open_questions(tmp_path, _STATE, _BRANCH) == (_open(1, None),)


def test_an_open_question_under_answered_is_left_out(tmp_path: Path) -> None:
    _plant(tmp_path, "answered/question_1.md", b"Raised by: Phase A\n")
    assert read_open_questions(tmp_path, _STATE, _BRANCH) == ()


def test_a_missing_directory_gives_no_open_questions(tmp_path: Path) -> None:
    assert read_open_questions(tmp_path, _STATE, _BRANCH) == ()


def test_max_question_index_with_no_directory_is_zero(tmp_path: Path) -> None:
    assert max_question_index(tmp_path, _STATE, _BRANCH) == 0


def test_max_question_index_is_the_highest_number(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"q\n")
    _plant(tmp_path, "question_3.md", b"q\n")
    assert max_question_index(tmp_path, _STATE, _BRANCH) == 3


def test_max_question_index_counts_a_question_under_answered(tmp_path: Path) -> None:
    _plant(tmp_path, "question_3.md", b"q\n")
    _plant(tmp_path, "answered/question_9.md", b"q\n")
    assert max_question_index(tmp_path, _STATE, _BRANCH) == 9


def test_max_question_index_ignores_a_name_that_does_not_match(tmp_path: Path) -> None:
    _plant(tmp_path, "question_2.md", b"q\n")
    _plant(tmp_path, "question_x.md", b"q\n")
    _plant(tmp_path, "answer_7.md", b"a\n")
    _plant(tmp_path, "question_8.md.bak", b"q\n")
    assert max_question_index(tmp_path, _STATE, _BRANCH) == 2


def test_max_question_index_reads_a_zero_padded_number_base_10(tmp_path: Path) -> None:
    _plant(tmp_path, "question_010.md", b"q\n")
    assert max_question_index(tmp_path, _STATE, _BRANCH) == 10


_INDEX = "harness-runs/test_fix_plans/feat_x_task_round_1.md"


def test_pairs_naming_finds_a_top_level_pair(tmp_path: Path) -> None:
    _plant(tmp_path, "question_2.md", f"Raised by: Phase G gates\n\n{_INDEX}\n".encode())
    _plant(tmp_path, "answer_2.md", b"yes\n")
    assert pairs_naming(tmp_path, _STATE, _BRANCH, _INDEX) == (
        "harness-runs/clarifications/feat_x/question_2.md",
    )


def test_pairs_naming_finds_an_archived_pair(tmp_path: Path) -> None:
    _plant(tmp_path, "answered/question_1.md", f"{_INDEX}\n".encode())
    _plant(tmp_path, "answered/answer_1.md", b"yes\n")
    _plant(tmp_path, "question_3.md", f"{_INDEX}\n".encode())
    _plant(tmp_path, "answer_3.md", b"yes\n")
    assert pairs_naming(tmp_path, _STATE, _BRANCH, _INDEX) == (
        "harness-runs/clarifications/feat_x/answered/question_1.md",
        "harness-runs/clarifications/feat_x/question_3.md",
    )


def test_pairs_naming_leaves_out_a_question_with_no_answer(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", f"{_INDEX}\n".encode())
    _plant(tmp_path, "answered/answer_1.md", b"yes\n")
    assert pairs_naming(tmp_path, _STATE, _BRANCH, _INDEX) == ()


def test_pairs_naming_leaves_out_a_question_not_naming_the_text(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"harness-runs/test_fix_plans/feat_x_task_round_2.md\n")
    _plant(tmp_path, "answer_1.md", f"{_INDEX}\n".encode())
    assert pairs_naming(tmp_path, _STATE, _BRANCH, _INDEX) == ()


def test_pairs_naming_with_no_directory_is_empty(tmp_path: Path) -> None:
    assert pairs_naming(tmp_path, _STATE, _BRANCH, _INDEX) == ()


def test_question_files_come_in_numeric_order_across_both_directories(tmp_path: Path) -> None:
    _plant(tmp_path, "question_10.md", b"q\n")
    _plant(tmp_path, "answered/question_9.md", b"q\n")
    _plant(tmp_path, "question_2.md", b"q\n")
    _plant(tmp_path, "answered/question_1.md", b"q\n")
    files = read_question_files(tmp_path, _STATE, _BRANCH)
    assert [(file.index, file.question) for file in files] == [
        (1, "harness-runs/clarifications/feat_x/answered/question_1.md"),
        (2, "harness-runs/clarifications/feat_x/question_2.md"),
        (9, "harness-runs/clarifications/feat_x/answered/question_9.md"),
        (10, "harness-runs/clarifications/feat_x/question_10.md"),
    ]


def test_question_files_reads_a_top_level_pair(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"Raised by: Phase G\r\n\r\n## Question\r\n")
    _plant(tmp_path, "answer_1.md", b"yes\r\n")
    assert read_question_files(tmp_path, _STATE, _BRANCH) == (
        QuestionFile(
            index=1,
            question="harness-runs/clarifications/feat_x/question_1.md",
            answer="harness-runs/clarifications/feat_x/answer_1.md",
            text="Raised by: Phase G\r\n\r\n## Question\r\n",
            answer_text="yes\r\n",
            raised_by="Phase G",
        ),
    )


def test_question_files_reads_an_archived_pair(tmp_path: Path) -> None:
    _plant(tmp_path, "answered/question_1.md", b"Raised by: Phase A\n")
    _plant(tmp_path, "answered/answer_1.md", b"no\n")
    assert read_question_files(tmp_path, _STATE, _BRANCH) == (
        QuestionFile(
            index=1,
            question="harness-runs/clarifications/feat_x/answered/question_1.md",
            answer="harness-runs/clarifications/feat_x/answered/answer_1.md",
            text="Raised by: Phase A\n",
            answer_text="no\n",
            raised_by="Phase A",
        ),
    )


def test_question_files_gives_none_for_an_archived_question_with_no_answer(tmp_path: Path) -> None:
    _plant(tmp_path, "answered/question_1.md", b"# Q\n")
    _plant(tmp_path, "answer_1.md", b"not beside its question\n")
    assert read_question_files(tmp_path, _STATE, _BRANCH) == (
        QuestionFile(
            index=1,
            question="harness-runs/clarifications/feat_x/answered/question_1.md",
            answer=None,
            text="# Q\n",
            answer_text=None,
            raised_by=None,
        ),
    )


def test_question_files_does_not_count_a_directory_as_an_answer(tmp_path: Path) -> None:
    question = _plant(tmp_path, "question_1.md", b"# Q\n")
    (question.parent / "answer_1.md").mkdir()
    (file,) = read_question_files(tmp_path, _STATE, _BRANCH)
    assert (file.answer, file.answer_text) == (None, None)


def test_question_files_keeps_bytes_that_are_not_utf8(tmp_path: Path) -> None:
    _plant(tmp_path, "question_1.md", b"Raised by: Phase G\n\xfe\n")
    _plant(tmp_path, "answer_1.md", b"caf\xe9 \xc3\xa9\n")
    (file,) = read_question_files(tmp_path, _STATE, _BRANCH)
    assert file.raised_by == "Phase G"
    assert file.text.encode("utf-8", "surrogateescape") == b"Raised by: Phase G\n\xfe\n"
    assert file.answer_text is not None
    assert file.answer_text.encode("utf-8", "surrogateescape") == b"caf\xe9 \xc3\xa9\n"


def test_question_files_takes_the_top_level_file_of_an_index_in_both_places(
    tmp_path: Path,
) -> None:
    _plant(tmp_path, "question_1.md", b"top\n")
    _plant(tmp_path, "answered/question_1.md", b"archived\n")
    _plant(tmp_path, "answered/answer_1.md", b"yes\n")
    (file,) = read_question_files(tmp_path, _STATE, _BRANCH)
    assert (file.text, file.answer) == ("top\n", None)


def test_question_files_leaves_out_a_name_that_is_not_all_digits(tmp_path: Path) -> None:
    _plant(tmp_path, "question_x.md", b"q\n")
    _plant(tmp_path, "answered/question_1a.md", b"q\n")
    assert read_question_files(tmp_path, _STATE, _BRANCH) == ()


def test_question_files_with_no_directory_is_empty(tmp_path: Path) -> None:
    assert read_question_files(tmp_path, _STATE, _BRANCH) == ()


_HASH = "sha256: `" + "0a" * 32 + "`\n"
_PARK = "# Unsafe\n\nRaised by: prompt-injection-reviewer (prompt-injection screen)\n"


@pytest.mark.parametrize(
    ("body", "files"),
    [
        ("Screened file: `state/a.md`\n" + _HASH, ("state/a.md",)),
        (
            f"Screened file: `state/b.md`\n{_HASH}Screened file: `state/a.md`\n{_HASH}\n## Q1\n",
            ("state/b.md", "state/a.md"),
        ),
        ("\n## Q1 — Review the file\n", ()),
        ("Screened file: `state/a.md`\n", ()),
        ("Screened file: `state/a.md`\n\n" + _HASH, ()),
        (f"Screened file: `state/a.md`\nScreened file: `state/b.md`\n{_HASH}", ("state/b.md",)),
        ("Screened file: `state/a.md`\nsha256: `0a0a`\n", ()),
        ("Screened file: `state/a.md`\n" + _HASH.replace("0a", "0A"), ()),
        ("Screened file: ``\n" + _HASH, ()),
        ("  Screened file: `state/a.md`\n" + _HASH, ()),
    ],
    ids=[
        "one-file",
        "several-in-file-order",
        "none",
        "no-hash-line",
        "a-blank-line-between",
        "only-the-line-right-before-the-hash",
        "a-short-hash",
        "an-upper-case-hash",
        "an-empty-path",
        "an-indented-line",
    ],
)
def test_the_files_a_screen_park_names(tmp_path: Path, body: str, files: tuple[str, ...]) -> None:
    _plant(tmp_path, "question_1.md", (_PARK + body).encode())
    assert read_screened_files(tmp_path, f"{_REL}/question_1.md") == files


def test_an_absent_question_names_no_screened_file(tmp_path: Path) -> None:
    assert read_screened_files(tmp_path, f"{_REL}/question_1.md") == ()


def test_a_park_that_is_not_utf8_raises(tmp_path: Path) -> None:
    question = _plant(tmp_path, "question_1.md", b"\xff\n")
    with pytest.raises(RecordError) as caught:
        read_screened_files(tmp_path, f"{_REL}/question_1.md")
    assert str(caught.value) == f"{question}: not UTF-8 text"


def test_read_pair_text_returns_the_file_text_unchanged(tmp_path: Path) -> None:
    _plant(tmp_path, "answer_1.md", b"Use the second option.\r\n\nThanks\n")
    assert read_pair_text(tmp_path, f"{_REL}/answer_1.md") == "Use the second option.\r\n\nThanks\n"


def test_read_pair_text_on_a_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as caught:
        read_pair_text(tmp_path, f"{_REL}/answer_9.md")
    assert str(caught.value) == (
        "the clarification file 'harness-runs/clarifications/feat_x/answer_9.md' cannot be read"
    )


def test_read_pair_text_on_a_non_utf8_file_raises(tmp_path: Path) -> None:
    answer = _plant(tmp_path, "answer_1.md", b"\xff\n")
    with pytest.raises(RecordError) as caught:
        read_pair_text(tmp_path, f"{_REL}/answer_1.md")
    assert str(caught.value) == f"{answer}: not UTF-8 text"
