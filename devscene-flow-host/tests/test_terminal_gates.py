"""The rule this file exists to enforce: in the gates of a task run typed in a terminal no change of
the user's is overwritten, put back or committed, and what an interrupted plan or fix left goes into
no other commit:
- `prepare_gates` puts back and copies aside what an interrupted writer or reviewer left in the
  round's own plan files, all but the review folder, and all that an interrupted fix changed; a file
  of both, or one with a git filter, refuses once;
- a change of the user's in the round's plan files refuses `resolve_gate_round` and a failed
  `run_gate_round` for as long as it stands;
- the plan's commit and a fix's leave the user's files out and ask once about a file of both, the
  plan's only about its own files; a commit that landed, right or wrong, closes the unit, and one
  that was not made leaves it open;
- at `pick_entry` a tick no commit holds is taken back, any other change of the index refuses, and a
  fix whose commit found no work keeps its files;
- what a check raises is the call's failure and names no machine path.

Each checkout is a real git repository under `tmp_path` holding a copy of the real
`commit-on-branch.sh`, read only from this repository, and `fake_launcher`'s launcher. The test
plays the agents and the user. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- Whose a file is, case by case: `test_task_files.py`. The unit open at each node:
  `test_gate_units.py`.
- The functions behind the guard: `test_run_gates.py`, `test_entry_loop.py`.
- The walk: the row's own suite.
"""

import asyncio
import json
import os
import shutil
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

import fake_launcher
from devscene_flow_host.host.entry_loop import EntryLoopFunctions, UnitNotes
from devscene_flow_host.host.fix_loop import GateFixLoop, fix_answers, gate_fix_row
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.gate_units import gate_units
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates import RunGatesFunctions
from devscene_flow_host.host.task_files import TaskFiles
from devscene_flow_host.host.terminal_gates import GuardedGatesFunctions, prepare_gates
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from round_fixtures import commit, git

_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_GRAPH: Final = load_graph_file(_SCRIPTS / "flows" / "task_run_gates.graph.json")
_INDEX: Final = "state/test_fix_plans/feat_x_task_round_1.md"
_FINDING_1: Final = "state/test_fix_plans/feat_x_task_round_1/finding_1.md"
_FINDING_2: Final = "state/test_fix_plans/feat_x_task_round_1/finding_2.md"
_REVIEW_0: Final = "state/test_fix_plan_reviews/feat_x_task_round_1/review_0.md"
_REVIEW_1: Final = "state/test_fix_plan_reviews/feat_x_task_round_1/review_1.md"
_PLAN: Final = "the test fix plan of gate round 1"
_FIX: Final = "Finding 1 of gate round 1"
_FAIL: Final = "fail state/test_run_logs/feat_x/task_round_1.log"
_NOT_FIXABLE: Final = (
    "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n## Not fixable on this branch\n\n- a\n"
)


def _index_text(first: str = " ", second: str = " ") -> str:
    return (
        "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{first}] **Finding 1** — one _(layer: general)_\n"
        f"2. [{second}] **Finding 2** — two _(layer: general)_\n"
    )


def _plan_changed(paths: str) -> Failed:
    return Failed(
        "agent",
        "the agents of the test fix plan of gate round 1 write these files again, and they hold "
        f"changes of yours that no commit holds: {paths}. Commit them, or move away a file that no "
        "commit holds, then answer.",
    )


def _commit_shared(unit: str, paths: str) -> Failed:
    return Failed(
        "agent",
        f"the commit of {unit} takes these files whole, and they hold changes of yours too: "
        f"{paths}. Commit your own part or take it out, then answer. What the files hold when you "
        "answer goes into that commit.",
    )


def _undo_shared(unit: str, paths: str) -> str:
    return (
        f"{unit} is done again from the start, and its part cannot be taken out of these files, "
        f"which hold changes of yours too or go through a git filter: {paths}. Take that part out, "
        "then answer. What the files hold when you answer is taken as yours."
    )


