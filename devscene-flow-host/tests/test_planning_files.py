"""The rule this file exists to enforce: in a task run typed in a terminal, no planning commit holds
a plan or review file the user changed. `users_planning_files` names such a file by the record and
the saved walk as they stood when the call began; `vouch` carries that judgement to the next call;
and `GuardedPlanningFunctions` refuses the three planning commits over it.

Each case plants a git repository under `tmp_path`, and the test itself plays the agents and the
user. The saved walk is planted as plain text, since only its digest counts. Every expected value is
a literal written from the rules; `unit-commit-lib.sh` and the planning graph are this checkout's,
both read only.

Deliberately not covered:
- An edit that cannot be told from the run's own: `host/planning_files.py` lists them.
- When the planning row reads the start, vouches and hands out: the row's.
"""

import asyncio
import json
import os
import subprocess
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, DispatchNode, Failed, NodeResult, load_graph_file

from devscene_flow_host.host import planning_files
from devscene_flow_host.host.planning_files import (
    PLANNING_COMMIT_PATHS,
    GuardedPlanningFunctions,
    PlanningFiles,
    PlanningFilesStore,
    PlanningStart,
    planning_files_path,
    read_planning_start,
    users_planning_files,
    vouch,
)
from round_fixtures import commit, git, init_repo

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_STORY: Final = "state/story_plans/feat_x_story_plan.md"
_TASK: Final = "state/task_plans/feat_x/task_1_plan.md"
_NOTE: Final = "state/plan_revisions/feat_x/task_plan_revision_1.md"
_PLAN_REVIEW: Final = "state/task_plan_reviews/feat_x/review_0.md"
_ARCH_REVIEW: Final = "state/architecture_reviews/feat_x/review_0.md"
_UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_UI_REVIEW: Final = "state/ui_test_plan_reviews/feat_x/review_0.md"
_WALK: Final = "state/.flow_walker_state/task_plan_writing/feat_x.json"
_RECORD: Final = "state/.flow_walker_state/planning_files/feat_x.json"
_GATES: Final = ("business_parity_review", "architecture_review", "plan_review")
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Run:
    def __init__(self, tmp_path: Path) -> None:
        self.root = tmp_path / "copy"
        init_repo(self.root)
        self.write("README.md", "read me\n")
        self.commit("README.md")

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], "chore: Plant")

    def start(self) -> PlanningStart:
        return read_planning_start(self.root, "state", "feat_x")

    def users(
        self, start: PlanningStart, kind: str = "plan-round", taken: tuple[str, ...] = ()
    ) -> tuple[str, ...]:
        return users_planning_files(self.root, "state", "feat_x", start, kind=kind, taken=taken)

    def vouch(
        self, start: PlanningStart, out: tuple[str, ...] = (), taken: tuple[str, ...] = ()
    ) -> None:
        vouch(self.root, "state", "feat_x", start, out=out, taken=taken)

    def record(self) -> PlanningFiles:
        record = PlanningFilesStore(self.root, "state", "feat_x").read()
        assert record is not None
        return record

    def handed_out(self, *out: str) -> None:
        """A first call, with nothing of the plan on disk, that hands `out` out."""
        start = self.start()
        self.write(_WALK, "walk 1")
        self.vouch(start, out)


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


# --- the tables ---------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", ["plan-round", "plan-round-partial", "task-plan", "ui-test-plan"])
def test_the_commit_paths_are_the_commit_librarys(kind: str) -> None:
    script = 'source "$1" && ucl_artifact "$2" state feat_x 1 && printf "%s\\n" "${UCL_PATHS[@]}"'
    library = _SCRIPTS / "lib" / "unit-commit-lib.sh"
    listed = subprocess.run(
        ["bash", "-c", script, "bash", str(library), kind],
        check=True,
        capture_output=True,
        text=True,
    )
    filled = [
        path.format(state_dir="state", branch="feat_x") for path in PLANNING_COMMIT_PATHS[kind]
    ]
    assert filled == listed.stdout.splitlines()


def test_the_commit_paths_name_the_four_kinds() -> None:
    assert set(PLANNING_COMMIT_PATHS) == {
        "plan-round",
        "plan-round-partial",
        "task-plan",
        "ui-test-plan",
    }


def test_every_dispatch_node_of_the_planning_graph_has_its_paths() -> None:
    graph = load_graph_file(_SCRIPTS / "flows" / "task_plan_writing.graph.json")
    nodes = {name: node for name, node in graph.nodes.items() if isinstance(node, DispatchNode)}
    assert set(planning_files._NODE_PATHS) == set(nodes)
    for name, node in nodes.items():
        if node.findings_folder is not None:
            assert planning_files._NODE_PATHS[name] == (node.findings_folder,)


