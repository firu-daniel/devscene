"""The rule this file exists to enforce: `run_interactive_tests_row` drives the real graph one call
at a time, from wherever the last call left it, and a dev server is alive after a call only while a
tester is out or the server is still starting.
- Every edge of the graph is walked by a case, which `test_every_edge_of_the_graph_is_walked` holds.
- Each end of a call, each entry rule, an edited task prompt, three overloaded returns, and STOP,
  the kill switch and PAUSE have a case.
- For a user-review round the same row walks that round's graph over its own test rounds, questions
  and review files, and names its own entry and command. Only that is asserted there.

The graphs, the plugin's prompt and the commit wrapper are the real ones, read only. One checkout,
the main one, is planted under `tmp_path`, its push script the suite's fake. The dev server is a
fake that keeps the real record, the test plays the tester and the user, and a function's failure is
planted at its node. Every expected value is a literal written from the task plan's rules and the
graph, never taken from the output of the code under test.

Deliberately not covered:
- What each function decides, and its causes: `test_test_round_functions.py`. What a tester's return
  must hold: `test_test_dispatch.py`. The questions' whole texts: `test_test_round_parks.py`.
- A real dev server: `test_dev_server.py` and `test_dev_server_record.py`.
- The command, its printed actions and its time limit for a call.
"""

import asyncio
import hashlib
import json
import os
import shutil
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, Walker, load_graph_file

from devscene_flow_host.host import interactive_tests_run as row

# The modules, not their names: pytest would collect an imported `TestResult` or
# `TestRoundFunctions` as a test.
from devscene_flow_host.host import test_results as kept
from devscene_flow_host.host import test_round_functions as rounds
from devscene_flow_host.host.dev_server import DevServerStarting, Halted, NotStarted, Ready
from devscene_flow_host.host.dev_server_record import (
    DevServerRecord,
    DevServerStore,
    KnownProcess,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.qa_scope import TASK_QA, QaScope, round_qa
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    PendingAgent,
    TerminalDrive,
    WaitNeeded,
)
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from drive_scripts import drive_record, plant_drive_scripts
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "task_interactive_tests.graph.json"
_FLOW: Final = "task_interactive_tests"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_PLAN: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_IGNORED: Final = (
    "scripts/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/STOP\nstate/PAUSE*\nstate/AUTONOMOUS_STOP\n"
)
_STARTING: Final = "the dev server on port 3007 is still starting"
_PUSH: Final = "push-branch.sh"

# What each call walks, as `<node> <outcome>`, in the cases below.
_TO_TESTER: Final = ["resolve run", "pick next", "server ready"]
_TO_NEXT_TESTER: Final = ["pick next", "server ready"]
_PASS: Final = ["test PASS", "commit_pass committed", "pass_push pushed"]
_TO_FIXES: Final = [
    "test FAIL",
    "pick done",
    "conclude failed",
    "commit_findings committed",
    "findings_push pushed",
    "resolve fix",
]
_TICK: Final = ["tick committed", "tick_push pushed"]
_TO_END: Final = ["test blocked", "pick done", "conclude passed", *_TICK]
_NOTHING_OPEN: Final = ["resolve passed", *_TICK]
_OPEN_PASS: Final = [
    "resolve run",
    "pick uncommitted_pass",
    "commit_open_pass committed",
    "pass_push pushed",
]
_INTERRUPTED: Final = ["server interrupted"]


def _plan(marks: str) -> str:
    entries = (f"{n}. [{mark}] **Test {n}** — T{n}\n" for n, mark in enumerate(marks, start=1))
    return f"# UI tests\n\n{_HEADING}\n\n{''.join(entries)}"


def _findings(marks: str) -> str:
    entries = (f"{n}. [{mark}] **Finding {n}** — F{n}\n" for n, mark in enumerate(marks, start=1))
    return f"{_HEADING}\n\n{''.join(entries)}"


