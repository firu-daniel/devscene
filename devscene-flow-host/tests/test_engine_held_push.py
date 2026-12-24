"""The rule this file exists to enforce: on every engine `run_engine` checks for a held push when a
drive starts and after each row, and turns one, found by a check or raised by a row, into one stop:
the kill switch, STOP and PAUSE first, else a park whose `held` names every answered pair the drive
did not use. An unanswered held-push question parks again with nothing run and no push call, and
an answered one is consumed, with one push call whatever the run copy's ref says.

Every repository is planted under `tmp_path` with an `origin` ref, its push script a fake that logs
its call and prints a recorded line. The setup row and the row runners are fakes; each engine's
table is cut to rows that need no story index. Every expected value is a literal written from the
task plan's rules, never taken from the code under test.

Deliberately not covered:
- The question's text, and each push result's own answer: `test_held_push.py`'s.
- The real rows raising the error, and the check around the end-of-run step.
"""

import asyncio
import json
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host import engine_run
from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.phases import (
    DOCS_CATALOG_PHASE,
    OBSERVATIONS_PHASE,
    REVIEW_OBSERVATIONS_PHASE,
    REVIEW_STATISTICS_PHASE,
    SETUP_TABLES,
    STATISTICS_PHASE,
    Phase,
    table_graph_files,
)
from devscene_flow_host.host.push_points import HeldPushError, PushPointError
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.setup_run import SetupOutcome, SetupRequest
from drive_scripts import (
    drive_record,
    plant_drive_scripts,
    plant_run_branch,
    run_digest,
    set_push_stdout,
)
from round_fixtures import commit, git

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_CI: Final = ".github/workflows/ci.yml"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_QUESTIONS: Final = "state/clarifications/feat_x"
_HELD_PUSH: Final = "held-push (script-driven planning)"
_WRITER: Final = "task-plan-writer (script-driven planning)"
_HOLDING: Final = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    f"push-branch.sh: held workflow path: {_CI}\n"
)
_REFUSING: Final = (
    "push-branch.sh: refusing to push: the commits to send change a file under .github/workflows/\n"
)
_PARKED: Final = "[run-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_TASK_ENTRIES: Final = ("P0", "P1", "P2", "P3", "A", "G", "Ds", "Do", "Dc", "D")
_ROUND_ENTRIES: Final = (
    "R0",
    "R1",
    "R2",
    "R3",
    "RU",
    "R4",
    "RG",
    "R5d",
    "R5s",
    "R5o",
    "R5c",
    "R5",
)
_TABLES: Final[dict[str, tuple[Phase, ...]]] = {
    "task": (STATISTICS_PHASE, OBSERVATIONS_PHASE),
    "user_review": (REVIEW_STATISTICS_PHASE, REVIEW_OBSERVATIONS_PHASE),
    "docs": (DOCS_CATALOG_PHASE,),
}
_ENGINES: Final = ("task", "user_review", "docs")


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


def _nothing() -> None:
    return None