async def _empty_process_table(_request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


class _FixLoop(GateFixLoop):
    """The loop with the call's notes and leave-out list, as the row builds it."""

    def __init__(self, root: Path, files: TaskFiles, notes: UnitNotes, said: list[str]) -> None:
        super().__init__(
            repo_root=root,
            main_repo=root,
            state_dir="state",
            branch="feat_x",
            observations=Observations(),
            narrate=said.append,
            answers=fix_answers((), _GRAPH, repo_root=root),
        )
        self._round_1 = EntryLoopFunctions(
            gate_fix_row(1),
            repo_root=root,
            state_dir="state",
            branch="feat_x",
            commit_wrapper=root / "scripts" / "commit-on-branch.sh",
            push_script=root / "scripts" / "push-branch.sh",
            observations=Observations(),
            narrate=said.append,
            notes=notes,
            leave_out=files.leave_out_file,
        )

    def functions(self, j: int) -> EntryLoopFunctions:
        assert j == 1
        return self._round_1


class _Gates:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.said: list[str] = []
        self.fails_every_round()
        shutil.copytree(_SCRIPTS / "lib", root / "scripts" / "lib")
        shutil.copy(_SCRIPTS / "commit-on-branch.sh", root / "scripts")
        git(root, "init", "-q", "-b", "feat_x")
        git(root, "config", "user.name", "r")
        git(root, "config", "user.email", "r@r")
        config = {
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": "scripts",
            "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
        }
        self.plants(
            {
                ".gitignore": (
                    "scripts/\nstate/.flow_walker_state/\nstate/clarifications/\n"
                    "state/scratch/\nstate/test_run_logs/\n"
                ),
                ".gitattributes": "*.big filter=lfs\n",
                "devscene.config.json": json.dumps(config),
                "a.txt": "a\n",
                "b.txt": "b\n",
            }
        )
        self.new_call()

    def fails_every_round(self) -> None:
        steps = [fake_launcher.pending(_FAIL)] * 3
        fake_launcher.plant_launcher(self.root, self.root, "state", "feat_x", steps)

    def new_call(self) -> None:
        """Another process. A unit whose agent was out has lost it."""
        self.said.clear()
        walker = open_walker(self.root, "feat_x", _GRAPH)
        units = gate_units(self.root, "state", "feat_x")
        self.files = TaskFiles(self.root, "state", "feat_x", walker, units, resumes=False)
        self.notes = notes = UnitNotes()
        inner = RunGatesFunctions(
            repo_root=self.root,
            main_repo=self.root,
            state_dir="state",
            branch="feat_x",
            narrate=self.said.append,
            environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
            observations=Observations(),
            read_process_table=_empty_process_table,
            fix_loop=_FixLoop(self.root, self.files, notes, self.said),
            leave_out=self.files.leave_out_file,
        )
        self.guard = GuardedGatesFunctions(
            inner,
            self.files,
            notes,
            repo_root=self.root,
            state_dir="state",
            branch="feat_x",
            clean=str,
            narrate=self.said.append,
        )

    def prepares(self) -> str | None:
        """A walk that starts afresh in another process."""
        self.new_call()
        return prepare_gates(
            self.files,
            repo_root=self.root,
            state_dir="state",
            branch="feat_x",
            clean=str,
            narrate=self.said.append,
        )

    def calls(self, node: str, function: str) -> NodeResult:
        call = Call(node, function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.guard.run(call))

    def resolves(self) -> NodeResult:
        return self.calls("resolve", "resolve_gate_round")

    def runs_gates(self) -> NodeResult:
        return self.calls("gates", "run_gate_round")

    def commits_plan(self) -> NodeResult:
        return self.calls("commit_plan", "commit_test_fix_plan")

    def picks(self) -> NodeResult:
        return self.calls("pick", "pick_entry")

    def commits_fix(self) -> NodeResult:
        return self.calls("commit", "commit_entry")

    def goes_out(self, unit: str) -> None:
        self.files.hand_out(unit)
        self.files.save()

    def agent(self, unit: str, changes: dict[str, str]) -> None:
        """An agent of the unit's goes out, makes the changes and returns."""
        self.goes_out(unit)
        self.writes(changes)
        self.files.returned()

    def writes(self, changes: dict[str, str]) -> None:
        for rel, text in changes.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def commits(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], "chore: Plant")

    def plants(self, texts: dict[str, str]) -> None:
        self.writes(texts)
        self.commits(*texts)

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def last_commit(self) -> list[str]:
        return git(self.root, "show", "--format=", "--name-only", "HEAD").splitlines()

    def status(self) -> list[str]:
        return git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()

    def copies(self) -> dict[str, str]:
        """Every file set aside, by its path in the checkout."""
        folder = self.root / "state/scratch/set-aside-feat_x"
        return {
            "/".join(path.relative_to(folder).parts[1:]): path.read_text(encoding="utf-8")
            for path in folder.rglob("*")
            if path.is_file()
        }


@pytest.fixture
def gates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Gates:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)
    return _Gates(tmp_path / "repo")


# --- before a walk starts -------------------------------------------------------------------------


