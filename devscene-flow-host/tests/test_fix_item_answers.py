"""The rule this file exists to enforce: `FixItemAnswers` hands an answered question, archived or
not, to the one fix of the one round it names, and takes no pair of any other origin.
- `answered_after` is the highest review number a limit question named for that fix and that layer.
- `consumed` is ascending top-level indices alone: a fix that landed in this drive, a fix not open
  in this round's plan, and a question naming no fix unless the walk still waits at its node. A plan
  that cannot be read closes no fix.
- A round line keeps only the questions carrying it, `nodes` only those raised at one of them, and
  `names` decides which unit is a fix.
- A question raised at an `undelivered` node names no fix, archived or not.

The graph is the real `cli/templates/scripts/flows/user_review_fixes.graph.json`, read only; the
questions and the plan are planted under `tmp_path`. Every expected value is a literal written from
the task plan, never taken from the code under test.

Deliberately not covered:
- The rendering of the notes beyond its first line and the answer: `tests/test_loop_prompts.py`.
"""

from collections.abc import Callable, Collection
from pathlib import Path
from typing import Final

import pytest
from graphscene import Failed, FunctionNode, load_graph_file

from devscene_flow_host.host.call_failures import function_failure_park
from devscene_flow_host.host.fix_item_answers import FixItemAnswers
from devscene_flow_host.host.fix_item_row import FIX_ITEMS_FLOW, fix_item_row, names_fix

_GRAPH: Final = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_fixes.graph.json"
)
_ROUND_1: Final = "Finding 1 of user-review round 1"
_ROUND_2: Final = "Finding 1 of user-review round 2"
_FOLDER: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_1"


def _plant(root: Path, index: int, raised_by: str, body: str, *, archived: bool = False) -> None:
    directory = root / "state" / "clarifications" / "feat_x"
    if archived:
        directory = directory / "answered"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"question_{index}.md").write_text(
        f"Raised by: {raised_by} (script-driven planning)\n\n{body}", encoding="utf-8"
    )
    (directory / f"answer_{index}.md").write_text(f"Ruling {index}.\n", encoding="utf-8")


def _escalation(unit: str, *, node: str = "implement", reason: str = "blocker") -> str:
    return f"The A loop escalated at `{node}`, reason `{reason}`, on {unit}.\n"


def _limit(unit: str, layer: str, number: int) -> str:
    return (
        _escalation(unit, node="limit", reason="cap")
        + f"\nReview limit: {layer} — {_FOLDER}/review_{number}.md\n"
    )


def _failed_call(node_id: str) -> str:
    node = _GRAPH.nodes[node_id]
    assert isinstance(node, FunctionNode)
    return function_failure_park(node, Failed("agent", "the wrapper exited 1")).body


def _plan(root: Path, marks: str, *, suffix: str = "") -> None:
    """`marks` is one character per finding, from Finding 1 on: a space is open, `x` ticked."""
    index = root / "state" / "user_reviews" / f"feat_x_fix_plan{suffix}.md"
    index.parent.mkdir(parents=True, exist_ok=True)
    entries = [
        f"{k}. [{mark}] **Finding {k}** — f{k} _(layer: cli)_" for k, mark in enumerate(marks, 1)
    ]
    index.write_text(
        "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n" + "\n".join(entries) + "\n",
        encoding="utf-8",
    )


def _answers(root: Path, number: int = 1) -> FixItemAnswers:
    return FixItemAnswers(
        _GRAPH, fix_item_row(number), repo_root=root, state_dir="state", branch="feat_x"
    )


def test_the_flow_constant_is_the_graphs_own() -> None:
    assert _GRAPH.flow == FIX_ITEMS_FLOW


# --- Delivery ----------------------------------------------------------------------------------


def test_an_answer_of_round_1_never_reaches_the_same_finding_of_round_2(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1))
    answers = _answers(tmp_path, 2)
    assert answers.notes_for(_ROUND_2) == ""
    assert "Ruling 1." in answers.notes_for(_ROUND_1)