# --- the three situations -----------------------------------------------------------------------


def test_a_record_of_the_saved_walk_is_recorded(run: _Run) -> None:
    run.handed_out("plan_writer")
    assert run.start() == PlanningStart("recorded", run.record())


def test_a_record_with_no_saved_walk_is_recorded(run: _Run) -> None:
    run.handed_out("plan_writer")
    (run.root / _WALK).unlink()
    run.write(_STORY, "the writer's\n")
    run.write(_PLAN_REVIEW, "mine\n")
    start = run.start()
    assert start == PlanningStart("recorded", run.record())
    assert run.users(start) == (_PLAN_REVIEW,)


def test_after_a_record_of_another_walk_only_the_recorded_users_files_stay_the_users(
    run: _Run,
) -> None:
    run.write(_STORY, "mine\n")
    run.handed_out()
    assert run.record().users == (_STORY,)
    run.write(_WALK, "walk 2, a headless run's")
    run.write(_TASK, "the headless run's\n")
    start = run.start()
    assert start.situation == "other_route"
    assert run.users(start) == (_STORY,)


def test_a_record_made_before_any_walk_is_another_routes_once_one_is_saved(run: _Run) -> None:
    run.vouch(run.start())
    assert run.record().walk is None
    assert run.start().situation == "recorded"
    run.write(_WALK, "walk 1")
    assert run.start().situation == "other_route"


@pytest.mark.parametrize("record", [None, "not json", "{}"], ids=["absent", "no-json", "no-keys"])
def test_with_a_saved_walk_and_no_readable_record_every_file_is_the_runs(
    run: _Run, record: str | None
) -> None:
    run.write(_WALK, "walk 1")
    run.write(_STORY, "the headless run's\n")
    if record is not None:
        run.write(_RECORD, record)
    start = run.start()
    assert start == PlanningStart("other_route", None)
    assert run.users(start) == ()


def test_with_neither_a_record_nor_a_walk_every_file_is_the_users(run: _Run) -> None:
    run.write(_STORY, "committed\n")
    run.commit(_STORY)
    run.write(_STORY, "mine\n")
    run.write(_TASK, "mine\n")
    start = run.start()
    assert start == PlanningStart("unknown", None)
    assert run.users(start) == (_STORY, _TASK)
    assert run.users(start, taken=("plan_writer",)) == (_STORY, _TASK)


# --- the judgement over a record ----------------------------------------------------------------


def test_a_recorded_digest_is_the_runs_until_the_file_changes(run: _Run) -> None:
    run.handed_out("plan_writer")
    run.write(_STORY, "abc")
    run.vouch(run.start(), _GATES, ("plan_writer",))
    assert dict(run.record().files) == {_STORY: _ABC_SHA}
    start = run.start()
    assert run.users(start) == ()
    run.write(_STORY, "abcd")
    assert run.users(start) == (_STORY,)


def test_an_out_nodes_files_are_the_runs(run: _Run) -> None:
    run.handed_out("plan_writer")
    for rel in (_STORY, _TASK, _NOTE, _ARCH_REVIEW):
        run.write(rel, "new\n")
    assert run.users(run.start()) == (_ARCH_REVIEW,)


def test_a_taken_nodes_files_are_the_runs(run: _Run) -> None:
    run.handed_out()
    run.write(_ARCH_REVIEW, "verdict: PASS\n")
    run.write(_PLAN_REVIEW, "verdict: PASS\n")
    start = run.start()
    assert run.users(start) == (_ARCH_REVIEW, _PLAN_REVIEW)
    assert run.users(start, taken=("architecture_review",)) == (_PLAN_REVIEW,)


def test_a_story_index_edited_while_only_the_gates_are_out_is_the_users(run: _Run) -> None:
    run.handed_out("plan_writer")
    run.write(_STORY, "the writer's\n")
    run.vouch(run.start(), _GATES, ("plan_writer",))
    run.write(_STORY, "the writer's, and mine\n")
    run.write(_PLAN_REVIEW, "verdict: PASS\n")
    assert run.users(run.start(), taken=_GATES) == (_STORY,)


@pytest.mark.parametrize("hand_written", [True, False])
def test_an_untracked_story_index_from_before_the_writer_stays_the_users(
    run: _Run, hand_written: bool
) -> None:
    if hand_written:
        run.write(_STORY, "mine\n")
    run.handed_out("plan_writer")
    run.write(_STORY, "the writer's\n")
    start = run.start()
    expected = (_STORY,) if hand_written else ()
    assert run.users(start, taken=("plan_writer",)) == expected
    run.vouch(start, _GATES, ("plan_writer",))
    assert run.record().users == expected
    assert run.users(run.start(), taken=_GATES) == expected
    run.commit(_STORY)
    after = run.start()
    assert run.users(after, taken=_GATES) == ()
    run.vouch(after)
    assert run.record().users == ()


