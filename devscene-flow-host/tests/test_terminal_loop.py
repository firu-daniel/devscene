"""The rule this file exists to enforce: with a `TerminalDrive`, `run_entry_loop` stops when it
needs a task's implementer, and a later call with a new drive goes on with what that agent returned:
- the call that takes a task's return commits it and hands out the next one, each task once;
- a failed attempt, a blocker, a refused commit and a held push each go on from where they stand,
  and an answer reaches its own task's prompt and no other;
- a submodule or an embedded repository in the checkout is no work of a task;
- the user's files are neither committed nor put back; a file both changed, or an ignored
  one a task uncovers, is asked about once, and what an interrupted task left is put back and
  copied aside;
- an edit of the flow-progress ledger goes into the task's commit;
- no agent goes out over a task prompt that was not screened, after the return owed is committed;
- STOP and the kill switch wait for that return.

The graph is the real `task_implementation.graph.json`, the row the real `TASK_ROW`, and the commit
wrapper a copy of the real `commit-on-branch.sh`; both sources are read only. One checkout, the
main one, is planted under `tmp_path`, its push and restore scripts the suite's fakes. The test
plays the session, its agents and the user. Every expected value is a literal written from the task
plan's rules, the graph and the prompt template.

Deliberately not covered:
- Whose a file is, case by case: `test_task_files.py`. How one is put back: `test_set_aside.py`.
- Attempts and overloads over a drive: `test_terminal_drive.py`.
- The setup row, the screening of an edited prompt and the printed actions: the engine's suites.
- The drive without a terminal: `test_loop_run.py`.
"""

import asyncio
import hashlib
import json
import os
import shutil
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, End, Failed, Halt, Interrupt, Stop, load_graph_file

from devscene_flow_host.host.entry_loop import UnitNotes
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_rows import ARCHITECTURE_ROW, TASK_ROW
from devscene_flow_host.host.loop_run import FixItems, LoopOutcome, LoopRequest, run_entry_loop
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.task_files import IGNORED, TaskFiles, TaskFilesStore
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_loop import GuardedLoopFunctions
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from drive_scripts import drive_record, plant_drive_scripts, pushed, set_push_stdout
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "task_implementation.graph.json"
_INDEX: Final = "state/story_plans/feat_x_story_plan.md"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_DETAIL_1: Final = "state/task_plans/feat_x/task_1_plan.md"
_DETAIL_2: Final = "state/task_plans/feat_x/task_2_plan.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_RECORD: Final = "state/.flow_walker_state/terminal_runs/feat_x.json"
_IGNORED: Final = (
    "bin/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/STOP\nstate/PAUSE*\nstate/AUTONOMOUS_STOP\n"
)
_PROMPT_1: Final = (
    "Implement Task 1 — one from state/task_plans/feat_x/task_1_plan.md.\n"
    "Story index: state/story_plans/feat_x_story_plan.md\n"
    "layer: general\n"
    "layers[].path: .\n"
    "layers[].conventions: g.md"
)
_PROMPT_2: Final = _PROMPT_1.replace("Task 1 — one", "Task 2 — two").replace("task_1", "task_2")
_PLANT: Final = "chore: Plant"
_TASK_1: Final = "feat: Task 1 — one"
_TASK_2: Final = "feat: Task 2 — two"
_CLOSED: Final = "chore: Flow progress A for feat_x"
_HOLD: Final = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
)


def _index_text(first: str = " ", second: str = " ") -> str:
    return (
        "# Story\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{first}] **Task 1** — one _(layer: general)_\n"
        f"2. [{second}] **Task 2** — two _(layer: general)_\n"
    )


def _screened(text: str) -> str:
    return f"  - screened: {_PROMPT} sha256={hashlib.sha256(text.encode()).hexdigest()}\n"