@dataclass
class _Drive:
    """One planted run. `in_row` runs inside each fake row before it ticks its entries, and the
    fakes answer `setup` and `row`. `ran` lists the flows run, the setup row's as `setup`."""

    engine: str
    root: Path
    scripts: Path
    setup: SetupOutcome = field(default_factory=lambda: SetupOutcome("passed"))
    row: StopKind = "handed_off"
    in_row: Callable[[], None] = _nothing
    ran: list[str] = field(default_factory=list)
    log: list[str] = field(default_factory=list)

    @property
    def flows(self) -> list[str]:
        return [phase.flow for phase in _TABLES[self.engine]]

    def run(self) -> EngineOutcome:
        return asyncio.run(run_engine(_request(self)))

    def commit_workflow(self) -> None:
        path = self.root / _CI
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("on: push\n", encoding="utf-8")
        commit(self.root, [path], "fixture: a workflow change")

    def land_by_hand(self) -> None:
        git(self.root, "update-ref", "refs/remotes/origin/feat_x", "HEAD")

    def question(self, n: int, raised_by: str, *, answered: bool) -> None:
        folder = self.root / _QUESTIONS
        folder.mkdir(parents=True, exist_ok=True)
        text = f"# A question\n\nRaised by: {raised_by}\n\n## Q1 — Which?\n"
        (folder / f"question_{n}.md").write_text(text, encoding="utf-8")
        if answered:
            (folder / f"answer_{n}.md").write_text("done\n", encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(path.name for path in (self.root / _QUESTIONS).glob("question_*.md"))

    def pushes(self) -> list[str]:
        return drive_record(self.scripts)

    def observed(self) -> str:
        path = self.root / "state" / "improvement_observations" / "feat_x.md"
        return path.read_text(encoding="utf-8")


def _plant(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str, *, finished: bool = False
) -> _Drive:
    """A run on `feat_x` whose every commit is on `origin`, its table's entries open unless
    `finished`, and a push script that holds."""
    root, scripts = tmp_path / "repo", tmp_path / "scripts"
    root.mkdir()
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": "state", "scriptsDir": "bin"}),
        encoding="utf-8",
    )
    plant_drive_scripts(root / "bin", scripts, branch="feat_x")
    set_push_stdout(scripts, _HOLDING)
    plant_run_branch(root, "feat_x")
    planted: dict[str, str] = {}
    if engine == "docs":
        planted[_CHECKLIST] = "- [x] A document\n"
    else:
        planted[_LEDGER] = _ledger(engine, finished=finished)
    if engine == "user_review":
        planted["state/user_reviews/feat_x_review.md"] = "1. An observation\n"
        planted["state/user_reviews/feat_x_fix_plan.md"] = (
            "# Fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n"
        )
    for rel, text in planted.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    commit(root, [root / rel for rel in planted], "fixture: the run's records")
    drive = _Drive(engine, root, scripts)
    drive.land_by_hand()
    _fake_rows(monkeypatch, drive)
    return drive


def _ledger(engine: str, *, finished: bool) -> str:
    table = _TABLES[engine]
    opened = () if finished else tuple(entry for phase in table for entry in phase.entries)
    entries = _TASK_ENTRIES if engine == "task" else _ROUND_ENTRIES
    title = "engine: task" if engine == "task" else "engine: user_review, round 1"
    digest = run_digest(_FLOWS, [phase.flow for phase in SETUP_TABLES[engine] + table])
    lines = [f"- [{' ' if entry in opened else 'x'}] {entry}. Entry {entry}" for entry in entries]
    return (
        f"# Flow progress — feat_x   ({title})\n\n"
        "## Run mode\n"
        "- phases: parity=false, qa=false, docs=false\n"
        "- remote-skipped: none\n"
        f"- graph-hash: {digest}\n\n"
        "## Entries\n" + "\n".join(lines) + "\n"
    )


def _fake_rows(monkeypatch: pytest.MonkeyPatch, drive: _Drive) -> None:
    async def setup(request: SetupRequest) -> SetupOutcome:
        drive.ran.append("setup")
        return drive.setup

    async def row(request: EngineRequest, phase: Phase, state_dir: str) -> engine_run._RowResult:
        drive.ran.append(phase.flow)
        drive.in_row()
        if drive.row == "handed_off" and phase.entries:
            ledger = drive.root / _LEDGER
            text = ledger.read_text(encoding="utf-8")
            for entry in phase.entries:
                text = text.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
            ledger.write_text(text, encoding="utf-8")
        return engine_run._RowResult(drive.row, ())

    monkeypatch.setattr(engine_run, "run_setup", setup)
    monkeypatch.setattr(engine_run, "_ROW_RUNNERS", dict.fromkeys(drive.flows, row))


def _request(drive: _Drive) -> EngineRequest:
    root = drive.root
    setup, table = SETUP_TABLES[drive.engine], _TABLES[drive.engine]
    observations = Observations()
    observations.bind(
        ObservationsTarget(
            repo_root=root,
            main_repo=root,
            state_dir="state",
            branch="feat_x",
            wrapper=root / "bin" / "commit-on-branch.sh",
            record=drive.scripts / "observations.json",
            home=None,
            now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
            log=lambda line: None,
        )
    )

    def narrator(prefix: str) -> Callable[[str], None]:
        return lambda line: drive.log.append(prefix + line)

    return EngineRequest(
        branch="feat_x",
        worktree=root,
        main_repo=root,
        plugin_dir=root,
        log_path=drive.scripts / "drive.log",
        formatter="true",
        plugin_dir_added=False,
        command=("false",),
        shared_args=(),
        environ={},
        venv=None,
        scratch=drive.scripts,
        observations=observations,
        engine=drive.engine,
        table=table,
        setup=setup,
        graphs={
            phase.flow: load_graph_file(_FLOWS / f"{phase.flow}.graph.json")
            for phase in setup + table
        },
        graph_files=table_graph_files(_FLOWS, setup + table),
        narrator=narrator,
    )


