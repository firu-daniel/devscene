"""The rule this file exists to enforce: in a user-review round typed in a terminal, no fix-planning
commit holds a file the user changed. `fix_plan_run_files` names what each commit stages and what
each agent of the round writes; `read_fix_plan_start` counts every change as the user's after a
headless run that had committed everything; and `GuardedFixPlanFunctions` refuses the four commits
over a file of the user's.

Each case plants a git repository under `tmp_path`, and the test itself plays the agents and the
user. Every walk is one the real `Walker` saved, parity on; the graph and `unit-commit-lib.sh` are
this checkout's, both read only. Every expected value is a literal written from the rules.

Deliberately not covered:
- The judgement itself and the record's shape: `test_run_files.py` and `test_planning_files.py`.
- Which files a restore puts back: `test_fix_plan_dispatch.py`.
"""

import asyncio
import json
import os
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    Call,
    Completed,
    DispatchNode,
    End,
    Failed,
    Interrupt,
    NodeResult,
    Stop,
    Walker,
    load_graph_file,
)

from devscene_flow_host.host.fix_plan_files import (
    GuardedFixPlanFunctions,
    fix_plan_run_files,
    read_fix_plan_start,
)
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.run_files import RunFiles, RunStart, users_files, vouch
from devscene_flow_host.host.walking import open_walker
from round_fixtures import commit, git, init_repo

_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_LESSONS: Final = "state/lessons.md"
_WRITER: Final = "fix_plan_writer"
_GATES: Final = ("business_parity_review", "architecture_review")
_KINDS: Final = ("lessons", "fix-plan-round", "fix-plan-round-partial", "fix-plan")


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Run:
    """One round's files. `other_note` and `other_review` are the other round's."""

    def __init__(self, root: Path, number: int) -> None:
        self.root = root
        self.number = number
        suffix = "" if number == 1 else "_2"
        reviews = "state/user_reviews/feat_x"
        self.review = f"{reviews}_review{suffix}.md"
        self.index = f"{reviews}_fix_plan{suffix}.md"
        self.finding = f"{reviews}_fix_plan{suffix}/finding_1.md"
        self.note = f"state/plan_revisions/feat_x/fix_plan_{number}_revision_0.md"
        self.answers = f"state/plan_revisions/feat_x/fix_plan_{number}_answers.md"
        self.other_note = f"state/plan_revisions/feat_x/fix_plan_{3 - number}_revision_0.md"
        parity = "state/business_parity_user_review_reviews/feat_x/user_review_"
        self.parity = f"{parity}{number}/review_0.md"
        self.other_review = f"{parity}{3 - number}/review_0.md"
        self.architecture = (
            f"state/architecture_user_review_reviews/feat_x/user_review_{number}/review_0.md"
        )
        init_repo(root)
        config = {"defaultBranch": "main", "stateDir": "state", "phases": {"parity": True}}
        self.write("devscene.config.json", json.dumps(config))
        self.commit("devscene.config.json")
        graph = load_graph_file(_SCRIPTS / "flows" / "user_review_fix_planning.graph.json")
        self.walker: Walker = open_walker(root, "feat_x", bind_review_round(graph, number))

    def write(self, *rels_and_text: str) -> None:
        *rels, text = rels_and_text
        for rel in rels:
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], "chore: Plant")

    def files(self) -> RunFiles:
        return fix_plan_run_files(self.walker.graph, self.root, "state", "feat_x", self.number)

    def start(self) -> RunStart:
        return read_fix_plan_start(self.walker, self.root, "state", "feat_x", self.number)

    def users(self, start: RunStart, kind: str, taken: tuple[str, ...] = ()) -> set[str]:
        return set(
            users_files(self.files(), self.root, "state", "feat_x", start, kind=kind, taken=taken)
        )

    def vouch(
        self, start: RunStart, out: tuple[str, ...] = (), taken: tuple[str, ...] = ()
    ) -> None:
        vouch(self.files(), self.root, "state", "feat_x", start, out=out, taken=taken)

    def handed_out(self, *out: str) -> None:
        """A first call that saves a walk and hands `out` out."""
        start = self.start()
        self.walker.start(_WRITER)
        self.vouch(start, out)


@pytest.fixture(params=[1, 2], ids=["round-1", "round-2"])
def run(tmp_path: Path, request: pytest.FixtureRequest) -> _Run:
    return _Run(tmp_path / "copy", request.param)


