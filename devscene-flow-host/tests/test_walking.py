"""The rule this file exists to enforce: the harness's own format-7 graph,
`cli/templates/scripts/flows/task_plan_writing.graph.json`, loads through every library check,
is refused at the schema check when an edge carries the format-6 key `ledger`,
and walks through `open_walker` on records planted under `tmp_path`: phases decide each skip,
an unanswerable predicate refuses without writing, and each branch walks in its own state file.
The raw `Walker` passes no function node, so each case records the commit node's `committed` and
the push node's `pushed` at every `Call` itself.

Every expected value is hand-written from reading the graph file and the engine's rules, never
taken from the walker's output.

Deliberately not covered:
- The walker's refusal texts and the state file's codec beyond the two refusals quoted here:
  GraphScene's own suites cover them.
"""

import json
from pathlib import Path

import pytest
from graphscene import (
    Call,
    Dispatch,
    DispatchSet,
    End,
    FlowGraph,
    GraphError,
    MilestonePassage,
    Passage,
    Refused,
    RoundPassage,
    SkipPassage,
    Violation,
    Wait,
    Walker,
    load_graph,
    load_graph_file,
)

from devscene_flow_host.host.predicates import HarnessPredicateHost
from devscene_flow_host.host.walking import open_walker

_GRAPH = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_plan_writing.graph.json"
)
_BRANCH = "feat_x"


def _plant(root: Path, phases: dict[str, object], ledger: str | None = None) -> None:
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": "state", "phases": phases}),
        encoding="utf-8",
    )
    if ledger is not None:
        path = root / "state" / "flow_progress" / f"{_BRANCH}_progress.md"
        path.parent.mkdir(parents=True)
        path.write_text(ledger, encoding="utf-8")


def _graph() -> FlowGraph:
    return load_graph_file(_GRAPH)


def _assert_plan_writer(step: object) -> None:
    """A first dispatch has no prompt: the engine sets one only from an arriving edge's `prompt`."""
    assert isinstance(step, Dispatch), step
    assert (step.node, step.agent, step.prompt_variant) == ("plan_writer", "task-plan-writer", None)


def _assert_call(step: object, node: str, passed: tuple[Passage, ...]) -> None:
    assert isinstance(step, Call), step
    assert (step.node, step.passed) == (node, passed)


def _through_convergence_calls(walker: Walker, joined: object, skip: SkipPassage) -> End:
    """From the round's `PASS` join, with `ui_writer` skipped: `commit_round_pass`,
    `push_round_pass`, `commit_task_plan`, `push_task_plan`, then `convergence`."""
    _assert_call(
        joined, "commit_round_pass", (RoundPassage("plan_round", 0, "pass"), MilestonePassage("P1"))
    )
    _assert_call(walker.next("committed"), "push_round_pass", ())
    _assert_call(walker.next("pushed"), "commit_task_plan", (skip,))
    _assert_call(walker.next("committed"), "push_task_plan", ())
    end = walker.next("pushed")
    assert isinstance(end, End), end
    assert end.passed == ()
    return end


def test_the_harness_graph_loads_through_every_check() -> None:
    assert _graph().flow == "task_plan_writing"


def test_the_harness_graph_with_the_old_ledger_key_is_refused() -> None:
    graph = json.loads(_GRAPH.read_text(encoding="utf-8"))
    passing = graph["nodes"]["plan_round"]["outcomes"]["PASS"]
    passing["ledger"] = passing.pop("milestone")

    with pytest.raises(GraphError) as raised:
        load_graph(graph)

    assert raised.value.stage == "schema"
    assert raised.value.violations == (
        Violation(
            "nodes.plan_round.outcomes.PASS",
            "Additional properties are not allowed ('ledger' was unexpected)",
        ),
    )


