"""The rule this file exists to enforce: `act_on_ui_test_plan_exit` turns each way a walk of
`user_review_ui_test_plan` stops into the right park, pause or stop. Every park opens with its
round's line, is raised by the flow and the node its answer is for, is found by
`read_open_update_parks`, and names no location on this machine; an open question of an earlier
round swallows none; a halt is recorded under the row's phase, and a STOP names the round's command;
any other exit is a `ValueError`; and every return field read is declared by the writer's schema.

Every record is planted under `tmp_path`. The graph is the real one, read only, bound to the
round, and every exit but a `Halt`, a `Refused` and the altered `Stop` is one the real `Walker`
emitted. Every expected value is a literal written from the task plan and the templates, never taken
from the code under test.

Deliberately not covered:
- Running the walk, and a park that is still open before it: the row's suite.
- What each function commits: `tests/test_ui_test_plan_step.py`.
"""

import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    CallRun,
    Completed,
    Dispatch,
    DispatchNode,
    End,
    Failed,
    FlowGraph,
    Halt,
    Interrupt,
    Launch,
    NodeResult,
    Refused,
    RunExit,
    Step,
    Stop,
    load_graph_file,
)

from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_control import FileRunSignals, KillSwitchSignals
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.time_budget import TimeBudget
from devscene_flow_host.host.ui_test_plan_exits import (
    PLAN_CHANGED_REASON,
    RETURN_FIELD_READS,
    act_on_ui_test_plan_exit,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.ui_test_plan_parks import read_open_update_parks

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _CHECKOUT / "cli/templates/scripts/flows/user_review_ui_test_plan.graph.json"
_SCHEMA: Final = _CHECKOUT / "plugin/schemas/ui-tests-plan-writer.return.json"
_FLOW: Final = "user_review_ui_test_plan"
_PARKED_LINE: Final = "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_CAUSE: Final = (
    "these plan files are not what the writer left: state/ui_test_plans/feat_x/test_1_plan.md"
)


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))


