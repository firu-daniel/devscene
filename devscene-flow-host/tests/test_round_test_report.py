"""The rule this file exists to enforce: what the user is told of a user-review round's interactive
tests is kept in
`<stateDir>/.flow_walker_state/test_reports/user_review_<n>/<quote(b, safe="")>.json`,
written under `RefusalStore`'s lock; `set_blocked` replaces the blocked tests and
`set_unchecked_server` holds for the round, neither changing the other's part; a file that is
missing, does not decode or names another start commit tells nothing; and `report_lines` names, by
number, the recorded tests the UI-test plan index on disk still holds open, or every one when that
index cannot be read, then the server.

Every repository is planted under `tmp_path`; every expected value is a literal written from the
task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Which commit began a round: `tests/test_ledger.py`.
- What the module's docstring lists as not covered.
"""

import json
import os
import threading
from pathlib import Path

import pytest

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.round_test_report import RoundTestReportStore, report_lines
from round_fixtures import commit, git, init_repo

_PLAN = "runs/ui_test_plans/feat_x_ui_test_plan.md"
_LEDGER = "runs/flow_progress/feat_x_progress.md"
_REPORT = "runs/.flow_walker_state/test_reports/user_review_1/feat_x.json"
_SERVER = (
    "the dev server of the interactive tests could not be checked: "
    "the process table could not be read"
)
_BLOCKED_3 = "interactive test 3 is still blocked: no account"
_BLOCKED_12 = "interactive test 12 is still blocked: no camera"
_BOUNDED_WAIT_SECONDS = 0.5
_FINISH_WAIT_SECONDS = 10.0


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    init_repo(repo)
    _commit_ledger(repo, 1)
    _plan(repo, {3: " ", 12: " "})
    return repo


