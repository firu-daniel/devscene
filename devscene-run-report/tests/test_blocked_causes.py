"""The rule this file exists to enforce: `read_blocked_tests` gives each blocked test the cause a
file at `HEAD` records, from the first place that has one — the run's own merged indices, the
observations' entry of the run, then, for a user-review round, the branch's other merged indices,
the earlier rounds' entries, newest first, and the task run's entry; a file that cannot be read is
named only when no place has the cause; and no cause anywhere is `None`.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- The forms a merged index's list may take, which `devscene-flow-host`'s
  `tests/test_blocked_tests.py` covers.
"""

import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest

from devscene_run_report.records.blocked_causes import BlockedTest, read_blocked_tests
from devscene_run_report.records.phase_ledger import Unreadable
from repo_fixtures import git

_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_FIRST: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
_SECOND: Final = "state/qa_reviews/feat_x_qa_review_2/qa_review_0.md"
_TASK_HEADING: Final = "UI test 5 was blocked"
_ROUND_HEADING: Final = "UI test 5 was blocked in user-review round 2"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _index(listed: str) -> str:
    return (
        "# QA\n\n## Context\n\n**Branch:** `feat_x`. **Date:** 2026-12-15. Interactive-test round "
        f"1: 0 passed, 1 failed, 1 blocked. Blocked: {listed}\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Finding 1** — t\n"
    )


def _entry(problem: str, evidence: str) -> str:
    return (
        f"## {problem}\n- **category:** tooling-gap\n- **evidence:** {evidence}\n"
        "- **cost this run:** one test without a verdict\n\n"
    )


def _repo(root: Path, files: Mapping[str, str | bytes]) -> None:
    git(root, "init", "-q", "-b", "feat_x")
    for rel, content in {"base.md": "base\n", **files}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    git(root, "add", "--all")
    git(root, "commit", "-q", "-m", "chore: artifacts")


def _cause(
    root: Path,
    own: Sequence[str] = (),
    others: Sequence[str] = (),
    review_round: int | None = None,
) -> str | Unreadable | None:
    (blocked,) = read_blocked_tests(
        root,
        "state",
        "feat_x",
        (5,),
        own_indices=own,
        other_indices=others,
        review_round=review_round,
    )
    assert blocked.test == 5
    return blocked.cause


def test_a_merged_index_wins_over_the_observations(tmp_path: Path) -> None:
    _repo(
        tmp_path,
        {
            _FIRST: _index("Test 5 — no test account is configured"),
            _OBSERVATIONS: _entry(_TASK_HEADING, "observed"),
        },
    )
    assert _cause(tmp_path, [_FIRST]) == "no test account is configured"


def test_the_newest_merged_index_wins(tmp_path: Path) -> None:
    _repo(tmp_path, {_FIRST: _index("Test 5 — older"), _SECOND: _index("Test 5 — newer")})
    assert _cause(tmp_path, [_SECOND, _FIRST]) == "newer"


def test_an_index_that_does_not_name_the_test_is_passed_over(tmp_path: Path) -> None:
    _repo(tmp_path, {_FIRST: _index("Test 5 — older"), _SECOND: _index("Test 50 — another")})
    assert _cause(tmp_path, [_SECOND, _FIRST]) == "older"


def test_the_observations_give_the_cause_no_index_has(tmp_path: Path) -> None:
    _repo(
        tmp_path,
        {
            _FIRST: _index("Test 4 — another"),
            _OBSERVATIONS: _entry(_TASK_HEADING, "observed") + _entry("Other", "not this"),
        },
    )
    assert _cause(tmp_path, [_FIRST]) == "observed"


def test_the_later_of_two_entries_with_the_same_heading_wins(tmp_path: Path) -> None:
    _repo(
        tmp_path,
        {_OBSERVATIONS: _entry(_TASK_HEADING, "first") + _entry(_TASK_HEADING, "second")},
    )
    assert _cause(tmp_path) == "second"