def test_an_answer_at_a_function_node_is_delivered(tmp_path: Path) -> None:
    body = _escalation(_ROUND_1, node="commit", reason="no_work")
    _plant(tmp_path, 1, "user_review_fixes commit", body)
    assert "Ruling 1." in _answers(tmp_path).notes_for(_ROUND_1)


def test_an_archived_answer_is_delivered_but_never_consumed(tmp_path: Path) -> None:
    _plan(tmp_path, " ")
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1), archived=True)
    _plant(tmp_path, 2, "user_review_fixes push", _failed_call("push"), archived=True)
    answers = _answers(tmp_path)

    notes = answers.notes_for(_ROUND_1)

    assert notes.startswith(
        "context_notes: answered escalation of Finding 1 of user-review round 1 — "
        "state/clarifications/feat_x/answered/question_1.md, "
        "state/clarifications/feat_x/answered/answer_1.md\n"
    )
    assert "Ruling 1." in notes
    answers.unit_committed(_ROUND_1)
    assert answers.consumed(()) == ()


def test_archived_and_top_level_answers_are_delivered_in_index_order(tmp_path: Path) -> None:
    _plant(tmp_path, 2, "user_review_fixes implement", _escalation(_ROUND_1), archived=True)
    _plant(tmp_path, 10, "user_review_fixes implement", _escalation(_ROUND_1))
    notes = _answers(tmp_path).notes_for(_ROUND_1)
    assert 0 < notes.index("Ruling 2.") < notes.index("Ruling 10.")


def test_an_index_in_both_places_is_the_top_level_pair(tmp_path: Path) -> None:
    _plan(tmp_path, "x")
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1), archived=True)
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1))
    answers = _answers(tmp_path)
    assert answers.notes_for(_ROUND_1).count("Ruling 1.") == 1
    assert answers.consumed(()) == (1,)


def test_a_pair_of_any_other_origin_is_never_taken(tmp_path: Path) -> None:
    _plan(tmp_path, "x")
    for index, raised_by in enumerate(
        ("task_implementation implement", "implement", "commit", "Phase A", "user_review_fixes"), 1
    ):
        _plant(tmp_path, index, raised_by, _escalation(_ROUND_1))
    answers = _answers(tmp_path)
    assert answers.notes_for(_ROUND_1) == ""
    answers.unit_committed(_ROUND_1)
    assert answers.consumed(()) == ()


# --- Undelivered nodes -------------------------------------------------------------------------


_NEXT_FIX: Final = "Finding 2 of user-review round 1"


def _after_commit_answers(root: Path) -> FixItemAnswers:
    return FixItemAnswers(
        _GRAPH,
        fix_item_row(1),
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        undelivered=("push", "close_push"),
    )


@pytest.mark.parametrize("node", ["push", "close_push"])
def test_an_undelivered_nodes_answer_reaches_no_fix_and_is_consumed_once_the_walk_left(
    tmp_path: Path, node: str
) -> None:
    _plan(tmp_path, "x ")
    body = _escalation(_NEXT_FIX, node=node, reason="branch_gone")
    _plant(tmp_path, 1, f"user_review_fixes {node}", body)

    delivering = _answers(tmp_path)
    assert "Ruling 1." in delivering.notes_for(_NEXT_FIX)
    assert delivering.consumed(()) == ()

    answers = _after_commit_answers(tmp_path)
    assert answers.notes_for(_NEXT_FIX) == ""
    answers.unit_committed(_NEXT_FIX)
    assert answers.consumed((node,)) == ()
    assert answers.consumed(()) == (1,)


def test_an_answer_at_commit_is_delivered_beside_the_undelivered_nodes(tmp_path: Path) -> None:
    _plan(tmp_path, "x ")
    body = _escalation(_NEXT_FIX, node="commit", reason="no_work")
    _plant(tmp_path, 1, "user_review_fixes commit", body)
    answers = _after_commit_answers(tmp_path)
    assert "Ruling 1." in answers.notes_for(_NEXT_FIX)
    assert answers.consumed(()) == ()
    answers.unit_committed(_NEXT_FIX)
    assert answers.consumed(()) == (1,)


