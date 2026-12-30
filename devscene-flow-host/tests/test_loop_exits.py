"""The rule this file exists to enforce: `act_on_loop_exit` acts on each exit of a loop row's drive
as `act_on_exit` does for planning, under the loop's own wording — `done` and an `End` narrate that
no open entry is left and hand off; the kill switch and STOP narrate their halt and observe it;
`parked` narrates the still-open park and writes none; a PAUSE writes the pause record under the
row's loop phase and its pick next step, and a PAUSE carrying a `time_stop` writes the same record
as the `budget` stop, differing only in phase, next step and observation; an undelivered halt
writes its API-overload pause; an `Interrupt` at a function node parks raised by that node, any
other `Interrupt` being a `ValueError`; a `Stop` parks raised by its node, naming the unit and
quoting the stopped node's `blocker`, `cause` or launch reason, ending on its `## Q1` question; a
`Refused` parks raised by `pick`; every park is raised by `<flow> <node>`, which
`call_failures.origin_node` reads back as a node id of the loop graph; and no arm calls the commit
wrapper. For a row with a review generator and no index on disk, a `Stop` names the review by its
label, which `loop_answers.escalation_unit` reads back, and a PAUSE pending `generate` names the
reviewer's dispatch as the next step. An `End` on such a row narrates that the review passed when
its index lists no entry, and that no open entry is left when every entry is ticked; an absent
index is the readiness `RecordError`. A `Stop` at
`generate` names the review while its index is on disk too, whether or not that index carries a
readiness section (`test_a_reviewer_error_names_the_review_while_its_index_is_on_disk`,
`test_a_reviewer_error_names_the_review_while_an_index_with_no_readiness_is_on_disk`). On a row
whose generator has a `questions_origin`, a `<review_ask>` interrupt writes one question file under
that origin carrying the `Review park:` line and every captured question verbatim, or a
not-captured sentence; a `Stop` at `meta` names the review; and a PAUSE pending `answer` names the
reviewer's dispatch. The same interrupt on a row with no question park is a `ValueError`. A review
the user's changes hold back is a question raised by `commit_review`, quoting the refusal. On the
fix row every escalation park carries the row's note before its question, and a `cap` stop at
`limit` or `review` with a `failed_review` also carries the `Review limit:` line, which
`parse_review_limit` reads back; a `cap` stop at `advance` does not, and a task row's parks carry
neither. A `blocker` opening `workflow park point: ` ends on the workflow question instead, showing
the unit's workflow change, or the file to read it in when it cannot be shown, or the blocker's own
text when no file can be named. Given a `round_line`, every park's body opens with that line and a
blank line ahead of the body written without one, the escalation's review-limit and note texts
included; with none, the same stops write the existing expectations byte for byte.

The graph is `entry_loop_graph(review=True, already_passing_closes=False)`, flow `entry_loop`, and
for the generator rows the shipped `task_architecture_review.graph.json` and
`task_branch_review.graph.json`, read-only, the latter's row planted here, and for the fix row the
shipped `user_review_fixes.graph.json`; the checkout is
`loop_plants.plant_loop_repo`'s under `tmp_path`, with no commit wrapper planted, so an arm that
called one would fail; the sessions are a `NodeSessions` fed by hand; `Observations` and the
narration are recording stand-ins. Every expected value is a literal written from the task plan's
contract, never taken from the code under test.

Deliberately not covered:
- Driving the loop to its exit: `tests/test_loop_run.py`.
- The function-failure park's own texts: `tests/test_call_failures.py`.
"""

import asyncio
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from graphscene import (
    CallRun,
    Completed,
    End,
    Failed,
    FlowGraph,
    Halt,
    Interrupt,
    Launch,
    NodeResult,
    Refused,
    RunExit,
    Stop,
    load_graph_file,
)

from devscene_flow_host.host.call_failures import origin_node
from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.entry_loop import LoopRow, ReviewGenerator
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.layer_reviews import FailedReview
from devscene_flow_host.host.loop_answers import escalation_unit
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_rows import ARCHITECTURE_ROW
from devscene_flow_host.host.loop_run import LoopKind, LoopOutcome
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.records.clarifications import RAISED_BY_PREFIX
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.review_limit import parse_review_limit
from drive_scripts import CLEAN_REVIEW_INDEX
from entry_loop_graph import entry_loop_graph
from loop_plants import BRANCH, INDEX, TASK_ROW, plant_loop_repo

_NOW = datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC)
_INDEX = "state/story_plans/feat_x_story_plan.md"
_PARKED = "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_CONTINUE = (
    "\n## Q1 — How should the A loop continue?\n\n"
    "The walker ended this walk at the escalation above and routes nowhere past it.\n"
)
_TIME_STOP = "the job has 300 s left; the next unit needs 1020 s"
_ARCH_GRAPH = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_architecture_review.graph.json"
)
_ARCH_ROW = LoopRow(
    row="A2",
    index="{state_dir}/architecture_branch_reviews/{branch}_arch_review.md",
    detail_file="{state_dir}/architecture_branch_reviews/{branch}_arch_review/finding_{k}.md",
    word="Finding",
    heading_in_index=False,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="",
    unit_label="Finding {k}",
    ledger_entry="A2f",
    generator=ReviewGenerator(
        agent="architecture-reviewer",
        step="arch-review",
        label="the architecture review",
        review_entry="A2g",
        tokens=(),
    ),
)


