"""The rule this file exists to enforce: `resolve_gate_round` derives the round and its arm as
`### G.0 Resolve the round` does — 1 + the complete indices, then pending an answer → `answer`,
tracked with a `[ ]` entry → `fix`, untracked or none → `run` — and an answered `fixable: 0` index
is never counted complete while it is pending an answer; `gate_answer_pairs` gives, on the `answer`
arm only, every top-level or `answered/` pair naming the round's index, ascending; and
`MAX_GATE_ROUNDS` is G.5's 5.

Every repository is planted under `tmp_path` with `git init`, its indices committed or left in the
working tree, with the machine's `git` configuration shut out; every expected `GateRound` is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- A `RecordError` from a reader, which passes through unchanged: each reader's own suite asserts
  its messages.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.host.gate_rounds import (
    MAX_GATE_ROUNDS,
    TASK_GATE_KEY,
    GateAnswerPair,
    GateRound,
    gate_answer_pairs,
    resolve_gate_round,
)
from round_fixtures import commit, git

_STATE = "harness-runs"
_INDEX_1 = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_INDEX_2 = "harness-runs/test_fix_plans/feat_x_task_round_2.md"
_OPEN = "# Index\n\nEach entry opens `[ ]`.\n\n1. [ ] **Fix 1** — a\n"
_DONE = "# Index\n\nEach entry opens `[ ]`.\n\n1. [x] **Fix 1** — a\n"
_NOT_FIXABLE = "# Index\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> Path:
    git(root, "init", "-q", "-b", "feat_x")
    return root


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _committed(root: Path, rel: str, text: str) -> None:
    commit(root, [_write(root, rel, text)], f"plant {rel}")


def _answered_pair(root: Path, branch: str, names: str, *, answered: bool = True) -> None:
    question = f"Raised by: Phase G gates\n\n{names}\n"
    _write(root, f"harness-runs/clarifications/{branch}/question_1.md", question)
    if answered:
        _write(root, f"harness-runs/clarifications/{branch}/answer_1.md", "Ship it.\n")


def test_no_index_runs_round_one(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    assert resolve_gate_round(root, _STATE, "feat_x", TASK_GATE_KEY) == GateRound(1, "run")


def test_an_untracked_draft_runs_its_round(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _INDEX_1, _OPEN)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(1, "run")


def test_a_tracked_index_with_an_open_entry_is_fixed(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _OPEN)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(1, "fix")


def test_a_tracked_index_with_every_entry_ticked_is_complete(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _DONE)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(2, "run")


def test_an_answered_not_fixable_index_is_pending_an_answer(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _NOT_FIXABLE)
    _answered_pair(root, "feat_x", _INDEX_1)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(1, "answer")


def test_a_not_fixable_index_with_no_answer_is_complete(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _NOT_FIXABLE)
    _answered_pair(root, "feat_x", _INDEX_1, answered=False)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(2, "run")


def test_a_consumed_answer_is_complete(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _NOT_FIXABLE + "\nPark answer consumed: question_1.md\n")
    _answered_pair(root, "feat_x", _INDEX_1)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(2, "run")


def test_an_answered_index_with_a_later_round_beside_it_is_complete(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _NOT_FIXABLE)
    _committed(root, _INDEX_2, _OPEN)
    _answered_pair(root, "feat_x", _INDEX_1)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(2, "fix")


def test_a_modified_answer_mode_revision_is_still_pending_an_answer(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _committed(root, _INDEX_1, _NOT_FIXABLE)
    _write(root, _INDEX_1, _OPEN)
    _answered_pair(root, "feat_x", _INDEX_1)
    assert resolve_gate_round(root, _STATE, "feat_x", "task") == GateRound(1, "answer")


def test_a_branch_with_a_slash_reads_its_own_indices_and_answers(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    index = "harness-runs/test_fix_plans/feat/x_task_round_1.md"
    _committed(root, index, _NOT_FIXABLE)
    _answered_pair(root, "feat/x", index)
    assert resolve_gate_round(root, _STATE, "feat/x", "task") == GateRound(1, "answer")


_CLARIFICATIONS = "harness-runs/clarifications/feat_x"
_NAMES_INDEX_1 = f"Raised by: Phase G gates\n\n{_INDEX_1}\n"


def test_the_answer_arm_yields_every_pair_naming_its_index_ascending(tmp_path: Path) -> None:
    _write(tmp_path, f"{_CLARIFICATIONS}/question_2.md", _NAMES_INDEX_1)
    _write(tmp_path, f"{_CLARIFICATIONS}/answer_2.md", "Ship it.\n")
    _write(tmp_path, f"{_CLARIFICATIONS}/answered/question_1.md", _NAMES_INDEX_1)
    _write(tmp_path, f"{_CLARIFICATIONS}/answered/answer_1.md", "Ship it.\n")
    assert gate_answer_pairs(tmp_path, _STATE, "feat_x", "task", GateRound(1, "answer")) == (
        GateAnswerPair(
            1,
            "harness-runs/clarifications/feat_x/answered/question_1.md",
            "harness-runs/clarifications/feat_x/answered/answer_1.md",
        ),
        GateAnswerPair(
            2,
            "harness-runs/clarifications/feat_x/question_2.md",
            "harness-runs/clarifications/feat_x/answer_2.md",
        ),
    )


def test_a_question_naming_another_rounds_index_is_not_yielded(tmp_path: Path) -> None:
    _write(tmp_path, f"{_CLARIFICATIONS}/question_1.md", _NAMES_INDEX_1)
    _write(tmp_path, f"{_CLARIFICATIONS}/answer_1.md", "Ship it.\n")
    assert gate_answer_pairs(tmp_path, _STATE, "feat_x", "task", GateRound(2, "answer")) == ()


@pytest.mark.parametrize("gate_round", [GateRound(1, "run"), GateRound(1, "fix")])
def test_a_run_or_fix_arm_yields_no_pair(tmp_path: Path, gate_round: GateRound) -> None:
    _write(tmp_path, f"{_CLARIFICATIONS}/question_1.md", _NAMES_INDEX_1)
    _write(tmp_path, f"{_CLARIFICATIONS}/answer_1.md", "Ship it.\n")
    assert gate_answer_pairs(tmp_path, _STATE, "feat_x", "task", gate_round) == ()


def test_the_round_cap_is_five_gate_runs() -> None:
    assert MAX_GATE_ROUNDS == 5
