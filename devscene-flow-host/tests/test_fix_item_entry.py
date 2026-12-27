"""The rule this file exists to enforce: what is finished is read from `HEAD`.
- `unfinished_fix` holds for a started fix `HEAD`'s index still has open, whatever the saved walk
  says, for a record that cannot be decoded, and, with no matching record, for an uncommitted review
  file of the first open fix or a tick on disk alone; a person's edit by itself is never one.
- `reopen_uncommitted_tick` reopens an `R3`, an `RU`, an `RG`, an `R5d`, an `R5c` and an `R5` mark
  no commit holds, each judged alone, and changes no other byte. It judges `A` only when asked to,
  and leaves a `[-]` when asked for `[x]` alone.
- `restore_fix_files` returns the state directory's modified tracked files to `HEAD`, less the
  branch's observations file and run reports record, and removes no file `HEAD` lacks.
- `fixes_begun` holds on a committed `R3` mark, on a tick in the round's committed plan, or on a
  record of one of its fixes or one that cannot be decoded, each alone; never on a tick on disk
  alone, on a record of another round, on a record with no committed plan, or on a committed plan
  that cannot be read.
- `fixes_resolved` needs the `R3` tick committed and no fix open.

Every repository is planted under `tmp_path`; the graph is the real
`cli/templates/scripts/flows/user_review_fixes.graph.json`, read only. Every expected value is a
literal written from the task plan, never taken from the code under test.

Deliberately not covered:
- Parks and the other branches of `loop_resolved`: `test_loop_entry.py`'s.
- The record's unreadable shapes one by one: `test_open_fix.py`'s.
"""

import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Dispatch, Walker, load_graph_file

from devscene_flow_host.host.fix_item_entry import (
    fixes_begun,
    fixes_resolved,
    reopen_uncommitted_tick,
    restore_fix_files,
    unfinished_fix,
)
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.open_fix import OpenFixStore, open_fix_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.ledger import IMPLEMENTATION_ENTRY
from round_fixtures import commit, git, init_repo, plant_review

_GRAPH: Final = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_fixes.graph.json"
)
_BRANCH: Final = "feat_x"
_ROW: Final = fix_item_row(1)
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_FINDING_1: Final = "state/user_reviews/feat_x_fix_plan/finding_1.md"
_FINDING_2: Final = "state/user_reviews/feat_x_fix_plan/finding_2.md"
_REVIEWS: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_REPORTS: Final = "state/run_summaries/feat_x_reports.json"
_SOURCE: Final = "src/app.py"
_HASH_LINE: Final = "- graph-hash: sha256:" + "0a" * 32 + "\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _index(marks: str) -> str:
    """`marks` is one character per finding, from Finding 1 on: a space is open, `x` ticked."""
    return "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n" + "".join(
        f"{k}. [{mark}] **Finding {k}** — f{k} _(layer: general)_\n"
        for k, mark in enumerate(marks, 1)
    )