def _index(folder: str, test: int) -> str:
    return f"{folder}/qa_review_0_t{test}.md"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Server:
    """Answers as `ensure_dev_server` and `stop_dev_server` do."""

    def __init__(self, root: Path) -> None:
        self._store = DevServerStore(root, "state", "feat_x")
        self.alive = False
        self.starts = 0
        self.answers = True
        self.halted = False
        self.refusal: NotStarted | None = None
        self.left: str | None = None

    async def ensure(
        self,
        _request: object,
        *,
        halted: Callable[[], bool],
        call_ends: Callable[[], bool],
        read_processes: object,
    ) -> Ready | NotStarted | Halted:
        if halted():
            # A walk that does not hear the halt comes back here for ever.
            assert not self.halted
            self.halted = True
            await self.stop()
            return Halted()
        if self.refusal is not None:
            return self.refusal
        if not self.alive:
            self.alive = True
            self.starts += 1
            self._store.write(DevServerRecord(3007, 99, (KnownProcess(99, 5),), 6, "state/log"))
        if not self.answers and call_ends():
            raise DevServerStarting(_STARTING)
        return Ready("http://localhost:3007", checked=True)

    async def stop(self, *_place: object, **_options: object) -> str | None:
        self.alive = False
        self._store.clear()
        return self.left


