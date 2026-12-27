"""The rule this file exists to enforce: `act_on_review_gates_exit` turns each way a walk of
`user_review_run_gates` stops into the right hand-off, park, pause or stop. Every park is raised by
the flow and its node, its body opening with `Run gates: user-review round <n>` for its own round,
so `records/round_parks.py` finds it for that round and for no other; a not-fixable park names
`RG`; a round-cap park lists each round's log that exists; an earlier round's open park beside it
changes nothing written; a stop in the fix loop parks as the loop does, naming the finding by its
gate round and user-review round and, on a spent review limit, the latest review; a halt names the
user-review command; an `End` hands off with nothing narrated and no ledger read; any other exit is
a `ValueError`. In a round typed in a terminal, the round-cap park and a writer's questions name the
gate round's `.verdict` file, in a headless one its `.commit` file. `park_users_files` raises the
question about the user's files at `resolve`, with its round's line and no machine path.

Every record is planted under `tmp_path`, the worktree a `git init` repository. The graph is the
real `cli/templates/scripts/flows/user_review_run_gates.graph.json`, read only, and every exit but
a `Halt` and a fix-loop `Stop`, built by hand at a loop node id, is one the real `Walker` emitted.
Every expected value is a literal written from the task plan and the templates, never taken from
the code under test.

Deliberately not covered:
- A `branch_gone` stop's park: `tests/test_run_exits.py`.
- The park texts in every variant: `tests/test_gates_parks.py` and `tests/test_call_failures.py`.
- Running the walk, and a park of the round still open before it: the row's suite.
"""

import asyncio
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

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
    RunExit,
    Step,
    Stop,
    load_graph_file,
)

