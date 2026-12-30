"""The rule this file exists to enforce: with a `TerminalDrive`, `run_ui_test_plan_row` stops for
the UI-test plan's writer, and a later call with a new drive goes on with what it returned:
- a changed plan is one pushed commit with `RU` ticked; with nothing to add, or no UI to test, `RU`
  is ticked alone;
- a writer's questions and its blocker are asked in the call that takes its return, and the answer
  is in the next prompt and used up once the update landed;
- a return that cannot be used is asked for again, from the committed plan; a refused commit is made
  again with no writer;
- a plan file the user changed is asked about before a writer goes out, with its bytes kept and the
  record of the started update unchanged;
- STOP waits for the return that is owed and commits nothing, and PAUSE waits for the commit too;
- no writer goes out over an edited task prompt, and a newer review file changes nothing;
- a request without the round's number is refused.

The graph, the plugin's prompt block and the commit wrapper are the real ones, read only; the
wrapper is a copy, because it takes the checkout it sits in for the main one. One checkout, the main
one, is planted under `tmp_path`, its push script the suite's fake. The test plays the session, the
writer, the user and the caller that archives the used pairs. Every expected value is a literal
written from the task plan's rules, the graph and the prompt block.

Deliberately not covered:
- The same row without a terminal: `test_ui_test_plan_run.py`.
- Which changes are the user's, case by case: `test_open_ui_test_update.py`.
- What a writer may leave: `test_ui_test_plan_dispatch.py`.
- The hand-over from the last fix and to the round's next entry, and the printed actions: the
  engine's suites.
"""

import asyncio
import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_ui_test_update import UiTestUpdate, UiTestUpdateStore
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.ui_test_plan_run import run_ui_test_plan_row
from drive_scripts import drive_record, plant_drive_scripts
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "user_review_ui_test_plan.graph.json"
_WRITER: Final = "ui_tests_writer"
_TASK_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_FILES: Final = "state/ui_test_plans/feat_x/"
_TEST_1: Final = f"{_FILES}test_1.md"
_TEST_2: Final = f"{_FILES}test_2.md"
_PAIRS: Final = "state/clarifications/feat_x"
_RECORD: Final = "state/.flow_walker_state/terminal_runs/feat_x.json"
_IGNORED: Final = (
    "bin/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/STOP\nstate/PAUSE*\n"
)
_PROMPT: Final = (
    "Augment the UI-test plan. Branch: feat_x. Additional input: user-review fix plan "
    "state/user_reviews/feat_x_fix_plan.md (+ its finding_<K>.md files under "
    "state/user_reviews/feat_x_fix_plan/). Index: state/ui_test_plans/feat_x_ui_test_plan.md. "
    "Per-test files: state/ui_test_plans/feat_x/."
)
_PLANT: Final = "chore: Plant"
_MINE: Final = "chore: Mine"
_UPDATE: Final = "chore: Add UI-test plan for feat_x"
_TICK: Final = "chore: Flow progress RU for feat_x"
_ASKED: Final = (
    "# The UI-test plan's writer would discard your uncommitted changes\n"
    "\n"
    "Raised by: user_review_ui_test_plan commit_update (script-driven planning)\n"
    "\n"
    "UI-test plan update: user-review round 1\n"
    "\n"
    "The UI-test plan's writer starts from the last commit, and that would discard your "
    "uncommitted changes in these files:\n"
    "\n"
    "- `{path}`\n"
    "\n"
    "No writer was started, and the files are as you left them.\n"
    "\n"
    "## Q1 — Are your changes in these files committed?\n"
    "\n"
    "Commit them, then answer. A file that no commit holds yet can be moved away instead. The next "
    "run looks at the files again before it starts the writer, and does not hand your answer to "
    "it.\n"
)


