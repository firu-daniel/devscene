"""The rule this file exists to enforce: with a `TerminalDrive`, `run_planning` stops at the writer
and at a round's reviewers, and a later call with a new drive goes on with what they returned: the
round is committed, a refused round file sends its gate out alone, a failed round's revision names
the findings files, and an answered pair is consumed only once the writer it went to returned. A
file the user changed is never put back and never committed: the walk parks naming it. A task prompt
that was not screened hands no agent out, after the returns that were owed are taken. The kill
switch and STOP wait for those returns too.

The graph is the real `task_plan_writing.graph.json` and the plugin the real `plugin/`, both read
only. A run copy, a git repository, and a main checkout are planted under `tmp_path`. The test plays
the session, its agents and the user; the commit wrapper is a stub that really commits, its subject
the arguments it was called with. Every expected value is a literal written from the task plan's
rules, the graph and the planning core's prompt blocks.

Deliberately not covered:
- The setup row, the screening of an edited prompt and the hand-off: the engine's suite.
- Which files are the user's, case by case: `test_planning_files.py`.
- Attempts and overloads over a drive: `test_terminal_drive.py`.
"""

import asyncio
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import End, Halt, Interrupt, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import (
    PlanningOutcome,
    PlanningRequest,
    run_planning,
)
from devscene_flow_host.host.run_exits import act_on_exit
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from drive_scripts import drive_record, plant_drive_scripts
from drive_scripts import return_block as commit_answer
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_plan_writing.graph.json"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_STORY: Final = "state/story_plans/feat_x_story_plan.md"
_TASK: Final = "state/task_plans/feat_x/task_1_plan.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_RECORD: Final = "state/.flow_walker_state/terminal_runs/feat_x.json"
_FOLDERS: Final = {
    "business_parity_review": "state/business_parity_reviews/feat_x",
    "architecture_review": "state/architecture_reviews/feat_x",
    "plan_review": "state/task_plan_reviews/feat_x",
}
_GATES: Final = list(_FOLDERS)
_WRITE_PROMPT: Final = (
    "Write the task plan.\n"
    "Branch: feat_x\n"
    "Task prompt: state/task_prompts/feat_x_task_prompt.md\n"
    "Outputs: story index at state/story_plans/feat_x_story_plan.md and per-task files at "
    "state/task_plans/feat_x/task_<N>_plan.md"
)
_ROUND_0: Final = "--artifact plan-round --round 0"
_ROUND_0_PASSED: Final = "--artifact plan-round --round 0 --flip P1"
_TASK_PLAN: Final = "--artifact task-plan --flip P3"
_PLANT: Final = "chore: Plant"
_GUARD_TEXT: Final = (
    "you have uncommitted changes in files this run would commit: "
    "state/story_plans/feat_x_story_plan.md. "
    "Commit them, then answer. A file that no commit holds yet can be moved away instead."
)
_IGNORED: Final = "state/.flow_walker_state/\nstate/scratch/\nstate/.dispatch_counter*\n"