def _fingerprint(text: str) -> str:
    data = text.encode("utf-8")
    return f"100644 {hashlib.sha1(b'blob %d' % len(data) + bytes(1) + data).hexdigest()}"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Run:
    """A main checkout on `feat_x` with a committed plan of two tasks. Each call builds a new drive,
    as a process would, and forgets the hand-out once the walk ended, as the command does."""

    def __init__(self, home: Path) -> None:
        self._home = home
        self.root = home / "repo"
        self.records = home / "records"
        self.said: list[str] = []
        (home / "scratch").mkdir()
        plant_drive_scripts(self.root / "bin", self.records, branch="feat_x")
        shutil.copytree(_SCRIPTS / "lib", self.root / "bin" / "lib")
        self._wrapper = self.root / "bin" / "commit-on-branch.sh"
        self.commits_work()
        git(self.root, "init", "-q", "-b", "feat_x")
        git(self.root, "config", "user.name", "r")
        git(self.root, "config", "user.email", "r@r")
        config = {
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": "bin",
            "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
        }
        texts = {
            ".gitignore": _IGNORED,
            "devscene.config.json": json.dumps(config),
            _PROMPT: "# Task\n",
            _LEDGER: (
                "# Flow progress\n\n## Planning\n"
                + _screened("# Task\n")
                + "- [x] P3. Planning committed\n- [ ] A. Implementation\n"
            ),
            _INDEX: _index_text(),
            _DETAIL_1: "### Task 1 — one\n",
            _DETAIL_2: "### Task 2 — two\n",
            **{f"{name}.txt": f"{name}\n" for name in "abcd"},
        }
        for rel, text in texts.items():
            self.write(rel, text)
        self.commit(*texts)
        self.drive = self._new_drive()

    # --- the checkout -----------------------------------------------------------------------------

    def commits_work(self) -> None:
        # Copied, because the script takes the checkout it sits in for the main one.
        shutil.copy(_SCRIPTS / "commit-on-branch.sh", self._wrapper)

    def commits_are_refused(self) -> None:
        self._wrapper.write_text(
            '#!/usr/bin/env bash\necho "error: this commit is refused"\nexit 1\n', encoding="utf-8"
        )

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], _PLANT)

    def subjects(self) -> list[str]:
        """Every commit's subject, the first made first."""
        return git(self.root, "log", "--reverse", "--format=%s").splitlines()

    def committed(self, subject: str) -> list[str]:
        """The files of the one commit with this subject."""
        logged = git(self.root, "log", "--format=%H %s").splitlines()
        [sha] = [line.split(" ", 1)[0] for line in logged if line.endswith(f" {subject}")]
        return git(self.root, "show", "--format=", "--name-only", sha).splitlines()

    def status(self) -> list[str]:
        return git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()

    # --- the session, its agents and the user -----------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.root, "state", "feat_x", narrate=self.said.append)

    def request(self) -> LoopRequest:
        return LoopRequest(
            branch="feat_x",
            worktree=self.root,
            main_repo=self.root,
            plugin_dir=_ROOT / "plugin",
            graph=load_graph_file(_GRAPH),
            log_path=self._home / "loop.log",
            formatter="true",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            environ={"PATH": os.environ.get("PATH", "")},
            venv=None,
            scratch=self._home / "scratch",
            observations=Observations(),
            narrate=self.drive.narrate,
            row=TASK_ROW,
            terminal=self.drive,
        )

    def call(self) -> LoopOutcome | PendingAgent:
        self.drive = self._new_drive()
        self.said.clear()
        try:
            outcome = asyncio.run(run_entry_loop(self.request()))
        except AgentsNeeded:
            [agent] = self.drive.pending()
            return agent
        except PromptEdited:
            self.forget()
            raise
        self.forget()
        return outcome

    def forget(self) -> None:
        """What the command does when the walk ended, and when it is typed again after a cut."""
        TerminalRecordStore(self.root, "state", "feat_x").clear()

    def hands_out(self) -> str:
        """The prompt of the implementer that goes out."""
        agent = self.call()
        if isinstance(agent, LoopOutcome):
            assert agent.sessions is not None
            pytest.fail(f"{agent.exit}: {agent.sessions.launch_result('commit')}")
        assert (agent.node, agent.agent) == ("implement", "layer-implementer")
        return agent.prompt

    def ends(self) -> LoopOutcome:
        outcome = self.call()
        assert isinstance(outcome, LoopOutcome), outcome
        return outcome

    def parks(self, outcome: LoopOutcome, number: int = 1) -> str:
        """The question `act_on_loop_exit` writes for the outcome."""
        kind = asyncio.run(
            act_on_loop_exit(
                outcome,
                row=TASK_ROW,
                graph=load_graph_file(_GRAPH),
                repo_root=self.root,
                main_repo=self.root,
                state_dir="state",
                branch="feat_x",
                observations=Observations(),
                narrate=lambda _line: None,
                now=datetime(2026, 12, 1, tzinfo=UTC),
            )
        )
        assert kind == "park"
        return self.read(f"{_CLARIFICATIONS}/question_{number}.md")

    def asks_at(self, node: str, number: int = 1) -> str:
        """The question of a call that ends at a function node's own park."""
        outcome = self.ends()
        assert isinstance(outcome.exit, Interrupt), outcome.exit
        assert outcome.exit.node == node
        return self.parks(outcome, number)

    def answers(self, text: str = "Done.\n", number: int = 1) -> None:
        self.write(f"{_CLARIFICATIONS}/answer_{number}.md", text)

    def archives(self, number: int = 1) -> None:
        for name in ("question", "answer"):
            (self.root / _CLARIFICATIONS / f"{name}_{number}.md").unlink()

    def returns(self, text: str) -> None:
        self.write("state/scratch/flow-walker-feat_x/implement.md", text)

    def outcome(self, outcome: str, **fields: str) -> None:
        self.returns(return_block({"outcome": outcome, **fields}))

    def implements(self, **files: str) -> None:
        """The agent writes `<name>.txt` for each keyword and returns."""
        for name, text in files.items():
            self.write(f"{name}.txt", text)
        self.outcome("implemented")

    def copies(self) -> dict[str, str]:
        """Every file set aside, by its path in the checkout."""
        folder = self.root / "state/scratch/set-aside-feat_x"
        return {
            "/".join(path.relative_to(folder).parts[1:]): path.read_text(encoding="utf-8")
            for path in folder.rglob("*")
            if path.is_file()
        }


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