def test_with_no_unit_open_nothing_is_put_back(gates: _Gates) -> None:
    gates.writes({"a.txt": "mine\n", _INDEX: _index_text()})
    assert gates.prepares() is None
    assert gates.status() == [" M a.txt", f"?? {_INDEX}"]
    assert gates.said == []


def test_an_interrupted_writer_is_put_back_and_the_source_files_stay(gates: _Gates) -> None:
    gates.writes({"a.txt": "mine\n"})
    gates.goes_out(_PLAN)
    # `b.txt` is the user's too: the plan's agents write no source file.
    gates.writes({_INDEX: _index_text(), _FINDING_1: "half\n", "b.txt": "mine too\n"})
    assert gates.prepares() is None
    assert gates.status() == [" M a.txt", " M b.txt"]
    assert (gates.read("a.txt"), gates.read("b.txt")) == ("mine\n", "mine too\n")
    assert gates.copies() == {_INDEX: _index_text(), _FINDING_1: "half\n"}
    [folder] = (gates.root / "state/scratch/set-aside-feat_x").iterdir()
    assert gates.said == [
        f"{_PLAN} is done again from the start: put back {_INDEX}, {_FINDING_1}; what they held is "
        f"kept in state/scratch/set-aside-feat_x/{folder.name}"
    ]
    assert gates.files.unit is None


def test_an_interrupted_reviewers_file_stays_and_no_leftover_finding_is_committed(
    gates: _Gates,
) -> None:
    gates.writes({"a.txt": "mine\n"})
    plan = {_INDEX: _index_text(), _FINDING_1: "first\n", _FINDING_2: "leftover\n"}
    gates.agent(_PLAN, plan)
    gates.goes_out(_PLAN)
    gates.writes({_REVIEW_0: "half\n"})
    assert gates.prepares() is None
    assert gates.copies() == plan
    assert gates.status() == [" M a.txt", f"?? {_REVIEW_0}"]
    # The kept review is the run's, so it holds nothing back.
    assert gates.resolves() == Completed("run")

    gates.agent(_PLAN, {_INDEX: _index_text(), _FINDING_1: "second\n"})
    gates.agent(_PLAN, {_REVIEW_1: "verdict: PASS\n"})
    assert gates.commits_plan() == Completed("committed")
    assert gates.last_commit() == [_REVIEW_0, _REVIEW_1, _INDEX, _FINDING_1]
    assert gates.status() == [" M a.txt"]
    assert gates.read("a.txt") == "mine\n"


def test_an_interrupted_fix_is_put_back_and_the_users_file_stays(gates: _Gates) -> None:
    gates.plants({_INDEX: _index_text()})
    gates.writes({"a.txt": "mine\n"})
    gates.goes_out(_FIX)
    gates.writes({"b.txt": "half\n", "new.txt": "half too\n"})
    assert gates.prepares() is None
    assert gates.status() == [" M a.txt"]
    assert gates.read("a.txt") == "mine\n"
    assert gates.copies() == {"b.txt": "half\n", "new.txt": "half too\n"}
    assert gates.files.unit is None


@pytest.mark.parametrize(
    ("rel", "before"), [("a.txt", {"a.txt": "mine\n"}), ("new.big", {})], ids=["shared", "filtered"]
)
def test_a_file_that_cannot_be_put_back_refuses_once(
    gates: _Gates, rel: str, before: dict[str, str]
) -> None:
    gates.plants({_INDEX: _index_text()})
    gates.writes(before)
    gates.goes_out(_FIX)
    gates.writes({rel: "both\n", "b.txt": "half\n"})
    assert gates.prepares() == _undo_shared(_FIX, rel)
    assert (gates.read("b.txt"), gates.copies()) == ("half\n", {})
    # The next process reads what the refused one saved.
    assert gates.prepares() is None
    assert gates.read(rel) == "both\n"
    assert gates.copies() == {"b.txt": "half\n"}


def test_a_plan_file_of_both_refuses_once_and_then_holds_the_round_back(gates: _Gates) -> None:
    gates.writes({_FINDING_1: "mine\n"})
    gates.goes_out(_PLAN)
    gates.writes({_FINDING_1: "both\n", _INDEX: _index_text()})
    assert gates.prepares() == _undo_shared(_PLAN, _FINDING_1)
    assert gates.prepares() is None
    assert gates.copies() == {_INDEX: _index_text()}
    assert gates.resolves() == _plan_changed(_FINDING_1)


# --- the user's files in the plan the writer writes again -----------------------------------------