class _Run:
    """A main checkout on `feat_x` whose reviews are done. Each call builds a new drive, as a
    process would, and forgets the hand-out once the walk ended, as the command does."""

    def __init__(
        self, home: Path, monkeypatch: pytest.MonkeyPatch, scope: QaScope = TASK_QA
    ) -> None:
        self._home = home
        self.scope = scope
        # The number of the scope's first test round.
        self.first = 1
        self.root = home / "repo"
        self.records = home / "records"
        self.said: list[str] = []
        self.walked: list[str] = []
        self.faults: dict[str, NodeResult | Exception] = {}
        self.server = _Server(self.root)
        self.store = kept.RoundResultsStore(self.root, "state", "feat_x")
        self._watch(monkeypatch)
        scripts = self.root / "scripts"
        plant_drive_scripts(scripts, self.records, branch="feat_x")
        shutil.copytree(_SCRIPTS / "lib", scripts / "lib")
        shutil.copy(_SCRIPTS / "commit-on-branch.sh", scripts)
        git(self.root, "init", "-q", "-b", "feat_x")
        git(self.root, "config", "user.name", "r")
        git(self.root, "config", "user.email", "r@r")
        config = {"defaultBranch": "main", "stateDir": "state", "scriptsDir": "scripts"}
        sha = hashlib.sha256(b"# Task\n").hexdigest()
        self.plants(
            {
                ".gitignore": _IGNORED,
                "devscene.config.json": json.dumps(config),
                _PROMPT: "# Task\n",
                _LEDGER: (
                    f"# Flow progress\n\n## Planning\n  - screened: {_PROMPT} sha256={sha}\n"
                    "- [x] C. Code review\n- [ ] E. QA testing passed\n- [ ] G. Run gates passed\n"
                ),
            }
        )
        self.drive = self._new_drive()

    def _watch(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(rounds, "ensure_dev_server", self.server.ensure)
        monkeypatch.setattr(rounds, "stop_dev_server", self.server.stop)
        monkeypatch.setattr(row, "stop_dev_server", self.server.stop)
        step, function = Walker.next, rounds.TestRoundFunctions.run

        def next_(walker: Walker, outcome: str, node: str | None = None, *rest: object) -> object:
            self.walked.append(outcome if node is None else f"{node} {outcome}")
            return step(walker, outcome, node)

        async def run(functions: rounds.TestRoundFunctions, call: Call) -> NodeResult:
            fault = self.faults.pop(call.node, None)
            if isinstance(fault, Exception):
                raise fault
            return await function(functions, call) if fault is None else fault

        monkeypatch.setattr(Walker, "next", next_)
        monkeypatch.setattr(rounds.TestRoundFunctions, "run", run)

    # --- the checkout -----------------------------------------------------------------------------

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def plants(self, texts: dict[str, str]) -> None:
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], "planted")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def commits(self) -> list[tuple[str, list[str]]]:
        """Subject and paths of each commit since the planted ones, oldest first."""
        found: list[tuple[str, list[str]]] = []
        for sha in git(self.root, "log", "--reverse", "--format=%H").split():
            shown = git(self.root, "show", "--format=%s", "--name-only", sha).split("\n")
            if shown[0] != "planted":
                found.append((shown[0], sorted(path for path in shown[1:] if path)))
        return found

    def pushes(self) -> int:
        return sum(line.startswith(_PUSH) for line in drive_record(self.records))

    # --- the session, its tester and the user -----------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.root, "state", "feat_x", narrate=self.said.append)

    def request(self, terminal: TerminalDrive | None) -> RowRequest:
        return RowRequest(
            branch="feat_x",
            worktree=self.root,
            main_repo=self.root,
            state_dir="state",
            graph=load_graph_file(_GRAPH.with_name(f"{self.scope.flow}.graph.json")),
            log_path=self._home / "tests.log",
            formatter="true",
            observations=Observations(),
            narrate=self.said.append if terminal is None else terminal.narrate,
            environ={"PATH": os.environ.get("PATH", "")},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self._home,
            terminal=terminal,
        )

    def call(self) -> RowOutcome | PendingAgent | str:
        """An outcome, the tester that goes out, or what the call waits for."""
        self.drive = self._new_drive()
        self.said.clear()
        self.walked.clear()
        request = self.request(self.drive)
        try:
            outcome = asyncio.run(
                row.run_interactive_tests_row(request, call_ends=lambda: True, scope=self.scope)
            )
        except AgentsNeeded:
            [agent] = self.drive.pending()
            assert self.server.alive
            return agent
        except WaitNeeded as waiting:
            assert self.server.alive
            return str(waiting)
        except Exception:
            self.forget()
            assert not self.server.alive
            raise
        self.forget()
        assert not self.server.alive
        assert self.drive.consumed() == outcome.consumed
        return outcome

    def forget(self) -> None:
        """What the command does when the walk ended, and when it is typed again after a cut."""
        TerminalRecordStore(self.root, "state", "feat_x").clear()

    def sends(self, test: int, walked: Sequence[str] | None = None) -> PendingAgent:
        agent = self.call()
        assert isinstance(agent, PendingAgent), (agent, self.said, self.questions())
        assert f"\ntest_ids: {test}\n" in agent.prompt
        assert walked is None or self.walked == walked
        return agent

    def ends(self, kind: str, walked: Sequence[str] | None = None) -> tuple[int, ...]:
        """The pairs the call used."""
        outcome = self.call()
        assert isinstance(outcome, RowOutcome), outcome
        assert outcome.kind == kind, (self.said, self.questions())
        assert walked is None or self.walked == walked
        return outcome.consumed

    def says(self, text: str) -> None:
        self.write("state/scratch/flow-walker-feat_x/test.md", text)

    def returns(self, **fields: object) -> None:
        self.says(return_block(fields))

    def folder(self, nth: int) -> str:
        """That of the scope's own `nth` test round."""
        number = self.first + nth - 1
        return _FOLDER if number == 1 else f"{_FOLDER}_{number}"

    def passes(self, test: int, folder: str | None = None) -> None:
        index = _index(folder or self.folder(1), test)
        self.write(index, f"{_HEADING}\n\nNo findings.\n")
        self.returns(outcome="PASS", findings_file=index)

    def fails(self, test: int) -> None:
        folder, finding = self.folder(1), f"finding_t{test}_1.md"
        self.write(f"{folder}/{finding}", f"finding of test {test}\n")
        self.write(
            _index(folder, test),
            f"{_HEADING}\n\n1. [ ] **Finding 1** — F{test} _(layer: ui)_\n\n## Must Fix\n\n"
            f"### 1. F{test}\n→ [{finding}]({Path(folder).name}/{finding})\n",
        )
        self.returns(outcome="FAIL", findings_file=_index(folder, test), must_fix_count=1)

    def blocks(self, test: int) -> None:
        self.returns(outcome="blocked", blocked_tests=[{"test_id": test, "cause": "No account."}])

    def questions(self) -> list[str]:
        folder = self.root / _CLARIFICATIONS
        return [path.read_text(encoding="utf-8") for path in sorted(folder.glob("question_*.md"))]

    def answers(self) -> None:
        self.write(f"{_CLARIFICATIONS}/answer_1.md", "Done.\n")


@pytest.fixture
def run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Run:
    return _Run(tmp_path, monkeypatch)


# --- whole rounds ---------------------------------------------------------------------------------


@pytest.mark.parametrize("marks", [None, "xx"])
def test_with_no_test_to_run_e_is_ticked_and_nothing_is_started(
    run: _Run, marks: str | None
) -> None:
    if marks is not None:
        run.plants({_PLAN: _plan(marks)})
    assert run.ends("handed_off", _NOTHING_OPEN) == ()
    assert run.server.starts == 0
    assert run.commits() == [("chore: Flow progress E for feat_x", [_LEDGER])]
    assert "- [x] E. QA testing passed\n" in run.read(_LEDGER)