from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.gates_dispatch import GatesMemory
from devscene_flow_host.host.layer_reviews import FailedReview
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_gates_exits import act_on_review_gates_exit, park_users_files
from devscene_flow_host.host.run_control import FileRunSignals, KillSwitchSignals
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.round_parks import read_open_round_parks
from round_fixtures import commit, init_repo

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _CHECKOUT / "cli/templates/scripts/flows/user_review_run_gates.graph.json"
_FLOW: Final = "user_review_run_gates"
_PARKED_LINE: Final = "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_LANE: Final = "state/test_run_logs/feat_x"
_NOT_FIXABLE: Final = "# Index\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
_RERUN_NOTE: Final = (
    "No agent reads an answer to this park. What the gates do next depends on where the run "
    "resumes.\n"
    "\n"
    "In the same checkout, as a local run does, an answer alone runs no gate: the resumed phase "
    "collects round 1's `fail` again. To get a fresh gate run, do one of these before answering:\n"
    "\n"
    "- Commit a change outside the state directory on this branch.\n"
    "- Where the cause was cleared outside the branch, delete "
    "`state/test_run_logs/feat_x/review_{number}_round_1.commit`.\n"
    "\n"
    "In a new GitHub job, the run starts from a new checkout and runs the gates again. Neither "
    "step is needed, and the file named above is not there to delete."
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _Run:
    def __init__(self, tmp_path: Path, *, number: int = 1) -> None:
        self.root = tmp_path / "worktree"
        self.main = tmp_path / "main"
        self.number = number
        self.graph: FlowGraph = load_graph_file(_GRAPH)
        self.memory = GatesMemory()
        self.narrated: list[str] = []
        init_repo(self.root)
        for checkout in (self.root, self.main):
            config = {"defaultBranch": "main", "stateDir": "state"}
            _write(checkout / "devscene.config.json", json.dumps(config))
            (checkout / "state").mkdir(parents=True, exist_ok=True)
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

    def session(self, node: str, result: NodeResult, document: dict[str, object]) -> None:
        self.sessions.record(_usage(node, result, document))
        self.sessions.record(Launch(1, node, f"{node}-agent", 1, 3, result))

    def act(
        self,
        exit_: RunExit | Step,
        *,
        failed_review: FailedReview | None = None,
        typed: bool = False,
    ) -> StopKind:
        assert isinstance(exit_, (End, Halt, Interrupt, Stop)), exit_
        return asyncio.run(
            act_on_review_gates_exit(
                exit_,
                graph=self.graph,
                walker=self.walker,
                signals=self.signals,
                sessions=self.sessions,
                memory=self.memory,
                repo_root=self.root,
                main_repo=self.main,
                home="/home/someone",
                state_dir="state",
                branch="feat_x",
                review_round=self.number,
                observations=Observations(),
                narrate=self.narrated.append,
                failed_review=failed_review,
                typed=typed,
            )
        )

    def park_users_files(self, refusal: str) -> None:
        asyncio.run(
            park_users_files(
                refusal,
                graph=self.graph,
                repo_root=self.root,
                main_repo=self.main,
                home="/home/someone",
                state_dir="state",
                branch="feat_x",
                review_round=self.number,
                narrate=self.narrated.append,
            )
        )

    def question(self, n: int = 1) -> str:
        path = self.root / "state/clarifications/feat_x" / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        folder = self.root / "state/clarifications/feat_x"
        return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []

    def open_parks(self, number: int) -> list[tuple[int, str | None]]:
        line = f"Run gates: user-review round {number}"
        parks = read_open_round_parks(self.root, "state", "feat_x", _FLOW, line)
        return [(park.index, park.raised_by) for park in parks]

    def index(self, j: int, text: str) -> None:
        rel = f"state/test_fix_plans/feat_x_review_{self.number}_round_{j}.md"
        commit(self.root, [_write(self.root / rel, text)], f"plant round {j}")


def _usage(node: str, result: NodeResult, document: dict[str, object]) -> SessionUsage:
    return SessionUsage(
        node=node,
        agent=f"{node}-agent",
        agent_prompt="",
        session_id=None,
        started_at=datetime(2026, 1, 1, tzinfo=UTC),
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


def _stop(node: str, reason: str, summary: str | None = None) -> Stop:
    return Stop("<escalate>", node, None, reason, summary, None, (), (), (), ())


def _body(question: str) -> list[str]:
    """The lines after the title and the `Raised by:` line."""
    return question.split("\n")[4:]


# --- The parks ------------------------------------------------------------------------------------


def _writer_questions(number: int) -> str:
    return (
        "# Phase G round 1: test-fix-plan-writer escalated (questions)\n"
        "\n"
        "Raised by: user_review_run_gates write (script-driven planning)\n"
        "\n"
        f"Run gates: user-review round {number}\n"
        "\n"
        "Origin: Phase G test-fix-plan-writer\n"
        "\n"
        "`test-fix-plan-writer` escalated at `write` in gate round 1, reason `questions`.\n"
        "\n" + _RERUN_NOTE.format(number=number) + "\n"
        "\n"
        "## Q1 — Which suite owns the flake?"
    )


def test_a_writers_questions_park_opens_with_its_rounds_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.memory.record_questions(["Which suite owns the flake?"])

    assert run.act(run.walk("run", "failed", "questions")) == "park"
    assert run.questions() == ["question_1.md"]
    assert run.question() == _writer_questions(1)
    assert "Test fix plan:" not in run.question()
    assert run.open_parks(1) == [(1, "user_review_run_gates write (script-driven planning)")]
    assert run.open_parks(2) == []
    assert run.narrated == [_PARKED_LINE]


def test_an_earlier_rounds_open_park_changes_nothing_written(tmp_path: Path) -> None:
    run = _Run(tmp_path, number=2)
    _write(
        run.root / "state/clarifications/feat_x/question_1.md",
        "# Asked\n\nRaised by: user_review_run_gates write (script-driven planning)\n\n"
        "Run gates: user-review round 1\n\n## Q1 — Why?\n",
    )
    run.memory.record_questions(["Which suite owns the flake?"])

    assert run.act(run.walk("run", "failed", "questions")) == "park"
    assert run.questions() == ["question_1.md", "question_2.md"]
    assert run.question(2) == _writer_questions(2)
    assert run.open_parks(2) == [(2, "user_review_run_gates write (script-driven planning)")]
    assert run.open_parks(1) == [(1, "user_review_run_gates write (script-driven planning)")]
    assert run.narrated == [_PARKED_LINE]


def test_a_not_fixable_park_names_its_gate_round_and_rg(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.index(1, _NOT_FIXABLE)

    exit_ = run.walk("run", "failed", "not_fixable", "unfixable", "pushed")
    assert run.act(exit_) == "park"
    question = run.question()
    assert question.startswith(
        "# Phase G round 1: nothing on the test fix plan is the branch's to fix\n"
        "\n"
        "Raised by: user_review_run_gates unfixable_push (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 1\n"
        "\n"
        "Origin: Phase G test-fix-plan-writer\n"
        "Test fix plan: state/test_fix_plans/feat_x_review_1_round_1.md\n"
    )
    assert "`RG` ticks only on `pass`, and Phase D halts" in question
    assert "`G` ticks" not in question
    assert run.open_parks(1) == [
        (1, "user_review_run_gates unfixable_push (script-driven planning)")
    ]
    assert run.narrated == [_PARKED_LINE]


def test_a_round_cap_park_lists_each_rounds_log(tmp_path: Path) -> None:
    run = _Run(tmp_path, number=2)
    for j in range(1, 5):
        run.index(j, "1. [x] **Finding 1** — a\n")
    for j in range(1, 6):
        _write(run.root / _LANE / f"review_2_round_{j}.log", "failed\n")

    assert run.act(run.walk("run", "round_cap")) == "park"
    question = run.question()
    assert question.startswith(
        "# Phase G round 5: the gates failed at the round cap of 5\n"
        "\n"
        "Raised by: user_review_run_gates gates (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        "Origin: Phase G gates\n"
    )
    assert (
        "Logs:\n\n"
        f"- `{_LANE}/review_2_round_1.log`\n"
        f"- `{_LANE}/review_2_round_2.log`\n"
        f"- `{_LANE}/review_2_round_3.log`\n"
        f"- `{_LANE}/review_2_round_4.log`\n"
        f"- `{_LANE}/review_2_round_5.log`\n"
        "\n"
        "Latest test fix plan: state/test_fix_plans/feat_x_review_2_round_4.md\n"
    ) in question
    assert f"delete `{_LANE}/review_2_round_5.commit`" in question
    assert str(run.root) not in question
    assert run.open_parks(2) == [(1, "user_review_run_gates gates (script-driven planning)")]
    assert run.narrated == [_PARKED_LINE]


def test_a_failed_call_is_raised_by_the_flow_and_its_node(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    reason = f"{run.main}/scripts/resolve.sh exited 1: refused"
    failed = Failed("agent", reason)
    run.sessions.record_call(CallRun("resolve", "resolve_gate_round", 1, 3, failed))

    assert run.act(run.walk("error")) == "park"
    assert run.question() == (
        "# A call failed at resolve (resolve_gate_round)\n"
        "\n"
        "Raised by: user_review_run_gates resolve (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 1\n"
        "\n"
        "The function `resolve_gate_round` at `resolve` failed:\n"
        "\n"
        "```text\n"
        "scripts/resolve.sh (main checkout) exited 1: refused\n"
        "```\n"
        "\n"
        "## Q1 — Re-run `resolve`?\n"
        "\n"
        "Answering re-runs `resolve` once its cause is fixed; "
        "the function checks before it acts.\n"
    )
    assert _body(run.question())[0] == "Run gates: user-review round 1"
    assert run.open_parks(1) == [(1, "user_review_run_gates resolve (script-driven planning)")]
    assert run.narrated == [_PARKED_LINE]


@pytest.mark.parametrize(
    ("typed", "named"),
    [
        (False, "delete `state/test_run_logs/feat_x/review_2_round_5.commit`."),
        (True, "delete `state/test_run_logs/feat_x/review_2_round_5.verdict`."),
    ],
)
def test_a_round_cap_park_names_the_file_to_delete(tmp_path: Path, typed: bool, named: str) -> None:
    run = _Run(tmp_path, number=2)
    for j in range(1, 5):
        run.index(j, "1. [x] **Finding 1** — a\n")
    _write(run.root / _LANE / "review_2_round_5.log", "failed\n")

    assert run.act(run.walk("run", "round_cap"), typed=typed) == "park"
    question = run.question()
    assert named in question
    assert question.count("delete `") == 1
    assert str(run.root) not in question


@pytest.mark.parametrize(
    ("typed", "named"),
    [
        (False, "delete `state/test_run_logs/feat_x/review_2_round_2.commit`."),
        (True, "delete `state/test_run_logs/feat_x/review_2_round_2.verdict`."),
    ],
)
def test_a_writers_questions_park_names_the_file_to_delete(
    tmp_path: Path, typed: bool, named: str
) -> None:
    run = _Run(tmp_path, number=2)
    run.index(1, "1. [x] **Finding 1** — a\n")
    run.memory.record_questions(["Which suite owns the flake?"])

    assert run.act(run.walk("run", "failed", "questions"), typed=typed) == "park"
    question = run.question()
    assert named in question
    assert question.count("delete `") == 1
    assert str(run.root) not in question


def test_the_users_files_park_is_its_rounds_and_raised_at_resolve(tmp_path: Path) -> None:
    run = _Run(tmp_path, number=2)

    run.park_users_files(f"{run.root}/a.txt holds your changes and the run's.")
    assert run.questions() == ["question_1.md"]
    assert run.question() == (
        "# Phase G: a check for your changes held the gates back\n"
        "\n"
        "Raised by: user_review_run_gates resolve (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        "Origin: Phase G gates\n"
        "\n"
        "The gates could not start:\n"
        "\n"
        "```text\n"
        "a.txt holds your changes and the run's.\n"
        "```\n"
        "\n"
        "## Q1 — Can the gates start now?\n"
        "\n"
        "Answering has the files checked again, and the gates start once nothing holds them "
        "back. No agent reads the answer."
    )
    assert run.open_parks(2) == [(1, "user_review_run_gates resolve (script-driven planning)")]
    assert run.open_parks(1) == []
    assert run.narrated == [_PARKED_LINE]


# --- The fix loop's parks -------------------------------------------------------------------------

_FIX: Final = "Finding 1 of gate round 1 of user-review round 2"
_OPEN_INDEX: Final = (
    "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n1. [ ] **Finding 1** — a\n"
)
_CONTINUE: Final = (
    "\n"
    "## Q1 — How should the G loop continue?\n"
    "\n"
    "The walker ended this walk at the escalation above and routes nowhere past it.\n"
)
_REVIEW_FILE: Final = "state/test_fix_point_reviews/feat_x_review_2_round_1/item_1/review_3.md"


def _fix_run(tmp_path: Path) -> _Run:
    run = _Run(tmp_path, number=2)
    run.index(1, _OPEN_INDEX)
    return run


def test_an_implementer_blocker_parks_naming_the_fix_and_its_round(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)
    run.session(
        "implement",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": "the symbol read_index is missing"},
    )

    assert run.act(_stop("implement", "blocker")) == "park"
    assert run.questions() == ["question_1.md"]
    assert run.question() == (
        "# G loop escalated at implement (blocker)\n"
        "\n"
        "Raised by: user_review_run_gates implement (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        f"The G loop escalated at `implement`, reason `blocker`, on {_FIX}.\n"
        "\n"
        "`implement` returned `blocker`:\n"
        "\n"
        "~~~~text\n"
        "the symbol read_index is missing\n"
        "~~~~\n" + _CONTINUE
    )
    assert run.open_parks(2) == [(1, "user_review_run_gates implement (script-driven planning)")]
    assert run.open_parks(1) == []
    assert run.narrated == [_PARKED_LINE]


def test_a_spent_review_limit_parks_naming_the_latest_review(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)
    failed = FailedReview(_FIX, "cli", _REVIEW_FILE)
    stop = _stop("limit", "cap", "the layer's review limit is spent")

    assert run.act(stop, failed_review=failed) == "park"
    assert run.question() == (
        "# G loop escalated at limit (cap)\n"
        "\n"
        "Raised by: user_review_run_gates limit (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        f"The G loop escalated at `limit`, reason `cap`, on {_FIX}.\n"
        "\n"
        "summary: the layer's review limit is spent\n"
        "\n"
        f"Review limit: cli — {_REVIEW_FILE}\n"
        "\n"
        "The reviews of layer `cli` failed as often as the limit allows, and the file above holds "
        "the latest one. An answer starts the limit again for this layer.\n" + _CONTINUE
    )
    assert run.open_parks(2) == [(1, "user_review_run_gates limit (script-driven planning)")]


def test_a_commit_with_no_work_parks_naming_the_fix(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)

    assert run.act(_stop("commit", "no_work")) == "park"
    assert run.question() == (
        "# G loop escalated at commit (no_work)\n"
        "\n"
        "Raised by: user_review_run_gates commit (script-driven planning)\n"
        "\n"
        "Run gates: user-review round 2\n"
        "\n"
        f"The G loop escalated at `commit`, reason `no_work`, on {_FIX}.\n" + _CONTINUE
    )
    assert run.open_parks(2) == [(1, "user_review_run_gates commit (script-driven planning)")]


def test_an_earlier_rounds_open_park_leaves_a_fix_park_written(tmp_path: Path) -> None:
    run = _fix_run(tmp_path)
    _write(
        run.root / "state/clarifications/feat_x/question_1.md",
        "# Asked\n\nRaised by: user_review_run_gates implement (script-driven planning)\n\n"
        "Run gates: user-review round 1\n\n## Q1 — Why?\n",
    )

    assert run.act(_stop("commit", "no_work")) == "park"
    assert run.questions() == ["question_1.md", "question_2.md"]
    assert _body(run.question(2))[0] == "Run gates: user-review round 2"
    assert run.open_parks(2) == [(2, "user_review_run_gates commit (script-driven planning)")]
    assert run.open_parks(1) == [(1, "user_review_run_gates implement (script-driven planning)")]
    assert run.narrated == [_PARKED_LINE]


# --- The end --------------------------------------------------------------------------------------


# No ledger is planted, so reading one would raise.
def test_an_end_hands_off_with_no_ledger_read(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(run.walk("run", "passed", "committed", "pushed")) == "handed_off"
    assert (run.narrated, run.questions()) == ([], [])


# --- The halts and what the row never takes -------------------------------------------------------


def test_a_pause_writes_the_g_pause(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.walk("run")

    assert run.act(Halt("pause", "")) == "pause"
    text = (run.root / "state/PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert text.split("\n", 2)[2] == "- phase: G\n- next step: call gates\n"
    assert run.narrated == ["PAUSED: feat_x — G"]
    assert run.questions() == []


def test_a_stop_names_the_user_review_command(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(Halt("stop", "")) == "stop"
    assert run.narrated == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-user-review-fix-autonomous to continue."
    ]
    assert not (run.root / "state/PAUSE_PROGRESS.md").exists()


def test_an_exit_the_row_never_takes_is_a_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="ended in Halt at 'none'"):
        _Run(tmp_path).act(Halt("cap", "x"))
