"""The rule this file exists to enforce: `GatesPromptBuilder` cuts the `write`, `revise` and `arch`
prompts from their G.2 headings and fills them from the tree at each dispatch — the round's log,
the earlier logs present or `none`, the round's plan, findings and review paths, the review
folder's next free index at `arch` and the recorded findings at `revise` — sending the `Park
answer:` clause only on the `answer` arm, its pairs joined by `; `, and refusing a block count
other than 1, an unknown dispatch node and a `revise` with no findings recorded; with a review
`gate_key` every path is that key's and a `task` index pending an answer delivers no pair.
`GatesExecutor` narrates the graph's own heartbeat and maps the writer's and the gate's returns: a
gate `PASS` or `FAIL` needs its saved file, and only a `FAIL`'s is recorded as findings; a writer's
index is checked at its `gate_key`. Both pass an `implement` or `review` dispatch to what was
injected for it, and refuse it by its node's name when nothing was. A `GatesMemory` and a
`GatesPromptBuilder` restored from their `state()` through JSON build the prompts of the same
drive: a revision names the recorded findings, and a retried agent gets its text again, with no
pair delivered twice, while any other dispatch is built anew; a state of another shape is a
`ValueError` naming the wrong part. A `heartbeat` given to `GatesExecutor` takes the line from
`narrate`.

The graph is a copy of this checkout's `cli/templates/scripts/flows/task_run_gates.graph.json`, or
for a `review` dispatch `user_review_run_gates.graph.json`, and the core a minimal one carrying the
three headings, both planted under `tmp_path`, so no case depends on the shipped core's text;
every repository is planted there with `git init`, the
machine's `git` configuration shut out. Every expected prompt and result is a literal written from
the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The builder against the shipped core and graph: the core-agreement suite's.
- The fix loop's own prompt, heartbeat and return mapping: the `host/fix_loop.py` suite's.
"""

import asyncio
import json
import os
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

import pytest
from graphscene import Completed, Dispatch, Executor, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.gates_dispatch import (
    GatesExecutor,
    GatesMemory,
    GatesPromptBuilder,
)
from devscene_flow_host.records.review_park import ReviewParkPair
from round_fixtures import commit, git