def test_a_failed_round_is_collected_whole_then_fixed_and_tested_again(run: _Run) -> None:
    run.plants({_PLAN: _plan("   ")})
    assert run.sends(1, _TO_TESTER) == PendingAgent(
        "test",
        "qa-tester",
        f"ui_test_index: {_PLAN}\n"
        "ui_test_files_dir: state/ui_test_plans/feat_x/\n"
        "test_ids: 1\n"
        "base_url: http://localhost:3007\n"
        f"findings_folder: {_FOLDER}/\n"
        "iteration: 0",
        0,
        "[E · qa · test 1 · iter 0] → qa-tester",
    )
    run.passes(1)
    run.sends(2, [*_PASS, *_TO_NEXT_TESTER])
    passed = ("chore: Mark UI test 1 passing for feat_x", [_index(_FOLDER, 1), _PLAN])
    assert run.commits() == [passed]
    run.fails(2)
    run.sends(3, ["test FAIL", *_TO_NEXT_TESTER])
    assert run.commits() == [passed]
    run.fails(3)
    assert run.ends("handed_off", _TO_FIXES) == ()
    assert run.server.starts == 1
    first, (_, committed) = run.commits()
    assert first == passed
    assert committed == [
        f"{_FOLDER}/finding_t2_1.md",
        f"{_FOLDER}/finding_t3_1.md",
        _MERGED,
        _index(_FOLDER, 2),
        _index(_FOLDER, 3),
    ]
    assert "- [ ] E. QA testing passed\n" in run.read(_LEDGER)

    # Another row fixes both findings.
    run.plants({_MERGED: run.read(_MERGED).replace("[ ]", "[x]")})
    second = f"{_FOLDER}_2"
    assert f"findings_folder: {second}/\n" in run.sends(2, _TO_TESTER).prompt
    run.passes(2, second)
    run.sends(3, [*_PASS, *_TO_NEXT_TESTER])
    run.blocks(3)
    assert run.ends("handed_off", _TO_END) == ()
    assert run.read(_PLAN) == _plan("xx ")
    assert "- [x] E. QA testing passed\n" in run.read(_LEDGER)


# --- the questions --------------------------------------------------------------------------------


def _one_test(run: _Run) -> None:
    run.plants({_PLAN: _plan(" ")})


def _tester_out(run: _Run) -> None:
    _one_test(run)
    run.sends(1)


def _test_passed(run: _Run) -> None:
    _tester_out(run)
    run.passes(1)


def _test_failed(run: _Run) -> None:
    _tester_out(run)
    run.fails(1)


def _test_blocked(run: _Run) -> None:
    _tester_out(run)
    run.blocks(1)


def _pass_left_open(run: _Run) -> None:
    """A call killed after it kept the result, whose record of the hand-out is gone."""
    _test_passed(run)
    _keep_the_pass(run)
    run.forget()


def _keep_the_pass(run: _Run) -> None:
    index = _index(_FOLDER, 1)
    sha = hashlib.sha256((run.root / index).read_bytes()).hexdigest()
    run.store.write(kept.RoundResults(1, {1: kept.TestResult("PASS", {index: sha})}, (), None))


def _three_failed_rounds(run: _Run) -> None:
    folders = [run.folder(1), run.folder(2), run.folder(3)]
    run.plants(
        {
            _PLAN: _plan(" "),
            **{
                f"{folder}/qa_review_0.md": _findings(mark)
                for folder, mark in zip(folders, "xx ", strict=True)
            },
        }
    )


def _server_refused(run: _Run) -> None:
    _one_test(run)
    run.server.refusal = NotStarted(f"no {run.root}/dev.js", "last line")


def _blocker(run: _Run) -> None:
    _tester_out(run)
    run.returns(outcome="blocker", blocker=f"nothing listens for {run.root}/app")


def _three_unusable_returns(run: _Run) -> None:
    _tester_out(run)
    for _ in range(2):
        run.returns(outcome="PASS", findings_file="elsewhere.md")
        run.sends(1, [])
    run.returns(outcome="PASS", findings_file="elsewhere.md")