def test_a_new_round_is_refused_until_the_users_file_is_moved(gates: _Gates) -> None:
    gates.writes({"a.txt": "mine\n", _FINDING_1: "mine\n", _INDEX: _index_text()})
    for _ in range(2):
        gates.new_call()
        assert gates.resolves() == _plan_changed(f"{_INDEX}, {_FINDING_1}")
        assert gates.said == []
    for rel in (_FINDING_1, _INDEX):
        (gates.root / rel).unlink()
    assert gates.resolves() == Completed("run")


def test_an_answered_round_is_refused_until_the_users_change_is_committed(gates: _Gates) -> None:
    gates.plants({_INDEX: _NOT_FIXABLE, _FINDING_1: "one\n"})
    folder = "state/clarifications/feat_x"
    gates.writes(
        {
            f"{folder}/question_1.md": f"Raised by: Phase G gates\n\n{_INDEX}\n",
            f"{folder}/answer_1.md": "Fix it.\n",
            _FINDING_1: "mine\n",
        }
    )
    assert gates.resolves() == _plan_changed(_FINDING_1)
    assert gates.resolves() == _plan_changed(_FINDING_1)
    gates.commits(_FINDING_1)
    assert gates.resolves() == Completed("answer")


def test_open_fixes_are_not_held_back_by_a_change_in_the_plan(gates: _Gates) -> None:
    gates.plants({_INDEX: _index_text(), _FINDING_1: "one\n"})
    gates.writes({_FINDING_1: "mine\n"})
    assert gates.resolves() == Completed("fix")


def test_a_failed_round_is_refused_until_the_users_file_is_moved(gates: _Gates) -> None:
    gates.writes({"a.txt": "mine\n", _FINDING_1: "mine\n"})
    assert gates.runs_gates() == _plan_changed(_FINDING_1)
    assert gates.runs_gates() == _plan_changed(_FINDING_1)
    assert gates.read(_FINDING_1) == "mine\n"
    (gates.root / _FINDING_1).unlink()
    assert gates.runs_gates() == Completed("failed")


# --- the plan's commit ----------------------------------------------------------------------------


def test_a_shared_plan_file_is_asked_about_once_at_the_plans_commit(gates: _Gates) -> None:
    gates.writes({"a.txt": "mine\n", "b.txt": "mine\n", _FINDING_1: "mine\n"})
    # `b.txt` holds changes of both and is not asked about: the plan's commit does not take it.
    changes = {_INDEX: _index_text(), _FINDING_1: "both\n", "b.txt": "both\n"}
    gates.agent(_PLAN, changes)
    assert gates.commits_plan() == _commit_shared(_PLAN, _FINDING_1)
    assert gates.files.unit == _PLAN
    gates.writes({_FINDING_1: "at the answer\n"})
    assert gates.commits_plan() == Completed("committed")
    assert gates.last_commit() == [_INDEX, _FINDING_1]
    assert git(gates.root, "show", f"HEAD:{_FINDING_1}") == "at the answer\n"
    assert gates.status() == [" M a.txt", " M b.txt"]
    assert gates.files.unit is None


def test_a_users_file_beside_the_plan_is_left_out_of_its_commit(gates: _Gates) -> None:
    gates.writes({_FINDING_2: "mine\n"})
    gates.agent(_PLAN, {_INDEX: _index_text(), _FINDING_1: "one\n"})
    assert gates.commits_plan() == Completed("committed")
    assert gates.last_commit() == [_INDEX, _FINDING_1]
    assert gates.status() == [f"?? {_FINDING_2}"]


def test_a_committed_plan_with_nothing_to_fix_closes_the_unit(gates: _Gates) -> None:
    gates.agent(_PLAN, {_INDEX: _NOT_FIXABLE})
    assert gates.commits_plan() == Completed("unfixable")
    assert gates.files.unit is None


@pytest.mark.parametrize(
    ("status", "detail", "unit"),
    [
        (0, "commit_sha: not reported — files_committed: not reported", None),
        (
            3,
            f"{_INDEX}: the wrapper reported nothing to commit, but the index is not committed",
            _PLAN,
        ),
    ],
    ids=["landed", "not made"],
)
def test_only_a_commit_that_was_made_closes_the_unit(
    gates: _Gates, status: int, detail: str, unit: str | None
) -> None:
    wrapper = gates.root / "scripts" / "commit-on-branch.sh"
    wrapper.write_text(f"#!/usr/bin/env bash\nexit {status}\n", encoding="utf-8")
    gates.agent(_PLAN, {_INDEX: _index_text()})
    assert gates.commits_plan() == Completed("landed_wrong", detail)
    assert gates.files.unit == unit