def test_an_archived_answer_at_an_undelivered_node_reaches_no_fix(tmp_path: Path) -> None:
    _plan(tmp_path, "x ")
    at_push = _escalation(_NEXT_FIX, node="push", reason="branch_gone")
    _plant(tmp_path, 1, "user_review_fixes push", at_push, archived=True)
    at_commit = _escalation(_NEXT_FIX, node="commit", reason="no_work")
    _plant(tmp_path, 2, "user_review_fixes commit", at_commit, archived=True)

    assert "Ruling 1." in _answers(tmp_path).notes_for(_NEXT_FIX)
    answers = _after_commit_answers(tmp_path)
    notes = answers.notes_for(_NEXT_FIX)
    assert "Ruling 1." not in notes
    assert "Ruling 2." in notes
    assert answers.consumed(()) == ()


# --- answered_after ----------------------------------------------------------------------------


def test_a_limit_answer_counts_for_its_own_fix_and_layer_only(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes limit", _limit(_ROUND_1, "cli", 4))
    answers = _answers(tmp_path)
    assert answers.answered_after(_ROUND_1, "cli") == 4
    assert answers.answered_after(_ROUND_1, "plugin") == -1
    assert answers.answered_after(_ROUND_2, "cli") == -1
    assert answers.answered_after("Finding 2 of user-review round 1", "cli") == -1


def test_the_highest_limit_answer_counts_archived_ones_included(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes limit", _limit(_ROUND_1, "cli", 9), archived=True)
    _plant(tmp_path, 2, "user_review_fixes review", _limit(_ROUND_1, "cli", 4))
    assert _answers(tmp_path).answered_after(_ROUND_1, "cli") == 9


def test_an_answer_naming_no_review_leaves_the_count_alone(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1))
    assert _answers(tmp_path).answered_after(_ROUND_1, "cli") == -1


# --- consumed ----------------------------------------------------------------------------------


def test_every_answer_of_a_landed_fix_is_consumed_and_an_open_fixs_is_not(tmp_path: Path) -> None:
    # The plan still lists Finding 1 open, so only its landing can consume its answers.
    _plan(tmp_path, "  ")
    _plant(tmp_path, 10, "user_review_fixes limit", _limit(_ROUND_1, "cli", 4))
    _plant(tmp_path, 2, "user_review_fixes implement", _escalation(_ROUND_1))
    other = _escalation("Finding 2 of user-review round 1")
    _plant(tmp_path, 3, "user_review_fixes implement", other)
    answers = _answers(tmp_path)
    assert answers.consumed(()) == ()
    answers.unit_committed(_ROUND_1)
    assert answers.consumed(()) == (2, 10)


def test_an_answer_for_a_fix_not_open_in_this_rounds_plan_is_consumed(tmp_path: Path) -> None:
    _plan(tmp_path, " ")
    _plan(tmp_path, " x", suffix="_2")
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1))
    _plant(tmp_path, 2, "user_review_fixes implement", _escalation(_ROUND_2))
    ticked = _escalation("Finding 2 of user-review round 2")
    _plant(tmp_path, 3, "user_review_fixes implement", ticked)
    absent = _escalation("Finding 7 of user-review round 2")
    _plant(tmp_path, 4, "user_review_fixes implement", absent)
    # A closed fix's answer is finished with, even where the walk waits at its node.
    assert _answers(tmp_path, 2).consumed(("implement",)) == (1, 3, 4)


def test_a_failed_calls_answer_is_consumed_unless_the_walk_waits_at_its_node(
    tmp_path: Path,
) -> None:
    _plan(tmp_path, " ")
    _plant(tmp_path, 1, "user_review_fixes push", _failed_call("push"))
    _plant(tmp_path, 2, "user_review_fixes commit", _failed_call("commit"))
    answers = _answers(tmp_path)
    assert answers.consumed(()) == (1, 2)
    assert answers.consumed(("push",)) == (2,)


def test_an_escalation_with_no_open_fix_is_read_as_naming_none(tmp_path: Path) -> None:
    _plan(tmp_path, "x")
    unit = "no open entry of `state/user_reviews/feat_x_fix_plan.md`"
    body = _escalation(unit, node="close_push", reason="branch_gone")
    _plant(tmp_path, 1, "user_review_fixes close_push", body)
    answers = _answers(tmp_path)
    assert answers.consumed(("close_push",)) == ()
    assert answers.consumed(()) == (1,)