_LEADS: Final[dict[str, Callable[[_Run], None]]] = {
    "resolve": _one_test,
    "pick": _one_test,
    "server": _one_test,
    "commit_pass": _test_passed,
    "commit_open_pass": _pass_left_open,
    "pass_push": _test_passed,
    "conclude": _test_blocked,
    "commit_findings": _test_failed,
    "findings_push": _test_failed,
    "tick": _test_blocked,
    "tick_push": _test_blocked,
}
_FUNCTIONS: Final = {
    "resolve": "resolve_test_round",
    "pick": "pick_test",
    "server": "start_dev_server",
    "commit_pass": "commit_test_pass",
    "commit_open_pass": "commit_test_pass",
    "pass_push": "push_branch",
    "conclude": "conclude_test_round",
    "commit_findings": "commit_test_findings",
    "findings_push": "push_branch",
    "tick": "tick_interactive_tests",
    "tick_push": "push_branch",
}
_PUSHES: Final = ("pass_push", "findings_push", "tick_push")
_COMMITS: Final = ("commit_pass", "commit_open_pass", "commit_findings", "tick")
# Node, outcome and title of the questions a planted result leads to.
_PLANTED: Final = [
    *((node, "error", "A call failed at {node} ({function})") for node in _LEADS),
    *((node, "landed_wrong", "A commit landed wrong at {node} ({function})") for node in _COMMITS),
    *((node, "push_held", "A push was held at {node} ({function})") for node in _PUSHES),
    *((node, "branch_gone", "A call failed at {node} ({function})") for node in _PUSHES),
]
_OWN: Final[list[tuple[Callable[[_Run], None], str, str, str, list[str]]]] = [
    (
        _three_failed_rounds,
        "resolve",
        "round_cap",
        "Phase E: 3 rounds of the interactive tests failed",
        [f"\nTest round: {_FOLDER}_3/qa_review_0.md\n"],
    ),
    (
        _server_refused,
        "server",
        "not_started",
        "Phase E: the dev server did not start or did not answer",
        ["dev.js", "last line"],
    ),
    (
        _blocker,
        "test",
        "blocker",
        "Phase E: the tester of test 1 cannot proceed",
        ["nothing listens for "],
    ),
    (
        _three_unusable_returns,
        "test",
        "error",
        "Phase E: no return of test 1's tester could be read",
        ["attempt 1 of 3 ", "attempt 3 of 3 "],
    ),
]


def _asks_once_and_goes_on(
    run: _Run, node: str, outcome: str, title: str, quoted: list[str]
) -> None:
    """The call that asks, one before the answer, and the one after it."""
    assert run.ends("park") == ()
    assert run.walked[-1] == f"{node} {outcome}"
    [question] = run.questions()
    raiser = f"{run.scope.flow} {node}"
    assert question.startswith(f"# {title}\n\nRaised by: {raiser} (script-driven planning)\n")
    assert all(text in question for text in quoted)
    assert str(run.root) not in question

    starts, pushes = run.server.starts, run.pushes()
    assert run.ends("park", []) == ()
    assert run.said == [f"PARKED: feat_x — the park at {node} is still unanswered; no node ran"]
    assert (len(run.questions()), run.server.starts, run.pushes()) == (1, starts, pushes)

    run.answers()
    run.server.refusal = None
    run.call()
    assert run.drive.consumed() == (1,)
    stops = outcome in ("round_cap", "blocker", "branch_gone") or node == "test"
    if stops:
        assert run.walked[0].startswith("resolve ")
    else:
        assert run.walked[0] == "answered"
        assert run.walked[1].startswith(f"{node} ")


@pytest.mark.parametrize(("node", "outcome", "title"), _PLANTED)
def test_a_function_that_cannot_go_on_is_asked_about_once(
    run: _Run, node: str, outcome: str, title: str
) -> None:
    _LEADS[node](run)
    run.faults[node] = (
        Failed("agent", "the cause") if outcome == "error" else Completed(outcome, "the cause")
    )
    title = title.format(node=node, function=_FUNCTIONS[node])
    _asks_once_and_goes_on(run, node, outcome, title, ["the cause"])


@pytest.mark.parametrize(("leads_to", "node", "outcome", "title", "quoted"), _OWN)
def test_each_question_of_the_tests_own_is_asked_once(
    run: _Run,
    leads_to: Callable[[_Run], None],
    node: str,
    outcome: str,
    title: str,
    quoted: list[str],
) -> None:
    leads_to(run)
    _asks_once_and_goes_on(run, node, outcome, title, quoted)


