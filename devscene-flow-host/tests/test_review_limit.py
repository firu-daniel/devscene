"""The rule this file exists to enforce: the limit line is `Review limit: <layer> — <review file
path>`, and `parse_review_limit` gives the layer, cut at the last ` — `, and the file's number from
the first line of that shape, or `None`.

Every expected value is a literal written from the task plan's rules, never taken from the output
of the code under test.
"""

import pytest

from devscene_flow_host.records.review_limit import parse_review_limit, review_limit_line


def test_the_line_names_the_layer_and_the_file() -> None:
    assert (
        review_limit_line("cli", "state/item_1/review_4.md")
        == "Review limit: cli — state/item_1/review_4.md"
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Review limit: cli — state/item_1/review_4.md", ("cli", 4)),
        ("Raised by: x\n\nReview limit: cli — a/review_12.md\r\n\nWhat now?\n", ("cli", 12)),
        ("Review limit: a — b — state/review_0.md\n", ("a — b", 0)),
        ("Review limit: cli — notes.md\nReview limit: general — review_3.md\n", ("general", 3)),
        ("Review limit: cli — a/review_1.md\nReview limit: cli — a/review_2.md\n", ("cli", 1)),
    ],
)
def test_the_layer_and_number_are_read_back(text: str, expected: tuple[str, int]) -> None:
    assert parse_review_limit(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "What now?\n",
        "see Review limit: cli — a/review_1.md\n",
        "Review limit: cli a/review_1.md\n",
        "Review limit:  — a/review_1.md\n",
        "Review limit: cli — a/review_x.md\n",
        "Review limit: cli — a/review_1.md is the latest\n",
    ],
)
def test_a_text_with_no_such_line_is_none(text: str) -> None:
    assert parse_review_limit(text) is None