def _screened(rel: str, text: str) -> str:
    return f"  - screened: {rel} sha256={hashlib.sha256(text.encode()).hexdigest()}\n"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Round:
    """A main checkout on `feat_x` whose round 1 has its fixes done and, with `planned`, a committed
    UI-test plan. Each call builds a new drive, as a process would, archives the pairs it used, and
    forgets the hand-out once the walk ended, as the command does."""

    def __init__(self, home: Path, *, planned: bool = True) -> None:
        self._home = home
        self.root = home / "repo"
        self.records = home / "records"
        self.said: list[str] = []
        plant_drive_scripts(self.root / "bin", self.records, branch="feat_x")
        shutil.copytree(_SCRIPTS / "lib", self.root / "bin" / "lib")
        self._wrapper = self.root / "bin" / "commit-on-branch.sh"
        self.commits_work()
        git(self.root, "init", "-q", "-b", "feat_x")
        git(self.root, "config", "user.name", "r")
        git(self.root, "config", "user.email", "r@r")
        config = {"defaultBranch": "main", "stateDir": "state", "scriptsDir": "bin", "layers": []}
        texts = {
            ".gitignore": _IGNORED,
            "devscene.config.json": json.dumps(config),
            _TASK_PROMPT: "# Task\n",
            _REVIEW: "1. The button\n",
            _LEDGER: (
                "# Flow progress — feat_x   (engine: user_review, round 1)\n\n"
                + _screened(_TASK_PROMPT, "# Task\n")
                + _screened(_REVIEW, "1. The button\n")
                + "- [x] R3. Fixes\n- [ ] RU. UI-test plan\n- [ ] R4. UI tests\n"
            ),
        }
        if planned:
            texts |= {_INDEX: "index\n", _TEST_1: "one\n"}
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], _PLANT)
        self.drive = self._new_drive()

    # --- the checkout -----------------------------------------------------------------------------

    def commits_work(self) -> None:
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

    def head(self, rel: str) -> str:
        return git(self.root, "show", f"HEAD:{rel}")

    def ticked(self) -> bool:
        return "- [x] RU. UI-test plan\n" in self.head(_LEDGER)

    def subjects(self) -> list[str]:
        """Every commit's subject after the planted one, the first made first."""
        subjects = git(self.root, "log", "--reverse", "--format=%s").splitlines()
        assert subjects[0] == _PLANT
        return subjects[1:]

    def pushes(self) -> int:
        return len([line for line in drive_record(self.records) if line.startswith("push-branch")])

    def status(self) -> list[str]:
        return git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()

    def started_update(self) -> UiTestUpdate | None:
        return UiTestUpdateStore(self.root, "state", "feat_x").read()

    # --- the session and the user -----------------------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.root, "state", "feat_x", narrate=self.said.append)

    def call(self, *, round_number: int | None = 1) -> RowOutcome | str:
        """The outcome, or the prompt of the writer that goes out."""
        self.drive = self._new_drive()
        self.said.clear()
        request = RowRequest(
            branch="feat_x",
            worktree=self.root,
            main_repo=self.root,
            state_dir="state",
            graph=load_graph_file(_GRAPH),
            log_path=self._home / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.drive.narrate,
            environ={"PATH": os.environ.get("PATH", "")},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self._home / "scratch",
            terminal=self.drive,
        )
        try:
            outcome = asyncio.run(
                run_ui_test_plan_row(request, worked_in_this_drive=False, round_number=round_number)
            )
        except AgentsNeeded:
            self._archive(self.drive.consumed())
            [agent] = self.drive.pending()
            assert (agent.node, agent.agent) == (_WRITER, "ui-tests-plan-writer")
            return agent.prompt
        except PromptEdited:
            self._archive(self.drive.consumed())
            self._forget()
            raise
        self._archive(outcome.consumed)
        self._forget()
        return outcome

    def _forget(self) -> None:
        TerminalRecordStore(self.root, "state", "feat_x").clear()

    def _archive(self, used: tuple[int, ...]) -> None:
        folder = self.root / _PAIRS
        for number in used:
            (folder / "answered").mkdir(exist_ok=True)
            for name in (f"question_{number}.md", f"answer_{number}.md"):
                (folder / name).rename(folder / "answered" / name)

    def ends(self, kind: StopKind, consumed: tuple[int, ...] = ()) -> None:
        outcome = self.call()
        assert outcome == RowOutcome(kind, consumed), (outcome, self.said)

    def question(self, number: int) -> str:
        return self.read(f"{_PAIRS}/question_{number}.md")

    def questions(self) -> list[str]:
        """The questions no caller archived yet."""
        return sorted(path.name for path in (self.root / _PAIRS).glob("question_*.md"))

    def answers(self, number: int, text: str = "Done.\n") -> None:
        self.write(f"{_PAIRS}/answer_{number}.md", text)

    def commits_mine(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], _MINE)

    # --- the writer -------------------------------------------------------------------------------

    def replies(self, text: str) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{_WRITER}.md", text)

    def returns(self, **document: object) -> None:
        self.replies(return_block(document))

    def updates(self, **changed: str) -> None:
        """The writer finishes after writing `index` and `test_2`, each when given."""
        for name, rel in (("index", _INDEX), ("test_2", _TEST_2)):
            if name in changed:
                self.write(rel, changed[name])
        self.returns(
            outcome="returned", ui_test_index=_INDEX, ui_test_files_dir=_FILES, tests_count=2
        )

    def parked_at_a_refused_commit(self) -> None:
        assert self.call() == _PROMPT
        self.updates(index="updated\n", test_2="two\n")
        self.commits_are_refused()
        self.ends("park")
        assert "Raised by: user_review_ui_test_plan commit_update (" in self.question(1)
        assert self.subjects() == []
        self.commits_work()


