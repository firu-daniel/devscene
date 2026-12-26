"""The rule this file exists to enforce: `run_ui_test_plan_row` takes a round's UI-test plan update
from wherever an earlier drive left it to its end, a park or a pause. An unanswered park runs
nothing; a walk at the update's commit or its tick goes on there; everything else starts the writer
from the committed plan. No pause or time stop falls between the writer and its commit, and
`consumed` is only the answers the update has used up. A held push loses neither the update nor the
writer's questions.

Every writer session is `fake_planning_agent.py`. The commit wrapper is a fake that logs its
arguments, ticks the ledger and commits for real, since the row reads `HEAD`. Everything is planted
under `tmp_path`; the graph and the plugin are this checkout's, read only. Every expected value is a
literal written from the task plan, never taken from the code under test.

Deliberately not covered:
- What each park says: `tests/test_ui_test_plan_exits.py`.
- The prompt's block, and what a writer may leave: `tests/test_ui_test_plan_dispatch.py`.
- What each function commits: `tests/test_ui_test_plan_step.py`.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Dispatch, NodeResult, load_graph_file

from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_ui_test_update import UiTestUpdateStore, plan_changes
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.host.ui_test_plan_run import UiTestPlanBoundary, run_ui_test_plan_row
from devscene_flow_host.host.ui_test_plan_step import UiTestPlanFunctions
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from drive_scripts import drive_record, return_block
from fake_planning_agent import plant, read_calls
from round_fixtures import commit, git, init_repo

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _CHECKOUT / "cli/templates/scripts/flows/user_review_ui_test_plan.graph.json"
_FLOW: Final = "user_review_ui_test_plan"
_WRITER: Final = "ui-tests-plan-writer"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_FILES: Final = "state/ui_test_plans/feat_x/"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"

_PLAN: Final[dict[str, object]] = {
    "return": {
        "outcome": "returned",
        "ui_test_index": _INDEX,
        "ui_test_files_dir": _FILES,
        "tests_count": 2,
    },
    "writes": {_INDEX: "updated\n", f"{_FILES}test_2.md": "two\n"},
}
_NO_UI: Final[dict[str, object]] = {"return": {"outcome": "no_ui", "reason": "a library"}}

_UPDATE_CALL: Final = "commit-on-branch.sh --artifact ui-test-plan --flip RU --push"
_QUESTIONS_CALL: Final = "commit-on-branch.sh --artifact ui-test-plan --push"
_TICK_CALL: Final = "commit-on-branch.sh --artifact ledger-flip --entry RU --push"


def _asks(question: str) -> dict[str, object]:
    return {"return": {"outcome": "questions", "questions": [question]}}


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Row:
    def __init__(self, tmp_path: Path, *, review: str | None = "feat_x_review.md") -> None:
        self.tmp_path = tmp_path
        self.root = tmp_path / "repo"
        self.records = tmp_path / "scripts"
        self.refusal = self.records / "refuse"
        self.narrated: list[str] = []
        self.records.mkdir(parents=True)
        init_repo(self.root)
        config = {"defaultBranch": "main", "stateDir": "state", "scriptsDir": "bin"}
        files = {
            "devscene.config.json": json.dumps(config),
            _LEDGER: "# Flow progress\n\n- [x] R3. Fixes\n- [ ] RU. UI tests\n",
            _INDEX: "index\n",
            f"{_FILES}test_1.md": "one\n",
        }
        if review is not None:
            files[f"state/user_reviews/{review}"] = "# Review\n"
        commit(self.root, [self.write(rel, body) for rel, body in files.items()], "start")
        wrapper = self.write(
            "bin/commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            f'if [ -e "{self.refusal}" ]; then echo "error: refused"; exit 1; fi\n'
            + return_block(_LEDGER, self.records)
            + 'git -C "$2" add -A -- state/ui_test_plans state/flow_progress\n'
            'git -C "$2" -c user.name=r -c user.email=r@r -c commit.gpgsign=false '
            "commit -q --allow-empty -m fake\n",
        )
        wrapper.chmod(0o755)

    def write(self, rel: str, body: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return path

    def question(
        self, n: int, node: str, *, flow: str = _FLOW, number: int = 1, folder: str = ""
    ) -> None:
        self.write(
            f"{_CLARIFICATIONS}/{folder}question_{n}.md",
            f"# Q\n\nRaised by: {flow} {node} (script-driven planning)\n\n"
            f"UI-test plan update: user-review round {number}\n\n## Q1 — Which?\n",
        )

    def answer(self, n: int, *, folder: str = "") -> None:
        self.write(f"{_CLARIFICATIONS}/{folder}answer_{n}.md", f"ruling {n}.\n")

    def archive(self, n: int) -> None:
        source = self.root / _CLARIFICATIONS
        (source / "answered").mkdir(exist_ok=True)
        for name in (f"question_{n}.md", f"answer_{n}.md"):
            (source / name).rename(source / "answered" / name)

    def questions(self) -> list[str]:
        folder = self.root / _CLARIFICATIONS
        return sorted(path.name for path in folder.glob("question_*.md"))

    def walk(self, *outcomes: str) -> None:
        """Saves the walk an earlier drive left after these outcomes."""
        walker = open_walker(self.root, "feat_x", bind_review_round(load_graph_file(_GRAPH), 1))
        walker.start()
        for outcome in outcomes:
            walker.next(outcome)

    def writer_left(self, text: str) -> None:
        """What a finished writer of an earlier drive leaves: its files, and their record."""
        self.write(_INDEX, text)
        written = plan_changes(self.root, "state", "feat_x")
        UiTestUpdateStore(self.root, "state", "feat_x").write(1, written)

    def run(
        self,
        *writer: dict[str, object],
        deadline: str | None = None,
        worked: bool = False,
    ) -> RowOutcome:
        """`writer` is the scripted writer sessions of this drive, in order."""
        for folder in ("agent", "scratch", "logs"):
            (self.tmp_path / folder).mkdir(exist_ok=True)
        agent = self.tmp_path / "agent"
        for cursor in agent.glob("*.cursor"):
            cursor.unlink()
        script = {"calls_log": str(agent / "calls.jsonl"), "returns": {_WRITER: list(writer)}}
        environ = {"PATH": os.environ.get("PATH", "")}
        if deadline is not None:
            environ["HARNESS_JOB_DEADLINE_EPOCH"] = deadline
        request = RowRequest(
            branch="feat_x",
            worktree=self.root,
            main_repo=self.root,
            state_dir="state",
            graph=load_graph_file(_GRAPH),
            log_path=self.tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.narrated.append,
            environ=environ,
            plugin_dir=_CHECKOUT / "plugin",
            plugin_dir_added=False,
            command=plant(agent, script),
            shared_args=(),
            venv=None,
            scratch=self.tmp_path / "scratch",
        )
        return asyncio.run(run_ui_test_plan_row(request, worked_in_this_drive=worked))

    def prompts(self) -> list[str]:
        """One per writer session, over every drive."""
        return [str(c["prompt"]) for c in read_calls(self.tmp_path / "agent" / "calls.jsonl")]

    def commits(self) -> list[str]:
        return drive_record(self.records)

    def head(self, rel: str) -> str:
        return git(self.root, "show", f"HEAD:{rel}")

    def ticked(self) -> bool:
        return "- [x] RU. UI tests" in self.head(_LEDGER)

    def counter(self) -> str:
        return (self.root / "state/.dispatch_counter").read_text(encoding="utf-8")


# --- The boundary --------------------------------------------------------------------------------


def test_only_the_writer_is_a_stopping_point_and_it_needs_its_two_calls() -> None:
    boundary = UiTestPlanBoundary()
    writer = Dispatch(
        node="ui_tests_writer",
        agent=_WRITER,
        prompt_variant=None,
        counters={},
        round_number=0,
        converging=None,
        closed_round=(),
        passed=(),
    )
    nodes = json.loads(_GRAPH.read_text(encoding="utf-8"))["nodes"]
    calls = [
        Call(node=name, function=n["function"], args={}, counters={}, closed_round=(), passed=())
        for name, n in nodes.items()
        if n["kind"] == "function"
    ]
    assert len(calls) == 3
    assert [boundary.seconds([call]) for call in calls] == [None, None, None]
    assert boundary.seconds([writer]) == 1080.0


# --- The starts ----------------------------------------------------------------------------------


def test_no_walk_starts_the_writer_and_lands_one_update(tmp_path: Path) -> None:
    row = _Row(tmp_path)

    assert row.run(_PLAN) == RowOutcome("handed_off")
    assert len(row.prompts()) == 1
    assert row.commits() == [_UPDATE_CALL]
    assert (row.head(_INDEX), row.head(f"{_FILES}test_2.md")) == ("updated\n", "two\n")
    assert row.ticked()
    assert row.counter() == "1\n"


def test_no_ui_ticks_the_entry_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path)

    assert row.run(_NO_UI) == RowOutcome("handed_off")
    assert row.commits() == [_TICK_CALL]
    assert row.head(_INDEX) == "index\n"
    assert row.ticked()


def test_no_review_file_is_a_record_error(tmp_path: Path) -> None:
    row = _Row(tmp_path, review=None)
    with pytest.raises(RecordError) as raised:
        row.run()
    assert str(raised.value) == "no user-review file exists for branch 'feat_x'"


def test_the_highest_round_is_the_one_updated(tmp_path: Path) -> None:
    row = _Row(tmp_path, review="feat_x_review_2.md")

    assert row.run(_PLAN).kind == "handed_off"
    assert "state/user_reviews/feat_x_fix_plan_2.md" in row.prompts()[0]


def test_a_walk_that_cannot_be_read_starts_the_writer(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    walk_state = walk_state_path(row.root, "state", "feat_x", _FLOW)
    row.write(walk_state.relative_to(row.root).as_posix(), "{")

    assert row.run(_PLAN).kind == "handed_off"
    assert len(row.prompts()) == 1
    lost = [line for line in row.narrated if line.startswith("walk: ")]
    assert len(lost) == 1
    assert lost[0].startswith("walk: the saved walk could not be read (")


@pytest.mark.parametrize(
    "outcomes",
    [
        (),
        ("blocker",),
        ("error",),
        ("questions",),
        ("questions", "committed"),
        ("questions", "error"),
    ],
)
def test_a_walk_before_the_updates_commit_starts_the_writer_over_the_committed_plan(
    tmp_path: Path, outcomes: tuple[str, ...]
) -> None:
    row = _Row(tmp_path)
    row.walk(*outcomes)
    row.write(f"{_FILES}test_9.md", "half-written\n")

    assert row.run(_PLAN).kind == "handed_off"
    assert len(row.prompts()) == 1
    assert row.commits() == [_UPDATE_CALL]
    assert not (row.root / f"{_FILES}test_9.md").exists()


def test_the_dispatch_counter_is_never_reset(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.write("state/.dispatch_counter", "7\n")

    row.run(_PLAN)
    assert row.counter() == "8\n"


# --- The walks that go on ------------------------------------------------------------------------


def test_a_walk_at_the_updates_commit_commits_without_a_writer(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.writer_left("left by the writer\n")
    row.walk("returned")

    assert row.run() == RowOutcome("handed_off")
    assert row.prompts() == []
    assert row.commits() == [_UPDATE_CALL]
    assert row.head(_INDEX) == "left by the writer\n"


def test_a_walk_at_the_tick_ticks_without_a_writer(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.walk("no_ui")

    assert row.run() == RowOutcome("handed_off")
    assert row.prompts() == []
    assert row.commits() == [_TICK_CALL]


@pytest.mark.parametrize(
    ("session", "node", "landed"),
    [(_PLAN, "commit_update", _UPDATE_CALL), (_NO_UI, "tick", _TICK_CALL)],
)
def test_a_failed_commit_parks_until_answered_and_then_runs_alone(
    tmp_path: Path, session: dict[str, object], node: str, landed: str
) -> None:
    row = _Row(tmp_path)
    row.refusal.touch()
    assert row.run(session) == RowOutcome("park")
    assert row.questions() == ["question_1.md"]
    row.refusal.unlink()

    assert row.run() == RowOutcome("park")
    assert row.narrated[-1] == (
        f"PARKED: feat_x — the park at {node} is still unanswered; no node ran"
    )
    assert (row.questions(), row.commits()) == (["question_1.md"], [])

    row.answer(1)
    assert row.run() == RowOutcome("handed_off", (1,))
    assert len(row.prompts()) == 1
    assert row.commits() == [landed]
    assert row.ticked()


def test_a_parked_commit_goes_on_though_its_answer_is_archived(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.writer_left("left by the writer\n")
    row.walk("returned", "error")
    row.question(1, "commit_update", folder="answered/")
    row.answer(1, folder="answered/")

    assert row.run() == RowOutcome("handed_off", ())
    assert row.prompts() == []
    assert row.commits() == [_UPDATE_CALL]


def test_a_walk_that_goes_on_keeps_its_redo_count(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.walk("returned", "redo", "returned")

    # No record of the writer: the second `redo`, which is the limit.
    assert row.run() == RowOutcome("park")
    assert row.prompts() == []
    assert row.questions() == ["question_1.md"]


# --- The open park -------------------------------------------------------------------------------


def test_an_open_park_runs_and_writes_nothing_and_uses_up_no_answer(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.question(1, "commit_questions")
    row.answer(1)
    row.question(2, "ui_tests_writer")
    row.question(3, "tick")
    row.question(4, "ui_tests_writer")

    assert row.run() == RowOutcome("park", ())
    assert row.narrated == [
        "PARKED: feat_x — the park at ui_tests_writer, tick is still unanswered; no node ran"
    ]
    assert (row.prompts(), row.commits()) == ([], [])
    assert not (row.root / "state/.dispatch_counter").exists()
    assert not walk_state_path(row.root, "state", "feat_x", _FLOW).exists()


def test_an_open_park_of_another_round_does_not_hold_this_one(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.question(1, "ui_tests_writer", number=2)

    assert row.run(_PLAN).kind == "handed_off"


# --- The answers ---------------------------------------------------------------------------------


def test_only_this_rounds_answers_to_the_writer_reach_it(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.question(1, "ui_tests_writer")
    row.question(2, "ui_tests_writer", number=2)
    row.question(3, "fix_plan_writer", flow="user_review_fix_planning")
    row.write(
        f"{_CLARIFICATIONS}/question_4.md",
        "# Q\n\nRaised by: Phase QA ui-tests-plan-writer\n\n"
        "UI-test plan update: user-review round 1\n\n## Q1 — Which?\n",
    )
    row.question(5, "commit_questions")
    for n in range(1, 6):
        row.answer(n)

    assert row.run(_PLAN) == RowOutcome("handed_off", (1, 5))
    prompt = row.prompts()[0]
    assert [n for n in range(1, 6) if f"ruling {n}." in prompt] == [1]


@pytest.mark.parametrize("archived", [False, True])
def test_a_second_round_of_questions_gives_the_writer_both_answers(
    tmp_path: Path, archived: bool
) -> None:
    row = _Row(tmp_path)
    assert row.run(_asks("Which screen?")) == RowOutcome("park")
    row.answer(1)
    assert row.run(_asks("Drop test 1?")) == RowOutcome("park", ())
    assert row.questions() == ["question_1.md", "question_2.md"]
    row.answer(2)
    if archived:
        row.archive(1)

    assert row.run(_PLAN) == RowOutcome("handed_off", (2,) if archived else (1, 2))
    prompts = row.prompts()
    assert [[n for n in (1, 2) if f"ruling {n}." in prompt] for prompt in prompts] == [
        [],
        [1],
        [1, 2],
    ]
    assert row.commits() == [_QUESTIONS_CALL, _QUESTIONS_CALL, _UPDATE_CALL]


def test_an_answer_is_kept_while_the_updates_commit_is_refused(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.question(1, "ui_tests_writer")
    row.answer(1)
    row.refusal.touch()

    assert row.run(_PLAN) == RowOutcome("park", ())

    row.refusal.unlink()
    row.answer(2)
    assert row.run() == RowOutcome("handed_off", (1, 2))
    assert len(row.prompts()) == 1


# --- The stops -----------------------------------------------------------------------------------


@pytest.mark.parametrize(("file", "kind"), [("AUTONOMOUS_STOP", "kill_switch"), ("STOP", "stop")])
def test_a_stop_starts_no_writer(tmp_path: Path, file: str, kind: str) -> None:
    row = _Row(tmp_path)
    row.write(f"state/{file}", "")

    assert row.run().kind == kind
    assert (row.prompts(), row.commits()) == ([], [])


def test_a_drive_that_starts_with_the_update_runs_it_whatever_the_time_left(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)

    assert row.run(_PLAN, deadline="1").kind == "handed_off"
    assert row.ticked()


def test_a_drive_that_has_worked_stops_before_a_writer_that_does_not_fit(tmp_path: Path) -> None:
    row = _Row(tmp_path)

    assert row.run(deadline="1", worked=True) == RowOutcome("budget")
    assert (row.prompts(), row.commits()) == ([], [])
    progress = (row.root / "state/PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert progress.endswith(
        "- phase: QA (UI-test plan)\n"
        "- next step: call ui_tests_writer; "
        "1080s needed, 0s left before HARNESS_JOB_DEADLINE_EPOCH\n"
    )

    assert row.run(_PLAN, deadline="1").kind == "handed_off"
    assert len(row.prompts()) == 1


def test_a_pause_while_the_writer_runs_waits_for_its_commit(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    paused = {**_PLAN, "writes": {_INDEX: "updated\n", "state/PAUSE": ""}}

    assert row.run(paused) == RowOutcome("handed_off")
    assert (row.root / "state/PAUSE").exists()
    assert row.head(_INDEX) == "updated\n"
    assert row.ticked()


# --- The held push -------------------------------------------------------------------------------


def _hold_pushes(row: _Row) -> None:
    wrapper = row.root / "bin/commit-on-branch.sh"
    text = wrapper.read_text(encoding="utf-8")
    assert text.count("pushed: no") == 1
    wrapper.write_text(text.replace("pushed: no", "pushed: held"), encoding="utf-8")


def test_a_held_push_of_the_update_leaves_the_row_finished(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _hold_pushes(row)

    assert row.run(_PLAN) == RowOutcome("handed_off")
    assert row.commits() == [_UPDATE_CALL]
    assert UiTestUpdateStore(row.root, "state", "feat_x").read() is None


def test_a_held_push_of_the_questions_commit_keeps_the_writers_questions(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _hold_pushes(row)

    assert row.run(_asks("Which screen?")) == RowOutcome("park")
    assert row.commits() == [_QUESTIONS_CALL]
    assert row.questions() == ["question_1.md"]
    question = (row.root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert "Which screen?" in question


# --- The plan edited under the update ------------------------------------------------------------


def _edit_before_commit(monkeypatch: pytest.MonkeyPatch, row: _Row, *, times: int) -> None:
    """Edits a plan file ahead of each of the first `times` runs of the update's commit."""
    left = [times]

    class Edited(UiTestPlanFunctions):
        async def run(self, call: Call) -> NodeResult:
            if call.function == "commit_ui_test_update" and left[0] > 0:
                left[0] -= 1
                row.write(_INDEX, "a person's edit\n")
            return await super().run(call)

    monkeypatch.setattr("devscene_flow_host.host.ui_test_plan_run.UiTestPlanFunctions", Edited)