def test_no_place_with_a_cause_is_none(tmp_path: Path) -> None:
    _repo(tmp_path, {_OBSERVATIONS: _entry("UI test 50 was blocked", "another")})
    assert _cause(tmp_path, [_FIRST]) is None


@pytest.mark.parametrize(
    "entry",
    [
        _entry(_TASK_HEADING, "  "),
        f"## {_TASK_HEADING}\n\n" + _entry("Other", "not this"),
        f"## {_TASK_HEADING}\n",
    ],
)
def test_an_entry_with_no_evidence_is_no_cause(tmp_path: Path, entry: str) -> None:
    _repo(tmp_path, {_OBSERVATIONS: entry})
    assert _cause(tmp_path) is None


def test_a_task_run_does_not_take_a_rounds_entry(tmp_path: Path) -> None:
    _repo(tmp_path, {_OBSERVATIONS: _entry(_ROUND_HEADING, "the round's")})
    assert _cause(tmp_path) is None


def test_a_rounds_own_entry_wins_over_the_rest_of_the_branch(tmp_path: Path) -> None:
    _repo(
        tmp_path,
        {
            _FIRST: _index("Test 5 — an earlier round's"),
            _OBSERVATIONS: (
                _entry(_ROUND_HEADING, "the round's") + _entry(_TASK_HEADING, "the task run's")
            ),
        },
    )
    assert _cause(tmp_path, others=[_FIRST], review_round=2) == "the round's"


def test_a_round_takes_another_index_before_the_task_runs_entry(tmp_path: Path) -> None:
    _repo(
        tmp_path,
        {
            _FIRST: _index("Test 5 — an earlier round's"),
            _OBSERVATIONS: _entry(_TASK_HEADING, "the task run's"),
        },
    )
    assert _cause(tmp_path, others=[_FIRST], review_round=2) == "an earlier round's"


def test_a_round_falls_back_to_the_task_runs_entry(tmp_path: Path) -> None:
    _repo(tmp_path, {_OBSERVATIONS: _entry(_TASK_HEADING, "the task run's")})
    assert _cause(tmp_path, review_round=2) == "the task run's"


def test_a_round_takes_the_newest_earlier_rounds_entry_before_the_task_runs(
    tmp_path: Path,
) -> None:
    _repo(
        tmp_path,
        {
            _OBSERVATIONS: (
                _entry("UI test 5 was blocked in user-review round 1", "round 1's")
                + _entry("UI test 5 was blocked in user-review round 2", "round 2's")
                + _entry("UI test 5 was blocked", "the task run's")
            ),
        },
    )
    assert _cause(tmp_path, review_round=3) == "round 2's"


def test_an_uncommitted_observations_file_counts_as_none(tmp_path: Path) -> None:
    _repo(tmp_path, {})
    path = tmp_path / _OBSERVATIONS
    path.parent.mkdir(parents=True)
    path.write_text(_entry(_TASK_HEADING, "only on disk"), encoding="utf-8")
    assert _cause(tmp_path) is None


def test_an_unreadable_file_is_passed_over_when_another_has_the_cause(tmp_path: Path) -> None:
    _repo(tmp_path, {_OBSERVATIONS: b"\xff\n", _FIRST: _index("Test 5 — listed")})
    assert _cause(tmp_path, others=[_FIRST], review_round=2) == "listed"


def test_an_unreadable_file_is_the_cause_when_no_other_has_one(tmp_path: Path) -> None:
    _repo(tmp_path, {_OBSERVATIONS: b"\xff\n", _FIRST: _index("Test 4 — listed")})
    broken = Unreadable(f"{tmp_path / _OBSERVATIONS} at HEAD: not UTF-8 text")
    tests = read_blocked_tests(tmp_path, "state", "feat_x", (5, 4), own_indices=[_FIRST])
    assert tests == (BlockedTest(5, broken), BlockedTest(4, "listed"))