@pytest.fixture
def run(tmp_path: Path) -> _Round:
    return _Round(tmp_path)


# --- the writer's return --------------------------------------------------------------------------


def test_a_changed_plan_is_one_pushed_commit_with_ru_ticked(run: _Round) -> None:
    assert run.call() == _PROMPT
    held = json.loads(run.read(_RECORD))
    assert (held["flow"], held["row_state"], held["checklist"]) == (
        "user_review_ui_test_plan",
        {},
        None,
    )
    assert (run.subjects(), run.pushes()) == ([], 0)

    run.updates(index="updated\n", test_2="two\n")
    run.ends("handed_off")
    assert run.subjects() == [_UPDATE]
    assert git(run.root, "show", "--format=", "--name-only", "HEAD").splitlines() == [
        _LEDGER,
        _TEST_2,
        _INDEX,
    ]
    assert (run.head(_INDEX), run.head(_TEST_2)) == ("updated\n", "two\n")
    assert run.ticked()
    assert run.pushes() == 1
    assert (run.status(), run.questions(), run.started_update()) == ([], [], None)
    assert run.read("state/.dispatch_counter") == "1\n"


def test_a_branch_with_no_plan_gets_its_first(tmp_path: Path) -> None:
    run = _Round(tmp_path, planned=False)
    assert run.call() == _PROMPT
    run.updates(index="first\n", test_2="two\n")
    run.ends("handed_off")
    assert run.subjects() == [_UPDATE]
    assert (run.head(_INDEX), run.head(_TEST_2)) == ("first\n", "two\n")
    assert run.ticked()


def test_a_writer_with_nothing_to_add_leaves_ru_ticked_alone(run: _Round) -> None:
    run.call()
    run.updates()
    run.ends("handed_off")
    assert run.subjects() == [_TICK]
    assert run.ticked()
    assert "QA: the UI-test plan needed no update" in run.said


def test_no_ui_leaves_ru_ticked_alone(run: _Round) -> None:
    run.call()
    run.returns(outcome="no_ui", reason="a library")
    run.ends("handed_off")
    assert run.subjects() == [_TICK]
    assert run.ticked()
    assert run.head(_INDEX) == "index\n"
    assert "the UI-test plan writer found no UI to test: a library" in run.said


