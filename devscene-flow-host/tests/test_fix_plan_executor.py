"""The rule this file exists to enforce: a `test-fix-plan-writer` `returned` becomes `returned` or
`unfixable` only after its `fix_plan_file` names this round's index and that file exists; an
architecture gate `FAIL` is recorded only with its findings file; each G.2 dispatch narrates its
heartbeat before the inner call; and an untracked draft is cleared before `write` alone.

Every repository is a real `git init` under `tmp_path` with the machine's configuration shut out,
the inner executor is a stub returning planted results and `documents` a planted mapping; every
expected reason and narration line is a literal written from the task plan, never taken from the
output of the code under test.

Deliberately not covered:
- Routing, parks and prompts: the graph, `tests/test_gate_parks.py` and
  `tests/test_fix_plan_prompts.py`.
- The removal rule's own cases — a tracked folder, a folder holding a tracked file:
  `tests/test_stale_review.py`.
"""

import asyncio
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed, Dispatch, Failed, NodeResult

from devscene_flow_host.host.fix_plan_executor import FixPlanExecutor
from devscene_flow_host.host.fix_plan_prompts import FixPlanMemory
from round_fixtures import commit, init_repo

_STATE: Final = "state"
_BRANCH: Final = "b"
_INDEX: Final = "state/test_fix_plans/b_task_round_1.md"
_FOLDER: Final = "state/test_fix_plans/b_task_round_1/"
_FINDINGS: Final = "state/test_fix_plan_reviews/b_task_round_1/review_0.md"
_OPEN: Final = "# Index\n\n1. [ ] **Fix 1** — a\n"
_WRITER_LINE: Final = "[G · test-fix-plan · iter 0] → test-fix-plan-writer"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Inner:
    def __init__(self, result: NodeResult, events: list[str]) -> None:
        self._result = result
        self._events = events

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self._events.append(f"inner {dispatch.node}")
        return self._result


def _repo(root: Path) -> None:
    init_repo(root)
    (root / "README.md").write_text("repo\n", encoding="utf-8")
    commit(root, [root / "README.md"], "one")


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _dispatch(node: str, agent: str, iteration: int = 0) -> Dispatch:
    return Dispatch(node, agent, None, {"iteration": iteration}, None, None, (), ())


def _run(
    root: Path,
    result: NodeResult,
    dispatch: Dispatch,
    *,
    documents: Mapping[str, Mapping[str, object]] | None = None,
    memory: FixPlanMemory | None = None,
    events: list[str] | None = None,
) -> NodeResult:
    lines = [] if events is None else events
    returns = {} if documents is None else documents
    executor = FixPlanExecutor(
        _Inner(result, lines),
        repo_root=root,
        state_dir=_STATE,
        branch=_BRANCH,
        memory=memory or FixPlanMemory(),
        documents=returns.get,
        narrate=lines.append,
    )
    return asyncio.run(executor.run(dispatch))


def _returned(root: Path, document: Mapping[str, object], node: str = "write") -> NodeResult:
    return _run(
        root,
        Completed("returned", None),
        _dispatch(node, "test-fix-plan-writer"),
        documents={node: document},
    )


def _writer_document(**fields: object) -> dict[str, object]:
    return {
        "outcome": "returned",
        "fix_plan_file": _INDEX,
        "fix_plan_dir": _FOLDER,
        "fixable": 2,
        "not_fixable": 0,
        **fields,
    }


class _Drafting:
    """An inner `write` that writes the round's index, as the writer does."""

    def __init__(self, root: Path) -> None:
        self._root = root

    async def run(self, dispatch: Dispatch) -> NodeResult:
        _write(self._root, _INDEX, _OPEN)
        return Completed("returned", None)


def _write_returned(root: Path, document: Mapping[str, object]) -> NodeResult:
    executor = FixPlanExecutor(
        _Drafting(root),
        repo_root=root,
        state_dir=_STATE,
        branch=_BRANCH,
        memory=FixPlanMemory(),
        documents={"write": document}.get,
        narrate=lambda line: None,
    )
    return asyncio.run(executor.run(_dispatch("write", "test-fix-plan-writer")))