def test_a_committed_file_moved_away_stays_the_users_until_it_is_committed(run: _Run) -> None:
    run.write(_STORY, "committed\n")
    run.commit(_STORY)
    run.handed_out("plan_writer")
    run.write(_STORY, "the writer's\n")
    run.vouch(run.start(), _GATES, ("plan_writer",))
    run.write(_STORY, "the writer's, and mine\n")
    run.vouch(run.start(), taken=_GATES)
    away = run.root / "my_story.md"
    (run.root / _STORY).rename(away)
    assert run.users(run.start()) == (_STORY,)
    away.rename(run.root / _STORY)
    run.commit(_STORY)
    assert run.users(run.start()) == ()


def test_a_deleted_file_is_judged_as_any_other(run: _Run) -> None:
    run.write(_TASK, "committed\n")
    run.write(_STORY, "committed\n")
    run.commit(_TASK, _STORY)
    run.handed_out("plan_writer")
    (run.root / _TASK).unlink()
    run.vouch(run.start(), _GATES, ("plan_writer",))
    assert dict(run.record().files) == {_TASK: "absent"}
    (run.root / _STORY).unlink()
    assert run.users(run.start(), taken=_GATES) == (_STORY,)


def test_a_link_in_place_of_a_file_is_judged_by_its_text(run: _Run) -> None:
    run.handed_out("plan_writer")
    (run.root / _STORY).parent.mkdir(parents=True)
    (run.root / _STORY).symlink_to("abc")
    run.vouch(run.start(), _GATES, ("plan_writer",))
    assert dict(run.record().files) == {_STORY: _ABC_SHA}


def test_a_file_stored_as_head_holds_it_is_nobodys_change(run: _Run) -> None:
    run.write(".gitattributes", "*.md text eol=crlf\n")
    run.write(_STORY, "a\n")
    run.commit(".gitattributes", _STORY)
    (run.root / _STORY).write_bytes(b"a\r\n")
    assert run.users(run.start()) == ()


def test_a_kind_names_only_the_files_its_commit_stages(run: _Run) -> None:
    other = "state/task_plans/feat_y/task_1_plan.md"
    for rel in (_STORY, _UI_INDEX, _UI_REVIEW, other, "src/a.py"):
        run.write(rel, "mine\n")
    start = run.start()
    assert run.users(start, "plan-round") == (_STORY,)
    assert run.users(start, "plan-round-partial") == (_STORY,)
    assert run.users(start, "task-plan") == (_STORY, _UI_REVIEW)
    assert run.users(start, "ui-test-plan") == (_UI_INDEX,)
    run.vouch(start)
    assert run.record().users == (_STORY, _UI_REVIEW, _UI_INDEX)


# --- the record ---------------------------------------------------------------------------------


def test_the_record_is_one_file_per_branch_with_the_stated_shape(run: _Run) -> None:
    run.write(_UI_INDEX, "mine\n")
    run.write(_WALK, "abc")
    start = PlanningStart("recorded", PlanningFiles({}, (), ("plan_writer",), None))
    run.write(_STORY, "abc")
    run.vouch(start, ("architecture_review", "plan_review"))
    assert json.loads((run.root / _RECORD).read_text(encoding="utf-8")) == {
        "version": 1,
        "files": {_STORY: _ABC_SHA},
        "users": [_UI_INDEX],
        "out": ["architecture_review", "plan_review"],
        "walk": _ABC_SHA,
    }


def test_a_branchs_slash_is_encoded_and_an_empty_branch_is_refused(tmp_path: Path) -> None:
    assert planning_files_path(tmp_path, "state", "feat/x") == (
        tmp_path / "state" / ".flow_walker_state" / "planning_files" / "feat%2Fx.json"
    )
    with pytest.raises(ValueError, match="a walk's branch is empty"):
        planning_files_path(tmp_path, "state", "")