def test_an_answered_round_cap_leads_to_the_fixes(run: _Run) -> None:
    _three_failed_rounds(run)
    assert run.ends("park", ["resolve round_cap"]) == ()
    run.answers()
    assert run.ends("handed_off", ["resolve fix"]) == (1,)


def test_every_edge_of_the_graph_is_walked() -> None:
    walks = (_TO_TESTER, _PASS, _TO_FIXES, _TO_END, _NOTHING_OPEN, _OPEN_PASS, _INTERRUPTED)
    walked = {step for walk in walks for step in walk}
    walked |= {f"{node} {outcome}" for node, outcome, _ in _PLANTED}
    walked |= {f"{node} {outcome}" for _, node, outcome, _, _ in _OWN}
    nodes = json.loads(_GRAPH.read_text(encoding="utf-8"))["nodes"]
    assert walked == {
        f"{name} {outcome}" for name, node in nodes.items() for outcome in node.get("outcomes", {})
    }


# --- the server and the end of a call -------------------------------------------------------------


def test_a_server_still_starting_is_waited_for_by_the_next_call(run: _Run) -> None:
    _one_test(run)
    run.server.answers = False
    assert run.call() == _STARTING
    record = TerminalRecordStore(run.root, "state", "feat_x").read()
    assert record is not None
    assert (record.flow, record.handed_out) == (_FLOW, ())
    assert run.call() == _STARTING
    assert run.walked == []
    run.server.answers = True
    run.sends(1, ["server ready"])
    assert run.server.starts == 1


def test_what_may_be_left_of_the_server_is_said(run: _Run) -> None:
    _tester_out(run)
    run.returns(outcome="blocker", blocker="no")
    run.server.left = f"the server of {run.root}/app may still be running"
    run.ends("park")
    assert run.said[-1].startswith("E: the server of ")
    assert run.said[-1].endswith("app may still be running")
    assert str(run.root) not in run.said[-1]


@pytest.mark.parametrize("node", list(_LEADS))
def test_after_an_exception_the_next_call_goes_on_at_a_commit_or_a_push(
    run: _Run, node: str
) -> None:
    _LEADS[node](run)
    run.faults[node] = RuntimeError("cut")
    with pytest.raises(RuntimeError, match="^cut$"):
        run.call()
    run.call()
    entered = node if node in (*_COMMITS, *_PUSHES) else "resolve"
    assert run.walked[0].startswith(f"{entered} ")


# --- the other entries ----------------------------------------------------------------------------


def test_without_a_terminal_the_row_is_refused(run: _Run) -> None:
    with pytest.raises(
        ValueError, match="^the interactive tests run only in a run typed in a terminal$"
    ):
        asyncio.run(
            row.run_interactive_tests_row(run.request(None), call_ends=lambda: True),
        )


def test_a_resumed_walk_that_waits_for_nothing_is_refused(run: _Run) -> None:
    run.drive.hold_wait(_FLOW, {})
    with pytest.raises(ValueError, match=f"^the saved walk of '{_FLOW}' waits for no agent$"):
        run.call()


def test_a_cut_testers_test_starts_again_from_resolve(run: _Run) -> None:
    _tester_out(run)
    run.forget()
    run.sends(1, _TO_TESTER)


@pytest.mark.parametrize("typed_again", [True, False])
def test_a_pass_kept_by_a_killed_call_is_committed_without_a_tester(
    run: _Run, typed_again: bool
) -> None:
    run.plants({_PLAN: _plan("  ")})
    run.sends(1)
    run.passes(1)
    _keep_the_pass(run)
    if typed_again:
        run.forget()
    run.sends(2, [*_OPEN_PASS, *_TO_NEXT_TESTER])


def test_only_a_fresh_drive_publishes_and_takes_back_ticks(run: _Run) -> None:
    run.plants({_PLAN: _plan("x  "), _MERGED: _findings("xx")})
    run.write(_PLAN, _plan("xx "))
    run.sends(2)
    assert run.read(_PLAN) == _plan("x  ")
    assert run.pushes() == 1
    run.write(_PLAN, _plan("x x"))
    run.returns(outcome="PASS", findings_file="elsewhere.md")
    run.sends(2, [])
    assert run.read(_PLAN) == _plan("x x")
    assert run.pushes() == 1