_REVIEW_GRAPH = _ARCH_GRAPH.with_name("task_branch_review.graph.json")
_REVIEW_INDEX = "state/code_reviews/feat_x_code_review.md"
_REVIEW_ROW = LoopRow(
    row="B",
    index="{state_dir}/code_reviews/{branch}_code_review.md",
    detail_file="{state_dir}/code_reviews/{branch}_code_review/finding_{k}.md",
    word="Finding",
    heading_in_index=False,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="",
    unit_label="Finding {k}",
    ledger_entry="C",
    generator=ReviewGenerator(
        agent="branch-reviewer",
        step="review-plan",
        label="the code review",
        review_entry="Bg",
        tokens=(),
        questions_origin="Phase B review questions",
    ),
)
_REVIEW_ASK = Interrupt("<review_ask>", "questions_push", None, "answer", "answered", ())


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))


def _usage(node: str, result: NodeResult, document: dict[str, object] | None) -> SessionUsage:
    return SessionUsage(
        node=node,
        agent=f"{node}-agent",
        agent_prompt="",
        session_id=None,
        started_at=_NOW,
        duration_seconds=1.0,
        stalled=False,
        total_cost_usd=None,
        cache_creation_input_tokens=None,
        cache_read_input_tokens=None,
        model_usage={},
        permission_denials=0,
        withheld_tools=(),
        stream="",
        stderr_tail="",
        returncode=0,
        return_document=document,
        result=result,
    )


class _Run:
    def __init__(
        self,
        tmp_path: Path,
        *,
        generator_row: bool = False,
        row: LoopRow | None = None,
        graph_file: Path | None = None,
    ) -> None:
        self.root = tmp_path / "repo"
        plant_loop_repo(self.root, ("1", "2"))
        self.row = row or (_ARCH_ROW if generator_row else TASK_ROW)
        graph_file = graph_file or (_ARCH_GRAPH if generator_row else None)
        self.graph: FlowGraph = (
            load_graph_file(graph_file)
            if graph_file is not None
            else entry_loop_graph(review=True, already_passing_closes=False)
        )
        self.observations = _RecordingObservations()
        self.narrated: list[str] = []
        self.sessions = NodeSessions(
            log_path=tmp_path / "loop.log",
            formatter="true",
            observations=Observations(),
            narrate=lambda _line: None,
            backoff_seconds=0,
            undelivered_limit=3,
        )

    def session(
        self, node: str, result: NodeResult, document: dict[str, object] | None = None
    ) -> None:
        self.sessions.record(_usage(node, result, document))
        self.sessions.record(Launch(1, node, f"{node}-agent", 1, 3, result))

    def act(
        self,
        exit_: RunExit | None,
        *,
        kind: LoopKind = "run",
        pending_nodes: tuple[str, ...] = (),
        time_stop: str | None = None,
        review_questions: tuple[str, ...] = (),
        failed_review: FailedReview | None = None,
        round_line: str | None = None,
        refusal: str | None = None,
    ) -> StopKind:
        outcome = LoopOutcome(
            kind,
            exit=exit_,
            sessions=self.sessions,
            pending_nodes=pending_nodes,
            time_stop=time_stop,
            review_questions=review_questions,
            failed_review=failed_review,
            refusal=refusal,
        )
        kind_ = asyncio.run(
            act_on_loop_exit(
                outcome,
                row=self.row,
                graph=self.graph,
                repo_root=self.root,
                main_repo=self.root,
                state_dir="state",
                branch=BRANCH,
                observations=self.observations,
                narrate=self.narrated.append,
                now=_NOW,
                round_line=round_line,
            )
        )
        assert not (self.root / "bin").exists(), "no loop exit calls the commit wrapper"
        return kind_

    def plant_index(self, rel: str, text: str) -> None:
        index = self.root / rel
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text(text, encoding="utf-8")

    def question(self, n: int) -> str:
        path = self.root / "state" / "clarifications" / BRANCH / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def origin(self, n: int) -> str:
        for line in self.question(n).split("\n"):
            if line.startswith(RAISED_BY_PREFIX):
                raised_by = line.removeprefix(RAISED_BY_PREFIX)
                assert raised_by.startswith(f"{self.graph.flow} ")
                origin = origin_node(self.graph, raised_by)
                assert origin in self.graph.nodes
                return origin
        raise AssertionError("the park carries no Raised by line")

    def no_park(self) -> bool:
        return not (self.root / "state" / "clarifications").exists()

    def state_file(self, name: str) -> str:
        return (self.root / "state" / name).read_text(encoding="utf-8")

    def pause_lines(self) -> list[str]:
        return [
            line
            for line in self.state_file("PAUSE_PROGRESS.md").split("\n")
            if line.startswith(("- phase:", "- next step:"))
        ]


def _stop(node: str, reason: str, summary: str | None = None) -> Stop:
    return Stop("<escalate>", node, None, reason, summary, None, (), (), (), ())


def test_the_plant_carries_the_index_the_exits_name() -> None:
    assert INDEX == _INDEX


# --- The end and the halts ---------------------------------------------------------------------


def test_done_narrates_that_no_entry_is_open_and_hands_off(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.act(None, kind="done") == "handed_off"
    assert run.narrated == ["A: no open entry left in state/story_plans/feat_x_story_plan.md"]
    assert run.observations.added == []
    assert run.no_park()


def test_an_end_narrates_the_same_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.act(End("<loop_end>", "loop_end", (), ())) == "handed_off"
    assert run.narrated == ["A: no open entry left in state/story_plans/feat_x_story_plan.md"]


def test_the_kill_switch_narrates_and_observes(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.act(None, kind="kill_switch") == "kill_switch"
    path = run.root / "state" / "AUTONOMOUS_STOP"
    assert run.narrated == [f"halted: the global kill switch {path} is present"]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "The global kill switch ended the A loop",
            f"{path} present",
            "no dispatch",
        )
    ]