# --- task after task ------------------------------------------------------------------------------


def test_each_return_is_committed_by_the_call_that_hands_out_the_next_task(run: _Run) -> None:
    first = run.call()
    assert first == PendingAgent(
        "implement",
        "layer-implementer",
        _PROMPT_1,
        0,
        "[A · Task 1 · general · iter 0] → layer-implementer",
    )
    assert run.subjects() == [_PLANT]

    run.implements(a="agent 1\n")
    second = run.call()
    assert isinstance(second, PendingAgent), second
    assert second.prompt == _PROMPT_2
    assert second.heartbeat == "[A · Task 2 · general · iter 0] → layer-implementer"
    assert run.subjects() == [_PLANT, _TASK_1]
    assert run.committed(_TASK_1) == ["a.txt", _INDEX]
    assert not (run.root / "state/scratch/flow-walker-feat_x/implement.md").exists()
    # The heartbeats are the agents', so none is a note.
    [line] = run.said
    assert line.startswith("Task 1 committed: ")
    assert line.endswith(f" {_TASK_1}")

    run.implements(b="agent 2\n")
    outcome = run.ends()
    assert outcome.kind == "run"
    assert isinstance(outcome.exit, End), outcome.exit
    assert outcome.consumed == ()
    assert run.subjects() == [_PLANT, _TASK_1, _TASK_2, _CLOSED]
    assert run.committed(_TASK_2) == ["b.txt", _INDEX]
    assert run.read(_INDEX) == _index_text("x", "x")
    assert "- [x] A. Implementation\n" in run.read(_LEDGER)
    assert run.read("state/.dispatch_counter") == "2\n"
    assert run.status() == []
    assert not any(line.startswith("restore-run-copy.sh") for line in drive_record(run.records))


@pytest.mark.parametrize(
    ("outcome", "clause"),
    [("prohibited", "dispositioned: no way"), ("park_point_landed", "park point landed: no way")],
)
def test_a_task_that_changes_no_work_file_is_closed(run: _Run, outcome: str, clause: str) -> None:
    run.hands_out()
    files = [_INDEX]
    if outcome == "prohibited":
        run.write(_DETAIL_1, "### Task 1 — one\n\n## Disposition\n\n**Cause:** no way\n")
        files.append(_DETAIL_1)
    run.outcome(outcome, cause="no way")
    assert run.hands_out() == _PROMPT_2
    assert run.committed(_TASK_1) == files
    assert run.said[0].endswith(f"; {clause}")


