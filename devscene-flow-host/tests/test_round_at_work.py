"""The rule this file exists to enforce: `host/round_at_work.py` tells whether the round the ledger
names is still at work. `round_under_way` holds while `HEAD`'s ledger has `R3`, `RU`, `RG` and `R5d`
resolved and any of `R5s`, `R5o`, `R5c` and `R5` open, whatever the disk says, and not once all are
resolved. `round_is_finishing` holds with `R5` resolved in `HEAD` and the completion row's walk
saved as a call or at a function node's park, with the round's checks recorded as owed, or with a
held push's answer used; not by that walk at its end, unreadable or missing, and never while `R5` is
open. `note_checks_owed` holds across a commit that changes the ledger below its first line, and not
for another round's ledger. After `note_checks_passed` the answer no longer counts, and the walk
still does. A malformed record counts as none. Neither function writes a file for a task run's
ledger or with no ledger, and those answer `False` in both. `waiting_round` is the newest review
file's round when it is later than the ledger's; it is `None` with no review file, with none later,
and beside a task run's ledger or no ledger.

Every repository is planted under `tmp_path`; the graph is
`cli/templates/scripts/flows/user_review_run_complete.graph.json`, read-only. Every expected value
is a literal written from the rules.

Deliberately not covered:
- The signs of a UI-test plan update under way, and open gates and documents:
  `tests/test_engine_run.py`, through a typed start.
"""

import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import FlowGraph, load_graph_file

from devscene_flow_host.host.round_at_work import (
    note_checks_owed,
    note_checks_passed,
    round_is_finishing,
    round_under_way,
    waiting_round,
)
from devscene_flow_host.host.walking import open_walker
from round_fixtures import commit, init_repo

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_FLOW: Final = "user_review_run_complete"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_WALK: Final = f"state/.flow_walker_state/{_FLOW}/feat_x.json"
_CHECKS: Final = "state/.flow_walker_state/round_checks/feat_x.json"
_ROUND_LINE: Final = "# Flow progress — feat_x   (engine: user_review, round 2)"
_ENTRIES: Final = ("R1", "R2", "R3", "RU", "R4", "RG", "R5d", "R5s", "R5o", "R5c", "R5")
_TASK_LEDGER: Final = "# Flow progress — feat_x   (engine: task)\n\n- [x] D. Done\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _ledger(*opened: str) -> str:
    """Round 2's ledger, every entry resolved but `opened`."""
    lines = [f"- [{' ' if entry in opened else 'x'}] {entry}. Entry {entry}" for entry in _ENTRIES]
    return "# Flow progress — feat_x   (engine: user_review, round 2)\n\n" + "\n".join(lines) + "\n"


def _repo(tmp_path: Path, ledger: str | None) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    config = {"defaultBranch": "main", "stateDir": "state", "phases": {}}
    files = {"devscene.config.json": json.dumps(config)}
    if ledger is not None:
        files[_LEDGER] = ledger
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    commit(root, [root / rel for rel in files], "one")
    return root


def _graph() -> FlowGraph:
    return load_graph_file(_FLOWS / f"{_FLOW}.graph.json")


def _save_walk(root: Path, *steps: tuple[str, str]) -> None:
    """Each step is an outcome and the node that returned it."""
    walker = open_walker(root, "feat_x", _graph())
    walker.start("check")
    for outcome, node in steps:
        walker.next(outcome, node)


def _no_walk(root: Path) -> None:
    assert not (root / _WALK).exists()


def _at_a_call(root: Path) -> None:
    _save_walk(root, ("complete", "check"), ("written", "write"))


def _at_a_park(root: Path) -> None:
    _save_walk(root, ("complete", "check"), ("nothing", "write"), ("landed_wrong", "tick"))


def _at_the_end(root: Path) -> None:
    _save_walk(root, ("complete", "check"), ("written", "write"), ("committed", "commit"))
    assert (root / _WALK).exists()


def _unreadable(root: Path) -> None:
    (root / _WALK).parent.mkdir(parents=True)
    (root / _WALK).write_text("{", encoding="utf-8")