@pytest.mark.parametrize(
    ("kind", "exit_"),
    [("stop_file", None), ("run", Halt("stop", "stop requested before a set of 1"))],
)
def test_stop_narrates_the_loop_stop_line(
    tmp_path: Path, kind: LoopKind, exit_: RunExit | None
) -> None:
    run = _Run(tmp_path)
    assert run.act(exit_, kind=kind) == "stop"
    assert run.narrated == [
        "Halted by STOP file at state/STOP. Delete the file and resume the run to continue."
    ]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A STOP file ended the A loop",
            "state/STOP present",
            "no further dispatch",
        )
    ]
    assert not (run.root / "state" / "PAUSE_ACK").exists()


def test_parked_narrates_the_open_park_and_writes_none(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.act(None, kind="parked", pending_nodes=("commit",)) == "park"
    assert run.narrated == ["PARKED: feat_x — the park at commit is still unanswered; no node ran"]
    assert run.no_park()


# --- The pauses --------------------------------------------------------------------------------


def test_a_pause_writes_the_loop_pause(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    halt = Halt("pause", "pause requested before a set of 1")
    assert run.act(halt, pending_nodes=("pick",)) == "pause"
    assert run.pause_lines() == [
        "- phase: A loop",
        "- next step: pick the next open entry of state/story_plans/feat_x_story_plan.md",
    ]
    assert run.state_file("PAUSE_ACK") == "2026-11-27T10:00:00Z\n"
    assert run.narrated == ["PAUSED: feat_x — A loop"]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A PAUSE request paused the A loop at a unit boundary",
            "before pick",
            "planning paused",
        )
    ]
    assert run.no_park()


def test_a_time_stop_is_the_budget_stop(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    halt = Halt("pause", "pause requested before a set of 1")
    assert run.act(halt, pending_nodes=("pick",), time_stop=_TIME_STOP) == "budget"
    assert run.pause_lines() == [
        "- phase: A loop (job time limit)",
        "- next step: pick the next open entry of state/story_plans/feat_x_story_plan.md; "
        "the job has 300 s left; the next unit needs 1020 s",
    ]
    assert run.state_file("PAUSE_ACK") == "2026-11-27T10:00:00Z\n"
    assert run.narrated == ["PAUSED: feat_x — A loop (job time limit)"]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "The job's remaining time stopped the A loop before a unit that did not fit",
            "before pick: the job has 300 s left; the next unit needs 1020 s",
            "planning paused",
        )
    ]


def test_the_budget_and_pause_arms_differ_only_in_phase_next_step_and_observation(
    tmp_path: Path,
) -> None:
    halt = Halt("pause", "pause requested before a set of 1")
    pause = _Run(tmp_path / "pause")
    budget = _Run(tmp_path / "budget")
    pause.act(halt, pending_nodes=("pick",))
    budget.act(halt, pending_nodes=("pick",), time_stop=_TIME_STOP)

    def rest(run: _Run) -> list[str]:
        return [
            line
            for line in run.state_file("PAUSE_PROGRESS.md").split("\n")
            if not line.startswith(("- phase:", "- next step:"))
        ]

    assert rest(pause) == rest(budget)
    assert pause.state_file("PAUSE_ACK") == budget.state_file("PAUSE_ACK")
    assert pause.narrated == [
        line.replace("A loop (job time limit)", "A loop") for line in budget.narrated
    ]
    assert [(c, cost) for c, _p, _e, cost in pause.observations.added] == [
        (c, cost) for c, _p, _e, cost in budget.observations.added
    ]
    assert pause.observations.added != budget.observations.added
    assert pause.no_park() and budget.no_park()


def test_an_undelivered_halt_writes_the_api_overload_pause(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    detail = "implement: 529 overloaded"
    assert run.act(Halt("undelivered", detail), pending_nodes=("implement",)) == "undelivered"
    assert run.pause_lines() == [
        "- phase: A loop (API overload)",
        "- next step: pick the next open entry of state/story_plans/feat_x_story_plan.md; "
        "three consecutive dispatches undelivered: implement: 529 overloaded",
    ]
    assert (run.root / "state" / "PAUSE_ACK").exists()
    assert run.narrated == ["PAUSED: feat_x — A loop (API overload)"]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "Sustained undelivered dispatches self-paused the A loop",
            "nodes: implement",
            "planning paused",
        )
    ]


def test_a_cap_halt_is_a_value_error(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    with pytest.raises(ValueError, match="sets no dispatch cap"):
        run.act(Halt("cap", "cap reached"))


# --- The parks ---------------------------------------------------------------------------------


def test_an_interrupt_at_a_function_node_parks_raised_by_that_node(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.sessions.record_call(
        CallRun("commit", "commit_entry", 1, 1, Failed("agent", "the wrapper exited 2"))
    )
    assert run.act(Interrupt("<ask>", "commit", None, "commit", "answered", ())) == "park"
    assert run.origin(1) == "commit"
    assert "\n## Q1 — Re-run `commit`?\n" in run.question(1)
    assert "```text\nthe wrapper exited 2\n```" in run.question(1)
    assert run.narrated == [_PARKED]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A failed function call parked the A loop",
            "commit_entry at commit",
            "planning parked",
        )
    ]