@pytest.mark.parametrize("outcomes", [None, ("returned", "redo")])
def test_a_plan_edited_once_is_written_again_and_lands_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outcomes: tuple[str, ...] | None
) -> None:
    row = _Row(tmp_path)
    if outcomes is not None:
        # A start counts from 0 again: this walk's earlier `redo` is not the first of two.
        row.walk(*outcomes)
    _edit_before_commit(monkeypatch, row, times=1)

    assert row.run(_PLAN, _PLAN) == RowOutcome("handed_off")
    assert len(row.prompts()) == 2
    assert row.commits() == [_UPDATE_CALL]
    assert row.head(_INDEX) == "updated\n"


def test_a_plan_edited_every_time_is_one_question_until_it_is_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    row = _Row(tmp_path)
    _edit_before_commit(monkeypatch, row, times=2)

    assert row.run(_PLAN, _PLAN) == RowOutcome("park")
    assert len(row.prompts()) == 2
    assert row.commits() == []
    assert row.questions() == ["question_1.md"]

    assert row.run(_PLAN) == RowOutcome("park")
    assert len(row.prompts()) == 2
    assert row.questions() == ["question_1.md"]

    row.answer(1)
    assert row.run(_PLAN) == RowOutcome("handed_off", (1,))
    assert len(row.prompts()) == 3
    assert "ruling 1." not in row.prompts()[2]
    assert row.commits() == [_UPDATE_CALL]
