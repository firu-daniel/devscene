"""The rule this file exists to enforce: with a `TerminalDrive` and `FixItems`, `run_entry_loop`
stops for each implementer and each reviewer of a user-review round's fixes, and a later call with a
new drive goes on with what that agent returned:
- each layer of a fix is implemented and reviewed, then the fix is one commit and one push, and once
  none is open `R3` is ticked in a commit of its own; a plan with no open finding needs no agent;
- a failed review's file is named to the next implementer; `prohibited` and `park_point_landed`
  close a layer with no review;
- the fifth failed review of a layer asks, whichever call or walk counted the others. That answer,
  or a blocker's, is in its own fix's next prompt alone, and the count starts again;
- a refused commit is made again over the same files, and a held push is made again with its answer
  in no prompt; an answered question at `limit` or `advance` does the whole fix again;
- the started fix is on record until its commit landed;
- STOP waits for the return that is owed, commits nothing, and the fix is done again from its
  implementer with its review file still counted;
- no agent goes out over a task prompt or a review file edited since it was screened;
- the run copy is never restored, and the user's files are neither committed nor put back;
- a request without the round's number is refused.

The graph is the real `user_review_fixes`, the row `fix_item_row(1)`, and the commit wrapper a copy
of the real `commit-on-branch.sh`; all are read only. One checkout, the main one, is planted under
`tmp_path`, its push and restore scripts the suite's fakes. The test plays the session, its agents
and the user. Every expected value is a literal written from the task plan's rules, the graph and
the prompt templates.

Deliberately not covered:
- What an interrupted fix shares with the user: `test_terminal_loop.py` and `test_task_files.py`.
- The headless drive of the same row: `test_loop_run.py`.
- The engine's hand-over to this row and the printed actions: the engine's suites.
"""

import asyncio
import hashlib
import json
import os
import shlex
import shutil
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import End, Halt, Interrupt, Stop, load_graph_file

from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_run import FixItems, LoopOutcome, LoopRequest, run_entry_loop
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.walking import open_walker
from drive_scripts import (
    drive_record,
    plant_drive_scripts,
    push_stdout_path,
    pushed,
    set_push_stdout,
)
from fix_item_drive_run import APP, SERVER, Fix, plan_files
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "user_review_fixes.graph.json"
_ROW: Final = fix_item_row(1)
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_FINDING_1: Final = "state/user_reviews/feat_x_fix_plan/finding_1.md"
_REVIEWS: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_IGNORED: Final = (
    "bin/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/STOP\n"
)
_ROUTES: Final = {
    APP: "layer: app\nlayers[].path: src\nlayers[].conventions: docs/app.md",
    SERVER: "layer: server\nlayers[].path: server\nlayers[].conventions: docs/server.md",
}
_TITLES: Final = {1: "Centre the button", 2: "Share the label"}
_FIXES: Final = (Fix(1, _TITLES[1]), Fix(2, _TITLES[2], layers=(APP, SERVER)))
_UNIT_1: Final = "Finding 1 of user-review round 1"
_PLANT: Final = "chore: Plant"
_FIX_1: Final = "fix: User review finding 1 — Centre the button."
_FIX_2: Final = "fix: User review finding 2 — Share the label."
_CLOSED: Final = "chore: Flow progress R3 for feat_x"
_PUSH: Final = "push-branch.sh"
_HOLD: Final = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
)


def _implement(k: int, layer: str = APP, *, after: int | None = None) -> str:
    """`after` is the number of the failed review an undone attempt left."""
    earlier = (
        ""
        if after is None
        else "\nAn earlier review of this layer failed, and all of this layer's edits have since "
        f"been undone: {_review_file(k, after)}. Implement the whole fix, and resolve that "
        "review's Must Fix items."
    )
    return (
        f"Implement {k}. {_TITLES[k]} from state/user_reviews/feat_x_fix_plan/finding_{k}.md."
        f"{earlier}\n{_ROUTES[layer]}"
    )


def _fix(k: int, number: int) -> str:
    return (
        f"Fix {k}. {_TITLES[k]} per {_review_file(k, number)} from "
        f"state/user_reviews/feat_x_fix_plan/finding_{k}.md.\n{_ROUTES[APP]}"
    )


