"""The rule this file exists to enforce: G.2's prompts are the core's templates with every token
filled from the tree, and the `Park answer:` clause is present only when G.0's round has answer
pairs.

Every record is planted under `tmp_path`, each git repository with the machine's configuration
shut out; every expected prompt is a literal written from
`plugin/instructions/plan_orchestration_instructions_core.md` →
`### G.2 Write and review the test fix plan`, never taken from the output of the code under test.

Deliberately not covered:
- Reading returns and narrating heartbeats: `tests/test_fix_plan_executor.py`.
- The parks: `tests/test_gate_parks.py`.
- The templates' agreement with the core: `tests/test_run_gates_agreement.py`.
"""

import os
from pathlib import Path

import pytest
from graphscene import Dispatch

from devscene_flow_host.host.fix_plan_prompts import FixPlanMemory, FixPlanPromptBuilder
from round_fixtures import PASS_BODY, commit, git, plant_review

_STATE = "state"
_BRANCH = "b"
_INDEX_1 = "state/test_fix_plans/b_task_round_1.md"
_DONE = "# Index\n\nEach entry opens `[ ]`.\n\n1. [x] **Fix 1** — a\n"
_NOT_FIXABLE = "# Index\n\n## Not fixable on this branch\n\n- a\n"
_FINDINGS = "state/test_fix_plan_reviews/b_task_round_1/review_0.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _committed(root: Path, rel: str, text: str) -> None:
    git(root, "init", "-q", "-b", _BRANCH)
    commit(root, [_write(root, rel, text)], f"plant {rel}")


def _builder(root: Path, memory: FixPlanMemory | None = None) -> FixPlanPromptBuilder:
    return FixPlanPromptBuilder(
        repo_root=root, state_dir=_STATE, branch=_BRANCH, memory=memory or FixPlanMemory()
    )


def _dispatch(node: str, agent: str = "test-fix-plan-writer") -> Dispatch:
    return Dispatch(node, agent, None, {"iteration": 3}, None, None, (), ())


def test_a_first_write_names_no_earlier_log_and_carries_no_clause(tmp_path: Path) -> None:
    assert _builder(tmp_path)(_dispatch("write")) == (
        "Write the test fix plan. Branch: b. Test log: state/test_run_logs/b/task_round_1.log. "
        "Earlier logs: none. Output: state/test_fix_plans/b_task_round_1.md."
    )


def test_a_round_two_write_names_round_ones_log(tmp_path: Path) -> None:
    _committed(tmp_path, _INDEX_1, _DONE)
    _write(tmp_path, "state/test_run_logs/b/task_round_1.log", "FAILED\n")
    assert _builder(tmp_path)(_dispatch("write")) == (
        "Write the test fix plan. Branch: b. Test log: state/test_run_logs/b/task_round_2.log. "
        "Earlier logs: state/test_run_logs/b/task_round_1.log. "
        "Output: state/test_fix_plans/b_task_round_2.md."
    )


def test_an_answer_dispatch_carries_every_pair_in_the_clause(tmp_path: Path) -> None:
    _committed(tmp_path, _INDEX_1, _NOT_FIXABLE)
    for n in (1, 2):
        _write(tmp_path, f"state/clarifications/b/question_{n}.md", f"Names {_INDEX_1}\n")
        _write(tmp_path, f"state/clarifications/b/answer_{n}.md", "Ship it.\n")
    assert _builder(tmp_path)(_dispatch("answer")) == (
        "Write the test fix plan. Branch: b. Test log: state/test_run_logs/b/task_round_1.log. "
        "Earlier logs: none. Output: state/test_fix_plans/b_task_round_1.md. "
        "Park answer: state/clarifications/b/question_1.md + state/clarifications/b/answer_1.md; "
        "state/clarifications/b/question_2.md + state/clarifications/b/answer_2.md."
    )


def test_a_revision_names_the_recorded_findings_file(tmp_path: Path) -> None:
    memory = FixPlanMemory()
    memory.record(_FINDINGS)
    assert _builder(tmp_path, memory)(_dispatch("revise")) == (
        "Revise the test fix plan at state/test_fix_plans/b_task_round_1.md per architecture "
        "findings: state/test_fix_plan_reviews/b_task_round_1/review_0.md."
    )


def test_a_revision_with_no_recorded_findings_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no recorded architecture findings file"):
        _builder(tmp_path)(_dispatch("revise"))


def test_the_gate_takes_the_next_free_review_index(tmp_path: Path) -> None:
    plant_review(tmp_path / "state/test_fix_plan_reviews/b_task_round_1", 0, PASS_BODY)
    assert _builder(tmp_path)(_dispatch("gate", "architecture-reviewer")) == (
        "story_path: state/test_fix_plans/b_task_round_1.md\n"
        "task_files_dir: state/test_fix_plans/b_task_round_1/\n"
        "prompt_path: state/test_run_logs/b/task_round_1.log\n"
        "findings_folder: state/test_fix_plan_reviews/b_task_round_1/\n"
        "iteration: 1"
    )


@pytest.mark.parametrize(
    ("node", "agent"),
    [("other", "test-fix-plan-writer"), ("gate", "test-fix-plan-writer"), ("write", "x")],
)
def test_an_unknown_node_or_agent_is_refused(tmp_path: Path, node: str, agent: str) -> None:
    with pytest.raises(ValueError, match="builds no prompt"):
        _builder(tmp_path)(_dispatch(node, agent))


def test_a_repeated_dispatch_returns_its_earlier_text(tmp_path: Path) -> None:
    memory = FixPlanMemory()
    memory.record(_FINDINGS)
    builder = _builder(tmp_path, memory)
    first = builder(_dispatch("revise"))
    memory.record("state/elsewhere.md")
    assert builder(_dispatch("revise")) == first