# --- The start check ---------------------------------------------------------------------------


@pytest.mark.parametrize("finished", [False, True], ids=["open", "finished"])
@pytest.mark.parametrize("engine", _ENGINES)
def test_a_push_held_at_the_start_parks_before_any_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str, finished: bool
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine, finished=finished)
    drive.commit_workflow()

    assert drive.run() == EngineOutcome("park")

    assert drive.ran == []
    assert drive.log == [_PARKED]
    assert drive.pushes() == [f"push-branch.sh --hold-workflows {drive.root}"]
    assert drive.questions() == ["question_1.md"]
    question = (drive.root / _QUESTIONS / "question_1.md").read_text(encoding="utf-8")
    assert f"\nRaised by: {_HELD_PUSH}\n" in question
    assert f"\n{_CI}\n" in question
    assert drive.observed().count("## A held push parked the run\n") == 1
    assert (
        "## A held push parked the run\n"
        "- **category:** flow-efficiency\n"
        f"- **evidence:** {_CI}\n" in drive.observed()
    )


@pytest.mark.parametrize("engine", _ENGINES)
def test_an_unanswered_held_push_question_stays_the_only_one_and_nothing_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.commit_workflow()
    drive.question(1, _WRITER, answered=True)
    drive.question(2, _HELD_PUSH, answered=False)

    assert drive.run() == EngineOutcome("park", held=(1,))

    assert (drive.ran, drive.pushes()) == ([], [])
    assert drive.questions() == ["question_1.md", "question_2.md"]
    assert drive.log == [
        "[run-drive] PARKED: feat_x — the park at held-push is still unanswered; no node ran"
    ]


@pytest.mark.parametrize("engine", _ENGINES)
def test_an_answer_is_consumed_once_the_push_is_through_and_the_drive_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.commit_workflow()
    drive.question(1, _HELD_PUSH, answered=True)
    drive.land_by_hand()
    set_push_stdout(drive.scripts, "push-branch.sh: pushed feat_x to origin\n")

    assert drive.run() == EngineOutcome("handed_off", consumed=(1,))

    assert drive.pushes() == [f"push-branch.sh --hold-workflows {drive.root}"]
    assert drive.ran == ["setup", *drive.flows]
    assert drive.questions() == ["question_1.md"]


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_push_landed_in_the_run_copy_that_the_script_still_holds_is_asked_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.commit_workflow()
    drive.question(1, _HELD_PUSH, answered=True)
    drive.land_by_hand()

    assert drive.run() == EngineOutcome("park", consumed=(1,))

    assert drive.pushes() == [f"push-branch.sh --hold-workflows {drive.root}"]
    assert drive.ran == []
    assert drive.questions() == ["question_1.md", "question_2.md"]


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_push_still_held_after_the_answer_is_asked_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.commit_workflow()
    drive.question(1, _HELD_PUSH, answered=True)

    assert drive.run() == EngineOutcome("park", consumed=(1,))

    assert drive.ran == []
    assert drive.questions() == ["question_1.md", "question_2.md"]


def test_another_open_question_skips_the_start_check_and_an_ordinary_park_never_holds_the_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    drive = _plant(tmp_path, monkeypatch, "user_review")
    drive.commit_workflow()
    drive.question(1, _HELD_PUSH, answered=True)
    drive.question(2, _WRITER, answered=False)
    drive.question(3, _WRITER, answered=True)
    drive.setup = SetupOutcome("park")

    assert drive.run() == EngineOutcome("park", held=(3,))

    assert (drive.ran, drive.pushes()) == (["setup"], [])
    assert drive.questions() == ["question_1.md", "question_2.md", "question_3.md"]