@pytest.mark.parametrize("wrote", [True, False], ids=["wrote-first", "wrote-nothing"])
def test_a_writers_questions_are_asked_and_the_next_prompt_carries_the_answer(
    run: _Round, wrote: bool
) -> None:
    run.call()
    named: dict[str, object] = {}
    if wrote:
        run.write(_INDEX, "half\n")
        named = {"ui_test_index": _INDEX}
    run.returns(outcome="questions", questions=["Which screen?"], **named)
    run.ends("park")
    assert "Raised by: user_review_ui_test_plan ui_tests_writer (" in run.question(1)
    assert "## Q1 — Which screen?\n" in run.question(1)
    asked = [_UPDATE] if wrote else []
    assert run.subjects() == asked
    assert not run.ticked()

    run.answers(1, "The start screen.\n")
    prompt = run.call()
    assert isinstance(prompt, str)
    assert prompt.startswith(f"{_PROMPT}\n")
    assert "\nThe start screen.\n" in prompt
    # The answer is used up only once the update landed.
    assert run.questions() == ["question_1.md"]
    run.updates(index="updated\n")
    run.ends("handed_off", (1,))
    assert run.subjects() == [*asked, _UPDATE]
    assert run.ticked()


def test_a_blocker_is_asked_about_and_the_next_prompt_carries_the_answer(run: _Round) -> None:
    run.call()
    run.write(_INDEX, "half\n")
    run.returns(outcome="blocker", blocker="cannot read the fix plan")
    run.ends("park")
    assert "- blocker: cannot read the fix plan\n" in run.question(1)
    assert run.read(_INDEX) == "index\n"
    assert run.subjects() == []

    run.answers(1, "It is readable now.\n")
    prompt = run.call()
    assert isinstance(prompt, str)
    assert "\nIt is readable now.\n" in prompt
    run.updates(index="updated\n")
    run.ends("handed_off", (1,))


def test_an_unusable_return_is_tried_again_from_the_committed_plan_and_then_asked_about(
    run: _Round,
) -> None:
    assert run.call() == _PROMPT
    for _ in range(2):
        run.write(_INDEX, "half\n")
        run.write(_TEST_2, "half\n")
        run.replies("I could not finish.")
        assert run.call() == _PROMPT
        assert run.status() == []
    run.replies("I could not finish.")
    run.ends("park")
    assert "Raised by: user_review_ui_test_plan ui_tests_writer (" in run.question(1)
    assert run.subjects() == []


def test_a_refused_commit_is_made_again_with_no_writer(run: _Round) -> None:
    run.parked_at_a_refused_commit()
    run.ends("park")
    assert run.questions() == ["question_1.md"]

    run.answers(1)
    run.ends("handed_off", (1,))
    assert run.subjects() == [_UPDATE]
    assert (run.head(_INDEX), run.head(_TEST_2)) == ("updated\n", "two\n")
    assert run.ticked()


# --- the user's files -----------------------------------------------------------------------------


@pytest.mark.parametrize("rel", [_INDEX, _TEST_2], ids=["changed", "new"])
def test_a_plan_file_of_the_users_is_asked_about_before_the_writer_goes_out(
    run: _Round, tmp_path: Path, rel: str
) -> None:
    run.write(rel, "mine\n")
    run.ends("park")
    assert run.question(1) == _ASKED.format(path=rel)
    assert run.said == ["PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"]
    assert run.started_update() is None
    # Unanswered, nothing runs and nothing is asked again.
    run.ends("park")
    assert run.questions() == ["question_1.md"]

    # Answered with the change still there, the files are looked at again.
    run.answers(1)
    run.ends("park", (1,))
    assert run.question(2) == _ASKED.format(path=rel)
    assert run.read(rel) == "mine\n"
    assert (run.started_update(), run.subjects()) == (None, [])

    if rel == _INDEX:
        run.commits_mine(rel)
    else:
        (run.root / rel).rename(tmp_path / "moved.md")
    run.answers(2)
    # The answer is no ruling for the writer.
    assert run.call() == _PROMPT
    assert run.drive.consumed() == (2,)
    run.updates(index="mine\nupdated\n")
    run.ends("handed_off")
    assert run.head(_INDEX) == "mine\nupdated\n"


