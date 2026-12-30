"""The rule this file exists to enforce: what the testers of the round at work answered is kept in
`<stateDir>/.flow_walker_state/test_results/<quote(b, safe="")>.json`, written under
`RefusalStore`'s lock, and a missing or undecodable file reads as `None`; and `standing_results`
counts a result only for its own round, while its test is open and its files have the recorded
bytes, counts a `PASS` whose test is ticked as committed, and keeps `current` only while its test is
open and has no result. A user-review round's results are kept in `test_results/user_review_<n>/`,
apart from the task run's and every other round's.

Every file is planted under `tmp_path`; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- What the module's docstring lists as not covered.
"""

import json
import threading
from pathlib import Path

import pytest

# The modules, not their names: pytest would collect an imported `TestResult` or `test_results_path`
# as a test.
from devscene_flow_host.host import test_results as kept
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.records import ui_test_rounds

_STATE = "harness-runs"
_BRANCH = "feat/x"
_INDEX = "harness-runs/qa_reviews/feat_x_qa_review/qa_review_0_t1.md"
_FINDING = "harness-runs/qa_reviews/feat_x_qa_review/finding_t1_1.md"
# `printf 'one\n' | shasum -a 256`
_ONE = "2c8b08da5ce60398e1f19af0e5dccc744df274b826abe585eaba68c525434806"
_BOUNDED_WAIT_SECONDS = 0.5
_FINISH_WAIT_SECONDS = 10.0

_PASS = kept.TestResult("PASS", {_INDEX: _ONE})
_FAIL = kept.TestResult("FAIL", {_INDEX: _ONE, _FINDING: _ONE})
_BLOCKED = kept.TestResult("blocked", {}, "no é account is free")


def _file(root: Path) -> Path:
    return root / "harness-runs/.flow_walker_state/test_results/feat%2Fx.json"


def _store(root: Path) -> kept.RoundResultsStore:
    return kept.RoundResultsStore(root, _STATE, _BRANCH)


def _plant(root: Path) -> None:
    for rel in (_INDEX, _FINDING):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"one\n")


def _round(*open_tests: int, number: int = 1) -> ui_test_rounds.TestRound:
    return ui_test_rounds.TestRound(
        open_tests=open_tests,
        failed=number - 1,
        last_failed=number - 1,
        fixing=None,
        number=number,
    )


def _held(
    results: dict[int, kept.TestResult],
    passed: tuple[int, ...] = (),
    current: int | None = None,
    number: int = 1,
) -> kept.RoundResults:
    return kept.RoundResults(number, results, passed, current)


def test_a_record_reads_back_each_outcome_and_is_the_only_file_beside_the_lock(
    tmp_path: Path,
) -> None:
    store = _store(tmp_path)
    assert store.read() is None
    held = _held({1: _PASS, 2: _FAIL, 12: _BLOCKED}, passed=(4, 3), current=5, number=2)
    store.write(held)
    assert store.read() == held
    assert {path for path in tmp_path.rglob("*") if path.is_file()} == {
        _file(tmp_path),
        tmp_path / "harness-runs/.flow_walker_state/round_refusals/feat%2Fx.json.lock",
    }
    store.clear()
    store.clear()
    assert store.read() is None


def test_a_user_review_round_sees_no_result_of_the_task_run_or_of_another_round(
    tmp_path: Path,
) -> None:
    task, first, second = (
        kept.RoundResultsStore(tmp_path, _STATE, _BRANCH, review_round)
        for review_round in (None, 1, 2)
    )
    of_the_task = _held({1: _BLOCKED})
    of_round_1 = _held({2: _BLOCKED})
    task.write(of_the_task)
    first.write(of_round_1)
    assert second.read() is None
    assert first.read() == of_round_1
    assert task.read() == of_the_task
    results = tmp_path / "harness-runs/.flow_walker_state/test_results"
    assert {path for path in results.rglob("*") if path.is_file()} == {
        results / "feat%2Fx.json",
        results / "user_review_1/feat%2Fx.json",
    }
    second.clear()
    assert first.read() == of_round_1


def test_the_record_is_written_only_once_the_refusal_lock_is_free(tmp_path: Path) -> None:
    written = threading.Event()

    def write() -> None:
        _store(tmp_path).write(_held({}))
        written.set()

    thread = threading.Thread(target=write, daemon=True)
    with RefusalStore(tmp_path, _STATE, _BRANCH).lock():
        thread.start()
        assert not written.wait(_BOUNDED_WAIT_SECONDS)
        assert not _file(tmp_path).exists()
    assert written.wait(_FINISH_WAIT_SECONDS)
    thread.join(_FINISH_WAIT_SECONDS)
    assert _file(tmp_path).is_file()


