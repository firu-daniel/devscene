"""The rule this file exists to enforce: `blocked_problem` is the heading text of a blocked test's
observation, with its user-review round when it has one; `blocked_list` is the end of a merged
index's `## Context` line, empty for no blocked test; and `listed_causes` gives back the causes of
such a line by test number, from the `## Context` section alone, without a test whose cause is
empty.

Every expected value is a literal written from the task plan's rules, never taken from the output
of the code under test.

Deliberately not covered:
- A cause that itself holds `; Test <digits> — `, which the module documents as read as two.
- That the two `host` writers use these functions: `test_test_findings.py` and
  `test_test_observations_host.py` assert the bytes they write.
"""

import pytest

from devscene_flow_host.records.blocked_tests import (
    blocked_list,
    blocked_problem,
    listed_causes,
)

_COUNTS = "Interactive-test round 2: 2 passed, 1 failed, 2 blocked."


def _index(context_end: str, finding: str = "The list is empty") -> str:
    return f"""\
## Context

**Branch:** `feat_x`. **Date:** 2026-03-04. {_COUNTS}{context_end}

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — {finding} _(layer: general)_

## Must Fix

### 1. {finding}
→ [finding_1.md](feat_x_2/ui_test_4/finding_1.md)
"""


def test_the_heading_of_a_task_run_names_the_test_alone() -> None:
    assert blocked_problem(5, None) == "UI test 5 was blocked"


def test_the_heading_of_a_review_round_names_the_round() -> None:
    assert blocked_problem(5, 2) == "UI test 5 was blocked in user-review round 2"


@pytest.mark.parametrize(
    ("causes", "expected"),
    [
        ([], ""),
        ([(5, "No account.")], " Blocked: Test 5 — No account."),
        ([(5, "a"), (6, "b")], " Blocked: Test 5 — a; Test 6 — b"),
    ],
)
def test_the_list_names_each_test_with_its_cause(
    causes: list[tuple[int, str]], expected: str
) -> None:
    assert blocked_list(causes) == expected


def test_a_whole_merged_index_gives_back_both_causes() -> None:
    text = _index(" Blocked: Test 5 — No account.; Test 16 — The server is down")
    assert listed_causes(text) == {5: "No account.", 16: "The server is down"}


@pytest.mark.parametrize(
    "causes",
    [
        {5: "a", 6: "b"},
        {5: "No account; none is free — ask; Test it later", 6: "b — c; d"},
        {5: "It was blocked. Blocked: by the login", 6: "b"},
    ],
)
def test_a_line_ending_in_the_list_gives_the_causes_it_was_built_from(
    causes: dict[int, str],
) -> None:
    assert listed_causes(_index(blocked_list(list(causes.items())))) == causes


@pytest.mark.parametrize(
    "context_end",
    [" Blocked: Test 5 — ; Test 6 — b", " Blocked: Test 6 — b; Test 7 — "],
)
def test_a_test_with_an_empty_cause_is_left_out(context_end: str) -> None:
    assert listed_causes(_index(context_end)) == {6: "b"}


def test_a_list_outside_the_context_section_is_not_read() -> None:
    finding = "It says 1 blocked. Blocked: Test 9 — not a cause"
    assert listed_causes(_index(" Blocked: Test 5 — a", finding)) == {5: "a"}
    assert listed_causes(_index("", finding)) == {}


def test_an_index_with_no_blocked_test_has_no_cause() -> None:
    assert listed_causes(_index("")) == {}


def test_a_text_with_no_context_section_has_no_cause() -> None:
    assert listed_causes(f"{_COUNTS} Blocked: Test 5 — a\n") == {}