def test_a_plan_file_the_user_changes_after_a_refused_commit_is_asked_about(run: _Round) -> None:
    run.parked_at_a_refused_commit()
    left = run.started_update()
    assert left is not None
    assert left.written is not None
    assert sorted(left.written) == [_TEST_2, _INDEX]
    run.write(_INDEX, "updated\nmine\n")
    run.answers(1)
    run.ends("park", (1,))
    assert run.question(2) == _ASKED.format(path=_INDEX)
    assert (run.read(_INDEX), run.read(_TEST_2)) == ("updated\nmine\n", "two\n")
    assert run.started_update() == left
    assert run.subjects() == []

    run.commits_mine(_INDEX)
    run.answers(2)
    assert run.call() == _PROMPT
    # What the earlier writer left starts over; the user's commit stays.
    assert run.status() == []
    assert run.read(_INDEX) == "updated\nmine\n"
    run.updates(test_2="two again\n")
    run.ends("handed_off")
    assert run.subjects() == [_MINE, _UPDATE]


# --- the stops ------------------------------------------------------------------------------------


def test_a_stop_takes_the_return_and_the_next_run_commits_it_with_no_writer(run: _Round) -> None:
    run.call()
    run.updates(index="updated\n")
    run.write("state/STOP", "")
    run.ends("stop")
    assert run.subjects() == []
    assert run.read(_INDEX) == "updated\n"

    (run.root / "state/STOP").unlink()
    run.ends("handed_off")
    assert run.subjects() == [_UPDATE]
    assert run.head(_INDEX) == "updated\n"
    assert run.ticked()


def test_a_pause_waits_for_the_updates_commit(run: _Round) -> None:
    run.call()
    run.updates(index="updated\n")
    run.write("state/PAUSE", "")
    run.ends("handed_off")
    assert (run.root / "state/PAUSE").exists()
    assert run.subjects() == [_UPDATE]
    assert run.ticked()


def test_an_interrupted_writers_files_are_no_change_of_the_users(run: _Round) -> None:
    run.call()
    run.write(_INDEX, "half\n")
    # The user types the command again, which clears the hand-out.
    TerminalRecordStore(run.root, "state", "feat_x").clear()
    assert run.call() == _PROMPT
    assert (run.status(), run.subjects()) == ([], [])
    assert not (run.root / _PAIRS).exists()


# --- the input files ------------------------------------------------------------------------------


def test_an_edited_task_prompt_hands_no_writer_out_and_changes_no_file(run: _Round) -> None:
    run.write(_INDEX, "mine\n")
    run.ends("park")
    run.answers(1)
    run.write(_TASK_PROMPT, "# Task, edited\n")
    with pytest.raises(PromptEdited) as raised:
        run.call()
    assert str(raised.value) == f"the task prompt {_TASK_PROMPT} was not screened as it is now"
    assert (run.drive.pending(), run.drive.consumed()) == ((), (1,))
    assert run.read(_INDEX) == "mine\n"
    assert (run.started_update(), run.subjects()) == (None, [])
    assert not (run.root / _RECORD).exists()


def test_an_owed_return_is_taken_although_the_task_prompt_was_edited(run: _Round) -> None:
    run.call()
    run.updates(index="updated\n")
    run.write(_TASK_PROMPT, "# Task, edited\n")
    run.ends("handed_off")
    assert run.subjects() == [_UPDATE]


def test_a_newer_review_file_changes_neither_the_round_nor_the_prompt(run: _Round) -> None:
    run.write(_REVIEW_2, "1. The colour\n")
    assert run.call() == _PROMPT
    run.returns(outcome="blocker", blocker="cannot read the fix plan")
    run.ends("park")
    assert "\nUI-test plan update: user-review round 1\n" in run.question(1)
    run.answers(1, "It is readable now.\n")
    prompt = run.call()
    assert isinstance(prompt, str)
    assert prompt.startswith(f"{_PROMPT}\n")
    assert "\nIt is readable now.\n" in prompt
    run.updates(index="updated\n")
    run.ends("handed_off", (1,))
    assert run.subjects() == [_UPDATE]


def test_a_call_without_the_rounds_number_is_refused(run: _Round) -> None:
    with pytest.raises(ValueError) as raised:
        run.call(round_number=None)
    assert str(raised.value) == (
        "a UI-test plan update typed in a terminal needs its round's number"
    )