def _plant(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _commit_ledger(root: Path, review_round: int, note: str = "") -> None:
    header = f"# Flow progress — feat_x   (engine: user_review, round {review_round})\n{note}"
    commit(root, [_plant(root, _LEDGER, header)], "ledger")


def _plan(root: Path, marks: dict[int, str]) -> None:
    entries = "".join(
        f"{position}. [{mark}] **Test {test}** — Title\n"
        for position, (test, mark) in enumerate(marks.items(), start=1)
    )
    _plant(root, _PLAN, f"## Phase 2 Readiness — Ordered Fix List\n\n{entries}")


def _store(root: Path, review_round: int = 1) -> RoundTestReportStore:
    return RoundTestReportStore(root, "runs", "feat_x", review_round)


def _lines(root: Path, review_round: int = 1) -> tuple[str, ...]:
    return report_lines(root, "runs", "feat_x", review_round)


def test_a_round_with_no_record_tells_nothing(root: Path) -> None:
    assert _lines(root) == ()


def test_the_tests_are_named_by_number_and_then_the_server(root: Path) -> None:
    _store(root).set_unchecked_server()
    _store(root).set_blocked({12: "no camera", 3: "no account"})
    assert _lines(root) == (_BLOCKED_3, _BLOCKED_12, _SERVER)
    start = git(root, "rev-parse", "HEAD").strip()
    assert json.loads((root / _REPORT).read_bytes()) == {
        "version": 1,
        "start": start,
        "blocked": {"3": "no account", "12": "no camera"},
        "unchecked_server": True,
    }


def test_the_server_is_kept_and_the_blocked_tests_are_replaced(root: Path) -> None:
    _store(root).set_blocked({3: "no account", 12: "no camera"})
    _store(root).set_unchecked_server()
    assert _lines(root) == (_BLOCKED_3, _BLOCKED_12, _SERVER)
    _store(root).set_blocked({12: "no camera"})
    assert _lines(root) == (_BLOCKED_12, _SERVER)
    _store(root).set_blocked({})
    assert _lines(root) == (_SERVER,)


def test_a_test_ticked_on_disk_or_gone_from_the_index_is_not_named(root: Path) -> None:
    _store(root).set_blocked({3: "no account", 4: "no network", 12: "no camera"})
    _plan(root, {3: "x", 12: " "})
    assert _lines(root) == (_BLOCKED_12,)


@pytest.mark.parametrize("text", [None, "# Plan\n"], ids=["missing", "no-readiness-section"])
def test_with_an_index_that_cannot_be_read_every_recorded_test_is_named(
    root: Path, text: str | None
) -> None:
    _store(root).set_blocked({3: "no account", 12: "no camera"})
    if text is None:
        (root / _PLAN).unlink()
    else:
        _plant(root, _PLAN, text)
    assert _lines(root) == (_BLOCKED_3, _BLOCKED_12)


def test_a_cause_of_two_lines_is_told_on_one(root: Path) -> None:
    _store(root).set_blocked({3: "no\naccount"})
    assert _lines(root) == (_BLOCKED_3,)


def test_the_report_outlives_a_later_commit_of_the_rounds_ledger(root: Path) -> None:
    _store(root).set_blocked({3: "no account"})
    _commit_ledger(root, 1, "\n- [x] R4. QA passed\n")
    assert _lines(root) == (_BLOCKED_3,)


def test_a_round_begun_again_shows_and_keeps_nothing_of_the_old_report(root: Path) -> None:
    _store(root).set_blocked({3: "no account"})
    _store(root).set_unchecked_server()
    _commit_ledger(root, 2)
    assert _lines(root) == ()
    assert _lines(root, 2) == ()
    _commit_ledger(root, 1)
    assert _lines(root) == ()
    _store(root).set_blocked({12: "no camera"})
    assert _lines(root) == (_BLOCKED_12,)


def test_nothing_is_written_while_the_ledger_is_another_rounds(root: Path) -> None:
    _store(root, 2).set_blocked({3: "no account"})
    _store(root, 2).set_unchecked_server()
    assert not (root / "runs/.flow_walker_state/test_reports").exists()
    assert _lines(root, 2) == ()


@pytest.mark.parametrize(
    "change",
    [
        {"version": 2},
        {"more": 1},
        {"blocked": []},
        {"blocked": {"three": "no account"}},
        {"blocked": {"3": None}},
        {"unchecked_server": 1},
    ],
)
def test_a_record_of_another_shape_tells_nothing(root: Path, change: dict[str, object]) -> None:
    valid: dict[str, object] = {
        "version": 1,
        "start": git(root, "rev-parse", "HEAD").strip(),
        "blocked": {"3": "no account"},
        "unchecked_server": True,
    }
    _plant(root, _REPORT, json.dumps(valid))
    assert _lines(root) == (_BLOCKED_3, _SERVER)
    _plant(root, _REPORT, json.dumps({**valid, **change}))
    assert _lines(root) == ()


@pytest.mark.parametrize("raw", [b"{", b"\xff", b"[]"])
def test_a_record_that_does_not_decode_tells_nothing(root: Path, raw: bytes) -> None:
    _plant(root, _REPORT, "").write_bytes(raw)
    assert _lines(root) == ()


def test_the_record_is_written_only_once_the_refusal_lock_is_free(root: Path) -> None:
    written = threading.Event()

    def write() -> None:
        _store(root).set_unchecked_server()
        written.set()

    thread = threading.Thread(target=write, daemon=True)
    with RefusalStore(root, "runs", "feat_x").lock():
        thread.start()
        assert not written.wait(_BOUNDED_WAIT_SECONDS)
        assert not (root / _REPORT).exists()
    assert written.wait(_FINISH_WAIT_SECONDS)
    thread.join(_FINISH_WAIT_SECONDS)
    assert _lines(root) == (_SERVER,)


def test_a_branchs_name_is_quoted_and_an_empty_one_is_refused(root: Path) -> None:
    ledger = "# Flow progress — feat/x   (engine: user_review, round 1)\n"
    commit(root, [_plant(root, "runs/flow_progress/feat/x_progress.md", ledger)], "ledger")
    RoundTestReportStore(root, "runs", "feat/x", 1).set_unchecked_server()
    assert (root / "runs/.flow_walker_state/test_reports/user_review_1/feat%2Fx.json").is_file()
    with pytest.raises(ValueError) as raised:
        RoundTestReportStore(root, "runs", "", 1)
    assert str(raised.value) == "a walk's branch is empty"