def test_a_tick_of_the_last_rounds_list_that_no_commit_holds_is_taken_back(run: _Run) -> None:
    run.plants({_PLAN: _plan(" "), _MERGED: _findings("x ")})
    run.write(_MERGED, _findings("xx"))
    assert run.ends("handed_off", ["resolve fix"]) == ()
    assert run.read(_MERGED) == _findings("x ")


def test_an_unreadable_plan_is_asked_about(run: _Run) -> None:
    run.plants({_PLAN: "no section\n"})
    assert run.ends("park", ["resolve error"]) == ()


# --- the prompt, overloads and signals ------------------------------------------------------------


def test_no_tester_goes_out_over_an_edited_prompt(run: _Run) -> None:
    run.plants({_PLAN: _plan("  ")})
    run.sends(1)
    run.blocks(1)
    run.write(_PROMPT, "# Another task\n")
    left = _index(_FOLDER, 2)
    run.write(left, "left\n")
    with pytest.raises(PromptEdited):
        run.call()
    assert run.drive.pending() == ()
    # The owed return is kept, and nothing was prepared for a tester that did not go out.
    held = run.store.read()
    assert held is not None
    assert held.results == {1: kept.TestResult("blocked", {}, "No account.")}
    assert run.read(left) == "left\n"


def test_three_overloaded_returns_pause_the_run(run: _Run) -> None:
    _tester_out(run)
    for _ in range(2):
        run.says("API Error: 529 Overloaded")
        run.sends(1, [])
    run.says("API Error: 529 Overloaded")
    assert run.ends("undelivered", []) == ()
    assert "- next step: call test\n" in run.read("state/PAUSE_PROGRESS.md")
    assert run.questions() == []


@pytest.mark.parametrize(
    ("signal", "kind", "walked", "goes_on"),
    [
        ("STOP", "stop", _PASS[:1], _PASS[1:]),
        ("AUTONOMOUS_STOP", "kill_switch", _PASS[:1], _PASS[1:]),
        ("PAUSE", "pause", _PASS[:2], _PASS[2:]),
    ],
)
def test_a_halt_waits_for_the_owed_return_and_pause_for_its_commit(
    run: _Run, signal: str, kind: str, walked: list[str], goes_on: list[str]
) -> None:
    _test_passed(run)
    run.write(f"state/{signal}", "")
    assert run.ends(kind, walked) == ()
    assert len(run.commits()) == len(walked) - 1
    (run.root / f"state/{signal}").unlink()
    run.ends("handed_off", [*goes_on, "pick done", "conclude passed", *_TICK])