def _finishing(root: Path, *, push_answered: bool) -> bool:
    return round_is_finishing(root, "state", "feat_x", _graph(), push_answered=push_answered)


@pytest.mark.parametrize("entry", ["R5s", "R5o", "R5c", "R5"])
def test_an_open_closing_entry_keeps_the_round_under_way(tmp_path: Path, entry: str) -> None:
    root = _repo(tmp_path, _ledger(entry))
    # A tick no commit holds decides nothing.
    (root / _LEDGER).write_text(_ledger(), encoding="utf-8")
    assert round_under_way(root, "state", "feat_x")


@pytest.mark.parametrize("push_answered", [False, True], ids=["no-answer", "push-answered"])
def test_an_open_r5_is_never_finishing(tmp_path: Path, push_answered: bool) -> None:
    root = _repo(tmp_path, _ledger("R5"))
    _at_a_call(root)
    assert not _finishing(root, push_answered=push_answered)


@pytest.mark.parametrize(
    ("save", "finishing"),
    [
        (_no_walk, False),
        (_at_a_call, True),
        (_at_a_park, True),
        (_at_the_end, False),
        (_unreadable, False),
    ],
    ids=["no-walk", "call", "park", "end", "unreadable"],
)
def test_a_resolved_round_is_finishing_by_its_walk_or_by_an_answered_push(
    tmp_path: Path, save: Callable[[Path], None], finishing: bool
) -> None:
    root = _repo(tmp_path, _ledger())
    save(root)
    assert not round_under_way(root, "state", "feat_x")
    assert _finishing(root, push_answered=False) is finishing
    assert _finishing(root, push_answered=True)


@pytest.mark.parametrize(
    "save", [_no_walk, _at_the_end, _unreadable], ids=["no-walk", "end", "unreadable"]
)
def test_owed_checks_keep_a_resolved_round_finishing_whatever_its_walk(
    tmp_path: Path, save: Callable[[Path], None]
) -> None:
    root = _repo(tmp_path, _ledger())
    save(root)
    note_checks_owed(root, "state", "feat_x")
    assert _finishing(root, push_answered=False)


def test_owed_checks_hold_across_a_ledger_commit_until_the_ledger_is_another_rounds(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path, _ledger())
    note_checks_owed(root, "state", "feat_x")
    screened = _ledger() + f"  - screened: state/answer_1.md sha256={'0' * 64}\n"
    (root / _LEDGER).write_text(screened, encoding="utf-8")
    commit(root, [root / _LEDGER], "two")
    assert _finishing(root, push_answered=False)

    (root / _LEDGER).write_text(screened.replace("round 2", "round 3"), encoding="utf-8")
    # The ledger on disk decides nothing until a commit holds it.
    assert _finishing(root, push_answered=False)
    commit(root, [root / _LEDGER], "three")
    assert not _finishing(root, push_answered=False)


def test_passed_checks_end_the_wait_until_the_ledger_is_another_rounds(tmp_path: Path) -> None:
    root = _repo(tmp_path, _ledger())
    note_checks_owed(root, "state", "feat_x")
    note_checks_passed(root, "state", "feat_x")
    assert not _finishing(root, push_answered=False)
    assert not _finishing(root, push_answered=True)

    (root / _LEDGER).write_text(_ledger().replace("round 2", "round 3"), encoding="utf-8")
    # The ledger on disk decides nothing until a commit holds it.
    assert not _finishing(root, push_answered=True)
    commit(root, [root / _LEDGER], "two")
    assert _finishing(root, push_answered=True)


@pytest.mark.parametrize("push_answered", [False, True], ids=["no-answer", "push-answered"])
def test_a_walk_saved_at_a_call_counts_after_the_checks_passed(
    tmp_path: Path, push_answered: bool
) -> None:
    root = _repo(tmp_path, _ledger())
    _at_a_call(root)
    note_checks_passed(root, "state", "feat_x")
    assert _finishing(root, push_answered=push_answered)