def _screened(text: str) -> str:
    return f"  - screened: {_PROMPT} sha256={hashlib.sha256(text.encode()).hexdigest()}\n"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Run:
    """A run copy on `feat_x` whose task prompt is screened, and its main checkout. Each call builds
    a new drive, as a process would, and forgets the hand-out once the walk ended."""

    def __init__(self, home: Path, *, parity: bool = True, qa: bool = False) -> None:
        self._home = home
        self.main = home / "main"
        self.copy = home / "copy"
        self.records = home / "records"
        (home / "scratch").mkdir()
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": parity, "qa": qa},
            }
        )
        plant_drive_scripts(self.main / "bin", self.records, branch="feat_x")
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        self.script(
            "commit-on-branch.sh",
            commit_answer(_LEDGER, self.records)
            + 'git -C "$2" add -- state\n'
            + 'git -C "$2" -c user.name=r -c user.email=r@r commit -q -m "${*:3}" >&2\n'
            + "exit 0\n",
        )
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        texts = {
            ".gitignore": _IGNORED,
            "devscene.config.json": config,
            _PROMPT: "# Task\n",
            _LEDGER: (
                "# Flow progress\n\n## Planning\n"
                + _screened("# Task\n")
                + "- [ ] P1. Task plan converged\n"
                "- [ ] P2. UI-test plan converged\n"
                "- [ ] P3. Planning committed\n"
            ),
        }
        for rel, text in texts.items():
            self.write(rel, text)
        self.commit(*texts)
        self.drive = self._new_drive()

    def script(self, name: str, body: str) -> None:
        path = self.main / "bin" / name
        path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
        path.chmod(0o755)

    def write(self, rel: str, text: str) -> None:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.copy / rel).read_text(encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.copy, [self.copy / rel for rel in rels], _PLANT)

    def subjects(self) -> list[str]:
        """Every commit's subject, the first made first."""
        return git(self.copy, "log", "--reverse", "--format=%s").splitlines()

    def row_state(self) -> dict[str, object]:
        state = json.loads(self.read(_RECORD))["row_state"]
        assert isinstance(state, dict)
        return state

    # --- the session and its agents ---------------------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.copy, "state", "feat_x", narrate=lambda _line: None)

    def request(self) -> PlanningRequest:
        return PlanningRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            plugin_dir=_PLUGIN_DIR,
            graph=load_graph_file(_GRAPH),
            log_path=self._home / "planning.log",
            formatter="true",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            environ={"PATH": os.environ.get("PATH", "")},
            venv=None,
            scratch=self._home / "scratch",
            observations=Observations(),
            narrate=self.drive.narrate,
            terminal=self.drive,
        )

    def call(self) -> PlanningOutcome | dict[str, str]:
        """The outcome, or the prompt of each agent that goes out, by node."""
        self.drive = self._new_drive()
        try:
            outcome = asyncio.run(run_planning(self.request()))
        except AgentsNeeded:
            return {agent.node: agent.prompt for agent in self.drive.pending()}
        except PromptEdited:
            self._forget()
            raise
        self._forget()
        return outcome

    def _forget(self) -> None:
        TerminalRecordStore(self.copy, "state", "feat_x").clear()

    def asks_for(self, *nodes: str) -> dict[str, str]:
        answer = self.call()
        assert isinstance(answer, dict), answer
        assert list(answer) == list(nodes)
        return answer

    def ends(self) -> PlanningOutcome:
        outcome = self.call()
        assert isinstance(outcome, PlanningOutcome), outcome
        return outcome

    def parks(self, outcome: PlanningOutcome, number: int) -> str:
        """The question `act_on_exit` writes for the outcome."""
        kind = asyncio.run(
            act_on_exit(
                outcome,
                graph=load_graph_file(_GRAPH),
                repo_root=self.copy,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=self.main / "bin" / "commit-on-branch.sh",
                observations=Observations(),
                narrate=lambda _line: None,
                now=datetime(2026, 12, 1, tzinfo=UTC),
                users_files=outcome.users_files,
            )
        )
        assert kind == "park"
        return self.read(f"{_CLARIFICATIONS}/question_{number}.md")

    def answers(self, number: int, text: str) -> None:
        self.write(f"{_CLARIFICATIONS}/answer_{number}.md", text)

    def archives(self, number: int) -> None:
        for name in ("question", "answer"):
            (self.copy / _CLARIFICATIONS / f"{name}_{number}.md").unlink()

    def returns(self, node: str, text: str) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{node}.md", text)

    def writer_returns(self, text: str = "# Story\n") -> None:
        self.write(_STORY, text)
        self.write(_TASK, "### Task 1\n")
        document = {
            "outcome": "returned",
            "story_file": _STORY,
            "task_files_dir": "state/task_plans/feat_x/",
            "tasks_count": 1,
            "story_points_total": 1,
        }
        self.returns("plan_writer", return_block(document))

    def gate_returns(self, node: str, n: int = 0, *, fails: bool = False) -> str:
        """The gate's round file, full path, as its return names it."""
        rel = f"{_FOLDERS[node]}/review_{n}.md"
        self.write(rel, FAIL_BODY if fails else PASS_BODY)
        path = str(self.copy / rel)
        document: dict[str, object] = {"outcome": "PASS", "findings_file": path}
        if fails:
            document = {"outcome": "FAIL", "findings_file": path, "must_fix_count": 1}
        self.returns(node, return_block(document))
        return path

    def at_the_gates(self) -> dict[str, str]:
        self.asks_for("plan_writer")
        self.writer_returns()
        return self.asks_for(*_GATES)


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