def test_phases_off_skip_parity_and_qa(tmp_path: Path) -> None:
    _plant(tmp_path, {"parity": False, "qa": False})
    walker = open_walker(tmp_path, _BRANCH, _graph())

    _assert_plan_writer(walker.start())

    round_step = walker.next("returned")
    assert isinstance(round_step, DispatchSet), round_step
    assert (round_step.round, round_step.number) == ("plan_round", 0)
    assert [dispatch.node for dispatch in round_step.dispatches] == [
        "architecture_review",
        "plan_review",
    ]
    assert round_step.passed == (SkipPassage("business_parity_review", "skipped"),)

    assert isinstance(walker.next("PASS", node="architecture_review"), Wait)

    end = _through_convergence_calls(
        walker, walker.next("PASS", node="plan_review"), SkipPassage("ui_writer", "skipped")
    )
    assert (end.node, end.binding) == ("convergence", "<terminal_handoff>")
    assert end.reports == (
        ("business_parity_review", "skipped"),
        ("architecture_review", "passed"),
        ("plan_review", "passed"),
        ("ui_test", "qa-phase-off"),
    )


def test_a_run_mode_skipped_line_skips_nothing(tmp_path: Path) -> None:
    _plant(tmp_path, {"parity": True, "qa": True}, "## Run mode\n- skipped: parity, qa\n")
    walker = open_walker(tmp_path, _BRANCH, _graph())

    _assert_plan_writer(walker.start())

    round_step = walker.next("returned")
    assert isinstance(round_step, DispatchSet), round_step
    assert [dispatch.node for dispatch in round_step.dispatches] == [
        "business_parity_review",
        "architecture_review",
        "plan_review",
    ]
    assert round_step.passed == ()

    assert isinstance(walker.next("PASS", node="business_parity_review"), Wait)
    assert isinstance(walker.next("PASS", node="architecture_review"), Wait)
    _assert_call(
        walker.next("PASS", node="plan_review"),
        "commit_round_pass",
        (RoundPassage("plan_round", 0, "pass"), MilestonePassage("P1")),
    )
    _assert_call(walker.next("committed"), "push_round_pass", ())

    ui_writer = walker.next("pushed")
    assert isinstance(ui_writer, Dispatch), ui_writer
    assert (ui_writer.node, ui_writer.agent, ui_writer.passed) == (
        "ui_writer",
        "ui-tests-plan-writer",
        (),
    )
    ui_review = walker.next("returned")
    assert isinstance(ui_review, Dispatch), ui_review
    assert ui_review.node == "ui_review"

    _assert_call(walker.next("PASS"), "commit_ui_test_plan", (MilestonePassage("P2"),))
    _assert_call(walker.next("committed"), "push_ui_test_plan", ())
    _assert_call(walker.next("pushed"), "commit_task_plan", ())
    _assert_call(walker.next("committed"), "push_task_plan", ())
    end = walker.next("pushed")
    assert isinstance(end, End), end
    assert end.reports == (
        ("business_parity_review", "passed"),
        ("architecture_review", "passed"),
        ("plan_review", "passed"),
        ("ui_test", "passed"),
    )


def test_an_unanswerable_predicate_refuses_and_writes_nothing(tmp_path: Path) -> None:
    _plant(tmp_path, {"parity": "on", "qa": True})
    graph = _graph()
    walker = open_walker(tmp_path, _BRANCH, graph)

    _assert_plan_writer(walker.start())
    assert walker.next("returned") == Refused(
        "the host cannot answer predicate 'phase_parity_off' for node 'business_parity_review'"
    )
    _assert_plan_writer(open_walker(tmp_path, _BRANCH, graph).current())
    assert HarnessPredicateHost(tmp_path, _BRANCH).refusal_reason("phase_parity_off") == (
        f"cannot resolve phases.parity in {tmp_path}/devscene.config.json"
    )


def test_each_branch_walks_in_its_own_state_file(tmp_path: Path) -> None:
    _plant(tmp_path, {"parity": False, "qa": False})
    graph = _graph()

    _assert_plan_writer(open_walker(tmp_path, "feat/a", graph).start())

    assert open_walker(tmp_path, "feat/b", graph).current() == Refused("no walk has started")
    _assert_plan_writer(open_walker(tmp_path, "feat/a", graph).current())
    state_files = sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*.json"))
    assert state_files == [
        "devscene.config.json",
        "state/.flow_walker_state/task_plan_writing/feat%2Fa.json",
    ]
