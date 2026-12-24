"""The rule this file exists to enforce: a changed UI-test plan and the `RU` tick go in one pushed
`ui-test-plan --flip RU` commit, made only while the plan is exactly what this round's writer left,
and an unchanged plan never gets that commit.
- `commit_ui_test_update` is `committed` with no commit once `RU` is resolved in `HEAD`, `redo` with
  its exact cause for a missing, unreadable or unfinished record and for a plan that differs from
  it, and `nothing` for a writer that changed nothing.
- `commit_ui_test_questions` commits without a flip, and `tick_ui_test_update` ticks `RU` alone.
- `committed` and `nothing` clear the record; every other result keeps it.
- `UI_TEST_PLAN_FUNCTIONS` binds exactly the shipped graph's functions.

The run copy is a real git repository under `tmp_path`. Only the main checkout, planted beside it,
carries a configuration and a commit wrapper: a bash script that logs its argv, prints a planted
return block and exits with a planted code per call, and commits nothing. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The real wrapper's `ui-test-plan` and `ledger-flip` kinds: its own suite's.
- The walk over the graph, its `redo` cap and its parks.
"""

import asyncio
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, FunctionNode, NodeResult, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_ui_test_update import UiTestUpdate, UiTestUpdateStore
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.ui_test_plan_step import UI_TEST_PLAN_FUNCTIONS, UiTestPlanFunctions
from round_fixtures import commit, init_repo

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_ui_test_plan.graph.json"
)
_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_TEST_1: Final = "state/ui_test_plans/feat_x/test_1.md"
_TEST_2: Final = "state/ui_test_plans/feat_x/test_2.md"
_TEST_3: Final = "state/ui_test_plans/feat_x/test_3.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_RECORD: Final = "state/.flow_walker_state/open_ui_test_update/feat_x.json"
# `git hash-object` of "new\n".
_NEW: Final = "100644 3e757656cf36eca53338e520d134963a44f793f8"
_WRITTEN: Final = {_INDEX: _NEW, _TEST_1: "absent", _TEST_3: _NEW}

_UPDATE: Final = "commit_ui_test_update"
_QUESTIONS: Final = "commit_ui_test_questions"
_TICK: Final = "tick_ui_test_update"
_NODES: Final = {_UPDATE: "commit_update", _QUESTIONS: "commit_questions", _TICK: "tick"}

_LOCKED: Final = (4, "error: a ref lock is held\n")
_REFUSED: Final = (1, "error: refused\n")
_NOTHING: Final = (3, "error: nothing to commit\n")
_UPDATED_LINE: Final = "QA: UI-test plan updated: 1234567 chore: Add UI-test plan for feat_x"
_TICKED_LINE: Final = "QA: ledger entry RU ticked: 1234567 chore: Flow progress RU for feat_x"
_NOTHING_LINE: Final = "QA: the UI-test plan needed no update"
_PUSH_OBSERVATION: Final = (
    "silent-failure",
    "A UI-test plan commit could not be pushed",
    "pushed: failed",
    "the landed commit stays unpushed until the next push",
)


def _ledger(mark: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"
        f"- [x] R3. Fixes\n- [{mark}] RU. UI tests\n"
    )


def _landed(
    subject: str, *, files: int = 4, flipped: str = "none", pushed: str = "yes"
) -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        f"subject: {subject}\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        f"ledger_flipped: {flipped}\n"
        f"pushed: {pushed}\n"
    )


def _plan_landed(*, flipped: str = "- [x] RU. UI tests", pushed: str = "yes") -> tuple[int, str]:
    return _landed("chore: Add UI-test plan for feat_x", flipped=flipped, pushed=pushed)