# --- a round, step by step ------------------------------------------------------------------------


def test_the_writer_then_every_gate_goes_out_and_the_round_is_committed(run: _Run) -> None:
    assert run.asks_for("plan_writer") == {"plan_writer": _WRITE_PROMPT}
    run.writer_returns()
    prompts = run.asks_for(*_GATES)
    for node, prompt in prompts.items():
        assert f"findings_folder: {_FOLDERS[node]}/\niteration: 0\n" in prompt
    assert run.subjects() == [_PLANT]

    for node in _GATES:
        run.gate_returns(node)
    outcome = run.ends()
    assert isinstance(outcome.exit, End), outcome.exit
    assert (outcome.kind, outcome.last_round, outcome.dispatched_round) == ("run", 0, 0)
    assert run.subjects() == [_PLANT, _ROUND_0_PASSED, _TASK_PLAN]
    assert git(run.copy, "show", f"HEAD:{_STORY}") == "# Story\n"
    assert run.read("state/.dispatch_counter") == "4\n"
    # The writer answered two calls ago.
    assert outcome.sessions is not None
    writer = outcome.sessions.return_document("plan_writer")
    assert writer is not None
    assert writer["tasks_count"] == 1


def test_a_gate_whose_round_file_is_refused_goes_out_again_alone(run: _Run) -> None:
    prompts = run.at_the_gates()
    for node in _GATES:
        run.gate_returns(node)
    run.write("state/architecture_reviews/feat_x/review_0.md", "no verdict here\n")
    assert run.asks_for("architecture_review") == {
        "architecture_review": prompts["architecture_review"]
    }
    assert run.subjects() == [_PLANT]
    run.gate_returns("architecture_review")
    assert isinstance(run.ends().exit, End)
    assert run.subjects() == [_PLANT, _ROUND_0_PASSED, _TASK_PLAN]


def test_a_failed_round_is_committed_and_its_revision_names_the_findings_files(run: _Run) -> None:
    run.at_the_gates()
    files = [run.gate_returns(node, fails=node == "plan_review") for node in _GATES]
    prompt = run.asks_for("plan_writer")["plan_writer"]
    assert prompt.split("\n")[:2] == [
        f"Revise the task plan per findings at {', '.join(files)}.",
        "Revision note: state/plan_revisions/feat_x/task_plan_revision_1.md",
    ]
    assert run.subjects() == [_PLANT, _ROUND_0]


def test_a_branch_with_no_ui_flips_p2_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, parity=False, qa=True)
    run.asks_for("plan_writer")
    run.writer_returns()
    run.asks_for("architecture_review", "plan_review")
    run.gate_returns("architecture_review")
    run.gate_returns("plan_review")
    run.asks_for("ui_writer")
    assert run.subjects() == [_PLANT, _ROUND_0_PASSED]
    run.returns("ui_writer", return_block({"outcome": "no_ui", "reason": "no UI change"}))
    outcome = run.ends()
    assert isinstance(outcome.exit, End), outcome.exit
    assert dict(outcome.exit.reports)["ui_test"] == "no_ui"
    assert run.subjects() == [
        _PLANT,
        _ROUND_0_PASSED,
        "--artifact ledger-flip --entry P2",
        _TASK_PLAN,
    ]


# --- questions and answers ------------------------------------------------------------------------