def test_a_plan_that_cannot_be_read_closes_no_fix(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_1))
    _plant(tmp_path, 2, "user_review_fixes pick", _failed_call("pick"))
    assert _answers(tmp_path).consumed(()) == (2,)


# --- A round's test fixes ----------------------------------------------------------------------


_GATE_1: Final = "Finding 1 of gate round 1 of user-review round 1"
_GATE_2: Final = "Finding 1 of gate round 1 of user-review round 2"


def _round_answers(
    root: Path,
    *,
    names: Callable[[str], bool] = names_fix,
    round_line: str | None = None,
    nodes: Collection[str] | None = None,
) -> FixItemAnswers:
    return FixItemAnswers(
        _GRAPH,
        fix_item_row(2),
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        names=names,
        round_line=round_line,
        nodes=nodes,
    )


def test_a_round_line_keeps_only_that_rounds_pairs(tmp_path: Path) -> None:
    _plan(tmp_path, " ", suffix="_2")
    line_2 = "\nRun gates: user-review round 2\n"
    line_1 = "\nRun gates: user-review round 1\n"
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_2) + line_2)
    _plant(tmp_path, 2, "user_review_fixes implement", _escalation(_ROUND_2) + line_1)
    body = _escalation(_ROUND_2) + line_2
    _plant(tmp_path, 3, "user_review_fixes implement", body, archived=True)
    answers = _round_answers(tmp_path, round_line="Run gates: user-review round 2")

    notes = answers.notes_for(_ROUND_2)

    assert "Ruling 1." in notes
    assert "Ruling 2." not in notes
    assert "Ruling 3." in notes
    answers.unit_committed(_ROUND_2)
    assert answers.consumed(()) == (1,)


def test_nodes_drop_a_pair_raised_at_another_node(tmp_path: Path) -> None:
    _plan(tmp_path, "x", suffix="_2")
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_ROUND_2))
    _plant(tmp_path, 2, "user_review_fixes limit", _limit(_ROUND_2, "cli", 4))
    body = _escalation(_ROUND_2, node="commit", reason="no_work")
    _plant(tmp_path, 3, "user_review_fixes commit", body)
    answers = _round_answers(tmp_path, nodes={"implement", "limit"})

    notes = answers.notes_for(_ROUND_2)

    assert "Ruling 1." in notes
    assert "Ruling 2." in notes
    assert "Ruling 3." not in notes
    assert answers.consumed(()) == (1, 2)


def test_a_names_predicate_decides_which_unit_is_a_fix(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes implement", _escalation(_GATE_2))
    _plant(tmp_path, 2, "user_review_fixes implement", _escalation(_GATE_1))
    answers = _round_answers(tmp_path, names=lambda unit: unit == _GATE_2)

    assert "Ruling 1." in answers.notes_for(_GATE_2)
    assert "Ruling 1." not in answers.notes_for(_GATE_1)
    # No plan is planted, so only a landing closes a named fix; `_GATE_1` names none.
    assert answers.consumed(()) == (2,)
    answers.unit_committed(_GATE_2)
    assert answers.consumed(()) == (1, 2)


def test_a_limit_answer_counts_for_the_accepted_unit(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "user_review_fixes limit", _limit(_GATE_2, "cli", 3))
    _plant(tmp_path, 2, "user_review_fixes limit", _limit(_GATE_1, "cli", 5))
    answers = _round_answers(tmp_path, names=lambda unit: unit == _GATE_2)
    assert answers.answered_after(_GATE_2, "cli") == 3
    assert answers.answered_after(_GATE_1, "cli") == -1


def test_with_no_clarification_folder_there_is_nothing(tmp_path: Path) -> None:
    _plan(tmp_path, " ")
    answers = _answers(tmp_path)
    assert answers.notes_for(_ROUND_1) == ""
    assert answers.answered_after(_ROUND_1, "cli") == -1
    assert answers.consumed(()) == ()