# --- the fixes ------------------------------------------------------------------------------------


def test_a_shared_file_is_asked_about_once_at_a_fixs_commit(gates: _Gates) -> None:
    gates.plants({_INDEX: _index_text()})
    gates.writes({"a.txt": "mine\n", "mine.txt": "mine\n"})
    assert gates.picks() == Completed("next")
    gates.agent(_FIX, {"a.txt": "both\n", "b.txt": "fixed\n"})
    assert gates.commits_fix() == _commit_shared(_FIX, "a.txt")
    assert gates.commits_fix() == Completed("committed")
    assert gates.last_commit() == ["a.txt", "b.txt", _INDEX]
    assert gates.read(_INDEX) == _index_text("x")
    assert gates.status() == ["?? mine.txt"]
    assert gates.files.unit is None


def test_a_change_of_the_index_other_than_a_tick_refuses_the_pick(gates: _Gates) -> None:
    gates.plants({_INDEX: _index_text()})
    gates.writes({_INDEX: _index_text() + "\nmine\n"})
    refused = Failed("agent", f"{_INDEX} has changes that no commit holds. Commit it, then answer.")
    assert gates.picks() == refused
    assert gates.picks() == refused
    gates.commits(_INDEX)
    assert gates.picks() == Completed("next")


def test_a_tick_no_commit_holds_is_taken_back_at_the_pick(gates: _Gates) -> None:
    gates.plants({_INDEX: _index_text()})
    gates.writes({_INDEX: _index_text("x")})
    assert gates.picks() == Completed("next")
    assert gates.read(_INDEX) == _index_text()


def test_a_fix_that_found_no_work_keeps_its_files_at_the_next_pick(gates: _Gates) -> None:
    gates.plants({_INDEX: _index_text(), _FINDING_1: "one\n"})
    assert gates.picks() == Completed("next")
    gates.agent(_FIX, {_FINDING_1: "one\n\nnoted\n"})
    # What the executor notes of an `implemented` return: the commit requires a work file.
    gates.notes.report_implemented()
    result = gates.commits_fix()
    assert isinstance(result, Completed), result
    assert result.outcome == "no_work"
    assert gates.picks() == Completed("next")
    assert gates.read(_FINDING_1) == "one\n\nnoted\n"
    assert gates.files.unit == _FIX
    # A second pick follows no commit, so the fix is done again from the start.
    assert gates.picks() == Completed("next")
    assert gates.read(_FINDING_1) == "one\n"
    assert gates.copies() == {_FINDING_1: "one\n\nnoted\n"}


# --- a check that raises --------------------------------------------------------------------------


class _NeverRun:
    def provides(self, function: str) -> bool:
        return True

    async def run(self, call: Call) -> NodeResult:
        raise AssertionError("the function ran")


@pytest.mark.parametrize(
    "function", ["resolve_gate_round", "commit_test_fix_plan", "pick_entry", "commit_entry"]
)
def test_a_check_that_raises_is_the_calls_failure(gates: _Gates, function: str) -> None:
    gates.plants({_INDEX: _index_text()})
    (gates.root / _INDEX).write_bytes(b"\xff")
    gates.guard = GuardedGatesFunctions(
        _NeverRun(),
        gates.files,
        UnitNotes(),
        repo_root=gates.root,
        state_dir="state",
        branch="feat_x",
        clean=machine_path_cleaner(worktree=str(gates.root), main_repo=str(gates.root), home=None),
        narrate=gates.said.append,
    )
    result = gates.calls("node", function)
    assert isinstance(result, Failed), result
    assert result.failure == "agent"
    assert result.reason.startswith("the files could not be checked for your changes: ")
    assert result.reason.endswith("not UTF-8 text")
    assert str(gates.root) not in result.reason


def test_a_check_that_raises_before_a_walk_is_a_refusal(gates: _Gates) -> None:
    elsewhere = gates.root.parent / "no-repository"
    elsewhere.mkdir()
    gates.plants({_INDEX: _index_text()})
    gates.agent(_FIX, {"b.txt": "half\n"})
    refusal = prepare_gates(
        gates.files,
        repo_root=elsewhere,
        state_dir="state",
        branch="feat_x",
        clean=machine_path_cleaner(worktree=str(elsewhere), main_repo=str(gates.root), home=None),
        narrate=gates.said.append,
    )
    assert refusal is not None
    assert refusal.startswith("the files could not be checked for your changes: git ")
    assert str(gates.root.parent) not in refusal
    assert gates.read("b.txt") == "half\n"