def _ledger(
    mark: str,
    *,
    ui_mark: str = " ",
    gates_mark: str = " ",
    docs_mark: str = " ",
    observations_mark: str = " ",
    digest_mark: str = " ",
    run_mode: str = "",
) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 1)\n\n"
        f"## Run mode\n- phases: qa=false\n{run_mode}\n"
        f"## Fixes\n- [x] R2. Plan committed\n- [{mark}] R3. Fixes\n- [{ui_mark}] RU. UI tests\n"
        f"- [{gates_mark}] RG. Run gates passed\n- [{docs_mark}] R5d. Docs phase resolved\n"
        f"- [{observations_mark}] R5o. Observations\n- [{digest_mark}] R5c. Clarification digest\n"
        "- [ ] R5. Round complete\n"
    )


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _read(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def _repo(tmp_path: Path, marks: str = "  ", ledger_mark: str = " ") -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    files = {
        "devscene.config.json": (
            '{"defaultBranch": "main", "stateDir": "state", "layers": '
            '[{"name": "general", "path": ".", "conventions": "g.md"}]}'
        ),
        _INDEX: _index(marks),
        _FINDING_1: "one\n",
        _FINDING_2: "two\n",
        _LEDGER: _ledger(ledger_mark),
        _OBSERVATIONS: "observed\n",
        _REPORTS: '{"reports": {}}\n',
        _SOURCE: "old\n",
    }
    commit(root, [_write(root, rel, text) for rel, text in files.items()], "one")
    return root


def _start(root: Path, unit: str) -> None:
    OpenFixStore(root, "state", _BRANCH).write(unit)


def _unfinished(root: Path) -> bool:
    return unfinished_fix(root, "state", _BRANCH, _ROW)


def _walker(root: Path) -> Walker:
    return open_walker(root, _BRANCH, _GRAPH)


# --- unfinished_fix ----------------------------------------------------------------------------


def test_a_started_fix_is_unfinished_when_no_work_led_the_walk_back_to_pick(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    walker = _walker(root)
    assert isinstance(walker.start("pick"), Call)
    assert isinstance(walker.next("next", "pick"), Call)
    assert isinstance(walker.next("within", "limit"), Dispatch)
    assert isinstance(walker.next("prohibited"), Call)
    assert isinstance(walker.next("last_layer", "advance"), Call)
    back = walker.next("no_work", "commit")
    assert isinstance(back, Call)
    assert back.node == "pick"
    _start(root, "Finding 1 of user-review round 1")
    _write(root, _FINDING_1, "one\n\n## Disposition\n")
    assert _unfinished(root) is True


def test_a_started_fix_is_unfinished_with_only_a_source_edit(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _start(root, "Finding 2 of user-review round 1")
    _write(root, _SOURCE, "half\n")
    assert _unfinished(root) is True


@pytest.mark.parametrize(
    "unit", ["Finding 1 of user-review round 1", "Finding 2 of user-review round 2"]
)
def test_a_record_of_a_landed_fix_or_another_round_is_no_started_fix(
    tmp_path: Path, unit: str
) -> None:
    root = _repo(tmp_path, "x ")
    _start(root, unit)
    _write(root, _SOURCE, "mine\n")
    assert _unfinished(root) is False


def test_a_record_that_cannot_be_decoded_counts_as_a_started_fix(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = open_fix_path(root, "state", _BRANCH)
    path.parent.mkdir(parents=True)
    path.write_text("{", encoding="utf-8")
    assert _unfinished(root) is True


def test_an_uncommitted_review_of_the_first_open_fix_is_evidence(tmp_path: Path) -> None:
    root = _repo(tmp_path, "x  ")
    plant_review(root / _REVIEWS / "item_1", 0, "x\n")
    plant_review(root / _REVIEWS / "item_3", 0, "x\n")
    assert _unfinished(root) is False
    review = plant_review(root / _REVIEWS / "item_2", 0, "x\n")
    assert _unfinished(root) is True
    commit(root, [review], "two")
    assert _unfinished(root) is False


def test_an_index_tick_only_the_disk_holds_is_evidence(tmp_path: Path) -> None:
    root = _repo(tmp_path, "x ")
    assert _unfinished(root) is False
    _write(root, _INDEX, _index("xx"))
    assert _unfinished(root) is True


def test_a_persons_edit_with_no_fix_started_is_not_an_unfinished_fix(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _SOURCE, "mine\n")
    _write(root, _FINDING_1, "mine\n")
    assert _unfinished(root) is False
    (root / _INDEX).unlink()
    assert _unfinished(root) is False


def test_nothing_is_unfinished_with_no_open_fix_in_head(tmp_path: Path) -> None:
    root = _repo(tmp_path, "xx")
    _start(root, "Finding 2 of user-review round 1")
    _write(root, _INDEX, _index("x "))
    assert _unfinished(root) is False
    git(root, "rm", "-q", "--cached", "--", _INDEX)
    git(root, "commit", "-q", "-m", "two")
    assert _unfinished(root) is False


# --- fixes_begun -------------------------------------------------------------------------------


def _begun(root: Path, number: int = 1) -> bool:
    return fixes_begun(root, "state", _BRANCH, number)


def test_a_committed_plan_with_every_fix_open_has_not_begun(tmp_path: Path) -> None:
    assert _begun(_repo(tmp_path)) is False


@pytest.mark.parametrize("mark", ["x", "-"])
def test_a_committed_fixes_mark_alone_is_begun(tmp_path: Path, mark: str) -> None:
    root = _repo(tmp_path, ledger_mark=mark)
    assert _begun(root) is True


def test_a_committed_landed_fix_alone_is_begun_for_its_own_round(tmp_path: Path) -> None:
    root = _repo(tmp_path, "x ")
    assert _begun(root) is True
    assert _begun(root, 2) is False


@pytest.mark.parametrize("k", [1, 2])
def test_a_picked_fix_alone_is_begun(tmp_path: Path, k: int) -> None:
    root = _repo(tmp_path)
    _start(root, f"Finding {k} of user-review round 1")
    assert _begun(root) is True


def test_ticks_on_disk_alone_are_not_begun(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _INDEX, _index("x "))
    _write(root, _LEDGER, _ledger("x"))
    assert _begun(root) is False


@pytest.mark.parametrize(
    "unit", ["Finding 1 of user-review round 2", "Finding 3 of user-review round 1"]
)
def test_a_record_of_no_fix_of_the_plan_is_not_begun(tmp_path: Path, unit: str) -> None:
    root = _repo(tmp_path)
    _start(root, unit)
    assert _begun(root) is False


def test_an_undecodable_record_is_begun_only_with_a_committed_plan(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = open_fix_path(root, "state", _BRANCH)
    path.parent.mkdir(parents=True)
    path.write_text("{", encoding="utf-8")
    assert _begun(root) is True
    assert _begun(root, 2) is False


def test_a_committed_plan_that_cannot_be_read_has_not_begun(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _start(root, "Finding 1 of user-review round 1")
    commit(root, [_write(root, _INDEX, "no readiness section\n")], "two")
    assert _begun(root) is False


# --- reopen_uncommitted_tick and fixes_resolved ------------------------------------------------


@pytest.mark.parametrize("mark", ["x", "-"])
def test_a_tick_on_disk_alone_is_not_resolved_and_is_reopened_in_place(
    tmp_path: Path, mark: str
) -> None:
    root = _repo(tmp_path, "xx")
    ledger = root / _LEDGER
    ledger.write_bytes(_ledger(mark, run_mode=_HASH_LINE).replace("\n", "\r\n").encode())
    assert fixes_resolved(_walker(root), root, "state", _BRANCH, _ROW) is False
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is True
    reopened = _ledger(" ", run_mode=_HASH_LINE).replace("\n", "\r\n").encode()
    assert ledger.read_bytes() == reopened
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert ledger.read_bytes() == reopened


@pytest.mark.parametrize(
    ("committed", "on_disk", "reopened"),
    [
        (("x", " "), ("x", "x"), ("x", " ")),
        (("x", " "), ("x", "-"), ("x", " ")),
        ((" ", " "), ("x", "x"), (" ", " ")),
        ((" ", "-"), ("x", "-"), (" ", "-")),
    ],
)
def test_each_of_the_two_ticks_is_judged_alone(
    tmp_path: Path,
    committed: tuple[str, str],
    on_disk: tuple[str, str],
    reopened: tuple[str, str],
) -> None:
    root = _repo(tmp_path, "xx")
    ledger = _write(root, _LEDGER, _ledger(committed[0], ui_mark=committed[1], run_mode=_HASH_LINE))
    commit(root, [ledger], "two")
    _write(root, _LEDGER, _ledger(on_disk[0], ui_mark=on_disk[1], run_mode=_HASH_LINE))
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is True
    expected = _ledger(reopened[0], ui_mark=reopened[1], run_mode=_HASH_LINE)
    assert _read(root, _LEDGER) == expected
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == expected


@pytest.mark.parametrize("ui_mark", ["x", "-"])
def test_a_ui_test_mark_head_holds_is_left_alone(tmp_path: Path, ui_mark: str) -> None:
    root = _repo(tmp_path, "xx")
    resolved = _ledger("x", ui_mark=ui_mark)
    commit(root, [_write(root, _LEDGER, resolved)], "two")
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == resolved


@pytest.mark.parametrize("gates_mark", ["x", "-"])
def test_a_run_gates_tick_on_disk_alone_is_reopened_and_no_other_byte_changes(
    tmp_path: Path, gates_mark: str
) -> None:
    root = _repo(tmp_path, "xx")
    committed = _ledger("x", ui_mark="-", run_mode=_HASH_LINE)
    commit(root, [_write(root, _LEDGER, committed)], "two")
    _write(root, _LEDGER, _ledger("x", ui_mark="-", gates_mark=gates_mark, run_mode=_HASH_LINE))
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is True
    assert _read(root, _LEDGER) == committed
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == committed


@pytest.mark.parametrize("gates_mark", ["x", "-"])
def test_a_run_gates_mark_head_holds_is_left_alone(tmp_path: Path, gates_mark: str) -> None:
    root = _repo(tmp_path, "xx")
    resolved = _ledger("x", ui_mark="x", gates_mark=gates_mark)
    commit(root, [_write(root, _LEDGER, resolved)], "two")
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == resolved


@pytest.mark.parametrize("docs_mark", ["x", "-"])
def test_a_docs_tick_on_disk_alone_is_reopened_and_no_other_byte_changes(
    tmp_path: Path, docs_mark: str
) -> None:
    root = _repo(tmp_path, "xx")
    committed = _ledger("x", ui_mark="-", gates_mark="x", run_mode=_HASH_LINE)
    ledger = _write(root, _LEDGER, committed)
    commit(root, [ledger], "two")
    head = ledger.read_bytes()
    on_disk = _ledger("x", ui_mark="-", gates_mark="x", docs_mark=docs_mark, run_mode=_HASH_LINE)
    assert on_disk != committed
    _write(root, _LEDGER, on_disk)
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is True
    assert ledger.read_bytes() == head
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert ledger.read_bytes() == head


@pytest.mark.parametrize("docs_mark", ["x", "-"])
def test_a_docs_mark_head_holds_is_left_alone(tmp_path: Path, docs_mark: str) -> None:
    root = _repo(tmp_path, "xx")
    resolved = _ledger("x", ui_mark="x", gates_mark="x", docs_mark=docs_mark)
    commit(root, [_write(root, _LEDGER, resolved)], "two")
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == resolved


@pytest.mark.parametrize("digest_mark", ["x", "-"])
def test_a_digest_tick_on_disk_alone_is_reopened_and_no_other_byte_changes(
    tmp_path: Path, digest_mark: str
) -> None:
    root = _repo(tmp_path, "xx")
    committed = _ledger("x", ui_mark="-", gates_mark="x", run_mode=_HASH_LINE)
    commit(root, [_write(root, _LEDGER, committed)], "two")
    on_disk = _ledger(
        "x",
        ui_mark="-",
        gates_mark="x",
        observations_mark="x",
        digest_mark=digest_mark,
        run_mode=_HASH_LINE,
    )
    _write(root, _LEDGER, on_disk)
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is True
    # The `R5o` tick is on disk alone too, and stays.
    expected = _ledger("x", ui_mark="-", gates_mark="x", observations_mark="x", run_mode=_HASH_LINE)
    assert _read(root, _LEDGER) == expected
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == expected


@pytest.mark.parametrize("digest_mark", ["x", "-"])
def test_a_digest_mark_head_holds_is_left_alone(tmp_path: Path, digest_mark: str) -> None:
    root = _repo(tmp_path, "xx")
    resolved = _ledger(
        "x", ui_mark="x", gates_mark="x", observations_mark="x", digest_mark=digest_mark
    )
    commit(root, [_write(root, _LEDGER, resolved)], "two")
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == resolved


@pytest.mark.parametrize("complete_mark", ["x", "-"])
def test_a_round_complete_tick_on_disk_alone_is_reopened_and_no_other_byte_changes(
    tmp_path: Path, complete_mark: str
) -> None:
    root = _repo(tmp_path, "xx")
    committed = _ledger(
        "x",
        ui_mark="-",
        gates_mark="x",
        observations_mark="x",
        digest_mark="x",
        run_mode=_HASH_LINE,
    )
    ledger = _write(root, _LEDGER, committed)
    commit(root, [ledger], "two")
    head = ledger.read_bytes()
    on_disk = committed.replace("- [ ] R5. ", f"- [{complete_mark}] R5. ")
    assert on_disk != committed
    _write(root, _LEDGER, on_disk)
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is True
    assert ledger.read_bytes() == head
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert ledger.read_bytes() == head


@pytest.mark.parametrize("mark", ["x", "-"])
def test_the_implementation_tick_is_reopened_only_when_asked_for(tmp_path: Path, mark: str) -> None:
    root = _repo(tmp_path)
    # `A1.5` is ticked on disk alone too, and is not asked for.
    text = "# Flow progress\n\n- [x] 0d. Plan\n- [{a}] A. Implementation\n- [{b}] A1.5. Parity\n"
    ledger = _write(root, _LEDGER, text.format(a=" ", b=" "))
    commit(root, [ledger], "two")
    _write(root, _LEDGER, text.format(a=mark, b="x"))
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == text.format(a=mark, b="x")
    asked = (IMPLEMENTATION_ENTRY,)
    assert reopen_uncommitted_tick(root, "state", _BRANCH, asked) is True
    assert _read(root, _LEDGER) == text.format(a=" ", b="x")
    assert reopen_uncommitted_tick(root, "state", _BRANCH, asked) is False


def test_only_the_marks_asked_for_are_reopened(tmp_path: Path) -> None:
    root = _repo(tmp_path, "xx")
    _write(root, _LEDGER, _ledger("x", ui_mark="-"))
    assert reopen_uncommitted_tick(root, "state", _BRANCH, marks=("x",)) is True
    assert _read(root, _LEDGER) == _ledger(" ", ui_mark="-")
    assert reopen_uncommitted_tick(root, "state", _BRANCH, marks=("x",)) is False
    assert _read(root, _LEDGER) == _ledger(" ", ui_mark="-")


def test_a_committed_tick_is_resolved_and_left_alone(tmp_path: Path) -> None:
    root = _repo(tmp_path, "xx", "x")
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == _ledger("x")
    assert fixes_resolved(_walker(root), root, "state", _BRANCH, _ROW) is True


def test_a_ledger_head_does_not_hold_is_left_alone(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    git(root, "rm", "-q", "--cached", "--", _LEDGER)
    git(root, "commit", "-q", "-m", "two")
    _write(root, _LEDGER, _ledger("x"))
    assert reopen_uncommitted_tick(root, "state", _BRANCH) is False
    assert _read(root, _LEDGER) == _ledger("x")


def test_a_committed_tick_with_a_fix_open_is_not_resolved(tmp_path: Path) -> None:
    root = _repo(tmp_path, "x ", "x")
    assert fixes_resolved(_walker(root), root, "state", _BRANCH, _ROW) is False


# --- restore_fix_files -------------------------------------------------------------------------


def test_a_restore_keeps_the_two_records_and_every_file_head_lacks(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _INDEX, _index("x "))
    _write(root, _FINDING_1, "one\n\n**Deviations from plan:** some\n")
    (root / _FINDING_2).unlink()
    _write(root, _LEDGER, _ledger("x"))
    _write(root, _OBSERVATIONS, "observed\nmore\n")
    _write(root, _REPORTS, '{"reports": {"a": 1}}\n')
    _write(root, _SOURCE, "half\n")
    untracked = plant_review(root / _REVIEWS / "item_1", 0, "first\n")
    # What a commit killed between its staging and its commit leaves.
    staged = plant_review(root / _REVIEWS / "item_1", 1, "second\n")
    git(root, "add", "--", str(staged), _INDEX)

    assert restore_fix_files(root, "state", _BRANCH) == (_LEDGER, _INDEX, _FINDING_1, _FINDING_2)

    assert _read(root, _INDEX) == _index("  ")
    assert _read(root, _FINDING_1) == "one\n"
    assert _read(root, _FINDING_2) == "two\n"
    assert _read(root, _LEDGER) == _ledger(" ")
    assert _read(root, _OBSERVATIONS) == "observed\nmore\n"
    assert _read(root, _REPORTS) == '{"reports": {"a": 1}}\n'
    assert _read(root, _SOURCE) == "half\n"
    assert untracked.read_text(encoding="utf-8") == "first\n"
    assert staged.read_text(encoding="utf-8") == "second\n"
    assert restore_fix_files(root, "state", _BRANCH) == ()
    assert _unfinished(root) is True