def test_owed_checks_decide_nothing_while_r5_is_open(tmp_path: Path) -> None:
    root = _repo(tmp_path, _ledger("R5"))
    note_checks_owed(root, "state", "feat_x")
    assert (root / _CHECKS).is_file()
    assert not _finishing(root, push_answered=False)


@pytest.mark.parametrize(
    "record",
    [
        b"{",
        b"\xff",
        b"[]",
        b"{}",
        json.dumps({"round": _ROUND_LINE}).encode(),
        json.dumps({"round": _ROUND_LINE, "checks": "other"}).encode(),
        json.dumps({"round": _ROUND_LINE, "checks": ["owed"]}).encode(),
        json.dumps({"checks": "owed"}).encode(),
        json.dumps({"round": None, "checks": "passed"}).encode(),
    ],
    ids=[
        "not-json",
        "not-utf-8",
        "not-an-object",
        "empty",
        "no-state",
        "another-state",
        "state-not-a-string",
        "owed-for-no-round",
        "passed-for-a-null-round",
    ],
)
def test_a_malformed_record_counts_as_none(tmp_path: Path, record: bytes) -> None:
    root = _repo(tmp_path, _ledger())
    (root / _CHECKS).parent.mkdir(parents=True)
    (root / _CHECKS).write_bytes(record)
    assert not _finishing(root, push_answered=False)
    assert _finishing(root, push_answered=True)


@pytest.mark.parametrize(
    ("note", "checks"),
    [(note_checks_owed, "owed"), (note_checks_passed, "passed")],
    ids=["owed", "passed"],
)
def test_the_record_holds_the_ledgers_first_line_and_the_state(
    tmp_path: Path, note: Callable[[Path, str, str], None], checks: str
) -> None:
    root = _repo(tmp_path, _ledger())
    note(root, "state", "feat_x")
    assert json.loads((root / _CHECKS).read_bytes()) == {"round": _ROUND_LINE, "checks": checks}


@pytest.mark.parametrize("note", [note_checks_owed, note_checks_passed], ids=["owed", "passed"])
@pytest.mark.parametrize("ledger", [_TASK_LEDGER, None], ids=["task-run", "no-ledger"])
def test_without_a_rounds_ledger_no_state_is_recorded(
    tmp_path: Path, ledger: str | None, note: Callable[[Path, str, str], None]
) -> None:
    root = _repo(tmp_path, ledger)
    note(root, "state", "feat_x")
    assert not (root / _CHECKS).exists()


@pytest.mark.parametrize("ledger", [_TASK_LEDGER, None], ids=["task-run", "no-ledger"])
def test_without_a_rounds_ledger_no_round_is_at_work(tmp_path: Path, ledger: str | None) -> None:
    root = _repo(tmp_path, ledger)
    _at_a_call(root)
    assert not round_under_way(root, "state", "feat_x")
    assert not _finishing(root, push_answered=True)


def _add_reviews(root: Path, *names: str) -> None:
    for name in names:
        file = root / "state" / "user_reviews" / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("Fix it.\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("reviews", "waiting"),
    [
        ((), None),
        (("feat_x_review.md", "feat_x_review_2.md"), None),
        (("feat_x_review.md", "feat_x_review_2.md", "feat_x_review_3.md"), 3),
    ],
    ids=["no-file", "newest-is-the-ledgers", "newest-is-later"],
)
def test_only_a_review_file_later_than_the_ledgers_round_waits(
    tmp_path: Path, reviews: tuple[str, ...], waiting: int | None
) -> None:
    root = _repo(tmp_path, _ledger())
    _add_reviews(root, *reviews)
    assert waiting_round(root, "state", "feat_x") == waiting


@pytest.mark.parametrize("ledger", [_TASK_LEDGER, None], ids=["task-run", "no-ledger"])
def test_without_a_rounds_ledger_no_review_file_waits(tmp_path: Path, ledger: str | None) -> None:
    root = _repo(tmp_path, ledger)
    _add_reviews(root, "feat_x_review_3.md")
    assert waiting_round(root, "state", "feat_x") is None