def test_a_returned_with_fixable_failures_stays_returned(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _write_returned(tmp_path, _writer_document(fixable=2)) == Completed("returned", None)


def test_a_returned_with_nothing_fixable_is_unfixable(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _write_returned(tmp_path, _writer_document(fixable=0)) == Completed("unfixable", None)


def test_an_absolute_fix_plan_file_under_the_root_is_read_repo_relative(tmp_path: Path) -> None:
    _repo(tmp_path)
    document = _writer_document(fix_plan_file=str(tmp_path / _INDEX))
    assert _write_returned(tmp_path, document) == Completed("returned", None)


def test_a_returned_with_no_fix_plan_file_fails_infra(tmp_path: Path) -> None:
    _repo(tmp_path)
    document = _writer_document()
    del document["fix_plan_file"]
    assert _returned(tmp_path, document) == Failed("infra", "returned carries no fix_plan_file")


def test_a_returned_naming_another_index_fails_the_agent(tmp_path: Path) -> None:
    _repo(tmp_path)
    document = _writer_document(fix_plan_file="state/test_fix_plans/b_task_round_2.md")
    assert _returned(tmp_path, document) == Failed(
        "agent",
        "test-fix-plan-writer returned names state/test_fix_plans/b_task_round_2.md, "
        "not state/test_fix_plans/b_task_round_1.md",
    )


def test_a_returned_that_wrote_no_index_fails_the_agent(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _returned(tmp_path, _writer_document()) == Failed(
        "agent",
        "test-fix-plan-writer returned named state/test_fix_plans/b_task_round_1.md "
        "but wrote no file",
    )


def test_a_returned_with_no_integer_fixable_fails_infra(tmp_path: Path) -> None:
    _repo(tmp_path)
    document = _writer_document(fixable="2")
    assert _write_returned(tmp_path, document) == Failed("infra", "returned carries no fixable")


def test_questions_and_blocker_pass_unchanged(tmp_path: Path) -> None:
    _repo(tmp_path)
    questions = Completed("questions", None)
    blocker = Completed("blocker", None)
    dispatch = _dispatch("write", "test-fix-plan-writer")
    assert _run(tmp_path, questions, dispatch) == questions
    assert _run(tmp_path, blocker, dispatch) == blocker


def test_a_failed_passes_unchanged(tmp_path: Path) -> None:
    _repo(tmp_path)
    failed = Failed("agent", "session ended")
    assert _run(tmp_path, failed, _dispatch("write", "test-fix-plan-writer")) == failed
    assert _run(tmp_path, failed, _dispatch("gate", "architecture-reviewer")) == failed


def test_a_gate_fail_records_its_findings_file_repo_relative(tmp_path: Path) -> None:
    _repo(tmp_path)
    memory = FixPlanMemory()
    result = Completed("FAIL", None)
    document = {"outcome": "FAIL", "findings_file": str(tmp_path / _FINDINGS), "must_fix_count": 1}
    assert (
        _run(
            tmp_path,
            result,
            _dispatch("gate", "architecture-reviewer"),
            documents={"gate": document},
            memory=memory,
        )
        == result
    )
    assert memory.findings() == "state/test_fix_plan_reviews/b_task_round_1/review_0.md"


def test_a_gate_fail_with_no_findings_file_fails_infra(tmp_path: Path) -> None:
    _repo(tmp_path)
    memory = FixPlanMemory()
    result = _run(
        tmp_path,
        Completed("FAIL", None),
        _dispatch("gate", "architecture-reviewer"),
        documents={"gate": {"outcome": "FAIL", "findings_file": " ", "must_fix_count": 1}},
        memory=memory,
    )
    assert result == Failed("infra", "FAIL carries no findings_file")
    assert memory.findings() is None


def test_a_gate_pass_and_blocker_pass_unchanged(tmp_path: Path) -> None:
    _repo(tmp_path)
    dispatch = _dispatch("gate", "architecture-reviewer")
    assert _run(tmp_path, Completed("PASS", None), dispatch) == Completed("PASS", None)
    assert _run(tmp_path, Completed("blocker", None), dispatch) == Completed("blocker", None)


def test_an_untracked_draft_is_removed_and_narrated_before_write(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _INDEX, "draft\n")
    _write(tmp_path, "state/test_fix_plans/b_task_round_1/fix_1.md", "one\n")
    events: list[str] = []
    _run(
        tmp_path,
        Completed("blocker", None),
        _dispatch("write", "test-fix-plan-writer"),
        events=events,
    )
    assert not (tmp_path / _INDEX).exists()
    assert not (tmp_path / "state/test_fix_plans/b_task_round_1").exists()
    assert events == [
        "G: removed state/test_fix_plans/b_task_round_1.md, which git does not track, "
        "before the test fix plan's dispatch",
        "G: removed state/test_fix_plans/b_task_round_1/, which git does not track, "
        "before the test fix plan's dispatch",
        _WRITER_LINE,
        "inner write",
    ]


def test_an_untracked_draft_is_kept_before_answer(tmp_path: Path) -> None:
    _repo(tmp_path)
    _write(tmp_path, _INDEX, "draft\n")
    _write(tmp_path, "state/test_fix_plans/b_task_round_1/fix_1.md", "one\n")
    events: list[str] = []
    _run(
        tmp_path,
        Completed("blocker", None),
        _dispatch("answer", "test-fix-plan-writer"),
        events=events,
    )
    assert (tmp_path / _INDEX).read_text(encoding="utf-8") == "draft\n"
    assert (tmp_path / "state/test_fix_plans/b_task_round_1/fix_1.md").is_file()
    assert events == [_WRITER_LINE, "inner answer"]


def test_a_tracked_index_is_kept_before_answer(tmp_path: Path) -> None:
    _repo(tmp_path)
    commit(tmp_path, [_write(tmp_path, _INDEX, _OPEN)], "index")
    _run(tmp_path, Completed("blocker", None), _dispatch("answer", "test-fix-plan-writer"))
    assert (tmp_path / _INDEX).read_text(encoding="utf-8") == _OPEN


def test_each_heartbeat_is_narrated_before_the_inner_call(tmp_path: Path) -> None:
    _repo(tmp_path)
    events: list[str] = []
    blocker = Completed("blocker", None)
    _run(tmp_path, blocker, _dispatch("revise", "test-fix-plan-writer", 3), events=events)
    _run(tmp_path, blocker, _dispatch("gate", "architecture-reviewer", 2), events=events)
    assert events == [
        "[G · test-fix-plan · iter 3] → test-fix-plan-writer",
        "inner revise",
        "[G · test-fix-plan · arch · iter 2] → architecture-reviewer",
        "inner gate",
    ]


def test_a_node_or_agent_outside_g2_is_a_value_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    with pytest.raises(ValueError, match="no dispatch of 'architecture-reviewer' at 'write'"):
        _run(tmp_path, Completed("PASS", None), _dispatch("write", "architecture-reviewer"))
    with pytest.raises(ValueError, match="no dispatch of 'test-fix-plan-writer' at 'commit'"):
        _run(tmp_path, Completed("PASS", None), _dispatch("commit", "test-fix-plan-writer"))