class _Run:
    def __init__(self, tmp_path: Path, *, number: int = 1) -> None:
        self.root = tmp_path / "worktree"
        self.main = tmp_path / "main"
        self.number = number
        self.graph: FlowGraph = bind_review_round(load_graph_file(_GRAPH), number)
        self.observations = _RecordingObservations()
        self.narrated: list[str] = []
        for checkout in (self.root, self.main):
            (checkout / "state").mkdir(parents=True, exist_ok=True)
            config = {"defaultBranch": "main", "stateDir": "state"}
            (checkout / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
        self.walker = open_walker(self.root, "feat_x", self.graph)
        self.signals = KillSwitchSignals(FileRunSignals(self.root, "state"), self.main)
        self.sessions = NodeSessions(
            log_path=tmp_path / "planning.log",
            formatter="true",
            observations=Observations(),
            narrate=lambda _line: None,
            backoff_seconds=0,
            undelivered_limit=3,
        )

    def walk(self, *outcomes: str) -> Step:
        step = self.walker.start()
        for outcome in outcomes:
            step = self.walker.next(outcome)
        return step

    def writer(
        self, result: NodeResult, document: dict[str, object] | None = None, *, attempt: int = 1
    ) -> None:
        usage = SessionUsage(
            node="ui_tests_writer",
            agent="ui-tests-plan-writer",
            agent_prompt="",
            session_id=None,
            started_at=datetime(2026, 12, 1, tzinfo=UTC),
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
        self.sessions.record(usage)
        self.sessions.record(
            Launch(1, "ui_tests_writer", "ui-tests-plan-writer", attempt, 3, result)
        )

    def call(self, node: str, function: str, result: NodeResult) -> None:
        self.sessions.record_call(CallRun(node, function, 1, 3, result))

    def act(self, exit_: RunExit | Step) -> StopKind:
        assert isinstance(exit_, (End, Halt, Interrupt, Refused, Stop)), exit_
        return asyncio.run(
            act_on_ui_test_plan_exit(
                exit_,
                graph=self.graph,
                walker=self.walker,
                signals=self.signals,
                sessions=self.sessions,
                repo_root=self.root,
                main_repo=self.main,
                home="/home/someone",
                state_dir="state",
                branch="feat_x",
                review_round=self.number,
                observations=self.observations,
                narrate=self.narrated.append,
            )
        )

    def question(self, n: int = 1) -> str:
        path = self.root / "state/clarifications/feat_x" / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        folder = self.root / "state/clarifications/feat_x"
        return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []

    def open_parks(self) -> list[tuple[int, str | None]]:
        parks = read_open_update_parks(self.root, "state", "feat_x", _FLOW, self.number)
        return [(park.index, park.raised_by) for park in parks]


# --- The return fields ---------------------------------------------------------------------------


def test_the_return_fields_read_are_the_writers_questions_and_blocker() -> None:
    assert RETURN_FIELD_READS == (
        ("ui_tests_writer", "questions"),
        ("ui_tests_writer", "blocker"),
    )


@pytest.mark.parametrize(("node", "field"), RETURN_FIELD_READS)
def test_every_field_read_is_declared_by_the_writers_schema(node: str, field: str) -> None:
    dispatched = load_graph_file(_GRAPH).nodes[node]
    assert isinstance(dispatched, DispatchNode)
    assert dispatched.agent == "ui-tests-plan-writer"
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    assert any(field in variant["properties"] for variant in schema["oneOf"])


# --- The questions park --------------------------------------------------------------------------

_QUESTIONS_HEAD: Final = (
    "# Questions from ui-tests-plan-writer\n"
    "\n"
    "Raised by: user_review_ui_test_plan ui_tests_writer (script-driven planning)\n"
    "\n"
    "UI-test plan update: user-review round {number}\n"
    "\n"
    "`ui-tests-plan-writer` needs the answers below to go on with the UI-test plan. "
    "Its next run reads them and starts from the committed plan.\n"
    "\n"
    "Commit or revert any edit you make to the UI-test plan before you answer. "
    "A headless run parks the round again at its next start over an uncommitted change "
    "to a plan file already committed, and removes an uncommitted new file. "
    "A round typed in a terminal asks about either before it starts the writer.\n"
    "\n"
)


def _ask(run: _Run, *items: str) -> StopKind:
    run.writer(Completed("questions"), {"outcome": "questions", "questions": list(items)})
    return run.act(run.walk("questions", "committed"))


def test_two_questions_are_one_file_raised_by_the_writer(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert _ask(run, "Which screen?\n\nTwo match:\n\n- A\n- B\n", "Drop test 4?") == "park"
    assert run.questions() == ["question_1.md"]
    assert run.question() == _QUESTIONS_HEAD.format(number=1) + (
        "## Q1 — Which screen?\n\nTwo match:\n\n- A\n- B\n\n## Q2 — Drop test 4?\n"
    )
    assert run.open_parks() == [
        (1, "user_review_ui_test_plan ui_tests_writer (script-driven planning)")
    ]
    assert run.narrated == [_PARKED_LINE]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A writer's questions parked script-driven planning",
            "ui-tests-plan-writer at ui_tests_writer",
            "planning parked",
        )
    ]


def test_questions_that_were_not_captured_still_ask_one(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(run.walk("questions", "committed")) == "park"
    assert run.question() == _QUESTIONS_HEAD.format(number=1) + (
        "## Q1 — Questions from ui-tests-plan-writer\n"
        "\n"
        "The writer `ui-tests-plan-writer` returned questions, but its return text was not "
        "captured in this session.\n"
    )


def test_an_open_question_of_round_1_does_not_stop_round_2s(tmp_path: Path) -> None:
    _ask(_Run(tmp_path), "Which screen?")
    second = _Run(tmp_path, number=2)

    assert _ask(second, "Drop test 4?") == "park"
    assert second.questions() == ["question_1.md", "question_2.md"]
    assert second.question(2) == _QUESTIONS_HEAD.format(number=2) + "## Q1 — Drop test 4?\n"
    assert [index for index, _ in second.open_parks()] == [2]


# --- The not-done park ---------------------------------------------------------------------------

_NOT_DONE_HEAD: Final = (
    "# The UI-test plan update stopped at ui_tests_writer ({reason})\n"
    "\n"
    "Raised by: user_review_ui_test_plan ui_tests_writer (script-driven planning)\n"
    "\n"
    "UI-test plan update: user-review round 1\n"
    "\n"
    "The UI-test plan update stopped because `ui-tests-plan-writer` could not do its work.\n"
    "\n"
    "### `ui_tests_writer` — {reason}\n"
    "\n"
    "- agent: `ui-tests-plan-writer`\n"
)
_NOT_DONE_TAIL: Final = (
    "\n"
    "## Q1 — How should the UI-test plan update continue?\n"
    "\n"
    "Remove the cause, then answer. "
    "The writer's next run reads your answer and starts from the committed plan.\n"
    "\n"
    "Commit or revert any edit you make to the UI-test plan before you answer. "
    "A headless run parks the round again at its next start over an uncommitted change "
    "to a plan file already committed, and removes an uncommitted new file. "
    "A round typed in a terminal asks about either before it starts the writer.\n"
)


def test_a_blocked_writer_is_quoted_without_this_machines_paths(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    blocker = f"{run.root}/state/lessons.md: permission denied, as is /home/someone/notes.md"
    run.writer(Completed("blocker"), {"outcome": "blocker", "blocker": blocker})

    assert run.act(run.walk("blocker")) == "park"
    assert run.question() == (
        _NOT_DONE_HEAD.format(reason="blocker")
        + "- blocker: state/lessons.md: permission denied, as is ~/notes.md\n"
        + _NOT_DONE_TAIL
    )
    assert run.open_parks() == [
        (1, "user_review_ui_test_plan ui_tests_writer (script-driven planning)")
    ]
    assert run.narrated == [_PARKED_LINE]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A walker escalation parked script-driven planning",
            "ui-tests-plan-writer at ui_tests_writer",
            "planning parked",
        )
    ]


def test_a_writer_that_failed_three_times_lists_its_attempts(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    for attempt in (1, 2, 3):
        run.writer(Failed("infra", f"stall {attempt}"), attempt=attempt)

    assert run.act(run.walk("error")) == "park"
    assert run.question() == (
        _NOT_DONE_HEAD.format(reason="error") + "- reason: stall 3\n"
        "- attempts: all 3 ended for an infrastructure reason, each re-dispatched alone while "
        "attempts remained:\n"
        "  - attempt 1 of 3 (#1): stall 1\n"
        "  - attempt 2 of 3 (#2): stall 2\n"
        "  - attempt 3 of 3 (#3): stall 3\n" + _NOT_DONE_TAIL
    )


# --- The failed-call park ------------------------------------------------------------------------


def test_a_failed_call_is_raised_by_the_flow_and_its_node(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    reason = f"{run.main}/scripts/commit-on-branch.sh exited 1: refused"
    run.call("commit_update", "commit_ui_test_update", Failed("agent", reason))

    assert run.act(run.walk("returned", "error")) == "park"
    assert run.question() == (
        "# A call failed at commit_update (commit_ui_test_update)\n"
        "\n"
        "Raised by: user_review_ui_test_plan commit_update (script-driven planning)\n"
        "\n"
        "UI-test plan update: user-review round 1\n"
        "\n"
        "The function `commit_ui_test_update` at `commit_update` failed:\n"
        "\n"
        "```text\n"
        "scripts/commit-on-branch.sh (main checkout) exited 1: refused\n"
        "```\n"
        "\n"
        "## Q1 — Re-run `commit_update`?\n"
        "\n"
        "Answering re-runs `commit_update` once its cause is fixed; "
        "the function checks before it acts.\n"
    )
    assert run.open_parks() == [
        (1, "user_review_ui_test_plan commit_update (script-driven planning)")
    ]
    assert run.narrated == [_PARKED_LINE]


@pytest.mark.parametrize(
    ("node", "function", "outcomes", "result", "problem"),
    [
        (
            "commit_questions",
            "commit_ui_test_questions",
            ("questions", "error"),
            Failed("agent", "refused"),
            "A failed function call parked script-driven planning",
        ),
        (
            "tick",
            "tick_ui_test_update",
            ("no_ui", "landed_wrong"),
            Completed("landed_wrong", "commit_sha: abc"),
            "A commit that landed wrong parked script-driven planning",
        ),
    ],
)
def test_a_failed_call_is_observed_by_what_failed(
    tmp_path: Path,
    node: str,
    function: str,
    outcomes: tuple[str, ...],
    result: NodeResult,
    problem: str,
) -> None:
    run = _Run(tmp_path)
    run.call(node, function, result)

    assert run.act(run.walk(*outcomes)) == "park"
    assert run.open_parks() == [(1, f"user_review_ui_test_plan {node} (script-driven planning)")]
    assert run.observations.added == [
        ("flow-efficiency", problem, f"{function} at {node}", "planning parked")
    ]


# --- The plan-changed park -----------------------------------------------------------------------


def _plan_changed(run: _Run) -> Stop:
    run.call("commit_update", "commit_ui_test_update", Completed("redo", _CAUSE))
    stop = run.walk("returned", "redo", "returned", "redo")
    assert isinstance(stop, Stop)
    return stop


def test_a_plan_that_keeps_changing_is_one_question_with_its_cause(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(_plan_changed(run)) == "park"
    assert run.questions() == ["question_1.md"]
    assert run.question() == (
        "# The UI-test plan update stopped at commit_update (plan_changed)\n"
        "\n"
        "Raised by: user_review_ui_test_plan commit_update (script-driven planning)\n"
        "\n"
        "UI-test plan update: user-review round 1\n"
        "\n"
        "The UI-test plan update stopped:\n"
        "\n"
        "```text\n"
        "summary: the plan files were not what the writer left 2 times\n"
        "last cause: these plan files are not what the writer left: "
        "state/ui_test_plans/feat_x/test_1_plan.md\n"
        "```\n"
        "\n"
        "Nothing was committed, and the writer is not started again until this question is "
        "answered.\n"
        "\n"
        "## Q1 — Has whatever edits the UI-test plan been stopped?\n"
        "\n"
        "1. Stop whatever edits `state/ui_test_plans/feat_x_ui_test_plan.md` or the files in "
        "`state/ui_test_plans/feat_x/`.\n"
        "2. Commit any edit you want to keep. A headless run drops an uncommitted one. "
        "A round typed in a terminal asks about it before it starts the writer.\n"
        "3. Answer this question.\n"
        "\n"
        "The next run starts the writer from the committed plan. "
        "It does not hand your answer to the writer.\n"
    )
    assert run.open_parks() == [
        (1, "user_review_ui_test_plan commit_update (script-driven planning)")
    ]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A walker escalation parked script-driven planning",
            "binding <escalate> at commit_update, reason plan_changed",
            "planning parked",
        )
    ]


# --- The end and what the row never takes --------------------------------------------------------


def test_the_end_is_handed_off_and_writes_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(run.walk("returned", "committed")) == "handed_off"
    assert (run.questions(), run.narrated, run.observations.added) == ([], [], [])


def test_a_stop_with_any_other_reason_is_a_value_error(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert PLAN_CHANGED_REASON == "plan_changed"

    with pytest.raises(ValueError, match="ended in Stop at 'commit_update'"):
        run.act(replace(_plan_changed(run), reason="cap"))
    assert run.questions() == []


@pytest.mark.parametrize(
    ("exit_", "named"), [(Halt("cap", "x"), "Halt"), (Refused("no such outcome"), "Refused")]
)
def test_an_exit_the_row_never_takes_is_a_value_error(
    tmp_path: Path, exit_: RunExit, named: str
) -> None:
    with pytest.raises(ValueError, match=f"ended in {named} at 'none'"):
        _Run(tmp_path).act(exit_)


# --- The halts -----------------------------------------------------------------------------------


def _pause_files(run: _Run) -> tuple[str, bool]:
    text = (run.root / "state/PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    return text.split("\n", 2)[2], (run.root / "state/PAUSE_ACK").is_file()


@pytest.mark.parametrize("reason", ["pause", "undelivered"])
def test_a_pausing_halt_writes_the_pause_and_is_its_own_kind(tmp_path: Path, reason: str) -> None:
    run = _Run(tmp_path)
    run.walk()
    halt = Halt("pause", "") if reason == "pause" else Halt("undelivered", "3 strikes")

    assert run.act(halt) == reason
    assert _pause_files(run) == (
        "- phase: QA (UI-test plan)\n- next step: call ui_tests_writer\n",
        True,
    )
    assert run.narrated == ["PAUSED: feat_x — QA (UI-test plan)"]
    assert run.questions() == []


def test_a_time_stop_is_a_budget_pause(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    step = run.walk()
    assert isinstance(step, Dispatch)
    budget = TimeBudget(60, clock=lambda: 0.0)
    inner = FileRunSignals(run.root, "state", budget=budget, first_exempt=False)
    run.signals = KillSwitchSignals(inner, run.main)
    assert run.signals.pause_requested([step]) is True

    assert run.act(Halt("pause", "")) == "budget"
    assert _pause_files(run) == (
        "- phase: QA (UI-test plan)\n"
        "- next step: call ui_tests_writer; "
        "960s needed, 60s left before HARNESS_JOB_DEADLINE_EPOCH\n",
        True,
    )


def test_a_stop_names_the_rounds_command_and_writes_no_pause(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(Halt("stop", "")) == "stop"
    assert run.narrated == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-user-review-fix-autonomous to continue."
    ]
    assert not (run.root / "state/PAUSE_PROGRESS.md").exists()


def test_the_kill_switch_is_its_own_kind(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    (run.main / "state/AUTONOMOUS_STOP").write_text("", encoding="utf-8")

    assert run.act(Halt("stop", "")) == "kill_switch"
    assert not (run.root / "state/PAUSE_PROGRESS.md").exists()
