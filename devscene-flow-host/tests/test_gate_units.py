"""The rule this file exists to enforce: at each node of the shipped `task_run_gates` graph,
`gate_units` opens the unit of the round the tree is on:
- at `write`, `revise`, `arch` and `commit_plan` the round's test fix plan, unless `HEAD` holds that
  plan and it is not pending an answer;
- at `implement`, `advance` and `commit` the first entry open in `HEAD`'s copy of the round's index,
  named with its round, so two rounds' findings of one number differ;
- at every other node none, whatever unit a record holds;
`plan_round` reads the round out of a plan's name and out of no other unit's; and `plan_paths` is
the round's index, findings folder and review folder.

Every repository is planted under `tmp_path`, with the machine's `git` configuration shut out. The
graph is read-only, and only for the names of its nodes. Every expected value is a literal written
from the task plan's rules.

Deliberately not covered:
- Deriving the round: `test_gate_rounds.py`.
- Whose a file is once a unit is open: `test_task_files.py`.
"""

import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.gate_units import gate_units, plan_paths, plan_round, plan_unit
from round_fixtures import commit, git, init_repo

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_run_gates.graph.json"
)
_INDEX_1: Final = "state/test_fix_plans/feat_x_task_round_1.md"
_INDEX_2: Final = "state/test_fix_plans/feat_x_task_round_2.md"
_PLAN_1: Final = "the test fix plan of gate round 1"
_PLAN_2: Final = "the test fix plan of gate round 2"
_PLAN_NODES: Final = ("write", "revise", "arch", "commit_plan")
_FIX_NODES: Final = ("implement", "advance", "commit")
_OTHER_NODES: Final = (
    "resolve",
    "gates",
    "plan_push",
    "pick",
    "fix_push",
    "unfixable_push",
    "flip",
    "push",
    "gates_end",
)
_NOT_FIXABLE: Final = (
    "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n## Not fixable on this branch\n\n- a\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    _write(root, "a.txt", "a\n")
    _commit(root, "a.txt")
    return root


def _plan(first: str, second: str) -> str:
    """The first entry is Finding 3, so its place and its id differ."""
    return (
        "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{first}] **Finding 3** — one _(layer: general)_\n"
        f"2. [{second}] **Finding 1** — two _(layer: general)_\n"
    )


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, rel: str) -> None:
    commit(root, [root / rel], "chore: Plant")


def _committed(root: Path, rel: str, text: str) -> None:
    _write(root, rel, text)
    _commit(root, rel)


def _answered(root: Path, index: str) -> None:
    folder = "state/clarifications/feat_x"
    _write(root, f"{folder}/question_1.md", f"Raised by: Phase G gates\n\n{index}\n")
    _write(root, f"{folder}/answer_1.md", "Fix it.\n")


def _units(root: Path, nodes: tuple[str, ...]) -> set[str | None]:
    open_unit = gate_units(root, "state", "feat_x")
    return {open_unit(node, None) for node in nodes}


def test_the_node_groups_are_the_graphs_nodes() -> None:
    assert sorted(load_graph_file(_GRAPH).nodes) == sorted(
        (*_PLAN_NODES, *_FIX_NODES, *_OTHER_NODES)
    )


def test_a_fresh_plan_is_open_before_and_after_its_draft_is_written(root: Path) -> None:
    assert _units(root, _PLAN_NODES) == {_PLAN_1}
    _write(root, _INDEX_1, _plan(" ", " "))
    assert _units(root, _PLAN_NODES) == {_PLAN_1}
    assert _units(root, (*_FIX_NODES, *_OTHER_NODES)) == {None}


def test_a_plan_staged_but_not_committed_is_open(root: Path) -> None:
    _write(root, _INDEX_1, _plan(" ", " "))
    git(root, "add", _INDEX_1)
    assert _units(root, _PLAN_NODES) == {_PLAN_1}


def test_a_plan_with_no_entry_staged_but_not_committed_is_open_at_its_commit(root: Path) -> None:
    _write(root, _INDEX_1, _NOT_FIXABLE)
    git(root, "add", _INDEX_1)
    assert _units(root, ("commit_plan",)) == {_PLAN_1}


def test_a_plan_in_answer_mode_is_open_though_head_holds_it(root: Path) -> None:
    _committed(root, _INDEX_1, _NOT_FIXABLE)
    _answered(root, _INDEX_1)
    assert _units(root, _PLAN_NODES) == {_PLAN_1}
    _write(root, _INDEX_1, _plan(" ", " "))
    assert _units(root, _PLAN_NODES) == {_PLAN_1}
    assert _units(root, (*_FIX_NODES, *_OTHER_NODES)) == {None}
    _commit(root, _INDEX_1)
    assert _units(root, _PLAN_NODES) == {None}


def test_a_committed_plan_leaves_its_first_open_fix(root: Path) -> None:
    _committed(root, _INDEX_1, _plan(" ", " "))
    assert _units(root, _PLAN_NODES) == {None}
    assert _units(root, _FIX_NODES) == {"Finding 3 of gate round 1"}
    assert _units(root, _OTHER_NODES) == {None}


def test_the_open_fix_is_the_first_one_open_at_head(root: Path) -> None:
    _committed(root, _INDEX_1, _plan("x", " "))
    assert _units(root, _FIX_NODES) == {"Finding 1 of gate round 1"}
    _committed(root, _INDEX_1, _plan(" ", " "))
    _write(root, _INDEX_1, _plan("x", " "))
    assert _units(root, _FIX_NODES) == {"Finding 3 of gate round 1"}


def test_a_plan_with_no_open_entry_leaves_no_fix_and_opens_the_next_plan(root: Path) -> None:
    _committed(root, _INDEX_1, _plan("x", "x"))
    assert _units(root, _FIX_NODES) == {None}
    assert _units(root, ("write", "revise", "arch")) == {_PLAN_2}


@pytest.mark.parametrize("text", [_NOT_FIXABLE, _NOT_FIXABLE + "\nPark answer consumed: a\n"])
def test_a_landed_plan_with_no_entry_is_not_open_at_its_commit(root: Path, text: str) -> None:
    """The round has moved on, and the walk has not left the node."""
    _committed(root, _INDEX_1, text)
    assert _units(root, ("commit_plan",)) == {None}


def test_a_second_rounds_finding_of_the_same_number_is_another_unit(root: Path) -> None:
    _committed(root, _INDEX_1, _plan("x", "x"))
    _write(root, _INDEX_2, _plan(" ", " "))
    assert _units(root, _PLAN_NODES) == {_PLAN_2}
    _commit(root, _INDEX_2)
    assert _units(root, _PLAN_NODES) == {None}
    assert _units(root, _FIX_NODES) == {"Finding 3 of gate round 2"}


def test_a_recorded_unit_opens_nothing_by_itself(root: Path) -> None:
    _committed(root, _INDEX_1, _plan(" ", " "))
    open_unit = gate_units(root, "state", "feat_x")
    assert open_unit("pick", "Finding 3 of gate round 1") is None
    assert open_unit("implement", "Finding 1 of gate round 1") == "Finding 3 of gate round 1"


def test_a_plans_name_and_paths_are_its_rounds() -> None:
    assert plan_unit(2) == "the test fix plan of gate round 2"
    assert plan_round("the test fix plan of gate round 12") == 12
    assert plan_round("Finding 3 of gate round 2") is None
    assert plan_paths("state", "feat_x", 2) == (
        "state/test_fix_plans/feat_x_task_round_2.md",
        "state/test_fix_plans/feat_x_task_round_2/",
        "state/test_fix_plan_reviews/feat_x_task_round_2/",
    )
