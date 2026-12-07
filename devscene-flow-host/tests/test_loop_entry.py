"""The rule this file exists to enforce: a loop row's drive never continues a live walk — with an
open entry it starts at `pick` whatever the saved walk holds, an unreadable saved walk included,
and with none open it is `LoopDone` unless the row owns a ledger entry that is open or has no
line, which starts at `pick` — except that an open question raised by a node of the graph
is `LoopStillParked` naming that node, and an answered park at a function node resuming at itself
is `ContinueLoop` with `answered`; both parks are checked before the index is read as finished.
`loop_resolved` holds exactly for `LoopDone`.

The configuration, the readiness index and the clarifications are planted under `tmp_path`; the
graph is `entry_loop_graph(review=False, already_passing_closes=False)` and every saved walk is
produced by driving the real `Walker`. Every expected value is a literal written from the task
plan's rules, never taken from the code under test.
"""

import json
from dataclasses import replace
from pathlib import Path
from typing import Final

from graphscene import Call, Dispatch, Interrupt, Walker

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.loop_entry import (
    ContinueLoop,
    LoopDone,
    LoopEntry,
    LoopStillParked,
    StartLoop,
    decide_loop_entry,
    loop_resolved,
)
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.host.walking import open_walker
from entry_loop_graph import entry_loop_graph

_BRANCH: Final = "feat_x"
_STATE_DIR: Final = "state"
_INDEX: Final = "state/story_plans/feat_x_story_plan.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_ROW: Final = LoopRow(
    row="A",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder=None,
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
)
_OWNING_ROW: Final = replace(_ROW, ledger_entry="A")
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"


def _write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _plant(root: Path, *, done: bool) -> Walker:
    _write(
        root / "devscene.config.json",
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE_DIR,
                "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
            }
        ),
    )
    second = "x" if done else " "
    _write(
        root / _INDEX,
        "# Story\n"
        "\n"
        "## Phase 2 Readiness — Ordered Fix List\n"
        "1. [x] **Task 1** — first _(layer: general)_\n"
        f"2. [{second}] **Task 2** — second _(layer: general)_\n",
    )
    return open_walker(root, _BRANCH, entry_loop_graph(review=False, already_passing_closes=False))


def _question(root: Path, n: int, node: str, *, answered: bool) -> None:
    _write(
        root / _CLARIFICATIONS / f"question_{n}.md",
        f"# Parked\n\nRaised by: {node} (script-driven planning)\n\n## Q1 — Go on?\n",
    )
    if answered:
        _write(root / _CLARIFICATIONS / f"answer_{n}.md", "yes\n")


def _plant_ledger(root: Path, mark: str) -> None:
    _write(root / _LEDGER, f"# Progress\n\n- [x] P3. Plan review\n- [{mark}] A. Implementation\n")


def _decide(walker: Walker, root: Path, row: LoopRow = _ROW) -> LoopEntry:
    decision = decide_loop_entry(walker, root, _STATE_DIR, _BRANCH, row)
    assert loop_resolved(walker, root, _STATE_DIR, _BRANCH, row) == isinstance(decision, LoopDone)
    return decision


def _at_implement(walker: Walker) -> None:
    assert isinstance(walker.start("pick"), Call)
    step = walker.next("next", "pick")
    assert isinstance(step, Dispatch), step
    assert step.node == "implement"


def _parked_at_commit(walker: Walker) -> None:
    _at_implement(walker)
    advance = walker.next("implemented")
    assert isinstance(advance, Call), advance
    assert advance.node == "advance"
    commit = walker.next("last_layer", "advance")
    assert isinstance(commit, Call), commit
    assert commit.node == "commit"
    parked = walker.next("error", "commit")
    assert isinstance(parked, Interrupt), parked
    assert (parked.node, parked.resume) == ("commit", "commit")


def test_no_saved_walk_with_an_open_entry_starts_at_pick(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_every_entry_ticked_is_loop_done(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    assert _decide(walker, tmp_path) == LoopDone()


def test_a_walk_saved_mid_unit_still_starts_at_pick(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _at_implement(walker)
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_an_unreadable_saved_walk_counts_as_none(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _write(walk_state_path(tmp_path, _STATE_DIR, _BRANCH, "entry_loop"), "not json\n")
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_an_open_question_from_implement_stays_parked_with_every_entry_ticked(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=True)
    _at_implement(walker)
    _question(tmp_path, 1, "implement", answered=False)
    assert _decide(walker, tmp_path) == LoopStillParked("implement")


def test_an_open_question_from_outside_the_graph_does_not_park(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _question(tmp_path, 1, "plan_writer", answered=False)
    assert _decide(walker, tmp_path) == LoopDone()


def test_an_answered_commit_park_is_continued_with_every_entry_ticked(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _parked_at_commit(walker)
    _question(tmp_path, 1, "commit", answered=True)
    assert _decide(walker, tmp_path) == ContinueLoop("answered")


def test_an_unanswered_commit_park_stays_parked(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _parked_at_commit(walker)
    _question(tmp_path, 1, "commit", answered=False)
    assert _decide(walker, tmp_path) == LoopStillParked("commit")


def test_every_entry_ticked_with_the_rows_ledger_entry_open_starts_at_pick(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, " ")
    assert _decide(walker, tmp_path, _OWNING_ROW) == StartLoop("pick")
    assert loop_resolved(walker, tmp_path, _STATE_DIR, _BRANCH, _OWNING_ROW) is False


def test_every_entry_ticked_with_the_rows_ledger_entry_ticked_is_loop_done(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, "x")
    assert _decide(walker, tmp_path, _OWNING_ROW) == LoopDone()
    assert loop_resolved(walker, tmp_path, _STATE_DIR, _BRANCH, _OWNING_ROW) is True


def test_a_row_owning_no_ledger_entry_ignores_the_ledger(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, " ")
    assert _decide(walker, tmp_path) == LoopDone()


def test_a_ledger_with_no_line_for_the_entry_counts_it_open(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _write(tmp_path / _LEDGER, "# Progress\n\n- [x] P3. Plan review\n")
    assert _decide(walker, tmp_path, _OWNING_ROW) == StartLoop("pick")


def test_an_open_question_from_a_node_wins_over_the_open_ledger_entry(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, " ")
    _at_implement(walker)
    _question(tmp_path, 1, "implement", answered=False)
    assert _decide(walker, tmp_path, _OWNING_ROW) == LoopStillParked("implement")