@pytest.mark.parametrize(
    ("signal", "kind"),
    [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill_switch"), ("PAUSE", "pause")],
)
def test_a_halt_reaches_a_starting_server_first(run: _Run, signal: str, kind: str) -> None:
    _one_test(run)
    run.server.answers = False
    run.call()
    run.write(f"state/{signal}", "")
    assert run.ends(kind, _INTERRUPTED) == ()


# --- a user-review round --------------------------------------------------------------------------

_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_OF_THE_ROUND: Final = "Interactive tests of user-review round 1"


def _begins(run: _Run, number: int) -> None:
    """User-review round `number`, whose review files and prompt were screened."""
    texts = {_PROMPT: "# Task\n", _REVIEW: "# Review\n"}
    if number == 2:
        texts[_REVIEW_2] = "# Review 2\n"
    screened = "".join(
        f"  - screened: {rel} sha256={hashlib.sha256(text.encode()).hexdigest()}\n"
        for rel, text in texts.items()
    )
    del texts[_PROMPT]
    ledger = (
        f"# Flow progress — feat_x   (engine: user_review, round {number})\n\n"
        f"## Planning\n{screened}- [x] RU. UI-test plan updated\n- [ ] R4. QA testing passed\n"
    )
    run.plants({**texts, _LEDGER: ledger})
    run.scope = round_qa(number)


@pytest.fixture
def review(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Run:
    """Round 1 of a branch whose task run left one failed test round, fixed."""
    run = _Run(tmp_path, monkeypatch, round_qa(1))
    run.plants({_MERGED: _findings("x")})
    _begins(run, 1)
    run.first = 2
    return run


def test_a_review_round_tests_in_its_own_folder_and_ticks_r4(review: _Run) -> None:
    _one_test(review)
    agent = review.sends(1, _TO_TESTER)
    assert f"\nfindings_folder: {_FOLDER}_2/\n" in agent.prompt
    assert agent.heartbeat == "[QA · qa · test 1 · iter 0] → qa-tester"
    review.passes(1)
    walked = [*_PASS, "pick done", "conclude passed", *_TICK]
    assert review.ends("handed_off", walked) == ()
    assert review.commits() == [
        ("chore: Mark UI test 1 passing for feat_x", [_index(f"{_FOLDER}_2", 1), _PLAN]),
        ("chore: Flow progress R4 for feat_x", [_LEDGER]),
    ]
    assert "- [x] R4. QA testing passed\n" in review.read(_LEDGER)


def test_a_review_rounds_failed_test_ends_the_walk_with_its_list_committed(review: _Run) -> None:
    _test_failed(review)
    review.server.left = "the server may still be running"
    assert review.ends("handed_off", _TO_FIXES) == ()
    assert review.said[-1] == "R4: the server may still be running"
    merged = f"{_FOLDER}_2/qa_review_0.md"
    [(_, committed)] = review.commits()
    assert committed == [
        f"{_FOLDER}_2/finding_t1_1.md",
        merged,
        _index(f"{_FOLDER}_2", 1),
    ]
    assert "- [ ] R4. QA testing passed\n" in review.read(_LEDGER)

    # A tick no commit holds is taken back in the round's own list, whose number is not its count.
    listed = review.read(merged)
    review.write(merged, listed.replace("[ ]", "[x]"))
    assert review.ends("handed_off", ["resolve fix"]) == ()
    assert review.read(merged) == listed


def _tick_failed(run: _Run) -> None:
    _test_blocked(run)
    run.faults["tick"] = Failed("agent", "the cause")


@pytest.mark.parametrize(
    ("leads_to", "node", "outcome", "title", "quoted"),
    [
        *(
            (leads_to, node, outcome, title.replace("Phase E", _OF_THE_ROUND), quoted)
            for leads_to, node, outcome, title, quoted in _OWN
            if outcome != "round_cap"
        ),
        (
            _three_failed_rounds,
            "resolve",
            "round_cap",
            f"{_OF_THE_ROUND}: 3 rounds of the interactive tests failed",
            [f"\nTest round: {_FOLDER}_4/qa_review_0.md\n"],
        ),
        (
            _tick_failed,
            "tick",
            "error",
            "A call failed at tick (tick_interactive_tests)",
            ["the cause"],
        ),
    ],
)
def test_each_question_of_a_review_round_has_the_rounds_line(
    review: _Run,
    leads_to: Callable[[_Run], None],
    node: str,
    outcome: str,
    title: str,
    quoted: list[str],
) -> None:
    leads_to(review)
    line = "\nInteractive tests: user-review round 1\n"
    _asks_once_and_goes_on(review, node, outcome, title, [line, *quoted])


def test_an_answer_of_round_1_does_not_reach_round_2(review: _Run) -> None:
    _server_refused(review)
    assert review.ends("park") == ()
    review.answers()
    review.server.refusal = None
    _begins(review, 2)
    # Round 1's walk waits at `server`, and its answer would let that walk go on there.
    review.sends(1, _TO_TESTER)
    assert review.drive.consumed() == ()


def test_only_the_review_rounds_own_file_holds_its_tester_back(review: _Run) -> None:
    _one_test(review)
    review.write(_REVIEW, "# Another review\n")
    with pytest.raises(PromptEdited):
        review.call()
    assert review.drive.pending() == ()
    review.write(_REVIEW, "# Review\n")
    review.write(_REVIEW_2, "# Never screened\n")
    review.sends(1)


def test_a_halted_review_round_names_its_own_command_and_entry(review: _Run) -> None:
    _test_passed(review)
    review.write("state/STOP", "")
    assert review.ends("stop") == ()
    assert (
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-user-review-fix-autonomous to continue."
    ) in review.said
    (review.root / "state/STOP").unlink()
    review.write("state/PAUSE", "")
    assert review.ends("pause") == ()
    assert "- phase: R4\n" in review.read("state/PAUSE_PROGRESS.md")


def test_a_graph_of_another_flow_is_refused(run: _Run) -> None:
    request = run.request(run.drive)
    with pytest.raises(ValueError, match="^the graph of 'task_interactive_tests' is not "):
        asyncio.run(
            row.run_interactive_tests_row(request, call_ends=lambda: True, scope=round_qa(1))
        )