_RESULT: dict[str, object] = {"outcome": "PASS", "files": {}, "cause": None}
_VALID: dict[str, object] = {
    "version": 1,
    "round": 1,
    "results": {"1": _RESULT},
    "passed": [],
    "current": None,
}


def test_the_document_the_undecodable_cases_change_decodes(tmp_path: Path) -> None:
    _file(tmp_path).parent.mkdir(parents=True)
    _file(tmp_path).write_text(json.dumps(_VALID), encoding="utf-8")
    assert _store(tmp_path).read() == _held({1: kept.TestResult("PASS", {})})


_CHANGES: tuple[dict[str, object], ...] = (
    {"version": 2},
    {"more": 1},
    {"round": "1"},
    {"passed": [True]},
    {"current": "1"},
    {"results": []},
    {"results": {"one": _RESULT}},
    {"results": {"1": {}}},
    {"results": {"1": {**_RESULT, "outcome": "blocker"}}},
    {"results": {"1": {**_RESULT, "files": {"a.md": 1}}}},
    {"results": {"1": {**_RESULT, "outcome": "blocked"}}},
    {"results": {"1": {**_RESULT, "cause": "why"}}},
)


@pytest.mark.parametrize(
    "raw",
    [b"{", b"\xff", b"[]", *(json.dumps({**_VALID, **change}).encode() for change in _CHANGES)],
)
def test_an_undecodable_record_reads_as_none(tmp_path: Path, raw: bytes) -> None:
    _file(tmp_path).parent.mkdir(parents=True)
    _file(tmp_path).write_bytes(raw)
    assert _store(tmp_path).read() is None


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        kept.RoundResultsStore(tmp_path, _STATE, "")
    assert str(raised.value) == "a walk's branch is empty"


@pytest.mark.parametrize("held", [None, _held({2: _BLOCKED}, passed=(3,), current=1)])
def test_no_record_and_an_older_rounds_count_for_nothing(
    tmp_path: Path, held: kept.RoundResults | None
) -> None:
    assert kept.standing_results(tmp_path, held, _round(1, 2, number=2)) == _held({}, number=2)


def test_results_of_open_tests_with_unchanged_files_stand(tmp_path: Path) -> None:
    _plant(tmp_path)
    held = _held({1: _FAIL, 2: _BLOCKED, 5: _PASS}, passed=(3,), current=4)
    assert kept.standing_results(tmp_path, held, _round(1, 2, 4, 5)) == held


@pytest.mark.parametrize("rel", [_INDEX, _FINDING])
@pytest.mark.parametrize("data", [b"two\n", None])
def test_a_fail_with_an_edited_or_missing_file_is_dropped(
    tmp_path: Path, rel: str, data: bytes | None
) -> None:
    _plant(tmp_path)
    if data is None:
        (tmp_path / rel).unlink()
    else:
        (tmp_path / rel).write_bytes(data)
    held = _held({1: _FAIL, 2: _BLOCKED})
    assert kept.standing_results(tmp_path, held, _round(1, 2)) == _held({2: _BLOCKED})


def test_of_the_tests_no_longer_open_only_a_pass_is_counted_as_committed(tmp_path: Path) -> None:
    _plant(tmp_path)
    held = _held({1: _PASS, 2: _FAIL, 3: _BLOCKED}, passed=(4,))
    assert kept.standing_results(tmp_path, held, _round(5)) == _held({}, passed=(4, 1))


def test_a_committed_pass_whose_test_is_open_again_does_not_count(tmp_path: Path) -> None:
    held = _held({}, passed=(3, 4))
    assert kept.standing_results(tmp_path, held, _round(3)) == _held({}, passed=(4,))


@pytest.mark.parametrize(("current", "kept_as"), [(1, 1), (2, None), (3, None)])
def test_current_is_kept_only_while_its_test_is_open_and_has_no_result(
    tmp_path: Path, current: int, kept_as: int | None
) -> None:
    held = _held({2: _BLOCKED}, current=current)
    expected = _held({2: _BLOCKED}, current=kept_as)
    assert kept.standing_results(tmp_path, held, _round(1, 2)) == expected