# --- the tables ---------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", _KINDS)
def test_the_commit_paths_are_the_commit_librarys_less_the_review_file(
    run: _Run, kind: str
) -> None:
    script = (
        'source "$1" && ucl_artifact "$2" state feat_x "$3" 0 && printf "%s\\n" "${UCL_PATHS[@]}"'
    )
    library = _SCRIPTS / "lib" / "unit-commit-lib.sh"
    listed = subprocess.run(
        ["bash", "-c", script, "bash", str(library), kind, str(run.number)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    if kind == "fix-plan":
        listed.remove(run.review)
    assert list(run.files().commit_paths[kind]) == listed


def test_the_files_name_the_four_kinds_and_every_dispatch_node(run: _Run) -> None:
    files = run.files()
    nodes = run.walker.graph.nodes.items()
    assert files.directory == "fix_plan_files"
    assert files.flow == "user_review_fix_planning"
    assert set(files.commit_paths) == set(_KINDS)
    assert set(files.node_paths) == {n for n, node in nodes if isinstance(node, DispatchNode)}


# --- the judgement ------------------------------------------------------------------------------


@pytest.mark.parametrize("taken", [False, True], ids=["out", "taken"])
@pytest.mark.parametrize("node", [_WRITER, *_GATES])
def test_a_nodes_files_are_the_runs_and_the_others_the_users(
    run: _Run, node: str, taken: bool
) -> None:
    run.handed_out(*(() if taken else (node,)))
    plan = {run.index, run.finding, run.note, run.answers}
    written = {
        _WRITER: {*plan, _LESSONS},
        "business_parity_review": {run.parity},
        "architecture_review": {run.architecture},
    }[node]
    in_round = {*plan, run.other_note, run.parity, run.architecture}
    run.write(*in_round, _LESSONS, run.other_review, run.review, "new\n")
    start = run.start()
    took = (node,) if taken else ()
    assert run.users(start, "lessons", took) == {_LESSONS} - written
    assert run.users(start, "fix-plan-round", took) == in_round - written
    assert run.users(start, "fix-plan-round-partial", took) == in_round - written
    assert run.users(start, "fix-plan", took) == {*in_round, run.other_review} - written


def test_a_line_in_the_lessons_is_the_users_while_only_the_gates_are_out(run: _Run) -> None:
    run.write(_LESSONS, "lessons\n")
    run.commit(_LESSONS)
    run.handed_out(_WRITER)
    run.write(_LESSONS, "lessons\nthe writer's\n")
    start = run.start()
    assert run.users(start, "lessons") == set()
    assert run.users(start, "lessons", (_WRITER,)) == set()
    run.commit(_LESSONS)
    run.vouch(start, _GATES, (_WRITER,))
    run.write(_LESSONS, "lessons\nthe writer's\nmine\n")
    assert run.users(run.start(), "lessons", _GATES) == {_LESSONS}


# --- after a headless run -----------------------------------------------------------------------


def _at_a_question(walker: Walker) -> None:
    walker.start(_WRITER)
    walker.next("questions")
    walker.next("committed")
    assert isinstance(walker.next("pushed"), Interrupt)


def _at_the_limit(walker: Walker) -> None:
    walker.start(_WRITER)
    for number in range(5):
        for outcome in ("returned", "committed", "committed", "pushed"):
            walker.next(outcome)
        walker.next("FAIL", node="business_parity_review", detail=f"p/review_{number}.md")
        step = walker.next("FAIL", node="architecture_review", detail=f"a/review_{number}.md")
        if number < 4:
            walker.next("committed")
            walker.next("pushed")
    assert isinstance(step, Stop) and step.reason == "cap"


def _at_the_end(walker: Walker) -> None:
    walker.start("commit_fix_plan")
    walker.next("committed")
    assert isinstance(walker.next("pushed"), End)


@pytest.mark.parametrize("stopped", [_at_a_question, _at_the_limit, _at_the_end])
@pytest.mark.parametrize("recorded", [False, True], ids=["no-record", "a-record"])
def test_after_a_headless_run_that_committed_everything_each_change_is_the_users(
    run: _Run, stopped: Callable[[Walker], None], recorded: bool
) -> None:
    if recorded:
        run.write(run.index, "mine\n")
        run.vouch(run.start(), (_WRITER,))
    stopped(run.walker)
    run.write(run.index, _LESSONS, "mine\n")
    start = run.start()
    assert start.situation == "unknown"
    assert run.users(start, "lessons") == {_LESSONS}
    assert run.users(start, "fix-plan-round") == {run.index}


def test_after_a_headless_run_killed_with_its_writer_out_only_the_recorded_files_are_the_users(
    run: _Run,
) -> None:
    run.write(_LESSONS, "mine\n")
    run.vouch(run.start())
    run.walker.start(_WRITER)
    run.write(run.index, run.finding, run.note, run.architecture, "the headless run's\n")
    start = run.start()
    assert start.situation == "other_route"
    assert run.users(start, "lessons") == {_LESSONS}
    assert run.users(start, "fix-plan") == set()


# --- the guard ----------------------------------------------------------------------------------


class _Inner:
    def __init__(self) -> None:
        self.ran: list[str] = []

    def provides(self, function: str) -> bool:
        return function == "push_branch"

    async def run(self, call: Call) -> NodeResult:
        self.ran.append(call.function)
        return Completed("done")


class _Edited(Exception):
    pass


def _guarded(
    run: _Run,
    inner: _Inner,
    *,
    taken: tuple[str, ...] = (),
    before_final_commit: Callable[[], None] = lambda: None,
) -> GuardedFixPlanFunctions:
    return GuardedFixPlanFunctions(
        inner,
        run.start(),
        graph=run.walker.graph,
        repo_root=run.root,
        main_repo=run.root.parent / "main",
        state_dir="state",
        branch="feat_x",
        review_round=run.number,
        home=None,
        taken=taken,
        before_final_commit=before_final_commit,
    )


def _answer(guarded: GuardedFixPlanFunctions, function: str) -> NodeResult:
    call = Call(node="x", function=function, args={}, counters={}, closed_round=(), passed=())
    return asyncio.run(guarded.run(call))


@pytest.mark.parametrize(
    ("function", "file"),
    [
        ("commit_lessons", "lessons"),
        ("commit_fix_plan_draft", "finding"),
        ("commit_fix_plan_round", "architecture"),
        ("commit_fix_plan", "other_review"),
    ],
)
def test_each_commit_does_not_run_over_the_users_file(run: _Run, function: str, file: str) -> None:
    rel = _LESSONS if file == "lessons" else getattr(run, file)
    inner = _Inner()
    guarded = _guarded(run, inner)
    assert _answer(guarded, function) == Completed("done")
    run.write(rel, "mine\n")
    assert _answer(guarded, function) == Failed(
        "agent",
        f"you have uncommitted changes in files this run would commit: {rel}. "
        "Commit them, then answer. A file that no commit holds yet can be moved away instead.",
    )
    assert inner.ran == [function]


def test_a_file_the_taken_writer_gained_since_the_start_is_the_runs(run: _Run) -> None:
    run.handed_out(_WRITER)
    inner = _Inner()
    guarded = _guarded(run, inner, taken=(_WRITER,))
    run.write(run.answers, "written when the return was taken\n")
    assert _answer(guarded, "commit_fix_plan_draft") == Completed("done")


def test_the_push_passes_through(run: _Run) -> None:
    run.write(run.index, _LESSONS, "mine\n")
    inner = _Inner()
    guarded = _guarded(run, inner)
    assert _answer(guarded, "push_branch") == Completed("done")
    assert inner.ran == ["push_branch"]
    assert guarded.provides("push_branch")
    assert not guarded.provides("commit_lessons")


def test_the_final_check_stands_before_the_final_commit_alone(run: _Run) -> None:
    def edited() -> None:
        raise _Edited

    inner = _Inner()
    guarded = _guarded(run, inner, before_final_commit=edited)
    others = ["commit_lessons", "commit_fix_plan_draft", "commit_fix_plan_round", "push_branch"]
    for function in others:
        assert _answer(guarded, function) == Completed("done")
    with pytest.raises(_Edited):
        _answer(guarded, "commit_fix_plan")
    assert inner.ran == others


def test_a_check_that_raises_is_a_failure_naming_the_cause(run: _Run) -> None:
    inner = _Inner()
    guarded = _guarded(run, inner)
    git(run.root, "update-ref", "-d", "HEAD")
    result = _answer(guarded, "commit_lessons")
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith(
        "the fix plan's files could not be checked for your changes: git "
    )
    assert str(run.root) not in result.reason
    assert inner.ran == []