def test_a_failed_attempt_goes_out_again_and_keeps_the_first_users(run: _Run) -> None:
    run.write("mine.txt", "mine\n")
    prompt = run.hands_out()
    run.write("a.txt", "first attempt\n")
    run.returns("I could not finish.")
    assert run.hands_out() == prompt
    record = TaskFilesStore(run.root, "state", "feat_x").read()
    assert record is not None
    users = {rel: state for rel, state in record.users.items() if state != IGNORED}
    assert (record.unit, users, record.runs) == (
        "Task 1",
        {"mine.txt": _fingerprint("mine\n")},
        None,
    )
    run.implements(b="second attempt\n")
    assert run.hands_out() == _PROMPT_2
    assert run.committed(_TASK_1) == ["a.txt", "b.txt", _INDEX]
    assert run.status() == ["?? mine.txt"]


def test_three_undelivered_returns_halt_the_walk(run: _Run) -> None:
    run.hands_out()
    for _ in range(2):
        run.returns("API Error: 529 Overloaded")
        assert run.hands_out() == _PROMPT_1
    run.returns("API Error: 529 Overloaded")
    outcome = run.ends()
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert (outcome.exit.reason, outcome.pending_nodes) == ("undelivered", ("implement",))
    assert run.subjects() == [_PLANT]
    assert run.hands_out() == _PROMPT_1


# --- questions and answers ------------------------------------------------------------------------


def test_a_blockers_answer_reaches_that_tasks_next_prompt_and_no_other(run: _Run) -> None:
    run.hands_out()
    run.write("a.txt", "half done\n")
    run.outcome("blocker", blocker="which cache?")
    outcome = run.ends()
    assert isinstance(outcome.exit, Stop), outcome.exit
    question = run.parks(outcome)
    assert "Raised by: task_implementation implement" in question
    assert "reason `blocker`, on Task 1." in question
    assert "which cache?" in question
    assert run.ends() == LoopOutcome("parked", pending_nodes=("implement",))

    run.answers("The shared cache.\n")
    prompt = run.hands_out()
    assert prompt.startswith(_PROMPT_1 + "\ncontext_notes: answered escalation of Task 1 — ")
    assert "\nThe shared cache.\n" in prompt
    assert run.drive.consumed() == ()
    # What the stopped agent left is not the next one's.
    assert run.read("a.txt") == "a\n"
    assert run.copies() == {"a.txt": "half done\n"}

    run.implements(b="done\n")
    assert run.hands_out() == _PROMPT_2
    assert run.drive.consumed() == (1,)
    assert run.committed(_TASK_1) == ["b.txt", _INDEX]


def test_an_answer_about_a_task_with_no_work_reaches_that_task(run: _Run) -> None:
    prompts = [run.hands_out()]
    run.outcome("implemented")
    outcome = run.call()
    while isinstance(outcome, PendingAgent):
        prompts.append(outcome.prompt)
        run.outcome("implemented")
        outcome = run.call()
    assert set(prompts) == {_PROMPT_1}
    assert isinstance(outcome.exit, Stop), outcome.exit
    assert (outcome.exit.node, outcome.exit.reason) == ("commit", "no_work")
    run.parks(outcome)
    run.answers("Write b.txt.\n")
    assert "\nWrite b.txt.\n" in run.hands_out()
    run.implements(b="done\n")
    assert run.hands_out() == _PROMPT_2
    assert run.drive.consumed() == (1,)


@pytest.mark.parametrize("submodule", [False, True], ids=["embedded", "submodule"])
def test_a_repository_inside_the_checkout_is_no_work_of_a_task(run: _Run, submodule: bool) -> None:
    inner = run.root / "vendor"
    inner.mkdir()
    git(inner, "init", "-q")
    git(inner, "config", "user.name", "r")
    git(inner, "config", "user.email", "r@r")
    run.write("vendor/f", "f\n")
    commit(inner, [inner / "f"], "one")
    if submodule:
        run.commit("vendor")
        run.write("vendor/f", "g\n")
        commit(inner, [inner / "f"], "two")
    before = run.status()
    run.hands_out()
    run.outcome("implemented")
    assert run.hands_out() == _PROMPT_1
    assert _TASK_1 not in run.subjects()
    run.implements(a="agent 1\n")
    assert run.hands_out() == _PROMPT_2
    assert run.committed(_TASK_1) == ["a.txt", _INDEX]
    assert run.status() == before