def test_an_answer_is_consumed_only_once_the_writer_it_went_to_returned(run: _Run) -> None:
    run.asks_for("plan_writer")
    run.returns(
        "plan_writer", return_block({"outcome": "questions", "questions": ["Which cache?"]})
    )
    outcome = run.ends()
    assert isinstance(outcome.exit, Interrupt), outcome.exit
    assert outcome.consumed == ()
    assert "## Q1 — Which cache?\n" in run.parks(outcome, 1)

    run.answers(1, "The shared cache.\n")
    prompt = run.asks_for("plan_writer")["plan_writer"]
    assert prompt.startswith(_WRITE_PROMPT)
    assert "\nThe shared cache.\n" in prompt
    assert run.drive.consumed() == ()
    assert run.row_state()["appended"] == {"node": "plan_writer", "indices": [1]}

    run.returns("plan_writer", "I could not finish.")
    assert run.asks_for("plan_writer") == {"plan_writer": prompt}
    assert run.drive.consumed() == ()

    run.writer_returns()
    run.asks_for(*_GATES)
    assert run.drive.consumed() == (1,)
    assert run.row_state()["appended"] is None


# --- the user's files -----------------------------------------------------------------------------


def test_an_untracked_file_of_the_users_outlives_a_fresh_start(run: _Run) -> None:
    run.script(
        "restore-run-copy.sh", 'git -C "$1" clean -fdq\necho "restored: 0 tracked, 1 untracked"\n'
    )
    run.write("notes.txt", "mine\n")
    run.asks_for("plan_writer")
    assert run.read("notes.txt") == "mine\n"
    assert drive_record(run.records) == [f"push-branch.sh --hold-workflows {run.copy}"]


def test_a_story_index_edited_while_the_gates_are_out_is_not_committed(run: _Run) -> None:
    run.at_the_gates()
    run.write(_STORY, "# Story, edited by hand\n")
    for node in _GATES:
        run.gate_returns(node)
    outcome = run.ends()
    assert isinstance(outcome.exit, Interrupt), outcome.exit
    assert outcome.exit.node == "commit_round_pass"
    assert _GUARD_TEXT in run.parks(outcome, 1)
    assert outcome.users_files is not None
    assert outcome.users_files("plan-round") == (_STORY,)
    assert run.subjects() == [_PLANT]

    # Answered with the edit still there, the same question is asked again and the answer is used.
    run.answers(1, "Done.\n")
    again = run.ends()
    assert again.consumed == (1,)
    run.archives(1)
    assert _GUARD_TEXT in run.parks(again, 1)
    assert run.subjects() == [_PLANT]

    run.commit(_STORY)
    run.answers(1, "Committed.\n")
    assert isinstance(run.ends().exit, End)
    assert run.subjects() == [_PLANT, _PLANT, _ROUND_0_PASSED, _TASK_PLAN]
    assert run.read(_STORY) == "# Story, edited by hand\n"


def _with_a_story_of_the_users(run: _Run) -> None:
    """An answered pair, so the walk starts at the writer though a story index exists."""
    run.write(_STORY, "# My own story\n")
    run.write(f"{_CLARIFICATIONS}/question_1.md", "Raised by: task-plan-writer\nWhich cache?\n")
    run.answers(1, "The shared cache.\n")
    run.asks_for("plan_writer")
    run.writer_returns("# My own story, revised\n")


def test_a_story_index_written_by_hand_before_the_first_call_is_not_committed(run: _Run) -> None:
    _with_a_story_of_the_users(run)
    run.asks_for(*_GATES)
    for node in _GATES:
        run.gate_returns(node)
    outcome = run.ends()
    assert _GUARD_TEXT in run.parks(outcome, 2)
    assert run.subjects() == [_PLANT]


# --- the task prompt ------------------------------------------------------------------------------