def test_a_held_push_is_observed_as_a_held_push(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.sessions.record_call(
        CallRun("push", "push_branch", 1, 1, Completed("push_held", ".github/workflows/ci.yml"))
    )
    assert run.act(Interrupt("<ask>", "push", None, "push", "answered", ())) == "park"
    assert run.origin(1) == "push"
    assert "\n## Q1 — Have the held commits been pushed by hand?\n" in run.question(1)
    assert run.observations.added[0][1] == "A held push parked the A loop"


def test_an_interrupt_at_a_dispatch_node_is_a_value_error(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    interrupt = Interrupt("<ask>", "implement", "layer-implementer", "implement", "answered", ())
    with pytest.raises(ValueError, match="only at a function node"):
        run.act(interrupt)


def test_an_implementer_blocker_parks_quoting_its_blocker(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.session(
        "implement",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": "the symbol read_index is missing"},
    )
    assert run.act(_stop("implement", "blocker")) == "park"
    assert run.question(1) == (
        "# A loop escalated at implement (blocker)\n"
        "\n"
        "Raised by: entry_loop implement (script-driven planning)\n"
        "\n"
        "The A loop escalated at `implement`, reason `blocker`, on Task 1.\n"
        "\n"
        "`implement` returned `blocker`:\n"
        "\n"
        "~~~~text\n"
        "the symbol read_index is missing\n"
        "~~~~\n" + _CONTINUE
    )
    assert run.origin(1) == "implement"
    assert run.narrated == [_PARKED]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A walker escalation parked the A loop",
            "binding <escalate> at implement, reason blocker",
            "planning parked",
        )
    ]


def test_a_reviewer_blocker_parks_raised_by_the_reviewer_node(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.session(
        "review", Completed("blocker"), {"outcome": "blocker", "blocker": "no findings folder"}
    )
    assert run.act(_stop("review", "blocker")) == "park"
    assert run.origin(1) == "review"
    assert "`review` returned `blocker`:\n\n~~~~text\nno findings folder\n~~~~\n" in run.question(1)
    assert run.question(1).endswith(_CONTINUE)


def test_an_already_passing_escalation_quotes_its_cause(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.session(
        "implement",
        Completed("already_passing"),
        {"outcome": "already_passing", "cause": "already passing after an earlier fix"},
    )
    assert run.act(_stop("implement", "already_passing")) == "park"
    assert run.question(1) == (
        "# A loop escalated at implement (already_passing)\n"
        "\n"
        "Raised by: entry_loop implement (script-driven planning)\n"
        "\n"
        "The A loop escalated at `implement`, reason `already_passing`, on Task 1.\n"
        "\n"
        "`implement` returned `cause`:\n"
        "\n"
        "~~~~text\n"
        "already passing after an earlier fix\n"
        "~~~~\n" + _CONTINUE
    )


def test_a_blocker_with_no_return_document_says_not_captured(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.act(_stop("implement", "blocker")) == "park"
    assert (
        "`implement` returned `blocker`:\n\n~~~~text\nnot captured in this session\n~~~~\n"
        in run.question(1)
    )


def test_an_error_escalation_quotes_the_launch_reason(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.session("implement", Failed("agent", "no return document"))
    assert run.act(_stop("implement", "error")) == "park"
    assert "`implement` failed:\n\n~~~~text\nno return document\n~~~~\n" in run.question(1)


def test_a_cap_escalation_carries_its_summary(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    stop = _stop("review", "cap", "5 layer-review iterations did not converge")
    assert run.act(stop) == "park"
    assert run.question(1) == (
        "# A loop escalated at review (cap)\n"
        "\n"
        "Raised by: entry_loop review (script-driven planning)\n"
        "\n"
        "The A loop escalated at `review`, reason `cap`, on Task 1.\n"
        "\n"
        "summary: 5 layer-review iterations did not converge\n" + _CONTINUE
    )


def test_an_escalation_with_no_open_entry_names_the_index(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    index = run.root / _INDEX
    index.write_text(index.read_text(encoding="utf-8").replace("[ ]", "[x]"), encoding="utf-8")
    assert run.act(_stop("push", "branch_gone")) == "park"
    assert run.origin(1) == "push"
    assert (
        "The A loop escalated at `push`, reason `branch_gone`, on no open entry of "
        "`state/story_plans/feat_x_story_plan.md`.\n" + _CONTINUE
    ) in run.question(1)


def test_a_refused_step_parks_raised_by_pick(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    reason = "the saved walk's pending action is a wait, which names no dispatch"
    assert run.act(Refused(reason)) == "park"
    assert run.question(1) == (
        "# A loop walk refused a step\n"
        "\n"
        "Raised by: entry_loop pick (script-driven planning)\n"
        "\n"
        "The A loop walk refused a step:\n"
        "\n"
        "```text\n"
        "the saved walk's pending action is a wait, which names no dispatch\n"
        "```\n" + _CONTINUE
    )
    assert run.origin(1) == "pick"
    assert run.observations.added == [
        ("silent-failure", "The A loop walk refused a step", reason, "the walk stopped; parked")
    ]


# --- The fix row's parks -----------------------------------------------------------------------


_FIX_UNIT = "Finding 3 of user-review round 2"
_FIX_REVIEW = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_3/review_4.md"
_FAILED_REVIEW = FailedReview(_FIX_UNIT, "cli", _FIX_REVIEW)
_LIMIT_TEXT = (
    "\n"
    "Review limit: cli — "
    "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_3/review_4.md\n"
    "\n"
    "The reviews of layer `cli` failed as often as the limit allows, and the file above holds the "
    "latest one. An answer starts the limit again for this layer.\n"
)
_FIX_NOTE = (
    "\n"
    "The fix starts again from its first layer once this is answered, and its uncommitted edits "
    "are undone. Commit any change of your own, to the fix plan too, before you answer.\n"
)


def _fix_run(tmp_path: Path) -> _Run:
    run = _Run(
        tmp_path,
        row=fix_item_row(2),
        graph_file=_ARCH_GRAPH.with_name("user_review_fixes.graph.json"),
    )
    run.plant_index(
        "state/user_reviews/feat_x_fix_plan_2.md",
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [ ] **Finding 3** — Fix x _(layers: cli, general)_\n",
    )
    return run


def _fix_park(node: str, reason: str, middle: str) -> str:
    return (
        f"# A loop escalated at {node} ({reason})\n"
        "\n"
        f"Raised by: user_review_fixes {node} (script-driven planning)\n"
        "\n"
        f"The A loop escalated at `{node}`, reason `{reason}`, on Finding 3 of user-review "
        "round 2.\n" + middle + _FIX_NOTE + _CONTINUE
    )


@pytest.mark.parametrize(
    ("node", "summary"),
    [
        ("limit", "the layer's review limit is spent"),
        ("review", "5 layer-review iterations did not converge"),
    ],
)
def test_a_spent_limit_parks_naming_the_layer_and_the_review_file(
    tmp_path: Path, node: str, summary: str
) -> None:
    run = _fix_run(tmp_path)
    assert run.act(_stop(node, "cap", summary), failed_review=_FAILED_REVIEW) == "park"
    question = run.question(1)
    assert question == _fix_park(node, "cap", f"\nsummary: {summary}\n" + _LIMIT_TEXT)
    assert escalation_unit(question, "A") == _FIX_UNIT
    assert parse_review_limit(question) == ("cli", 4)
    assert run.origin(1) == node


def test_a_spent_layer_count_names_no_review(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)
    stop = _stop("advance", "cap", "the unit names more layers than the 20-layer cap")
    assert run.act(stop, failed_review=_FAILED_REVIEW) == "park"
    assert run.question(1) == _fix_park(
        "advance", "cap", "\nsummary: the unit names more layers than the 20-layer cap\n"
    )
    assert parse_review_limit(run.question(1)) is None


@pytest.mark.parametrize("node", ["implement", "review"])
def test_a_fixs_blocker_parks_with_its_reason_and_the_note(tmp_path: Path, node: str) -> None:
    run = _fix_run(tmp_path)
    run.session(node, Completed("blocker"), {"outcome": "blocker", "blocker": "a gap"})
    assert run.act(_stop(node, "blocker"), failed_review=_FAILED_REVIEW) == "park"
    assert run.question(1) == _fix_park(
        node, "blocker", f"\n`{node}` returned `blocker`:\n\n~~~~text\na gap\n~~~~\n"
    )


@pytest.mark.parametrize("node", ["implement", "review"])
def test_a_fixs_agent_failure_parks_with_its_reason_and_the_note(tmp_path: Path, node: str) -> None:
    run = _fix_run(tmp_path)
    run.session(node, Failed("agent", "no return document"))
    assert run.act(_stop(node, "error"), failed_review=_FAILED_REVIEW) == "park"
    assert run.question(1) == _fix_park(
        node, "error", f"\n`{node}` failed:\n\n~~~~text\nno return document\n~~~~\n"
    )


# --- A workflow park point ---------------------------------------------------------------------


_TASK_DETAIL = "state/task_plans/feat_x/task_1_plan.md"
_FIX_DETAIL = "state/user_reviews/feat_x_fix_plan_2/finding_3.md"
_CHANGE = (
    "### Workflow change (applied by hand)\n"
    "\n"
    "`.github/workflows/ci.yml`, the whole file:\n"
    "\n"
    "```yaml\n"
    "### nightly\n"
    "on: push\n"
    "```\n"
)
_WORKFLOW_INTRO = (
    "\n"
    "No unattended run may commit or push a change under `.github/workflows/`, so the plan leaves "
    "this change to you:\n"
    "\n"
)
_WORKFLOW_QUESTION = (
    "\n"
    "Commit exactly this change on `feat_x`, on top of its tip, and push it. For a run on this "
    "machine, do it in the run's working copy. For a run in a GitHub job, do it in any checkout "
    "that is up to date with the remote branch.\n"
    "\n"
    "```\n"
    "git push origin feat_x\n"
    "```\n"
    "\n"
    "## Q1 — Is this workflow change committed and pushed on feat_x?\n"
    "\n"
    "Answer only once the push has landed. An answer alone changes nothing: the run asks again "
    "while the change is not on the branch.\n"
)


def _park_point_blocker(detail: str) -> str:
    return (
        f"workflow park point: {detail} → ### Workflow change (applied by hand) is not on the "
        "branch tip"
    )


def _park_point(run: _Run, detail: str) -> str:
    run.session(
        "implement",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": _park_point_blocker(detail)},
    )
    assert run.act(_stop("implement", "blocker")) == "park"
    return run.question(1)


def _task_park_point(change: str) -> str:
    return (
        "# A loop escalated at implement (blocker)\n"
        "\n"
        "Raised by: entry_loop implement (script-driven planning)\n"
        "\n"
        "The A loop escalated at `implement`, reason `blocker`, on Task 1.\n"
        "\n"
        "`implement` returned `blocker`:\n"
        "\n"
        "~~~~text\n"
        "workflow park point: state/task_plans/feat_x/task_1_plan.md → ### Workflow change "
        "(applied by hand) is not on the branch tip\n"
        "~~~~\n" + _WORKFLOW_INTRO + change + _WORKFLOW_QUESTION
    )


def test_a_tasks_park_point_shows_the_change_and_asks_for_the_push(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant_index(_TASK_DETAIL, "### Task 1 — t1\n\n" + _CHANGE + "\n### Targets\n\nnone\n")
    question = _park_point(run, _TASK_DETAIL)
    assert question == _task_park_point(_CHANGE)
    assert escalation_unit(question, "A") == "Task 1"
    assert run.origin(1) == "implement"
    assert run.narrated == [_PARKED]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A walker escalation parked the A loop",
            "binding <escalate> at implement, reason blocker",
            "planning parked",
        )
    ]


def test_a_fixs_park_point_keeps_its_note_ahead_of_the_question(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)
    run.plant_index(_FIX_DETAIL, "### 3. Fix x\n\n" + _CHANGE)
    question = _park_point(run, _FIX_DETAIL)
    assert question == (
        "# A loop escalated at implement (blocker)\n"
        "\n"
        "Raised by: user_review_fixes implement (script-driven planning)\n"
        "\n"
        "The A loop escalated at `implement`, reason `blocker`, on Finding 3 of user-review "
        "round 2.\n"
        "\n"
        "`implement` returned `blocker`:\n"
        "\n"
        "~~~~text\n"
        "workflow park point: state/user_reviews/feat_x_fix_plan_2/finding_3.md → ### Workflow "
        "change (applied by hand) is not on the branch tip\n"
        "~~~~\n" + _FIX_NOTE + _WORKFLOW_INTRO + _CHANGE + _WORKFLOW_QUESTION
    )
    assert escalation_unit(question, "A") == _FIX_UNIT


@pytest.mark.parametrize("detail", ["no section", "absent", "a directory"])
def test_a_park_point_whose_change_cannot_be_read_names_its_file(
    tmp_path: Path, detail: str
) -> None:
    run = _Run(tmp_path)
    if detail != "no section":
        (run.root / _TASK_DETAIL).unlink()
    if detail == "a directory":
        (run.root / _TASK_DETAIL).mkdir()
    question = _park_point(run, _TASK_DETAIL)
    assert question == _task_park_point(
        "The change could not be shown here. Read it in "
        "`state/task_plans/feat_x/task_1_plan.md`, under "
        "`### Workflow change (applied by hand)`.\n"
    )
    assert escalation_unit(question, "A") == "Task 1"


def test_a_park_point_whose_file_cannot_be_named_shows_the_blocker(tmp_path: Path) -> None:
    run = _Run(tmp_path, row=replace(TASK_ROW, detail_in_index=True))
    question = _park_point(run, _TASK_DETAIL)
    assert question == _task_park_point(
        "workflow park point: state/task_plans/feat_x/task_1_plan.md → ### Workflow change "
        "(applied by hand) is not on the branch tip\n"
    )
    assert escalation_unit(question, "A") == "Task 1"


# --- A review row before its index exists ------------------------------------------------------


def test_a_reviewer_blocker_names_the_review(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    run.session(
        "generate",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": "the story index has no Context section"},
    )
    assert run.act(_stop("generate", "blocker")) == "park"
    assert run.question(1) == (
        "# A2 loop escalated at generate (blocker)\n"
        "\n"
        "Raised by: task_architecture_review generate (script-driven planning)\n"
        "\n"
        "The A2 loop escalated at `generate`, reason `blocker`, on the architecture review.\n"
        "\n"
        "`generate` returned `blocker`:\n"
        "\n"
        "~~~~text\n"
        "the story index has no Context section\n"
        "~~~~\n"
        "\n## Q1 — How should the A2 loop continue?\n\n"
        "The walker ended this walk at the escalation above and routes nowhere past it.\n"
    )
    assert run.origin(1) == "generate"
    assert escalation_unit(run.question(1), "A2") == "the architecture review"


_LEFT_INDEX = "state/architecture_branch_reviews/feat_x_arch_review.md"


def _reviewer_error_with_index_on_disk(tmp_path: Path, text: str) -> _Run:
    run = _Run(tmp_path, generator_row=True)
    run.plant_index(_LEFT_INDEX, text)
    run.session(
        "generate",
        Failed("agent", f"architecture-reviewer FAIL names state/elsewhere.md, not {_LEFT_INDEX}"),
        {"outcome": "FAIL", "index_path": "state/elsewhere.md"},
    )
    assert run.act(_stop("generate", "error")) == "park"
    return run


def test_a_reviewer_error_names_the_review_while_its_index_is_on_disk(tmp_path: Path) -> None:
    run = _reviewer_error_with_index_on_disk(
        tmp_path,
        "## Phase 2 Readiness — Ordered Fix List\n\n1. [ ] **Finding 1** — Move x _(layer: cli)_\n",
    )
    assert (
        "The A2 loop escalated at `generate`, reason `error`, on the architecture review.\n"
        in run.question(1)
    )
    assert escalation_unit(run.question(1), "A2") == "the architecture review"


def test_a_reviewer_error_names_the_review_while_an_index_with_no_readiness_is_on_disk(
    tmp_path: Path,
) -> None:
    run = _reviewer_error_with_index_on_disk(tmp_path, "# Architecture review\n")
    assert (
        "The A2 loop escalated at `generate`, reason `error`, on the architecture review.\n"
        in run.question(1)
    )
    assert escalation_unit(run.question(1), "A2") == "the architecture review"


def test_a_pause_before_the_reviewer_names_its_dispatch(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    halt = Halt("pause", "pause requested before a set of 1")
    assert run.act(halt, pending_nodes=("generate",)) == "pause"
    assert run.pause_lines() == [
        "- phase: A2 loop",
        "- next step: dispatch architecture-reviewer for the architecture review",
    ]
    assert run.no_park()


def test_a_time_stop_before_the_reviewer_adds_its_detail(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    halt = Halt("pause", "pause requested before a set of 1")
    assert run.act(halt, pending_nodes=("generate",), time_stop=_TIME_STOP) == "budget"
    assert run.pause_lines() == [
        "- phase: A2 loop (job time limit)",
        "- next step: dispatch architecture-reviewer for the architecture review; "
        "the job has 300 s left; the next unit needs 1020 s",
    ]


# --- The end of a review row -------------------------------------------------------------------


def test_an_end_over_a_clean_index_narrates_the_clean_pass(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    run.plant_index(_LEFT_INDEX, CLEAN_REVIEW_INDEX)
    assert run.act(End("<loop_end>", "loop_end", (), ())) == "handed_off"
    assert run.narrated == ["A2: the architecture review passed with no findings; nothing to fix"]
    assert run.no_park()


def test_the_branch_review_row_narrates_the_same_clean_pass(tmp_path: Path) -> None:
    run = _Run(tmp_path, row=_REVIEW_ROW, graph_file=_REVIEW_GRAPH)
    run.plant_index(_REVIEW_INDEX, CLEAN_REVIEW_INDEX)
    assert run.act(None, kind="done") == "handed_off"
    assert run.narrated == ["B: the code review passed with no findings; nothing to fix"]


def test_an_end_over_a_ticked_index_narrates_that_no_entry_is_open(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    run.plant_index(
        _LEFT_INDEX,
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [x] **Finding 1** — Move x _(layer: cli)_\n"
        "2. [x] **Finding 2** — Move y _(layer: cli)_\n",
    )
    assert run.act(End("<loop_end>", "loop_end", (), ())) == "handed_off"
    assert run.narrated == [
        "A2: no open entry left in state/architecture_branch_reviews/feat_x_arch_review.md"
    ]
    assert run.no_park()


def test_an_end_with_no_index_is_a_record_error(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    with pytest.raises(RecordError, match=r"feat_x_arch_review\.md' does not exist"):
        run.act(End("<loop_end>", "loop_end", (), ()))
    assert run.narrated == []


# --- The review-question park ------------------------------------------------------------------


def _review_run(tmp_path: Path) -> _Run:
    return _Run(tmp_path, row=_REVIEW_ROW, graph_file=_REVIEW_GRAPH)


def test_a_review_ask_parks_every_question_verbatim(tmp_path: Path) -> None:
    run = _review_run(tmp_path)
    questions = (
        "Is the retry in fetch_page deliberate?\n\nIt swallows a 500 on the third attempt.",
        "Should the CLI keep the --legacy flag?",
    )
    assert run.act(_REVIEW_ASK, review_questions=questions) == "park"
    assert run.question(1) == (
        "# Phase B review questions\n"
        "\n"
        "Raised by: task_branch_review questions_push (script-driven planning)\n"
        "\n"
        "Review park: state/code_reviews/feat_x_code_review.md\n"
        "\n"
        "## Q1 — Is the retry in fetch_page deliberate?\n"
        "\n"
        "It swallows a 500 on the third attempt.\n"
        "\n"
        "## Q2 — Should the CLI keep the --legacy flag?\n"
        "\n"
    )
    assert run.question(1).split("\n")[0].count("Phase B review questions") == 1
    assert run.question(1).count("Review park: ") == 1
    assert not (run.root / "state" / "clarifications" / BRANCH / "question_2.md").exists()
    assert run.origin(1) == "questions_push"
    assert run.narrated == [_PARKED]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A reviewer's questions parked the run driver",
            "branch-reviewer at questions_push",
            "planning parked",
        )
    ]


def test_a_review_ask_with_no_captured_questions_escalates(tmp_path: Path) -> None:
    run = _review_run(tmp_path)
    assert run.act(_REVIEW_ASK) == "park"
    question = run.question(1)
    assert question.startswith("# B loop escalated at generate (error)\n")
    assert (
        "summary: The reviewer `branch-reviewer` returned questions, but they were not captured "
        "in this session.\n"
    ) in question
    assert "Review park: " not in question
    assert run.origin(1) == "generate"


def test_a_meta_cap_names_the_review(tmp_path: Path) -> None:
    run = _review_run(tmp_path)
    stop = _stop("meta", "cap", "the review plan did not pass its meta-review in 5 iterations")
    assert run.act(stop) == "park"
    assert run.question(1) == (
        "# B loop escalated at meta (cap)\n"
        "\n"
        "Raised by: task_branch_review meta (script-driven planning)\n"
        "\n"
        "The B loop escalated at `meta`, reason `cap`, on the code review.\n"
        "\n"
        "summary: the review plan did not pass its meta-review in 5 iterations\n"
        "\n## Q1 — How should the B loop continue?\n\n"
        "The walker ended this walk at the escalation above and routes nowhere past it.\n"
    )
    assert escalation_unit(run.question(1), "B") == "the code review"


def test_a_pause_pending_the_answer_names_the_reviewers_dispatch(tmp_path: Path) -> None:
    run = _review_run(tmp_path)
    halt = Halt("pause", "pause requested before a set of 1")
    assert run.act(halt, pending_nodes=("answer",)) == "pause"
    assert run.pause_lines() == [
        "- phase: B loop",
        "- next step: dispatch branch-reviewer for the code review",
    ]
    assert run.no_park()


def test_a_review_ask_on_a_row_with_no_question_park_is_a_value_error(tmp_path: Path) -> None:
    run = _Run(tmp_path, row=ARCHITECTURE_ROW, graph_file=_ARCH_GRAPH)
    with pytest.raises(ValueError, match="has no review question park"):
        run.act(_REVIEW_ASK, review_questions=("Why?",))
    assert run.no_park()


# --- A review the user's changes hold back -----------------------------------------------------


def test_a_review_held_back_by_the_users_files_is_asked_about(tmp_path: Path) -> None:
    run = _Run(tmp_path, generator_row=True)
    refusal = f"these files hold changes of yours: {_LEFT_INDEX}. Commit them, then answer."
    assert run.act(None, kind="users_files", refusal=refusal) == "park"
    assert run.question(1) == (
        "# A2 loop could not start the architecture review\n"
        "\n"
        "Raised by: task_architecture_review commit_review (script-driven planning)\n"
        "\n"
        "The A2 loop could not start the architecture review:\n"
        "\n"
        "```text\n"
        "these files hold changes of yours: "
        "state/architecture_branch_reviews/feat_x_arch_review.md. Commit them, then answer.\n"
        "```\n"
        "\n"
        "## Q1 — Can the architecture review start now?\n"
        "\n"
        "Answering has the files checked again, and the architecture review starts once nothing "
        "holds it back. No agent reads the answer.\n"
    )
    assert run.origin(1) == "commit_review"
    assert escalation_unit(run.question(1), "A2") is None
    assert run.narrated == [_PARKED]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A check for the user's changes parked the A2 loop",
            refusal,
            "planning parked",
        )
    ]


@pytest.mark.parametrize(("generator_row", "refusal"), [(True, None), (False, "a refusal")])
def test_a_held_back_review_without_its_text_or_its_review_is_a_value_error(
    tmp_path: Path, generator_row: bool, refusal: str | None
) -> None:
    run = _Run(tmp_path, generator_row=generator_row)
    with pytest.raises(ValueError, match="has no refused review"):
        run.act(None, kind="users_files", refusal=refusal)
    assert run.no_park()


# --- A round's line ----------------------------------------------------------------------------


_ROUND_LINE = "Run gates: user-review round 2"
_TASK_BLOCKER_BODY = (
    "The A loop escalated at `implement`, reason `blocker`, on Task 1.\n"
    "\n"
    "`implement` returned `blocker`:\n"
    "\n"
    "~~~~text\n"
    "the symbol read_index is missing\n"
    "~~~~\n" + _CONTINUE
)
_TASK_BLOCKER_HEAD = (
    "# A loop escalated at implement (blocker)\n"
    "\n"
    "Raised by: entry_loop implement (script-driven planning)\n"
    "\n"
)
_LIMIT_SUMMARY = "the layer's review limit is spent"


def _body_lines(question: str) -> list[str]:
    _head, _, body = question.partition(" (script-driven planning)\n\n")
    return body.split("\n")


def _task_blocker(run: _Run, round_line: str | None) -> str:
    run.session(
        "implement",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": "the symbol read_index is missing"},
    )
    assert run.act(_stop("implement", "blocker"), round_line=round_line) == "park"
    return run.question(1)


def test_a_round_line_opens_the_escalation_body(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    question = _task_blocker(run, _ROUND_LINE)
    assert _body_lines(question)[:2] == ["Run gates: user-review round 2", ""]
    assert question == (
        _TASK_BLOCKER_HEAD + "Run gates: user-review round 2\n\n" + _TASK_BLOCKER_BODY
    )
    assert run.origin(1) == "implement"
    assert run.narrated == [_PARKED]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A walker escalation parked the A loop",
            "binding <escalate> at implement, reason blocker",
            "planning parked",
        )
    ]


def test_a_round_line_precedes_the_review_limit_text(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)
    stop = _stop("limit", "cap", _LIMIT_SUMMARY)
    assert run.act(stop, failed_review=_FAILED_REVIEW, round_line=_ROUND_LINE) == "park"
    question = run.question(1)
    assert question == (
        "# A loop escalated at limit (cap)\n"
        "\n"
        "Raised by: user_review_fixes limit (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        "The A loop escalated at `limit`, reason `cap`, on Finding 3 of user-review round 2.\n"
        "\n"
        "summary: the layer's review limit is spent\n" + _LIMIT_TEXT + _FIX_NOTE + _CONTINUE
    )
    assert parse_review_limit(question) == ("cli", 4)
    assert escalation_unit(question, "A") == _FIX_UNIT
    assert run.origin(1) == "limit"


def test_without_a_round_line_the_same_stops_write_todays_bytes(tmp_path: Path) -> None:
    assert _task_blocker(_Run(tmp_path / "task"), None) == _TASK_BLOCKER_HEAD + _TASK_BLOCKER_BODY
    fix = _fix_run(tmp_path / "fix")
    stop = _stop("limit", "cap", _LIMIT_SUMMARY)
    assert fix.act(stop, failed_review=_FAILED_REVIEW) == "park"
    assert fix.question(1) == _fix_park(
        "limit", "cap", f"\nsummary: {_LIMIT_SUMMARY}\n" + _LIMIT_TEXT
    )


def test_a_round_line_opens_the_function_failure_park_body(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.sessions.record_call(
        CallRun("commit", "commit_entry", 1, 1, Failed("agent", "the wrapper exited 2"))
    )
    interrupt = Interrupt("<ask>", "commit", None, "commit", "answered", ())
    assert run.act(interrupt, round_line=_ROUND_LINE) == "park"
    assert _body_lines(run.question(1))[:2] == ["Run gates: user-review round 2", ""]
    assert "\n## Q1 — Re-run `commit`?\n" in run.question(1)
    assert run.origin(1) == "commit"


def test_a_round_line_opens_the_refused_park_body(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    reason = "the saved walk's pending action is a wait, which names no dispatch"
    assert run.act(Refused(reason), round_line=_ROUND_LINE) == "park"
    assert run.question(1) == (
        "# A loop walk refused a step\n"
        "\n"
        "Raised by: entry_loop pick (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        "The A loop walk refused a step:\n"
        "\n"
        "```text\n"
        "the saved walk's pending action is a wait, which names no dispatch\n"
        "```\n" + _CONTINUE
    )


def test_a_round_line_opens_the_review_question_park_body(tmp_path: Path) -> None:
    run = _review_run(tmp_path)
    questions = ("Should the CLI keep the --legacy flag?",)
    assert run.act(_REVIEW_ASK, review_questions=questions, round_line=_ROUND_LINE) == "park"
    assert run.question(1) == (
        "# Phase B review questions\n"
        "\n"
        "Raised by: task_branch_review questions_push (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        "Review park: state/code_reviews/feat_x_code_review.md\n"
        "\n"
        "## Q1 — Should the CLI keep the --legacy flag?\n"
        "\n"
    )