def _tick_landed(*, files: int = 1, pushed: str = "yes") -> tuple[int, str]:
    return _landed("chore: Flow progress RU for feat_x", files=files, pushed=pushed)


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Run:
    """Round 2's functions over a repository whose `HEAD` holds an index and two tests."""

    def __init__(
        self,
        tmp_path: Path,
        calls: Sequence[tuple[int, str]] = (),
        *,
        mark: str = " ",
        config: bool = True,
    ) -> None:
        """`calls` is one `(exit code, stdout)` per wrapper call, in order."""
        self.main = tmp_path / "main"
        self.root = tmp_path / "copy"
        self.lines: list[str] = []
        self.observations = _Observations()
        scripts = self.main / "tools"
        scripts.mkdir(parents=True)
        if config:
            (self.main / "devscene.config.json").write_text(
                json.dumps({"defaultBranch": "main", "stateDir": "state", "scriptsDir": "tools"}),
                encoding="utf-8",
            )
        for n, (code, stdout) in enumerate(calls, start=1):
            (scripts / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
            (scripts / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
        (scripts / "commit-on-branch.sh").write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
            'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
            'cat "$here/stdout_$n.txt"\n'
            'exit "$(cat "$here/code_$n.txt")"\n',
            encoding="utf-8",
        )
        init_repo(self.root)
        files = {_LEDGER: _ledger(mark), _INDEX: "index\n", _TEST_1: "one\n", _TEST_2: "two\n"}
        commit(self.root, [self.write(rel, text) for rel, text in files.items()], "one")
        self.store = UiTestUpdateStore(self.root, "state", "feat_x")
        self.functions = UiTestPlanFunctions(
            repo_root=self.root,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            review_round=2,
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
        )

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def change_plan(self) -> None:
        """The changes `_WRITTEN` records."""
        self.write(_INDEX, "new\n")
        (self.root / _TEST_1).unlink()
        self.write(_TEST_3, "new\n")

    def written(self, written: Mapping[str, str] | None) -> None:
        self.store.write(2, written)

    def run(self, function: str) -> NodeResult:
        call = Call(
            _NODES.get(function, "x"), function, MappingProxyType({}), MappingProxyType({}), (), ()
        )
        return asyncio.run(self.functions.run(call))

    def wrapper_calls(self) -> list[str]:
        log = self.main / "tools" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def update_call(self) -> str:
        return f"--repo {self.root} --artifact ui-test-plan --flip RU --push"

    @property
    def questions_call(self) -> str:
        return f"--repo {self.root} --artifact ui-test-plan --push"

    @property
    def tick_call(self) -> str:
        return f"--repo {self.root} --artifact ledger-flip --entry RU --push"


def _updated(tmp_path: Path, calls: Sequence[tuple[int, str]] = ()) -> _Run:
    run = _Run(tmp_path, calls)
    run.change_plan()
    run.written(_WRITTEN)
    return run


def _assert_redo(run: _Run, detail: str) -> None:
    before = run.root.joinpath(_RECORD).read_bytes() if (run.root / _RECORD).exists() else None
    assert run.run(_UPDATE) == Completed("redo", detail)
    after = run.root.joinpath(_RECORD).read_bytes() if (run.root / _RECORD).exists() else None
    assert after == before
    assert run.wrapper_calls() == []
    assert run.lines == []


# --- the table ----------------------------------------------------------------------------------


def test_the_table_binds_exactly_the_graphs_functions(tmp_path: Path) -> None:
    assert dict(UI_TEST_PLAN_FUNCTIONS) == {
        _UPDATE: "committed",
        _QUESTIONS: "committed",
        _TICK: "committed",
    }
    nodes = load_graph_file(_GRAPH).nodes
    named = {name: node.function for name, node in nodes.items() if isinstance(node, FunctionNode)}
    assert named == {"commit_update": _UPDATE, "commit_questions": _QUESTIONS, "tick": _TICK}
    functions = _Run(tmp_path).functions
    assert all(functions.provides(name) for name in (_UPDATE, _QUESTIONS, _TICK))
    assert not functions.provides("commit_statistics")


def test_an_unknown_function_is_a_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError) as raised:
        _Run(tmp_path).run("commit_statistics")
    assert str(raised.value) == "UiTestPlanFunctions provides no function 'commit_statistics'"