def test_a_prompt_edited_while_the_gates_are_out_hands_no_agent_out(run: _Run) -> None:
    run.at_the_gates()
    for node in _GATES:
        run.gate_returns(node, fails=True)
    run.write(_PROMPT, "# Task, edited\n")
    with pytest.raises(PromptEdited):
        run.call()
    assert run.drive.pending() == ()
    assert run.subjects() == [_PLANT, _ROUND_0]

    # Screened again, the walk goes on where it stood and repeats nothing.
    run.write(_LEDGER, run.read(_LEDGER) + _screened("# Task, edited\n"))
    prompt = run.asks_for("plan_writer")["plan_writer"]
    assert prompt.startswith("Revise the task plan per findings at ")
    assert run.subjects() == [_PLANT, _ROUND_0]


def test_the_users_files_stay_the_users_after_a_prompt_edit(run: _Run) -> None:
    _with_a_story_of_the_users(run)
    run.write(_PROMPT, "# Task, edited\n")
    with pytest.raises(PromptEdited):
        run.call()
    assert run.drive.consumed() == (1,)
    run.archives(1)

    run.write(_LEDGER, run.read(_LEDGER) + _screened("# Task, edited\n"))
    run.asks_for(*_GATES)
    for node in _GATES:
        run.gate_returns(node)
    outcome = run.ends()
    assert _GUARD_TEXT in run.parks(outcome, 1)
    assert run.subjects() == [_PLANT]


# --- the stops, and a state that does not decode --------------------------------------------------


def test_a_stop_waits_for_the_returns_that_are_owed(run: _Run) -> None:
    run.at_the_gates()
    for node in _GATES:
        run.gate_returns(node)
    run.write("state/STOP", "")
    outcome = run.ends()
    assert outcome.kind == "run"
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert (outcome.exit.reason, outcome.pending_nodes) == ("stop", ("commit_round_pass",))
    assert run.subjects() == [_PLANT]
    assert run.ends().kind == "stop_file"

    # The returns were taken, so the round is committed with no agent handed out again.
    (run.copy / "state" / "STOP").unlink()
    assert isinstance(run.ends().exit, End)
    assert run.subjects() == [_PLANT, _ROUND_0_PASSED, _TASK_PLAN]


def test_the_kill_switch_waits_for_the_returns_that_are_owed(run: _Run) -> None:
    run.at_the_gates()
    for node in _GATES:
        run.gate_returns(node)
    (run.main / "state").mkdir()
    switch = run.main / "state" / "AUTONOMOUS_STOP"
    switch.write_text("", encoding="utf-8")
    outcome = run.ends()
    assert (outcome.kind, outcome.pending_nodes) == ("kill_switch", ("commit_round_pass",))
    fresh = run.ends()
    assert (fresh.kind, fresh.exit) == ("kill_switch", None)
    assert run.subjects() == [_PLANT]
    switch.unlink()
    assert isinstance(run.ends().exit, End)
    assert run.subjects() == [_PLANT, _ROUND_0_PASSED, _TASK_PLAN]


@pytest.mark.parametrize(
    ("state", "cause"),
    [
        ({"returns": {}}, "its keys are not the row's"),
        ({"returns": {"plan_writer": 1}, "appended": None}, "returns is not an object of objects"),
        (
            {"returns": {}, "appended": {"node": "plan_writer"}},
            "appended is not a node and its indices",
        ),
        (
            {"returns": {}, "appended": {"node": 1, "indices": []}},
            "the appended node is not a string",
        ),
        (
            {"returns": {}, "appended": {"node": "plan_writer", "indices": [True]}},
            "the appended indices are not numbers",
        ),
    ],
)
def test_a_state_that_does_not_decode_is_refused_naming_the_flow(
    run: _Run, state: dict[str, object], cause: str
) -> None:
    run.asks_for("plan_writer")
    run.write(_RECORD, json.dumps({**json.loads(run.read(_RECORD)), "row_state": state}))
    run.writer_returns()
    with pytest.raises(ValueError) as raised:
        run.call()
    assert str(raised.value) == (
        f"the terminal record's state of 'task_plan_writing' does not decode: {cause}"
    )