# --- The row checks ----------------------------------------------------------------------------


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_push_held_after_the_setup_row_parks_before_the_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)

    async def setup(request: SetupRequest) -> SetupOutcome:
        drive.ran.append("setup")
        drive.commit_workflow()
        return SetupOutcome("passed")

    monkeypatch.setattr(engine_run, "run_setup", setup)

    assert drive.run() == EngineOutcome("park")

    assert drive.ran == ["setup"]
    assert drive.questions() == ["question_1.md"]


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_push_held_after_a_row_parks_before_the_next_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.in_row = drive.commit_workflow

    assert drive.run() == EngineOutcome("park")

    assert drive.ran == ["setup", drive.flows[0]]
    assert drive.log[-1] == _PARKED
    assert drive.questions() == ["question_1.md"]


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_row_that_stopped_for_another_reason_is_returned_as_it_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.in_row, drive.row = drive.commit_workflow, "budget"

    assert drive.run() == EngineOutcome("budget")

    assert (drive.pushes(), drive.questions()) == ([], [])


# --- A row that raises -------------------------------------------------------------------------


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_row_raising_the_error_parks_and_holds_the_answers_the_drive_did_not_use(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.question(1, _WRITER, answered=True)
    drive.question(2, _WRITER, answered=True)
    drive.setup = SetupOutcome("passed", (2,))

    def raise_with_no_paths() -> None:
        drive.commit_workflow()
        raise HeldPushError

    drive.in_row = raise_with_no_paths

    assert drive.run() == EngineOutcome("park", consumed=(2,), held=(1,))

    assert drive.ran == ["setup", drive.flows[0]]
    question = (drive.root / _QUESTIONS / "question_3.md").read_text(encoding="utf-8")
    assert f"\n{_CI}\n" in question
    assert f"- **evidence:** {_CI}\n" in drive.observed()


@pytest.mark.parametrize(
    ("signals", "kind"),
    [
        (("AUTONOMOUS_STOP", "STOP", "PAUSE"), "kill_switch"),
        (("STOP", "PAUSE"), "stop"),
        (("PAUSE",), "pause"),
    ],
    ids=["kill-switch", "stop", "pause"],
)
@pytest.mark.parametrize("engine", _ENGINES)
def test_a_signal_wins_over_the_park_and_writes_no_question(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    engine: str,
    signals: tuple[str, ...],
    kind: StopKind,
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)

    def signal_then_raise() -> None:
        for name in signals:
            (drive.root / "state" / name).write_text("", encoding="utf-8")
        raise HeldPushError((_CI,))

    drive.in_row = signal_then_raise

    assert drive.run() == EngineOutcome(kind)

    assert drive.questions() == []
    assert "A held push parked the run" not in drive.observed()
    progress = drive.root / "state" / "PAUSE_PROGRESS.md"
    assert progress.exists() == (kind == "pause")
    if kind == "pause":
        assert drive.log[-1] == "[run-drive] PAUSED: feat_x — held push"
        assert progress.read_text(encoding="utf-8").endswith(
            "- phase: held push\n"
            "- next step: push the commits that change a workflow file by hand\n"
        )


# --- A GitHub job, and a run with nothing to hold ----------------------------------------------


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_refused_push_in_a_github_job_raises_and_writes_no_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    monkeypatch.setenv("HARNESS_JOB_MODE", "1")
    drive = _plant(tmp_path, monkeypatch, engine)
    drive.commit_workflow()
    set_push_stdout(drive.scripts, _REFUSING)

    with pytest.raises(PushPointError):
        drive.run()

    assert drive.pushes() == [f"push-branch.sh {drive.root}"]
    assert (drive.ran, drive.questions()) == ([], [])


@pytest.mark.parametrize("engine", _ENGINES)
def test_a_run_with_no_workflow_commit_makes_no_push_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    drive = _plant(tmp_path, monkeypatch, engine)
    source = drive.root / "app.py"
    source.write_text("x = 1\n", encoding="utf-8")
    commit(drive.root, [source], "fixture: an unpushed source change")

    assert drive.run() == EngineOutcome("handed_off")

    assert drive.ran == ["setup", *drive.flows]
    assert drive.pushes() == []