def test_a_refused_commit_is_answered_and_made_again_with_the_same_files(run: _Run) -> None:
    run.write("mine.txt", "mine\n")
    run.hands_out()
    run.implements(a="agent\n")
    run.commits_are_refused()
    assert "this commit is refused" in run.asks_at("commit")
    assert run.subjects() == [_PLANT]

    run.commits_work()
    run.write("c.txt", "mine, since\n")
    run.answers()
    assert run.hands_out() == _PROMPT_2
    assert run.drive.consumed() == (1,)
    assert run.committed(_TASK_1) == ["a.txt", _INDEX]
    assert run.status() == [" M c.txt", "?? mine.txt"]


def test_a_held_push_is_asked_about_and_its_answer_reaches_no_task(run: _Run) -> None:
    run.hands_out()
    run.implements(a="agent\n")
    set_push_stdout(run.records, _HOLD)
    assert ".github/workflows/ci.yml" in run.asks_at("push")
    assert run.subjects() == [_PLANT, _TASK_1]

    set_push_stdout(run.records, pushed("feat_x"))
    run.answers()
    assert run.hands_out() == _PROMPT_2
    assert run.drive.consumed() == (1,)
    assert run.subjects() == [_PLANT, _TASK_1]


def test_an_answer_about_a_branch_that_was_gone_reaches_no_task(run: _Run) -> None:
    run.write(
        f"{_CLARIFICATIONS}/question_1.md",
        "# Parked\n\nRaised by: task_implementation push (script-driven planning)\n\n"
        "The A loop escalated at `push`, reason `branch_gone`, on Task 1.\n\n## Q1 — Go on?\n",
    )
    run.answers()
    assert run.hands_out() == _PROMPT_1
    assert run.drive.consumed() == (1,)


# --- the user's files -----------------------------------------------------------------------------