_ROOT = Path(__file__).resolve().parents[2]
_GRAPH = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_REVIEW_GRAPH = _GRAPH.with_name("user_review_run_gates.graph.json")
_STATE = "harness-runs"
_BRANCH = "feat_x"
_INDEX_1 = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_REVIEW_0 = "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/review_0.md"
_DONE = "# Index\n\n1. [x] **Fix 1** — a\n"
_NOT_FIXABLE = "# Index\n\n## Not fixable on this branch\n\n- a\n"
_WRITE = (
    "Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or none>. "
    "Output: <test_fix_plan_path>. Park answer: <question_file> + <answer_file>."
)
_REVISE = (
    "Revise the test fix plan at <test_fix_plan_path> per architecture findings: "
    "<findings_file>. Park answer: <question_file> + <answer_file>."
)
_ARCH = (
    "story_path: <test_fix_plan_path>\ntask_files_dir: <test_fix_findings_dir>\n"
    "prompt_path: <log>\nfindings_folder: <test_fix_review_folder>\n"
    "iteration: <test_fix_review_index>"
)
_PAIRS = (
    ReviewParkPair(
        index=1,
        question="harness-runs/clarifications/feat_x/question_1.md",
        answer="harness-runs/clarifications/feat_x/answer_1.md",
    ),
    ReviewParkPair(
        index=2,
        question="harness-runs/clarifications/feat_x/answered/question_2.md",
        answer="harness-runs/clarifications/feat_x/answered/answer_2.md",
    ),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _dispatch(node: str, agent: str, iteration: int | None = None) -> Dispatch:
    return Dispatch(
        node=node,
        agent=agent,
        prompt_variant=None,
        counters={} if iteration is None else {"iteration": iteration},
        round_number=None,
        converging=None,
        closed_round=(),
        passed=(),
    )


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _plugin(tmp_path: Path, write_blocks: str = f"```\n{_WRITE}\n```\n") -> Path:
    plugin = tmp_path / "plugin"
    _write(
        plugin,
        "instructions/plan_orchestration_instructions_core.md",
        "# Core\n\n## Phase G — Run gates\n\n"
        f"### G.2 Write and review the test fix plan\n\n{write_blocks}\n"
        f"### G.2.1 Architecture gate over the test fix plan\n\n```\n{_ARCH}\n```\n\n"
        f"### G.2.2 Revise the test fix plan\n\n```\n{_REVISE}\n```\n",
    )
    return plugin


def _graph(tmp_path: Path, write_heartbeat: str | None = None, source: Path = _GRAPH) -> Path:
    data = json.loads(source.read_text(encoding="utf-8"))
    if write_heartbeat is not None:
        data["nodes"]["write"]["heartbeat"] = write_heartbeat
    path = tmp_path / source.name
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", _BRANCH)
    return root


class _Pairs:
    def __init__(self) -> None:
        self.calls = 0

    def __call__(self) -> tuple[ReviewParkPair, ...]:
        self.calls += 1
        return _PAIRS


def _fix_prompt(dispatch: Dispatch) -> str:
    return f"fix prompt for {dispatch.node}"


def _builder(
    tmp_path: Path,
    root: Path,
    memory: GatesMemory,
    pairs: _Pairs | None = None,
    fix_prompt: Callable[[Dispatch], str] | None = _fix_prompt,
    source: Path = _GRAPH,
) -> GatesPromptBuilder:
    return GatesPromptBuilder(
        load_graph_file(_graph(tmp_path, source=source)),
        plugin_dir=_plugin(tmp_path),
        repo_root=root,
        state_dir=_STATE,
        branch=_BRANCH,
        memory=memory,
        answer_pairs=pairs or _Pairs(),
        fix_prompt=fix_prompt,
    )


def _answer_arm(root: Path) -> None:
    commit(root, [_write(root, _INDEX_1, _NOT_FIXABLE)], "plant the index")
    for pair in _PAIRS:
        _write(root, pair.question, f"{_INDEX_1}\n")
        _write(root, pair.answer, "Ship it.\n")


def test_the_write_prompt_on_a_run_arm_carries_no_clause_and_no_earlier_logs(
    tmp_path: Path,
) -> None:
    pairs = _Pairs()
    prompt = _builder(tmp_path, _repo(tmp_path), GatesMemory(), pairs)(
        _dispatch("write", "test-fix-plan-writer")
    )
    assert prompt == (
        "Write the test fix plan. Branch: feat_x. "
        "Test log: harness-runs/test_run_logs/feat_x/task_round_1.log. Earlier logs: none. "
        "Output: harness-runs/test_fix_plans/feat_x_task_round_1.md."
    )
    assert pairs.calls == 0


def test_the_write_prompt_on_round_two_lists_round_ones_log(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    commit(root, [_write(root, _INDEX_1, _DONE)], "plant the index")
    _write(root, "harness-runs/test_run_logs/feat_x/task_round_1.log", "fail\n")
    prompt = _builder(tmp_path, root, GatesMemory())(_dispatch("write", "test-fix-plan-writer"))
    assert prompt == (
        "Write the test fix plan. Branch: feat_x. "
        "Test log: harness-runs/test_run_logs/feat_x/task_round_2.log. "
        "Earlier logs: harness-runs/test_run_logs/feat_x/task_round_1.log. "
        "Output: harness-runs/test_fix_plans/feat_x_task_round_2.md."
    )


def test_the_write_and_revise_prompts_on_an_answer_arm_join_two_pairs(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _answer_arm(root)
    memory = GatesMemory()
    memory.record_findings("harness-runs/test_fix_plan_reviews/feat_x_task_round_1/review_0.md")
    pairs = _Pairs()
    builder = _builder(tmp_path, root, memory, pairs)
    clause = (
        " Park answer: harness-runs/clarifications/feat_x/question_1.md + "
        "harness-runs/clarifications/feat_x/answer_1.md; "
        "harness-runs/clarifications/feat_x/answered/question_2.md + "
        "harness-runs/clarifications/feat_x/answered/answer_2.md."
    )
    assert builder(_dispatch("write", "test-fix-plan-writer", 0)) == (
        "Write the test fix plan. Branch: feat_x. "
        "Test log: harness-runs/test_run_logs/feat_x/task_round_1.log. Earlier logs: none. "
        "Output: harness-runs/test_fix_plans/feat_x_task_round_1.md." + clause
    )
    assert builder(_dispatch("revise", "test-fix-plan-writer", 1)) == (
        "Revise the test fix plan at harness-runs/test_fix_plans/feat_x_task_round_1.md per "
        "architecture findings: "
        "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/review_0.md." + clause
    )
    assert pairs.calls == 2


def test_a_retried_dispatch_gets_the_same_prompt_and_delivers_no_pair_twice(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    _answer_arm(root)
    pairs = _Pairs()
    builder = _builder(tmp_path, root, GatesMemory(), pairs)
    first = builder(_dispatch("write", "test-fix-plan-writer", 0))
    assert builder(_dispatch("write", "test-fix-plan-writer", 0)) == first
    assert pairs.calls == 1


def test_the_arch_prompt_takes_the_review_folders_next_free_index(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/review_0.md", "x\n")
    prompt = _builder(tmp_path, root, GatesMemory())(_dispatch("arch", "architecture-reviewer", 0))
    assert prompt == (
        "story_path: harness-runs/test_fix_plans/feat_x_task_round_1.md\n"
        "task_files_dir: harness-runs/test_fix_plans/feat_x_task_round_1/\n"
        "prompt_path: harness-runs/test_run_logs/feat_x/task_round_1.log\n"
        "findings_folder: harness-runs/test_fix_plan_reviews/feat_x_task_round_1/\n"
        "iteration: 1"
    )


def test_a_review_gate_key_names_the_rounds_paths_and_ignores_a_pending_task_index(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    _answer_arm(root)
    commit(
        root,
        [_write(root, "harness-runs/test_fix_plans/feat_x_review_2_round_1.md", _DONE)],
        "plant the round's first index",
    )
    _write(root, "harness-runs/test_run_logs/feat_x/review_2_round_1.log", "fail\n")
    _write(root, "harness-runs/test_fix_plan_reviews/feat_x_review_2_round_2/review_0.md", "x\n")
    memory = GatesMemory()
    memory.record_findings("harness-runs/test_fix_plan_reviews/feat_x_review_2_round_2/review_0.md")
    pairs = _Pairs()
    builder = GatesPromptBuilder(
        load_graph_file(_graph(tmp_path)),
        plugin_dir=_plugin(tmp_path),
        repo_root=root,
        state_dir=_STATE,
        branch=_BRANCH,
        memory=memory,
        answer_pairs=pairs,
        fix_prompt=_fix_prompt,
        gate_key="review_2",
    )
    assert builder(_dispatch("write", "test-fix-plan-writer", 0)) == (
        "Write the test fix plan. Branch: feat_x. "
        "Test log: harness-runs/test_run_logs/feat_x/review_2_round_2.log. "
        "Earlier logs: harness-runs/test_run_logs/feat_x/review_2_round_1.log. "
        "Output: harness-runs/test_fix_plans/feat_x_review_2_round_2.md."
    )
    assert builder(_dispatch("revise", "test-fix-plan-writer", 1)) == (
        "Revise the test fix plan at harness-runs/test_fix_plans/feat_x_review_2_round_2.md per "
        "architecture findings: "
        "harness-runs/test_fix_plan_reviews/feat_x_review_2_round_2/review_0.md."
    )
    assert builder(_dispatch("arch", "architecture-reviewer", 0)) == (
        "story_path: harness-runs/test_fix_plans/feat_x_review_2_round_2.md\n"
        "task_files_dir: harness-runs/test_fix_plans/feat_x_review_2_round_2/\n"
        "prompt_path: harness-runs/test_run_logs/feat_x/review_2_round_2.log\n"
        "findings_folder: harness-runs/test_fix_plan_reviews/feat_x_review_2_round_2/\n"
        "iteration: 1"
    )
    assert pairs.calls == 0


def test_a_heading_with_two_blocks_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        GatesPromptBuilder(
            load_graph_file(_graph(tmp_path)),
            plugin_dir=_plugin(tmp_path, f"```\n{_WRITE}\n```\n\n```\nsecond\n```\n"),
            repo_root=tmp_path,
            state_dir=_STATE,
            branch=_BRANCH,
            memory=GatesMemory(),
            answer_pairs=_Pairs(),
        )
    assert str(raised.value) == (
        "GatesPromptBuilder: the heading '### G.2 Write and review the test fix plan' carries 2 "
        "fenced block(s) in 'instructions/plan_orchestration_instructions_core.md', "
        "where node 'write' needs 1"
    )


def test_revise_with_no_recorded_findings_is_refused(tmp_path: Path) -> None:
    builder = _builder(tmp_path, _repo(tmp_path), GatesMemory())
    with pytest.raises(ValueError) as raised:
        builder(_dispatch("revise", "test-fix-plan-writer", 1))
    assert str(raised.value) == "no architecture findings are recorded for 'revise'"


def test_an_implement_dispatch_gets_the_injected_prompt(tmp_path: Path) -> None:
    builder = _builder(tmp_path, _repo(tmp_path), GatesMemory())
    assert builder(_dispatch("implement", "layer-implementer", 0)) == "fix prompt for implement"


def test_a_builder_without_a_fix_prompt_refuses_an_implement_dispatch(tmp_path: Path) -> None:
    builder = _builder(tmp_path, _repo(tmp_path), GatesMemory(), fix_prompt=None)
    with pytest.raises(ValueError) as raised:
        builder(_dispatch("implement", "layer-implementer", 0))
    assert str(raised.value) == (
        "GatesPromptBuilder: no fix_prompt was given for dispatch node 'implement'"
    )


def test_a_review_dispatch_gets_the_injected_prompt(tmp_path: Path) -> None:
    builder = _builder(tmp_path, _repo(tmp_path), GatesMemory(), source=_REVIEW_GRAPH)
    assert builder(_dispatch("review", "layer-reviewer", 0)) == "fix prompt for review"


def test_a_builder_without_a_fix_prompt_refuses_a_review_dispatch(tmp_path: Path) -> None:
    builder = _builder(
        tmp_path, _repo(tmp_path), GatesMemory(), fix_prompt=None, source=_REVIEW_GRAPH
    )
    with pytest.raises(ValueError) as raised:
        builder(_dispatch("review", "layer-reviewer", 0))
    assert str(raised.value) == (
        "GatesPromptBuilder: no fix_prompt was given for dispatch node 'review'"
    )


def test_a_fourth_unknown_dispatch_node_is_refused_by_name(tmp_path: Path) -> None:
    graph = load_graph_file(_graph(tmp_path))
    with pytest.raises(ValueError) as raised:
        GatesPromptBuilder(
            replace(graph, nodes={**graph.nodes, "extra": graph.nodes["implement"]}),
            plugin_dir=_plugin(tmp_path),
            repo_root=tmp_path,
            state_dir=_STATE,
            branch=_BRANCH,
            memory=GatesMemory(),
            answer_pairs=_Pairs(),
            fix_prompt=_fix_prompt,
        )
    assert str(raised.value) == "GatesPromptBuilder: dispatch node 'extra' is not one it builds"


def test_a_write_dispatch_around_an_implement_one_keeps_its_own_text(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _answer_arm(root)
    pairs = _Pairs()
    builder = _builder(tmp_path, root, GatesMemory(), pairs)
    expected = (
        "Write the test fix plan. Branch: feat_x. "
        "Test log: harness-runs/test_run_logs/feat_x/task_round_1.log. Earlier logs: none. "
        "Output: harness-runs/test_fix_plans/feat_x_task_round_1.md. "
        "Park answer: harness-runs/clarifications/feat_x/question_1.md + "
        "harness-runs/clarifications/feat_x/answer_1.md; "
        "harness-runs/clarifications/feat_x/answered/question_2.md + "
        "harness-runs/clarifications/feat_x/answered/answer_2.md."
    )
    write = _dispatch("write", "test-fix-plan-writer", 0)
    assert builder(write) == expected
    assert builder(_dispatch("implement", "layer-implementer", 0)) == "fix prompt for implement"
    assert builder(write) == expected
    # One delivery over both writes: the `implement` call left the retry cache alone.
    assert pairs.calls == 1


class _Stub:
    def __init__(self, result: NodeResult) -> None:
        self._result = result
        self.dispatched: list[Dispatch] = []

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self.dispatched.append(dispatch)
        return self._result


def _executor(
    tmp_path: Path,
    root: Path,
    inner: Executor,
    fix: Executor | None,
    lines: list[str],
    document: Mapping[str, object] | None = None,
    *,
    write_heartbeat: str | None = None,
    memory: GatesMemory | None = None,
    source: Path = _GRAPH,
) -> GatesExecutor:
    return GatesExecutor(
        inner,
        graph=load_graph_file(_graph(tmp_path, write_heartbeat, source)),
        repo_root=root,
        state_dir=_STATE,
        branch=_BRANCH,
        memory=memory or GatesMemory(),
        documents=lambda node: document,
        narrate=lines.append,
        fix=fix,
    )


def _run(
    tmp_path: Path,
    root: Path,
    dispatch: Dispatch,
    result: NodeResult,
    document: Mapping[str, object] | None = None,
    *,
    write_heartbeat: str | None = None,
    memory: GatesMemory | None = None,
) -> tuple[NodeResult, list[str]]:
    lines: list[str] = []
    executor = _executor(
        tmp_path,
        root,
        _Stub(result),
        _Stub(Completed("implemented")),
        lines,
        document,
        write_heartbeat=write_heartbeat,
        memory=memory,
    )
    return asyncio.run(executor.run(dispatch)), lines


def test_an_implement_dispatch_runs_the_injected_executor_alone(tmp_path: Path) -> None:
    inner = _Stub(Completed("returned"))
    fix = _Stub(Completed("blocker", "no layer"))
    lines: list[str] = []
    dispatch = _dispatch("implement", "layer-implementer", 0)
    result = asyncio.run(_executor(tmp_path, tmp_path, inner, fix, lines).run(dispatch))
    assert result == Completed("blocker", "no layer")
    assert fix.dispatched == [dispatch]
    assert inner.dispatched == []
    assert lines == []


def test_an_executor_without_a_fix_refuses_an_implement_dispatch(tmp_path: Path) -> None:
    inner = _Stub(Completed("implemented"))
    lines: list[str] = []
    executor = _executor(tmp_path, tmp_path, inner, None, lines)
    with pytest.raises(ValueError) as raised:
        asyncio.run(executor.run(_dispatch("implement", "layer-implementer", 0)))
    assert str(raised.value) == (
        "GatesExecutor: no fix executor was given for dispatch node 'implement'"
    )
    assert inner.dispatched == []
    assert lines == []


def test_a_review_dispatch_runs_the_injected_executor_alone(tmp_path: Path) -> None:
    inner = _Stub(Completed("returned"))
    fix = _Stub(Completed("PASS", "review_1.md"))
    lines: list[str] = []
    dispatch = _dispatch("review", "layer-reviewer", 0)
    executor = _executor(tmp_path, tmp_path, inner, fix, lines, source=_REVIEW_GRAPH)
    assert asyncio.run(executor.run(dispatch)) == Completed("PASS", "review_1.md")
    assert fix.dispatched == [dispatch]
    assert inner.dispatched == []
    assert lines == []


def test_an_executor_without_a_fix_refuses_a_review_dispatch(tmp_path: Path) -> None:
    inner = _Stub(Completed("PASS"))
    lines: list[str] = []
    executor = _executor(tmp_path, tmp_path, inner, None, lines, source=_REVIEW_GRAPH)
    with pytest.raises(ValueError) as raised:
        asyncio.run(executor.run(_dispatch("review", "layer-reviewer", 0)))
    assert str(raised.value) == (
        "GatesExecutor: no fix executor was given for dispatch node 'review'"
    )
    assert inner.dispatched == []
    assert lines == []


def test_a_returned_plan_with_nothing_fixable_is_not_fixable(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _INDEX_1, _NOT_FIXABLE)
    result, _ = _run(
        tmp_path,
        root,
        _dispatch("write", "test-fix-plan-writer"),
        Completed("returned"),
        {"outcome": "returned", "fixable": 0},
    )
    assert result == Completed("not_fixable")


def test_a_returned_writer_that_wrote_no_index_fails(tmp_path: Path) -> None:
    result, _ = _run(
        tmp_path,
        _repo(tmp_path),
        _dispatch("write", "test-fix-plan-writer"),
        Completed("returned"),
        {"outcome": "returned", "fixable": 2},
    )
    assert result == Failed(
        "agent",
        "test-fix-plan-writer returned and wrote no harness-runs/test_fix_plans/"
        "feat_x_task_round_1.md",
    )


def test_a_review_gate_keys_writer_is_checked_against_the_rounds_index(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _INDEX_1, _NOT_FIXABLE)
    lines: list[str] = []
    executor = GatesExecutor(
        _Stub(Completed("returned")),
        graph=load_graph_file(_graph(tmp_path)),
        repo_root=root,
        state_dir=_STATE,
        branch=_BRANCH,
        memory=GatesMemory(),
        documents=lambda node: {"outcome": "returned", "fixable": 0},
        narrate=lines.append,
        gate_key="review_2",
    )
    result = asyncio.run(executor.run(_dispatch("write", "test-fix-plan-writer")))
    assert result == Failed(
        "agent",
        "test-fix-plan-writer returned and wrote no harness-runs/test_fix_plans/"
        "feat_x_review_2_round_1.md",
    )


@pytest.mark.parametrize("detail", [None, " "])
@pytest.mark.parametrize(
    ("outcome", "reason"),
    [
        ("PASS", "PASS carries no findings_file"),
        ("FAIL", "FAIL carries no findings_file"),
    ],
)
def test_a_gate_verdict_with_no_detail_fails_as_infra(
    tmp_path: Path, outcome: str, reason: str, detail: str | None
) -> None:
    memory = GatesMemory()
    result, _ = _run(
        tmp_path,
        _repo(tmp_path),
        _dispatch("arch", "architecture-reviewer", 0),
        Completed(outcome, detail),
        memory=memory,
    )
    assert result == Failed("infra", reason)
    assert memory.findings() is None


@pytest.mark.parametrize("absolute", [True, False])
@pytest.mark.parametrize(
    ("outcome", "reason"),
    [
        ("PASS", f"architecture-reviewer PASS named {_REVIEW_0} but wrote no file"),
        ("FAIL", f"architecture-reviewer FAIL named {_REVIEW_0} but wrote no file"),
    ],
)
def test_a_gate_verdict_naming_no_file_fails_as_the_agents(
    tmp_path: Path, outcome: str, reason: str, absolute: bool
) -> None:
    root = _repo(tmp_path)
    memory = GatesMemory()
    result, _ = _run(
        tmp_path,
        root,
        _dispatch("arch", "architecture-reviewer", 0),
        Completed(outcome, str(root / _REVIEW_0) if absolute else _REVIEW_0),
        memory=memory,
    )
    assert result == Failed("agent", reason)
    assert memory.findings() is None


@pytest.mark.parametrize(("outcome", "findings"), [("PASS", None), ("FAIL", _REVIEW_0)])
def test_a_gate_verdict_with_its_file_passes_through_and_only_a_fail_records_it(
    tmp_path: Path, outcome: str, findings: str | None
) -> None:
    root = _repo(tmp_path)
    saved = str(_write(root, _REVIEW_0, "# Architecture review\n"))
    memory = GatesMemory()
    result, _ = _run(
        tmp_path,
        root,
        _dispatch("arch", "architecture-reviewer", 0),
        Completed(outcome, saved),
        memory=memory,
    )
    assert result == Completed(outcome, saved)
    assert memory.findings() == findings


def test_the_heartbeat_is_the_graphs_own(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _, shipped = _run(
        tmp_path, root, _dispatch("write", "test-fix-plan-writer", 0), Completed("blocker")
    )
    assert shipped == ["[G · test-fix-plan · iter 0] → test-fix-plan-writer"]
    _, planted = _run(
        tmp_path,
        root,
        _dispatch("write", "test-fix-plan-writer", 3),
        Completed("blocker"),
        write_heartbeat="[planted · iter {iteration}] → writer",
    )
    assert planted == ["[planted · iter 3] → writer"]


def test_a_given_heartbeat_takes_the_line_from_narrate(tmp_path: Path) -> None:
    narrated: list[str] = []
    heartbeats: list[str] = []
    executor = GatesExecutor(
        _Stub(Completed("blocker")),
        graph=load_graph_file(_graph(tmp_path)),
        repo_root=_repo(tmp_path),
        state_dir=_STATE,
        branch=_BRANCH,
        memory=GatesMemory(),
        documents=lambda node: None,
        narrate=narrated.append,
        heartbeat=heartbeats.append,
    )
    asyncio.run(executor.run(_dispatch("write", "test-fix-plan-writer", 0)))
    assert heartbeats == ["[G · test-fix-plan · iter 0] → test-fix-plan-writer"]
    assert narrated == []


# --- the memory between two calls ---------------------------------------------------------------


def test_a_restored_memory_builds_the_same_revision_prompt(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    memory = GatesMemory()
    memory.record_findings(_REVIEW_0)
    memory.record_questions(["q"])
    memory.record_blocker("b")
    state = json.loads(json.dumps(memory.state()))
    assert state == "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/review_0.md"
    restored = GatesMemory.restored(state)
    assert restored.questions() == ()
    assert restored.blocker() is None

    revise = _dispatch("revise", "test-fix-plan-writer", 1)
    prompt = _builder(tmp_path, root, restored)(revise)
    assert prompt == (
        "Revise the test fix plan at harness-runs/test_fix_plans/feat_x_task_round_1.md per "
        "architecture findings: "
        "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/review_0.md."
    )
    assert prompt == _builder(tmp_path, root, memory)(revise)


def test_a_memory_with_no_findings_file_is_restored_empty() -> None:
    assert GatesMemory().state() is None
    assert GatesMemory.restored(None).findings() is None


@pytest.mark.parametrize("state", ["", " ", 1, ["a"], {}])
def test_a_memory_state_of_another_shape_is_a_value_error(state: object) -> None:
    with pytest.raises(ValueError) as raised:
        GatesMemory.restored(state)
    assert str(raised.value) == "the gates memory's findings file is neither a path nor null"


def _arch_prompt(iteration: int) -> str:
    return (
        "story_path: harness-runs/test_fix_plans/feat_x_task_round_1.md\n"
        "task_files_dir: harness-runs/test_fix_plans/feat_x_task_round_1/\n"
        "prompt_path: harness-runs/test_run_logs/feat_x/task_round_1.log\n"
        "findings_folder: harness-runs/test_fix_plan_reviews/feat_x_task_round_1/\n"
        f"iteration: {iteration}"
    )


def test_a_reviewer_that_failed_after_its_file_gets_the_same_prompt_when_restored(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    arch = _dispatch("arch", "architecture-reviewer", 0)
    earlier = _builder(tmp_path, root, GatesMemory())
    assert earlier(arch) == _arch_prompt(0)
    state = json.loads(json.dumps(earlier.state()))
    assert state == {
        "node": "arch",
        "counters": {"iteration": 0},
        "round": 1,
        "arm": "run",
        "text": _arch_prompt(0),
    }
    _write(root, _REVIEW_0, "x\n")

    restored = _builder(tmp_path, root, GatesMemory()).restored(state)
    assert restored.state() == state
    assert restored(arch) == _arch_prompt(0)
    assert restored(arch) == _arch_prompt(0)
    assert restored(_dispatch("arch", "architecture-reviewer", 1)) == _arch_prompt(1)


@pytest.mark.parametrize(
    "change",
    [{"node": "write"}, {"counters": {"iteration": 1}}, {"round": 2}, {"arm": "answer"}],
    ids=["node", "counters", "round", "arm"],
)
def test_a_restored_prompt_answers_no_other_dispatch(
    tmp_path: Path, change: dict[str, object]
) -> None:
    root = _repo(tmp_path)
    _write(root, _REVIEW_0, "x\n")
    state = {
        "node": "arch",
        "counters": {"iteration": 0},
        "round": 1,
        "arm": "run",
        "text": "earlier",
        **change,
    }
    builder = _builder(tmp_path, root, GatesMemory()).restored(state)
    assert builder(_dispatch("arch", "architecture-reviewer", 0)) == _arch_prompt(1)


def test_a_restored_prompt_delivers_no_pair_again(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _answer_arm(root)
    write = _dispatch("write", "test-fix-plan-writer", 0)
    earlier = _builder(tmp_path, root, GatesMemory())
    text = earlier(write)
    pairs = _Pairs()
    restored = _builder(tmp_path, root, GatesMemory(), pairs).restored(
        json.loads(json.dumps(earlier.state()))
    )
    assert restored(write) == text
    assert pairs.calls == 0


def test_a_builder_that_built_nothing_is_restored_empty(tmp_path: Path) -> None:
    builder = _builder(tmp_path, _repo(tmp_path), GatesMemory())
    assert builder.state() is None
    assert builder.restored(None).state() is None


_PROMPT_STATE: Mapping[str, object] = {
    "node": "arch",
    "counters": {"iteration": 0},
    "round": 1,
    "arm": "run",
    "text": "t",
}
_PROMPT_KEYS = "the last prompt's keys are not node, counters, round, arm and text"
_PROMPT_COUNTERS = "the last prompt's counters are not whole numbers by name"
_PROMPT_ROUND = "the last prompt's round is not a round number"


@pytest.mark.parametrize(
    ("state", "message"),
    [
        ("t", _PROMPT_KEYS),
        ({"node": "arch"}, _PROMPT_KEYS),
        ({**_PROMPT_STATE, "more": 1}, _PROMPT_KEYS),
        ({**_PROMPT_STATE, "node": "implement"}, "the last prompt's node is unknown"),
        ({**_PROMPT_STATE, "node": ["arch"]}, "the last prompt's node is unknown"),
        ({**_PROMPT_STATE, "counters": [0]}, _PROMPT_COUNTERS),
        ({**_PROMPT_STATE, "counters": {"iteration": True}}, _PROMPT_COUNTERS),
        ({**_PROMPT_STATE, "counters": {"iteration": "0"}}, _PROMPT_COUNTERS),
        ({**_PROMPT_STATE, "round": 0}, _PROMPT_ROUND),
        ({**_PROMPT_STATE, "round": True}, _PROMPT_ROUND),
        ({**_PROMPT_STATE, "round": "1"}, _PROMPT_ROUND),
        ({**_PROMPT_STATE, "arm": "walk"}, "the last prompt's arm is unknown"),
        ({**_PROMPT_STATE, "text": " "}, "the last prompt's text is blank or no string"),
        ({**_PROMPT_STATE, "text": None}, "the last prompt's text is blank or no string"),
    ],
)
def test_a_prompt_state_of_another_shape_is_a_value_error(
    tmp_path: Path, state: object, message: str
) -> None:
    builder = _builder(tmp_path, _repo(tmp_path), GatesMemory())
    with pytest.raises(ValueError) as raised:
        builder.restored(state)
    assert str(raised.value) == message
