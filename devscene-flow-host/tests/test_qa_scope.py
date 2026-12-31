"""The rule this file exists to enforce: `TASK_QA` and `round_qa(number)` hold the values in which
the interactive tests of a task run and of a user-review round differ; each reads its own test
rounds and requires its own screened inputs; and a user-review round's open nodes and answered pairs
are those of its own questions alone, never another round's or the task run's.

Every file is planted under `tmp_path`; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- How each reader and each screening check judges its files: `test_ui_test_rounds.py`,
  `test_screened_prompt.py`, `test_round_parks.py`, `test_row_walk.py`.
"""

import os
from dataclasses import asdict, replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import FlowGraph, load_graph_file

from devscene_flow_host.host.qa_scope import TASK_QA, QaScope, round_qa
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.records.clarifications import AnsweredPair
from round_fixtures import commit, git, init_repo

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_TASK_GRAPH: Final = _FLOWS / "task_interactive_tests.graph.json"
_QUESTIONS: Final = "state/clarifications/feat_x"
_ROUND_1: Final = "Interactive tests: user-review round 1"
_ROUND_2: Final = "Interactive tests: user-review round 2"
_TASK_FLOW: Final = "task_interactive_tests"
_ROUND_FLOW: Final = "user_review_interactive_tests"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
# The SHA-256 of `abc`.
_ABC: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def _task_graph() -> FlowGraph:
    return load_graph_file(_TASK_GRAPH)


def _round_graph() -> FlowGraph:
    return replace(_task_graph(), flow=_ROUND_FLOW)


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _question(
    root: Path, n: int, flow: str, node: str, line: str, *, answered: bool = False
) -> None:
    origin = f"{flow} {node} (script-driven planning)"
    text = f"# Question\n\nRaised by: {origin}\n\n{line}\n\n## Q1\n\nWhich one?\n"
    _write(root, f"{_QUESTIONS}/question_{n}.md", text)
    if answered:
        _write(root, f"{_QUESTIONS}/answer_{n}.md", "This one.\n")


def _pair(n: int, flow: str, node: str) -> AnsweredPair:
    return AnsweredPair(
        index=n,
        question=f"{_QUESTIONS}/question_{n}.md",
        answer=f"{_QUESTIONS}/answer_{n}.md",
        raised_by=f"{flow} {node} (script-driven planning)",
    )


def test_the_task_runs_scope() -> None:
    assert asdict(TASK_QA) == {
        "flow": "task_interactive_tests",
        "entry": "E",
        "review_round": None,
        "heartbeat_tag": "E",
        "title_prefix": "Phase E",
        "park_line": None,
        "reentry_command": "/devscene:branch-start-plan-autonomous",
    }


def test_a_user_review_rounds_scope() -> None:
    assert asdict(round_qa(3)) == {
        "flow": "user_review_interactive_tests",
        "entry": "R4",
        "review_round": 3,
        "heartbeat_tag": "QA",
        "title_prefix": "Interactive tests of user-review round 3",
        "park_line": "Interactive tests: user-review round 3",
        "reentry_command": "/devscene:branch-start-user-review-fix-autonomous",
    }


def _plant_questions(root: Path, *, answered: bool) -> None:
    _question(root, 1, _ROUND_FLOW, "server", _ROUND_1, answered=answered)
    _question(root, 2, _TASK_FLOW, "test", "The tester has a question.", answered=answered)
    _question(root, 3, _ROUND_FLOW, "test", _ROUND_2, answered=answered)
    _question(root, 4, _ROUND_FLOW, "resolve", "No round line.", answered=answered)
    _question(root, 5, _ROUND_FLOW, "no_such_node", _ROUND_2, answered=answered)
    _question(root, 6, _ROUND_FLOW, "conclude", _ROUND_2, answered=answered)
    _question(root, 7, _ROUND_FLOW, "test", _ROUND_2, answered=answered)


def test_a_rounds_open_nodes_are_its_own_questions(tmp_path: Path) -> None:
    _plant_questions(tmp_path, answered=False)
    place = (tmp_path, "state", "feat_x")
    assert round_qa(2).open_nodes(_round_graph(), *place) == ("test", "conclude")
    assert round_qa(1).open_nodes(_round_graph(), *place) == ("server",)
    assert round_qa(3).open_nodes(_round_graph(), *place) == ()
    assert TASK_QA.open_nodes(_task_graph(), *place) == ("test",)
    assert round_qa(2).answered_pairs(_round_graph(), *place) == []


def test_a_rounds_answered_pairs_are_its_own_questions(tmp_path: Path) -> None:
    _plant_questions(tmp_path, answered=True)
    place = (tmp_path, "state", "feat_x")
    assert round_qa(2).answered_pairs(_round_graph(), *place) == [
        _pair(3, _ROUND_FLOW, "test"),
        _pair(6, _ROUND_FLOW, "conclude"),
        _pair(7, _ROUND_FLOW, "test"),
    ]
    assert round_qa(1).answered_pairs(_round_graph(), *place) == [_pair(1, _ROUND_FLOW, "server")]
    assert round_qa(3).answered_pairs(_round_graph(), *place) == []
    assert TASK_QA.answered_pairs(_task_graph(), *place) == [_pair(2, _TASK_FLOW, "test")]
    assert round_qa(2).open_nodes(_round_graph(), *place) == ()


def _plant_screened(root: Path, header: str, *paths: str) -> None:
    lines = "".join(f"  - screened: {path} sha256={_ABC}\n" for path in paths)
    _write(root, _LEDGER, f"# Flow progress — feat_x   ({header})\n\n## Planning\n{lines}")
    for path in paths:
        _write(root, path, "abc")


def _refusal(scope: QaScope, root: Path) -> str:
    with pytest.raises(PromptEdited) as raised:
        scope.require_screened(root, "state", "feat_x")
    return str(raised.value)


def test_the_task_run_requires_its_screened_prompt(tmp_path: Path) -> None:
    _plant_screened(tmp_path, "engine: task", _PROMPT)
    TASK_QA.require_screened(tmp_path, "state", "feat_x")
    _write(tmp_path, _PROMPT, "abcd")
    assert _refusal(TASK_QA, tmp_path) == "the task prompt has changed since it was screened"


def test_a_round_requires_its_screened_review_and_no_later_one(tmp_path: Path) -> None:
    _plant_screened(tmp_path, "engine: user_review, round 1", _REVIEW)
    _write(tmp_path, _REVIEW_2, "never screened")
    round_qa(1).require_screened(tmp_path, "state", "feat_x")
    _write(tmp_path, _REVIEW, "abcd")
    assert _refusal(round_qa(1), tmp_path) == (
        "the review file state/user_reviews/feat_x_review.md was not screened as it is now"
    )


def test_a_round_counts_its_own_test_rounds_and_the_task_run_the_branchs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    root = tmp_path / "repo"
    init_repo(root)
    git(root, "commit", "-q", "--allow-empty", "-m", "one")
    index = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
    fixed = "## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Finding 1** — One\n"
    commit(root, [_write(root, index, fixed)], "a failed round of the task run")
    ledger = "# Flow progress — feat_x   (engine: user_review, round 1)\n\n- [ ] R4. Tests\n"
    commit(root, [_write(root, _LEDGER, ledger)], "the round's ledger")

    of_the_task = TASK_QA.test_round(root, "state", "feat_x")
    assert (of_the_task.failed, of_the_task.number) == (1, 2)
    of_the_round = round_qa(1).test_round(root, "state", "feat_x")
    assert (of_the_round.failed, of_the_round.number) == (0, 2)