# --- commit_ui_test_update ----------------------------------------------------------------------


def test_a_changed_plan_the_tick_and_the_push_go_in_one_call(tmp_path: Path) -> None:
    run = _updated(tmp_path, [_plan_landed()])
    assert run.run(_UPDATE) == Completed("committed")
    assert run.wrapper_calls() == [run.update_call]
    assert run.lines == [_UPDATED_LINE]
    assert run.observations.added == []
    assert run.store.read() is None


def test_an_unchanged_plan_is_nothing_and_calls_no_wrapper(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written({})
    assert run.run(_UPDATE) == Completed("nothing")
    assert run.wrapper_calls() == []
    assert run.lines == [_NOTHING_LINE]
    assert run.store.read() is None


@pytest.mark.parametrize("mark", ["x", "-"])
def test_a_commit_that_landed_though_the_walk_did_not_move_on_is_not_made_again(
    tmp_path: Path, mark: str
) -> None:
    run = _Run(tmp_path, mark=mark)
    run.written(_WRITTEN)
    assert run.run(_UPDATE) == Completed("committed")
    assert run.wrapper_calls() == []
    assert run.store.read() is None


def test_a_tick_on_disk_alone_does_not_count_as_landed(tmp_path: Path) -> None:
    run = _updated(tmp_path, [_plan_landed(flipped="already-[x]: - [x] RU. UI tests")])
    run.write(_LEDGER, _ledger("x"))
    assert run.run(_UPDATE) == Completed("committed")
    assert run.wrapper_calls() == [run.update_call]


def test_no_record_is_redo(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change_plan()
    _assert_redo(run, "there is no record of what the writer left in round 2")


def test_a_record_of_another_round_is_redo(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change_plan()
    run.store.write(1, _WRITTEN)
    _assert_redo(run, "there is no record of what the writer left in round 2")


def test_a_record_that_cannot_be_read_is_redo_and_names_no_absolute_path(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change_plan()
    run.write(_RECORD, "{")
    _assert_redo(run, "the record of what the writer left cannot be read: not valid JSON")


def test_a_writer_that_never_finished_is_redo(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change_plan()
    run.written(None)
    _assert_redo(run, "the writer of round 2 never finished")


def test_a_plan_mixed_from_two_versions_is_redo_naming_the_files_that_differ(
    tmp_path: Path,
) -> None:
    run = _updated(tmp_path)
    run.write(_TEST_1, "one\n")
    run.write(_TEST_3, "older\n")
    _assert_redo(run, f"these plan files are not what the writer left: {_TEST_1}, {_TEST_3}")


def test_a_persons_edit_after_the_writer_returned_is_redo(tmp_path: Path) -> None:
    run = _updated(tmp_path)
    run.write(_TEST_2, "mine\n")
    _assert_redo(run, f"these plan files are not what the writer left: {_TEST_2}")


def test_an_edit_after_a_writer_that_changed_nothing_is_redo(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written({})
    run.write(_INDEX, "mine\n")
    _assert_redo(run, f"these plan files are not what the writer left: {_INDEX}")


def test_a_plan_back_at_head_is_redo_and_not_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written({_INDEX: _NEW})
    _assert_redo(run, f"these plan files are not what the writer left: {_INDEX}")


def test_a_path_that_would_break_the_line_is_flattened(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written({"a\nb\udcff.md": "absent"})
    _assert_redo(run, "these plan files are not what the writer left: a b?.md")


def test_an_edit_outside_the_plan_changes_nothing(tmp_path: Path) -> None:
    run = _updated(tmp_path, [_plan_landed()])
    run.write("src/app.py", "mine\n")
    assert run.run(_UPDATE) == Completed("committed")


def test_a_refused_update_keeps_the_record_and_runs_again_alone(tmp_path: Path) -> None:
    run = _updated(tmp_path, [_REFUSED, _plan_landed()])
    assert run.run(_UPDATE) == Failed(
        "agent", "commit-on-branch.sh --artifact ui-test-plan exited 1: refused"
    )
    assert run.lines == []
    assert run.store.read() == UiTestUpdate(round=2, written=_WRITTEN)
    assert run.run(_UPDATE) == Completed("committed")
    assert run.wrapper_calls() == [run.update_call] * 2
    assert run.store.read() is None


def test_a_ref_lock_is_an_infra_failure_not_retried_here(tmp_path: Path) -> None:
    run = _updated(tmp_path, [_LOCKED])
    assert run.run(_UPDATE) == Failed(
        "infra", "commit-on-branch.sh --artifact ui-test-plan exited 4: a ref lock is held"
    )
    assert run.wrapper_calls() == [run.update_call]
    assert run.store.read() == UiTestUpdate(round=2, written=_WRITTEN)


def test_an_update_without_its_tick_landed_wrong_and_keeps_the_record(tmp_path: Path) -> None:
    run = _updated(tmp_path, [_plan_landed(flipped="none")])
    assert run.run(_UPDATE) == Completed(
        "landed_wrong", "commit_sha: 1234567 — ledger_flipped: none, not RU"
    )
    assert run.lines == []
    assert run.store.read() == UiTestUpdate(round=2, written=_WRITTEN)


def test_an_unreadable_configuration_is_an_agent_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, config=False)
    run.change_plan()
    run.written(_WRITTEN)
    assert run.run(_UPDATE) == Failed("agent", f"no devscene.config.json at {run.main}")


# --- commit_ui_test_questions -------------------------------------------------------------------


def test_the_questions_changes_are_committed_without_the_tick(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_plan_landed(flipped="none")])
    run.change_plan()
    run.written(None)
    assert run.run(_QUESTIONS) == Completed("committed")
    assert run.wrapper_calls() == [run.questions_call]
    assert run.store.read() is None


def test_questions_with_nothing_to_commit_are_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_NOTHING])
    run.written(None)
    assert run.run(_QUESTIONS) == Completed("committed")
    assert run.wrapper_calls() == [run.questions_call]
    assert run.store.read() is None


def test_a_refused_questions_commit_keeps_the_record(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    run.change_plan()
    run.written(None)
    assert run.run(_QUESTIONS) == Failed(
        "agent", "commit-on-branch.sh --artifact ui-test-plan exited 1: refused"
    )
    assert run.store.read() == UiTestUpdate(round=2, written=None)


# --- tick_ui_test_update ------------------------------------------------------------------------


def test_the_tick_is_its_own_commit(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_landed()])
    assert run.run(_TICK) == Completed("committed")
    assert (run.root / _LEDGER).read_text(encoding="utf-8") == _ledger("x")
    assert run.wrapper_calls() == [run.tick_call]
    assert run.lines == [_TICKED_LINE]


def test_a_tick_that_landed_wrong_keeps_the_record(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_landed(files=0)])
    run.written({})
    assert run.run(_TICK) == Completed("landed_wrong", "commit_sha: 1234567 — files_committed: 0")
    assert run.store.read() == UiTestUpdate(round=2, written={})


# --- the push -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("function", "landed", "line"),
    [
        (_UPDATE, _plan_landed(pushed="failed"), [_UPDATED_LINE]),
        (_QUESTIONS, _plan_landed(flipped="none", pushed="failed"), []),
        (_TICK, _tick_landed(pushed="failed"), [_TICKED_LINE]),
    ],
)
def test_a_push_that_failed_is_reported_and_changes_no_outcome(
    tmp_path: Path, function: str, landed: tuple[int, str], line: list[str]
) -> None:
    run = _updated(tmp_path, [landed])
    assert run.run(function) == Completed("committed")
    assert run.lines == [*line, "QA: the push did not land: failed"]
    assert run.observations.added == [_PUSH_OBSERVATION]