def test_the_users_files_are_in_no_commit_and_stay_as_they_are(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write("staged.txt", "mine\n")
    git(run.root, "add", "staged.txt")
    (run.root / "b.txt").unlink()
    run.write("untracked.txt", "mine\n")
    before = [" M a.txt", " D b.txt", "A  staged.txt", "?? untracked.txt"]
    assert run.status() == before
    run.hands_out()
    run.implements(c="agent 1\n")
    run.hands_out()
    run.implements(d="agent 2\n")
    assert isinstance(run.ends().exit, End)
    assert run.committed(_TASK_1) == ["c.txt", _INDEX]
    assert run.committed(_TASK_2) == ["d.txt", _INDEX]
    assert run.committed(_CLOSED) == [_LEDGER]
    assert run.status() == before
    assert run.read("a.txt") == "mine\n"


def test_an_edit_of_the_ledger_goes_into_the_tasks_commit(run: _Run) -> None:
    run.write(_LEDGER, run.read(_LEDGER) + "\nA note.\n")
    run.hands_out()
    run.implements(a="agent 1\n")
    assert run.hands_out() == _PROMPT_2
    assert run.committed(_TASK_1) == ["a.txt", _LEDGER, _INDEX]
    assert run.status() == []


def _with_a_shared_file(run: _Run) -> str:
    """The question about `a.txt`, which the user changed before the agent did."""
    run.write("a.txt", "mine\n")
    run.hands_out()
    run.implements(a="mine and the agent's\n")
    question = run.asks_at("commit")
    assert run.subjects() == [_PLANT]
    return question


def test_a_file_both_changed_is_asked_about_once_then_committed_whole(run: _Run) -> None:
    question = _with_a_shared_file(run)
    assert (
        "the commit of Task 1 takes these files whole, and they hold changes of yours too: a.txt. "
        "Commit your own part or take it out, then answer. What the files hold when you answer "
        "goes into the task's commit."
    ) in question
    run.write("a.txt", "at the answer\n")
    run.answers()
    assert run.hands_out() == _PROMPT_2
    assert run.committed(_TASK_1) == ["a.txt", _INDEX]
    assert git(run.root, "show", "HEAD:a.txt") == "at the answer\n"


def _with_an_ignored_file(run: _Run) -> None:
    """The user's `.env` is ignored, and the implementer that is out drops the rule."""
    run.write(".gitignore", _IGNORED + ".env\n")
    run.commit(".gitignore")
    run.write(".env", "mine\n")
    run.hands_out()
    run.write(".gitignore", _IGNORED)


def test_an_ignored_file_a_task_uncovers_is_asked_about_before_the_commit(run: _Run) -> None:
    _with_an_ignored_file(run)
    run.implements(a="agent 1\n")
    assert ".env" in run.asks_at("commit")
    assert _TASK_1 not in run.subjects()
    run.write(".gitignore", _IGNORED + ".env\n")
    run.answers()
    assert run.hands_out() == _PROMPT_2
    assert run.committed(_TASK_1) == ["a.txt", _INDEX]
    assert run.read(".env") == "mine\n"


def test_an_ignored_file_an_interrupted_task_uncovered_is_not_put_back(run: _Run) -> None:
    _with_an_ignored_file(run)
    run.forget()
    assert ".env" in run.asks_at("pick")
    run.answers()
    assert run.hands_out() == _PROMPT_1
    assert run.read(".env") == "mine\n"
    assert run.copies() == {".gitignore": _IGNORED}


def test_a_task_whose_file_the_user_committed_whole_still_closes(run: _Run) -> None:
    _with_a_shared_file(run)
    run.commit("a.txt")
    run.answers()
    assert run.hands_out() == _PROMPT_2
    assert run.subjects() == [_PLANT, _PLANT, _TASK_1]
    assert run.committed(_TASK_1) == [_INDEX]


def test_an_interrupted_task_is_put_back_and_copied_and_the_users_files_stay(run: _Run) -> None:
    run.write("mine.txt", "mine\n")
    run.hands_out()
    run.write("a.txt", "half done\n")
    run.write("new.txt", "half done too\n")
    run.forget()
    assert run.hands_out() == _PROMPT_1
    assert run.read("a.txt") == "a\n"
    assert run.status() == ["?? mine.txt"]
    assert run.copies() == {"a.txt": "half done\n", "new.txt": "half done too\n"}
    [folder] = (run.root / "state/scratch/set-aside-feat_x").iterdir()
    assert run.said[-1] == (
        "Task 1 is done again from the start: put back a.txt, new.txt; what they held is kept in "
        f"state/scratch/set-aside-feat_x/{folder.name}"
    )
    run.implements(b="done\n")
    run.hands_out()
    assert run.committed(_TASK_1) == ["b.txt", _INDEX]


def test_a_file_both_changed_in_an_interrupted_task_is_the_users_once_asked(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.hands_out()
    run.write("a.txt", "mine and the agent's\n")
    run.write("b.txt", "half done\n")
    run.forget()
    question = run.asks_at("pick")
    assert "Task 1 is done again from the start" in question
    assert "or go through a git filter: a.txt. Take the task's part out, then answer." in question
    # Nothing is put back before the answer.
    assert run.read("b.txt") == "half done\n"

    run.write("a.txt", "mine again\n")
    run.answers()
    assert run.hands_out() == _PROMPT_1
    assert run.drive.consumed() == (1,)
    assert (run.read("a.txt"), run.read("b.txt")) == ("mine again\n", "b\n")
    assert run.copies() == {"b.txt": "half done\n"}
    run.implements(c="done\n")
    run.hands_out()
    assert run.committed(_TASK_1) == ["c.txt", _INDEX]
    assert run.status() == [" M a.txt"]


def test_a_file_with_a_git_filter_is_asked_about_and_not_put_back(run: _Run) -> None:
    run.write(".gitattributes", "*.big filter=lfs\n")
    run.commit(".gitattributes")
    run.hands_out()
    run.write("new.big", "half done\n")
    run.forget()
    assert "or go through a git filter: new.big. " in run.asks_at("pick")
    run.answers()
    assert run.hands_out() == _PROMPT_1
    assert run.read("new.big") == "half done\n"


# --- the story index ------------------------------------------------------------------------------


def test_a_tick_no_commit_holds_is_taken_back(run: _Run) -> None:
    run.write(_INDEX, _index_text("x", "x"))
    assert run.hands_out() == _PROMPT_1
    assert run.read(_INDEX) == _index_text()


def test_any_other_change_of_the_index_is_asked_about_until_committed(run: _Run) -> None:
    run.write(_INDEX, _index_text() + "\nmine\n")
    cause = f"the story index {_INDEX} has changes that no commit holds. Commit it, then answer."
    assert cause in run.asks_at("pick")
    run.answers()
    outcome = run.ends()
    assert outcome.consumed == (1,)
    run.archives()
    assert cause in run.parks(outcome)
    run.commit(_INDEX)
    run.answers()
    assert run.hands_out() == _PROMPT_1


# --- the task prompt ------------------------------------------------------------------------------


def test_a_prompt_edited_while_the_agent_is_out_hands_no_agent_out(run: _Run) -> None:
    run.hands_out()
    run.implements(a="agent\n")
    run.write(_PROMPT, "# Task, edited\n")
    with pytest.raises(PromptEdited):
        run.call()
    assert run.drive.pending() == ()
    assert run.subjects() == [_PLANT, _TASK_1]
    assert run.committed(_TASK_1) == ["a.txt", _INDEX]
    assert run.status() == [f" M {_PROMPT}"]

    run.write(_LEDGER, run.read(_LEDGER) + _screened("# Task, edited\n"))
    run.commit(_LEDGER, _PROMPT)
    assert run.hands_out() == _PROMPT_2
    assert run.copies() == {}


# --- the stops, and what a terminal does not take -------------------------------------------------


@pytest.mark.parametrize(
    ("name", "stopped", "at_once"),
    [("STOP", "run", "stop_file"), ("AUTONOMOUS_STOP", "kill_switch", "kill_switch")],
)
def test_a_stop_waits_for_the_return_that_is_owed(
    run: _Run, name: str, stopped: str, at_once: str
) -> None:
    run.hands_out()
    run.implements(a="agent\n")
    run.write(f"state/{name}", "")
    outcome = run.ends()
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert (outcome.kind, outcome.exit.reason) == (stopped, "stop")
    assert outcome.pending_nodes == ("advance",)
    fresh = run.ends()
    assert (fresh.kind, fresh.exit) == (at_once, None)
    assert run.subjects() == [_PLANT]

    # The task is done again as a whole.
    (run.root / "state" / name).unlink()
    assert run.hands_out() == _PROMPT_1
    assert run.copies() == {"a.txt": "agent\n"}


@pytest.mark.parametrize(
    ("change", "cause"),
    [
        ({"extra": 1}, "its keys are not the row's"),
        ({"picked": ["Task"]}, "the picked entry is not a word and an id"),
        ({"notes": {}}, "the unit notes' keys are not clauses and without_work"),
        ({"clauses": {}}, "the clause memory's keys are not kept and park_point"),
    ],
)
def test_a_state_that_does_not_decode_is_refused_naming_the_flow(
    run: _Run, change: dict[str, object], cause: str
) -> None:
    run.hands_out()
    record = json.loads(run.read(_RECORD))
    assert record["row_state"] == {
        "picked": ["Task", "1"],
        "notes": {"clauses": [], "without_work": True},
        "clauses": {"kept": None, "park_point": None},
    }
    record["row_state"].update(change)
    run.write(_RECORD, json.dumps(record))
    run.implements(a="agent\n")
    with pytest.raises(ValueError) as raised:
        run.call()
    assert str(raised.value) == (
        f"the terminal record's state of 'task_implementation' does not decode: {cause}"
    )


def test_a_generator_or_fix_items_are_refused_with_a_terminal(run: _Run) -> None:
    request = run.request()
    with pytest.raises(ValueError, match="^row A2: a review generator or fix items do not run"):
        replace(request, row=ARCHITECTURE_ROW)
    with pytest.raises(ValueError, match="^row A: a review generator or fix items do not run"):
        replace(request, fix_items=FixItems(unfinished=False))


def test_a_check_that_raises_is_the_calls_failure_and_names_no_machine_path(run: _Run) -> None:
    class _NeverRun:
        def provides(self, function: str) -> bool:
            return True

        async def run(self, call: Call) -> Failed:
            raise AssertionError("the function ran")

    walker = open_walker(run.root, "feat_x", load_graph_file(_GRAPH))
    elsewhere = run.root.parent / "no-repository"
    elsewhere.mkdir()
    functions = GuardedLoopFunctions(
        _NeverRun(),
        TaskFiles(run.root, "state", "feat_x", walker, TASK_ROW, resumes=False),
        UnitNotes(),
        repo_root=elsewhere,
        state_dir="state",
        branch="feat_x",
        index=_INDEX,
        clean=machine_path_cleaner(worktree=str(elsewhere), main_repo=str(run.root), home=None),
        narrate=run.said.append,
    )
    step = walker.start("pick")
    assert isinstance(step, Call), step
    result = asyncio.run(functions.run(step))
    assert isinstance(result, Failed), result
    assert result.failure == "agent"
    assert result.reason.startswith("the files could not be checked for your changes: git ")
    assert str(run.root.parent) not in result.reason