@pytest.mark.parametrize(
    "text",
    [
        "\udcff",
        "[]",
        '{"version": 1, "files": {}, "users": [], "out": []}',
        '{"version": 2, "files": {}, "users": [], "out": [], "walk": null}',
        '{"version": true, "files": {}, "users": [], "out": [], "walk": null}',
        '{"version": 1, "files": [], "users": [], "out": [], "walk": null}',
        '{"version": 1, "files": {"a": 1}, "users": [], "out": [], "walk": null}',
        '{"version": 1, "files": {}, "users": "a", "out": [], "walk": null}',
        '{"version": 1, "files": {}, "users": [], "out": [1], "walk": null}',
        '{"version": 1, "files": {}, "users": [], "out": [], "walk": 1}',
    ],
)
def test_an_unreadable_record_is_none(run: _Run, text: str) -> None:
    path = run.root / _RECORD
    path.parent.mkdir(parents=True)
    path.write_bytes(text.encode("utf-8", errors="surrogateescape"))
    assert PlanningFilesStore(run.root, "state", "feat_x").read() is None


# --- the walk moves inside the call -------------------------------------------------------------


def test_a_recorded_start_still_judges_after_the_call_moved_the_walk(run: _Run) -> None:
    run.handed_out("plan_writer")
    run.write(_STORY, "the writer's\n")
    run.vouch(run.start(), _GATES, ("plan_writer",))
    start = run.start()
    run.write(_STORY, "the writer's, and mine\n")
    run.write(_WALK, "walk 2, this call's own")
    guarded, inner = _guarded(run, start, _GATES)
    assert _answer(guarded, "commit_plan_round") == _refused(_STORY)
    assert inner.ran == []
    run.vouch(start, taken=_GATES)
    assert run.record().users == (_STORY,)
    assert _answer(guarded, "commit_plan_round") == _refused(_STORY)
    assert run.start() == PlanningStart("recorded", run.record())


def test_an_unknown_start_still_judges_after_the_call_saved_a_walk(run: _Run) -> None:
    run.write(_STORY, "mine\n")
    start = run.start()
    run.write(_WALK, "walk 1, this call's own")
    assert run.users(start) == (_STORY,)
    run.vouch(start, ("plan_writer",))
    assert run.users(run.start(), taken=("plan_writer",)) == (_STORY,)


# --- the guard ----------------------------------------------------------------------------------


class _Inner:
    def __init__(self) -> None:
        self.ran: list[str] = []

    def provides(self, function: str) -> bool:
        return function == "push_branch"

    async def run(self, call: Call) -> NodeResult:
        self.ran.append(call.function)
        return Completed("done")


def _guarded(
    run: _Run, start: PlanningStart, taken: tuple[str, ...] = ()
) -> tuple[GuardedPlanningFunctions, _Inner]:
    inner = _Inner()
    guarded = GuardedPlanningFunctions(
        inner,
        start,
        repo_root=run.root,
        main_repo=run.root.parent / "main",
        state_dir="state",
        branch="feat_x",
        home=None,
        taken=taken,
    )
    return guarded, inner


def _answer(guarded: GuardedPlanningFunctions, function: str) -> NodeResult:
    call = Call(node="x", function=function, args={}, counters={}, closed_round=(), passed=())
    return asyncio.run(guarded.run(call))


def _refused(paths: str) -> Failed:
    return Failed(
        "agent",
        f"you have uncommitted changes in files this run would commit: {paths}. "
        "Commit them, then answer. A file that no commit holds yet can be moved away instead.",
    )


@pytest.mark.parametrize(
    ("function", "rels"),
    [
        ("commit_plan_round", (_STORY, _TASK)),
        ("commit_ui_test_plan", (_UI_INDEX,)),
        ("commit_task_plan", (_UI_REVIEW,)),
    ],
)
def test_each_planning_commit_does_not_run_over_the_users_file(
    run: _Run, function: str, rels: tuple[str, ...]
) -> None:
    guarded, inner = _guarded(run, run.start())
    assert _answer(guarded, function) == Completed("done")
    for rel in rels:
        run.write(rel, "mine\n")
    assert _answer(guarded, function) == _refused(", ".join(rels))
    assert inner.ran == [function]


@pytest.mark.parametrize("function", ["push_branch", "flip_ledger"])
def test_every_other_function_passes_through(run: _Run, function: str) -> None:
    run.write(_STORY, "mine\n")
    guarded, inner = _guarded(run, run.start())
    assert _answer(guarded, function) == Completed("done")
    assert inner.ran == [function]


def test_the_guard_provides_what_the_inner_host_provides(run: _Run) -> None:
    guarded, _ = _guarded(run, run.start())
    assert guarded.provides("push_branch")
    assert not guarded.provides("commit_plan_round")


def test_a_check_that_raises_is_a_failure_naming_the_cause(run: _Run) -> None:
    guarded, inner = _guarded(run, run.start())
    git(run.root, "update-ref", "-d", "HEAD")
    result = _answer(guarded, "commit_plan_round")
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith("the plan files could not be checked for your changes: git ")
    assert str(run.root) not in result.reason
    assert inner.ran == []