def _review(k: int, number: int, layer: str = APP) -> str:
    return (
        "Review the in-progress task.\n"
        f"task_file: state/user_reviews/feat_x_fix_plan/finding_{k}.md\n"
        f"task_heading: {k}. {_TITLES[k]}\n"
        f"findings_folder: {_REVIEWS}/item_{k}/\n"
        f"iteration: {number}\n"
        f"{_ROUTES[layer]}"
    )


def _review_file(k: int, number: int) -> str:
    return f"{_REVIEWS}/item_{k}/review_{number}.md"


def _screened(rel: str, text: str) -> str:
    return f"  - screened: {rel} sha256={hashlib.sha256(text.encode()).hexdigest()}\n"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Round:
    """A main checkout on `feat_x` with round 1's committed fix plan. Each call builds a new drive,
    as a process would, and forgets the hand-out once the walk ended, as the command does."""

    def __init__(self, home: Path, *fixes: Fix) -> None:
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
            "layers": [
                {"name": APP, "path": "src", "conventions": "docs/app.md"},
                {"name": SERVER, "path": "server", "conventions": "docs/server.md"},
            ],
        }
        texts = {
            ".gitignore": _IGNORED,
            "devscene.config.json": json.dumps(config),
            _PROMPT: "# Task\n",
            _REVIEW: "1. The button\n",
            _LEDGER: (
                "# Flow progress\n\n## Fix planning\n"
                + _screened(_PROMPT, "# Task\n")
                + _screened(_REVIEW, "1. The button\n")
                + "- [x] R2. Fix plan committed\n## Fixing\n- [ ] R3. Fixes\n- [ ] R5. Complete\n"
            ),
            "src/a.txt": "a\n",
            "server/b.txt": "b\n",
            **plan_files(*fixes),
        }
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], _PLANT)
        self.drive = self._new_drive()

    # --- the checkout -----------------------------------------------------------------------------

    def commits_work(self) -> None:
        # Copied, because the script takes the checkout it sits in for the main one.
        shutil.copy(_SCRIPTS / "commit-on-branch.sh", self._wrapper)

    def commits_are_refused(self) -> None:
        self._wrapper.write_text(
            '#!/usr/bin/env bash\necho "error: this commit is refused"\nexit 1\n', encoding="utf-8"
        )

    def a_commit_holds_the_next_push(self) -> None:
        real = self._wrapper.rename(self._wrapper.with_name("real-commit.sh"))
        held = self._home / "held.txt"
        held.write_text(_HOLD, encoding="utf-8")
        to = push_stdout_path(self.records)
        self._wrapper.write_text(
            "#!/usr/bin/env bash\n"
            f'bash {shlex.quote(str(real))} "$@" || exit\n'
            f"cp {shlex.quote(str(held))} {shlex.quote(str(to))}\n",
            encoding="utf-8",
        )

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def subjects(self) -> list[str]:
        """Every commit's subject after the planted one, the first made first."""
        subjects = git(self.root, "log", "--reverse", "--format=%s").splitlines()
        assert subjects[0] == _PLANT
        return subjects[1:]

    def committed(self, subject: str) -> list[str]:
        """The files of the one commit with this subject."""
        logged = git(self.root, "log", "--format=%H %s").splitlines()
        [sha] = [line.split(" ", 1)[0] for line in logged if line.endswith(f" {subject}")]
        return git(self.root, "show", "--format=", "--name-only", sha).splitlines()

    def status(self) -> list[str]:
        return git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()

    def scripts_run(self) -> list[str]:
        """The push and restore scripts, in the order they ran."""
        return [line.split(" ", 1)[0] for line in drive_record(self.records)]

    def started_fix(self) -> str | None:
        return OpenFixStore(self.root, "state", "feat_x").read()

    def copies(self) -> dict[str, str]:
        """Every file set aside, by its path in the checkout."""
        folder = self.root / "state/scratch/set-aside-feat_x"
        return {
            "/".join(path.relative_to(folder).parts[1:]): path.read_text(encoding="utf-8")
            for path in folder.rglob("*")
            if path.is_file()
        }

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
            row=_ROW,
            # What a headless drive would restore the run copy for.
            fix_items=FixItems(unfinished=True, round_number=1),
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
        TerminalRecordStore(self.root, "state", "feat_x").clear()

    def implementer(self) -> str:
        """The prompt of the implementer that goes out."""
        return self._goes_out("implement", "layer-implementer")

    def reviewer(self) -> str:
        return self._goes_out("review", "layer-reviewer")

    def _goes_out(self, node: str, name: str) -> str:
        agent = self.call()
        assert isinstance(agent, PendingAgent), agent
        assert (agent.node, agent.agent) == (node, name)
        return agent.prompt

    def ends(self) -> LoopOutcome:
        outcome = self.call()
        assert isinstance(outcome, LoopOutcome), outcome
        return outcome

    def asks(self, number: int = 1) -> tuple[LoopOutcome, str]:
        """A call that ends at a question, and the question `act_on_loop_exit` writes for it."""
        outcome = self.ends()
        kind = asyncio.run(
            act_on_loop_exit(
                outcome,
                row=_ROW,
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
        return outcome, self.read(f"{_CLARIFICATIONS}/question_{number}.md")

    def asks_at(self, node: str) -> str:
        """The question of a call that ends at a function node's own park."""
        outcome, question = self.asks()
        assert isinstance(outcome.exit, Interrupt), outcome.exit
        assert outcome.exit.node == node
        return question

    def answers(self, text: str = "Done.\n", number: int = 1) -> None:
        self.write(f"{_CLARIFICATIONS}/answer_{number}.md", text)

    def returns(self, node: str, **document: object) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{node}.md", return_block(document))

    def implements(self, rel: str = "src/a.txt", text: str = "fixed\n") -> None:
        self.write(rel, text)
        self.returns("implement", outcome="implemented")

    def passes(self, k: int, number: int, layer: str = APP) -> None:
        rel = _review_file(k, number)
        self.write(rel, f"# {layer} review — {k}. {_TITLES[k]}\n\nNo Must Fix.\n")
        self.returns("review", outcome="PASS", findings_file=rel)

    def fails(self, k: int, number: int) -> None:
        rel = _review_file(k, number)
        self.write(rel, f"# app review — {k}. {_TITLES[k]}\n\n## Must Fix\n\n1. **It breaks.**\n")
        self.returns("review", outcome="FAIL", findings_file=rel, must_fix_count=1)


@pytest.fixture
def fixes(tmp_path: Path) -> _Round:
    return _Round(tmp_path, *_FIXES)


# --- fix after fix --------------------------------------------------------------------------------


def test_each_fix_is_implemented_reviewed_committed_and_pushed_then_r3_is_ticked(
    fixes: _Round,
) -> None:
    fixes.write("mine.txt", "mine\n")
    first = fixes.call()
    assert first == PendingAgent(
        "implement",
        "layer-implementer",
        _implement(1),
        0,
        "[A · Item 1 · app · iter 0] → layer-implementer",
    )
    assert fixes.started_fix() == _UNIT_1
    fixes.implements()
    assert fixes.reviewer() == _review(1, 0)
    assert fixes.subjects() == []
    assert fixes.scripts_run() == [_PUSH]

    fixes.passes(1, 0)
    assert fixes.implementer() == _implement(2)
    assert fixes.subjects() == [_FIX_1]
    assert fixes.committed(_FIX_1) == ["src/a.txt", _review_file(1, 0), _INDEX]
    assert fixes.scripts_run() == [_PUSH, _PUSH]
    assert fixes.started_fix() == "Finding 2 of user-review round 1"

    fixes.implements(text="fixed twice\n")
    assert fixes.reviewer() == _review(2, 0)
    fixes.passes(2, 0)
    assert fixes.implementer() == _implement(2, SERVER)
    assert fixes.subjects() == [_FIX_1]
    fixes.implements("server/b.txt")
    assert fixes.reviewer() == _review(2, 1, SERVER)
    fixes.passes(2, 1, SERVER)
    outcome = fixes.ends()

    assert (outcome.kind, outcome.consumed, outcome.failed_review) == ("run", (), None)
    assert isinstance(outcome.exit, End), outcome.exit
    assert fixes.subjects() == [_FIX_1, _FIX_2, _CLOSED]
    assert fixes.committed(_FIX_2) == [
        "server/b.txt",
        "src/a.txt",
        _review_file(2, 0),
        _review_file(2, 1),
        _INDEX,
    ]
    assert fixes.committed(_CLOSED) == [_LEDGER]
    assert "- [x] R3. Fixes\n- [ ] R5. Complete\n" in fixes.read(_LEDGER)
    assert fixes.started_fix() is None
    # The start's push, one per fix and the tick's; the run copy is never restored.
    assert fixes.scripts_run() == [_PUSH] * 4
    assert fixes.status() == ["?? mine.txt"]


def test_a_failed_reviews_file_is_in_the_next_implementers_prompt(fixes: _Round) -> None:
    fixes.implementer()
    fixes.implements(text="half\n")
    fixes.reviewer()
    fixes.fails(1, 0)
    assert fixes.implementer() == _fix(1, 0)
    # Asked for again in a later call, the prompt is found from the files alone.
    fixes.write("state/scratch/flow-walker-feat_x/implement.md", "I could not finish.")
    assert fixes.implementer() == _fix(1, 0)
    fixes.implements()
    assert fixes.reviewer() == _review(1, 1)
    fixes.passes(1, 1)
    assert fixes.implementer() == _implement(2)
    assert fixes.committed(_FIX_1) == [
        "src/a.txt",
        _review_file(1, 0),
        _review_file(1, 1),
        _INDEX,
    ]


@pytest.mark.parametrize(
    ("outcome", "clause"),
    [("prohibited", "dispositioned: no way"), ("park_point_landed", "park point landed: no way")],
)
def test_a_fix_that_changes_no_work_file_is_closed_with_no_review(
    fixes: _Round, outcome: str, clause: str
) -> None:
    fixes.implementer()
    files = [_INDEX]
    if outcome == "prohibited":
        text = fixes.read(_FINDING_1) + "\n## Disposition\n\n**Cause:** no way\n"
        fixes.write(_FINDING_1, text)
        files.append(_FINDING_1)
    fixes.returns("implement", outcome=outcome, cause="no way")
    assert fixes.implementer() == _implement(2)
    assert fixes.committed(_FIX_1) == files
    assert fixes.said[0].endswith(f"; {clause}")


def test_a_plan_with_no_open_finding_ticks_r3_with_no_agent(tmp_path: Path) -> None:
    empty = _Round(tmp_path)
    outcome = empty.ends()
    assert isinstance(outcome.exit, End), outcome.exit
    assert empty.subjects() == [_CLOSED]
    assert "- [x] R3. Fixes\n" in empty.read(_LEDGER)
    assert empty.status() == []


# --- questions and answers ------------------------------------------------------------------------


def _fails_until_asked(fixes: _Round, first: int, question: int) -> str:
    """Fails five reviews from number `first` on, with the first implementer out."""
    for number in range(first, first + 5):
        fixes.implements(text=f"attempt {number}\n")
        assert fixes.reviewer() == _review(1, number)
        fixes.fails(1, number)
        if number < first + 4:
            assert fixes.implementer() == _fix(1, number)
    outcome, text = fixes.asks(question)
    assert isinstance(outcome.exit, Stop), outcome.exit
    assert outcome.exit.reason == "cap"
    assert outcome.failed_review is not None
    assert outcome.failed_review.file == _review_file(1, first + 4)
    return text


def test_the_fifth_failed_review_asks_and_its_answer_starts_the_count_again(
    fixes: _Round,
) -> None:
    fixes.implementer()
    question = _fails_until_asked(fixes, 0, 1)
    assert f"reason `cap`, on {_UNIT_1}.\n" in question
    assert f"\nReview limit: app — {_review_file(1, 4)}\n" in question
    assert fixes.ends().kind == "parked"

    fixes.answers("Use a grid.\n")
    prompt = fixes.implementer()
    notes = f"\ncontext_notes: answered escalation of {_UNIT_1} — "
    assert prompt.startswith(_implement(1, after=4) + notes)
    assert "\nUse a grid.\n" in prompt
    assert fixes.drive.consumed() == ()
    assert fixes.read("src/a.txt") == "a\n"
    assert fixes.copies() == {"src/a.txt": "attempt 4\n"}

    # Every prompt in between is asserted whole, so the answer is in none of them.
    question = _fails_until_asked(fixes, 5, 2)
    assert f"\nReview limit: app — {_review_file(1, 9)}\n" in question
    fixes.answers("Use a table.\n", 2)
    assert "\nUse a table.\n" in fixes.implementer()
    fixes.implements()
    fixes.reviewer()
    fixes.passes(1, 10)
    assert fixes.implementer() == _implement(2)
    assert fixes.drive.consumed() == (1, 2)
    assert fixes.subjects() == [_FIX_1]


def test_a_blockers_answer_is_in_that_fixs_next_prompt_and_in_no_other(fixes: _Round) -> None:
    fixes.implementer()
    fixes.write("src/a.txt", "half done\n")
    fixes.returns("implement", outcome="blocker", blocker="which button?")
    outcome, question = fixes.asks()
    assert isinstance(outcome.exit, Stop), outcome.exit
    assert "Raised by: user_review_fixes implement" in question
    assert f"reason `blocker`, on {_UNIT_1}.\n" in question
    assert "which button?" in question
    assert fixes.started_fix() == _UNIT_1

    fixes.answers("The blue one.\n")
    prompt = fixes.implementer()
    assert prompt.startswith(f"{_implement(1)}\ncontext_notes: answered escalation of {_UNIT_1} — ")
    assert "\nThe blue one.\n" in prompt
    assert fixes.drive.consumed() == ()
    assert fixes.read("src/a.txt") == "a\n"
    assert fixes.copies() == {"src/a.txt": "half done\n"}

    fixes.implements()
    assert fixes.reviewer() == _review(1, 0)
    fixes.passes(1, 0)
    assert fixes.implementer() == _implement(2)
    assert fixes.drive.consumed() == (1,)


def _reviewed(fixes: _Round) -> None:
    """The first fix is implemented, and its passing review is what the next call takes."""
    fixes.implementer()
    fixes.implements()
    fixes.reviewer()
    fixes.passes(1, 0)


def test_a_refused_commit_is_asked_about_and_made_again_with_the_same_files(
    fixes: _Round,
) -> None:
    fixes.write("mine.txt", "mine\n")
    _reviewed(fixes)
    fixes.commits_are_refused()
    assert "this commit is refused" in fixes.asks_at("commit")
    assert fixes.subjects() == []
    assert fixes.started_fix() == _UNIT_1

    fixes.commits_work()
    fixes.write("server/b.txt", "mine, since\n")
    fixes.answers()
    assert fixes.implementer() == _implement(2)
    assert fixes.drive.consumed() == (1,)
    assert fixes.committed(_FIX_1) == ["src/a.txt", _review_file(1, 0), _INDEX]
    assert fixes.status() == [" M server/b.txt", "?? mine.txt"]


def test_a_held_push_is_asked_about_and_its_answer_reaches_no_agent(fixes: _Round) -> None:
    _reviewed(fixes)
    set_push_stdout(fixes.records, _HOLD)
    assert ".github/workflows/ci.yml" in fixes.asks_at("push")
    assert fixes.subjects() == [_FIX_1]

    set_push_stdout(fixes.records, pushed("feat_x"))
    fixes.answers()
    assert fixes.implementer() == _implement(2)
    assert fixes.drive.consumed() == (1,)
    assert fixes.subjects() == [_FIX_1]


@pytest.mark.parametrize(
    ("node", "landed"), [("close", []), ("close_push", [_CLOSED])], ids=["close", "close_push"]
)
def test_an_answer_at_the_end_runs_that_step_alone(
    tmp_path: Path, node: str, landed: list[str]
) -> None:
    empty = _Round(tmp_path)
    if node == "close":
        empty.commits_are_refused()
    else:
        # Held from the start, the push of the call's own start would raise.
        empty.a_commit_holds_the_next_push()
    empty.asks_at(node)
    assert empty.subjects() == landed

    empty.commits_work()
    set_push_stdout(empty.records, pushed("feat_x"))
    empty.answers()
    outcome = empty.ends()
    assert isinstance(outcome.exit, End), outcome.exit
    assert outcome.consumed == (1,)
    assert empty.subjects() == [_CLOSED]


@pytest.mark.parametrize(("node", "verdict"), [("advance", "PASS"), ("limit", "FAIL")])
def test_an_answer_at_limit_or_advance_does_the_whole_fix_again(
    tmp_path: Path, node: str, verdict: str
) -> None:
    fixes = _Round(tmp_path, Fix(2, _TITLES[2], layers=(APP, SERVER)))
    fixes.implementer()
    fixes.implements()
    fixes.reviewer()
    fixes.passes(2, 0)
    assert fixes.implementer() == _implement(2, SERVER)
    # The second layer's check failed, as in a headless run this one takes over from.
    fixes.write("server/b.txt", "half done\n")
    walker = open_walker(fixes.root, "feat_x", load_graph_file(_GRAPH))
    for outcome in ("implemented", verdict):
        walker.next(outcome)
    parked = walker.next("error")
    assert isinstance(parked, Interrupt), parked
    assert parked.node == node
    fixes.forget()
    fixes.write(
        f"{_CLARIFICATIONS}/question_1.md",
        f"# Parked\n\nRaised by: user_review_fixes {node} (script-driven planning)\n\n"
        f"The function at `{node}` failed.\n",
    )
    fixes.answers()

    assert fixes.implementer() == _implement(2)
    assert fixes.drive.consumed() == (1,)
    assert (fixes.read("src/a.txt"), fixes.read("server/b.txt")) == ("a\n", "b\n")
    assert fixes.copies() == {"src/a.txt": "fixed\n", "server/b.txt": "half done\n"}
    assert fixes.subjects() == []
    assert "restore-run-copy.sh" not in fixes.scripts_run()


# --- the stops, and what a terminal does not take -------------------------------------------------


def test_a_stop_waits_for_the_reviewer_and_the_fix_is_done_again_with_its_review_counted(
    fixes: _Round,
) -> None:
    fixes.implementer()
    fixes.implements(text="stopped\n")
    fixes.reviewer()
    fixes.fails(1, 0)
    fixes.write("state/STOP", "")
    outcome = fixes.ends()
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert (outcome.kind, outcome.exit.reason) == ("run", "stop")
    assert outcome.pending_nodes == ("limit",)
    assert not (fixes.root / "state/scratch/flow-walker-feat_x/review.md").exists()
    assert fixes.ends().kind == "stop_file"
    assert fixes.subjects() == []
    assert fixes.started_fix() == _UNIT_1

    (fixes.root / "state/STOP").unlink()
    assert fixes.implementer() == _implement(1, after=0)
    assert fixes.read("src/a.txt") == "a\n"
    assert fixes.copies() == {"src/a.txt": "stopped\n"}
    # With the stopped walk's one, the fourth failure here is the fifth.
    for number in range(1, 5):
        fixes.implements(text=f"attempt {number}\n")
        assert fixes.reviewer() == _review(1, number)
        fixes.fails(1, number)
        if number < 4:
            assert fixes.implementer() == _fix(1, number)
    outcome, question = fixes.asks()
    assert isinstance(outcome.exit, Stop), outcome.exit
    assert (outcome.exit.node, outcome.exit.reason) == ("limit", "cap")
    assert f"\nReview limit: app — {_review_file(1, 4)}\n" in question


@pytest.mark.parametrize(
    ("rel", "cause"),
    [
        (_PROMPT, f"the task prompt {_PROMPT} was not screened as it is now"),
        (_REVIEW, f"the review file {_REVIEW} was not screened as it is now"),
    ],
    ids=["prompt", "review"],
)
def test_an_input_edited_while_an_implementer_is_out_hands_no_agent_out(
    fixes: _Round, rel: str, cause: str
) -> None:
    fixes.implementer()
    fixes.implements()
    fixes.write(rel, "edited\n")
    with pytest.raises(PromptEdited) as raised:
        fixes.call()
    assert str(raised.value) == cause
    assert fixes.drive.pending() == ()
    assert fixes.subjects() == []
    assert fixes.read(rel) == "edited\n"


def test_fix_items_in_a_terminal_need_their_rounds_number(fixes: _Round) -> None:
    with pytest.raises(ValueError) as raised:
        replace(fixes.request(), fix_items=FixItems(unfinished=False))
    assert str(raised.value) == "row A: fix items in a terminal need their round's number"
