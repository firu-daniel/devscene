"""The rule this file exists to enforce: `TestRoundFunctions` decides from the branch and the
round's record where the interactive tests stand, and each of its functions gives the same answer,
and leaves the same commits and files, when it runs again after its effect landed.
- A passed test's commit holds the UI-test index and that test's index, a failed round's the merged
  index and the files of its failed tests, and neither anything else.
- What the run did not write is refused, left out or moved to a copy, never committed.
- A round is `passed` only when each open test was blocked, and those tests stay open.
- For a user-review round the same functions count, name, tick and narrate that round's own, and
  keep its report, whatever test rounds and results the task run left.

The run copy is a git repository under `tmp_path`. The main checkout beside it carries a
configuration and a commit wrapper: a Python script that ticks, honours the leave-out list and makes
real commits as `commit-on-branch.sh` states them, or answers as planted. Every expected value is a
literal written from the task plan's rules and the graph, never taken from the output of the code
under test.

Deliberately not covered:
- How the dev server is started and stopped: `test_dev_server.py` and `test_dev_server_record.py`.
  `ensure_dev_server` is replaced here.
- `push_branch`: `test_planning_functions.py` has its mapping.
- The whole text of a merged index: `test_test_findings.py` has it.
"""

import asyncio
import hashlib
import json
import os
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, FunctionNode, NodeResult, load_graph_file

from devscene_flow_host.host import dev_server
from devscene_flow_host.host import dev_server_record as servers

# The modules, not their names: pytest would collect an imported `TestRoundFunctions` or
# `TestResult` as a test.
from devscene_flow_host.host import test_results as kept
from devscene_flow_host.host import test_round_functions as rounds
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.qa_scope import TASK_QA, QaScope, round_qa
from devscene_flow_host.host.round_test_report import RoundTestReport, RoundTestReportStore
from round_fixtures import commit, git, init_repo

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/task_interactive_tests.graph.json"
)
_PLAN: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_INDEX_1: Final = f"{_FOLDER}/qa_review_0_t1.md"
_INDEX_2: Final = f"{_FOLDER}/qa_review_0_t2.md"
_FINDING_2: Final = f"{_FOLDER}/finding_t2_1.md"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_PASSED_INDEX: Final = f"{_HEADING}\n\nNo findings.\n"
_FAILED_INDEX: Final = f"""{_HEADING}

1. [ ] **Finding 1** — Show the list. _(layer: ui)_

## Must Fix

### 1. The list is empty
→ [finding_t2_1.md](feat_x_qa_review/finding_t2_1.md)
"""
_MERGED_TEXT: Final = (
    "## Context\n\n**Branch:** `feat_x`. **Date:** 2026-03-04. "
    "Interactive-test round 1: 0 passed, 1 failed, 0 blocked.\n\n" + _FAILED_INDEX
)
_PASS_SUBJECT: Final = "chore: Mark UI test 1 passing for feat_x"
_FINDINGS_SUBJECT: Final = "chore: add code review for feat_x"
_LEDGER_SUBJECT: Final = "chore: Flow progress E for feat_x"

# `planted.json`, when there, is the `[exit status, stdout]` of every call, which then does nothing.
_WRAPPER: Final = """import json, pathlib, re, subprocess, sys
here = pathlib.Path(sys.argv[0]).parent
value = dict(zip(sys.argv[1::2], sys.argv[2::2]))
root = pathlib.Path(value["--repo"])
with open(here / "calls", "a") as calls:
    calls.write(" ".join(sys.argv[3:]) + "\\n")
planted = here / "planted.json"
if planted.exists():
    status, out = json.loads(planted.read_text())
    print(out)
    sys.exit(status)

def git(*args):
    argv = ["git", "-C", str(root), "-c", "user.name=r", "-c", "user.email=r@r", *args]
    return subprocess.run(argv, check=True, capture_output=True, text=True).stdout

plan, flipped = value.get("--plan"), "none"
if value.get("--unit") == "ui_test_pass":
    subject = f"chore: Mark UI test {value['--id']} passing for feat_x"
    paths = [plan, value["--extra"]]
    text = (root / plan).read_text()
    named = r"^[0-9]+\\. \\[[ x]\\] \\*\\*Test " + value["--id"] + r"\\*\\* .*$"
    entry = re.search(named, text, re.M)[0]
    flipped = entry.replace("[ ]", "[x]")
    (root / plan).write_text(text.replace(entry, flipped))
elif value.get("--unit") == "review_plan_file":
    subject = "chore: add code review for feat_x"
    folder = str(pathlib.PurePosixPath(plan).parent)
    listed = git("ls-files", "-z", "-m", "-d", "-o", "--exclude-standard", "--", folder)
    left = (root / value["--leave-out"]).read_text().split("\\0") if "--leave-out" in value else []
    paths = [path for path in listed.split("\\0") if path and path not in left]
else:
    subject = f"chore: Flow progress {value['--entry']} for feat_x"
    paths = ["state/flow_progress/feat_x_progress.md"]
if paths:
    git("add", "-A", "--", *paths)
if not paths or not git("diff", "--cached", "--name-only", "HEAD", "--", *paths):
    print("error: nothing to commit")
    sys.exit(3)
git("commit", "-q", "-m", subject, "--only", "--", *paths)
print("commit_sha: 1234567")
print("subject: " + subject)
print("files_committed: " + str(len(paths)))
print("plan_flipped: " + flipped)
print("ledger_flipped: none")
print("pushed: no")
"""


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[str] = []

    def add_once(self, category: str, problem: str, evidence: str, cost: str) -> bool:
        added = super().add_once(category, problem, evidence, cost)
        if added:
            self.added.append(f"{problem}: {evidence}")
        return added


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


async def _unreadable() -> None:
    return None


def _plan(marks: str) -> str:
    entries = (f"{n}. [{mark}] **Test {n}** — T{n}\n" for n, mark in enumerate(marks, start=1))
    return f"# UI tests\n\n{_HEADING}\n\n{''.join(entries)}"


class _Run:
    """A branch whose `HEAD` holds a plan of three open tests and a ledger with `E` open."""

    def __init__(self, tmp_path: Path, scope: QaScope = TASK_QA) -> None:
        self.root = tmp_path / "copy"
        self.tools = tmp_path / "main/tools"
        self.tools.mkdir(parents=True)
        config = {"defaultBranch": "main", "stateDir": "state", "scriptsDir": "tools"}
        (tmp_path / "main/devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
        (self.tools / "wrapper.py").write_text(_WRAPPER, encoding="utf-8")
        (self.tools / "commit-on-branch.sh").write_text(
            f"exec '{sys.executable}' '{self.tools}/wrapper.py' \"$@\"\n", encoding="utf-8"
        )
        self.lines: list[str] = []
        self.observations = _Observations()
        self.store = kept.RoundResultsStore(self.root, "state", "feat_x", scope.review_round)
        self.functions = rounds.TestRoundFunctions(
            repo_root=self.root,
            main_repo=tmp_path / "main",
            state_dir="state",
            branch="feat_x",
            plugin_dir=tmp_path / "plugin",
            environ={},
            halted=lambda: False,
            call_ends=lambda: False,
            observations=self.observations,
            clean=lambda text: text.replace(f"{self.root}/", ""),
            narrate=self.lines.append,
            today=lambda: date(2026, 3, 4),
            read_processes=_unreadable,
            scope=scope,
        )
        init_repo(self.root)
        self.landed(
            {
                ".gitignore": "/state/.flow_walker_state\n/state/scratch\n",
                "src/app.py": "old\n",
                _PLAN: _plan("   "),
                _LEDGER: "# Flow progress\n\n- [ ] E. QA testing passed\n- [ ] G. Run gates\n",
            }
        )

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def landed(self, files: dict[str, str]) -> None:
        commit(self.root, [self.write(rel, text) for rel, text in files.items()], "planted")

    def result(self, outcome: str, *rels: str, cause: str | None = None) -> kept.TestResult:
        files = {rel: hashlib.sha256((self.root / rel).read_bytes()).hexdigest() for rel in rels}
        return kept.TestResult(outcome, files, cause)

    def hold(self, results: dict[int, kept.TestResult], passed: tuple[int, ...] = ()) -> None:
        self.store.write(kept.RoundResults(1, results, passed, None))

    def test_1_passed(self) -> None:
        self.write(_INDEX_1, _PASSED_INDEX)
        self.hold({1: self.result("PASS", _INDEX_1)})

    def test_2_failed(self) -> None:
        self.write(_INDEX_2, _FAILED_INDEX)
        self.write(_FINDING_2, "the finding\n")
        self.hold({2: self.result("FAIL", _INDEX_2, _FINDING_2)})

    def run(self, function: str) -> NodeResult:
        call = Call("node", function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.functions.run(call))

    def answer_with(self, status: int, out: str) -> None:
        (self.tools / "planted.json").write_text(json.dumps([status, out]), encoding="utf-8")

    def wrapper_calls(self) -> list[str]:
        calls = self.tools / "calls"
        return calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []

    def commits(self) -> list[tuple[str, list[str]]]:
        """Subject and paths of each commit since the planted ones, oldest first."""
        found: list[tuple[str, list[str]]] = []
        for sha in git(self.root, "log", "--reverse", "--format=%H").split():
            shown = git(self.root, "show", "--format=%s", "--name-only", sha).split("\n")
            if shown[0] != "planted":
                found.append((shown[0], sorted(path for path in shown[1:] if path)))
        return found


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


def _twice(run: _Run, function: str) -> NodeResult:
    first = run.run(function)
    assert run.run(function) == first
    return first


def test_the_table_binds_the_graphs_functions_each_to_an_outcome_of_its_nodes() -> None:
    assert dict(rounds.TEST_ROUND_FUNCTIONS) == {
        "resolve_test_round": "run",
        "pick_test": "next",
        "start_dev_server": "ready",
        "commit_test_pass": "committed",
        "push_branch": "pushed",
        "conclude_test_round": "passed",
        "commit_test_findings": "committed",
        "tick_interactive_tests": "committed",
    }
    nodes = [n for n in load_graph_file(_GRAPH).nodes.values() if isinstance(n, FunctionNode)]
    assert {node.function for node in nodes} == set(rounds.TEST_ROUND_FUNCTIONS)
    for node in nodes:
        assert rounds.TEST_ROUND_FUNCTIONS[node.function] in node.outcomes


def test_an_unknown_function_is_a_value_error(run: _Run) -> None:
    with pytest.raises(ValueError, match="^TestRoundFunctions provides no function 'flip'$"):
        run.run("flip")


# --- resolve_test_round --------------------------------------------------------------------------


def _merged(number: int) -> str:
    return _MERGED if number == 1 else f"{_FOLDER}_{number}/qa_review_0.md"


def _failed_rounds(run: _Run, count: int, *, last: str = "  ", first: int = 1) -> None:
    """The rounds `first` to `count`. Every round's findings are fixed but the last one's, which has
    two with the given marks."""
    for number in range(first, count + 1):
        marks = last if number == count else "xx"
        entries = "".join(
            f"{n}. [{mark}] **Finding {n}** — F{n}\n" for n, mark in enumerate(marks, start=1)
        )
        run.landed({_merged(number): f"{_HEADING}\n\n{entries}"})


def _question(
    run: _Run,
    folder: str,
    index: str,
    *,
    answered: bool = True,
    flow: str = "task_interactive_tests",
) -> None:
    run.write(
        f"state/clarifications/feat_x/{folder}question_1.md",
        f"Raised by: {flow} resolve (script-driven planning)\n\n"
        f"Test round: {index}\n\n## Q1 — Fix them?\n",
    )
    if answered:
        run.write(f"state/clarifications/feat_x/{folder}answer_1.md", "Yes.\n")


def _no_plan(run: _Run) -> None:
    (run.root / _PLAN).unlink()


@pytest.mark.parametrize(
    ("plant", "outcome"),
    [
        (_no_plan, "passed"),
        (lambda run: run.landed({_PLAN: _plan("xxx")}), "passed"),
        (lambda run: None, "run"),
        (lambda run: _failed_rounds(run, 3, last="xx"), "run"),
        (lambda run: _failed_rounds(run, 2), "fix"),
        (lambda run: _failed_rounds(run, 3), "round_cap"),
        (lambda run: _failed_rounds(run, 4), "round_cap"),
        (lambda run: _failed_rounds(run, 3, last="x "), "fix"),
    ],
)
def test_where_the_run_stands(run: _Run, plant: Callable[[_Run], None], outcome: str) -> None:
    plant(run)
    assert _twice(run, "resolve_test_round") == Completed(outcome)


@pytest.mark.parametrize(
    ("folder", "number", "answered", "outcome"),
    [
        ("", 3, True, "fix"),
        ("answered/", 3, True, "fix"),
        ("", 3, False, "round_cap"),
        ("", 2, True, "round_cap"),
    ],
)
def test_only_an_answer_for_this_list_lifts_the_cap(
    run: _Run, folder: str, number: int, answered: bool, outcome: str
) -> None:
    _failed_rounds(run, 3)
    _question(run, folder, _merged(number), answered=answered)
    assert run.run("resolve_test_round") == Completed(outcome)


def test_an_unreadable_plan_fails_without_a_machine_path(run: _Run) -> None:
    run.write(_PLAN, "no section\n")
    assert run.run("resolve_test_round") == Failed("agent", f"{_PLAN}: no '{_HEADING}' section")


# --- pick_test -----------------------------------------------------------------------------------


def test_the_next_test_is_the_first_open_one_without_a_result(run: _Run) -> None:
    run.landed({_PLAN: _plan("x  ")})
    blocked = run.result("blocked", cause="No account.")
    run.hold({2: blocked}, passed=(1,))
    assert _twice(run, "pick_test") == Completed("next")
    assert run.store.read() == kept.RoundResults(1, {2: blocked}, (1,), 3)


def test_an_open_test_that_passed_goes_first(run: _Run) -> None:
    run.test_1_passed()
    assert _twice(run, "pick_test") == Completed("uncommitted_pass")


def test_a_round_with_every_result_is_done(run: _Run) -> None:
    blocked = run.result("blocked", cause="No account.")
    run.hold({1: blocked, 2: blocked, 3: blocked})
    assert _twice(run, "pick_test") == Completed("done")


# --- start_dev_server ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("answer", "result", "log", "noted"),
    [
        (dev_server.Ready("http://localhost:1", checked=True), Completed("ready"), "", []),
        (
            dev_server.Ready("http://localhost:1", checked=False),
            Completed("ready"),
            "",
            [
                "The dev server of the interactive tests could not be checked: "
                "the process table could not be read"
            ],
        ),
        (dev_server.Halted(), Completed("interrupted"), "", []),
        (
            dev_server.NotStarted("no such\nfile {root}/dev.js", "a\nb"),
            Completed("not_started", "no such file dev.js"),
            "a\nb",
            [],
        ),
    ],
)
def test_the_servers_answer_is_the_outcome(
    run: _Run,
    monkeypatch: pytest.MonkeyPatch,
    answer: dev_server.Ready | dev_server.Halted | dev_server.NotStarted,
    result: Completed,
    log: str,
    noted: list[str],
) -> None:
    if isinstance(answer, dev_server.NotStarted):
        answer = dev_server.NotStarted(answer.cause.format(root=run.root), answer.log)

    async def ensure(*_args: object, **_options: object) -> object:
        return answer

    monkeypatch.setattr(rounds, "ensure_dev_server", ensure)
    assert _twice(run, "start_dev_server") == result
    assert run.functions.start_log() == log
    assert run.observations.added == noted


def test_a_server_still_starting_ends_the_call(run: _Run, monkeypatch: pytest.MonkeyPatch) -> None:
    async def ensure(*_args: object, **_options: object) -> object:
        raise dev_server.DevServerStarting("still starting")

    monkeypatch.setattr(rounds, "ensure_dev_server", ensure)
    with pytest.raises(dev_server.DevServerStarting):
        run.run("start_dev_server")


# --- commit_test_pass ----------------------------------------------------------------------------

_PASS_COMMIT: Final = (_PASS_SUBJECT, [_INDEX_1, _PLAN])


def test_a_passed_test_is_committed_once_with_its_index_and_nothing_else(run: _Run) -> None:
    run.test_1_passed()
    run.write("src/app.py", "the user's\n")
    run.write(f"{_FOLDER}/notes.md", "the user's\n")
    held = run.store.read()
    assert held is not None
    assert _twice(run, "commit_test_pass") == Completed("committed")
    assert run.commits() == [_PASS_COMMIT]
    assert run.read(_PLAN) == _plan("x  ")
    assert run.lines == [f"E: UI test 1 marked passing: 1234567 {_PASS_SUBJECT}"]
    moved = kept.RoundResults(1, {}, (1,), None)
    assert run.store.read() == moved

    # A call killed between the commit and the record.
    run.store.write(held)
    assert run.run("commit_test_pass") == Completed("committed")
    assert run.store.read() == moved
    assert len(run.wrapper_calls()) == 1


def test_a_tick_a_killed_call_left_on_disk_is_committed(run: _Run) -> None:
    run.test_1_passed()
    run.write(_PLAN, _plan("x  "))
    assert run.run("commit_test_pass") == Completed("committed")
    assert run.commits() == [_PASS_COMMIT]


@pytest.mark.parametrize(
    "edited",
    [
        _plan("   ").replace("T3", "The user's"),
        _plan("x  ").replace("T3", "The user's"),
        _plan("  x"),
        _plan("x x"),
        _plan("   ") + "The user's.\n",
    ],
)
def test_a_pass_is_refused_while_the_plan_holds_another_change(run: _Run, edited: str) -> None:
    run.test_1_passed()
    held = run.store.read()
    run.write(_PLAN, edited)
    refusal = Failed(
        "agent",
        f"commit_test_pass at 'node': the commit of UI test 1's pass takes {_PLAN} whole, and that "
        "file holds a change besides the test's tick that no commit holds. Commit or take back "
        "that change, then answer.",
    )
    assert _twice(run, "commit_test_pass") == refusal
    assert run.wrapper_calls() == []
    assert (run.read(_PLAN), run.store.read()) == (edited, held)
    run.landed({_PLAN: _plan("   ").replace("T3", "The user's")})
    assert run.run("commit_test_pass") == Completed("committed")
    assert run.commits() == [_PASS_COMMIT]


def test_a_pass_is_refused_while_its_index_is_not_the_testers(run: _Run) -> None:
    run.test_1_passed()
    run.write(_INDEX_1, _PASSED_INDEX + "The user's.\n")
    refusal = Failed(
        "agent",
        "commit_test_pass at 'node': these files are not as their tester left them, and no commit "
        f"holds them: {_INDEX_1}. Commit them or put them back, then answer.",
    )
    assert _twice(run, "commit_test_pass") == refusal
    assert run.wrapper_calls() == []
    run.landed({_INDEX_1: _PASSED_INDEX + "The user's.\n"})
    assert run.run("commit_test_pass") == Completed("committed")


_LANDED: Final = "commit_sha: 1234567\nfiles_committed: 2\nplan_flipped: "


@pytest.mark.parametrize(
    ("status", "out", "result"),
    [
        (
            1,
            "error: no",
            Failed("agent", "commit-on-branch.sh --unit ui_test_pass exited 1: no"),
        ),
        (
            4,
            "error: locked",
            Failed("infra", "commit-on-branch.sh --unit ui_test_pass exited 4: locked"),
        ),
        (
            0,
            f"{_LANDED}none",
            Completed("landed_wrong", "commit_sha: 1234567 — plan_flipped: none, not Test 1"),
        ),
    ],
)
def test_a_pass_that_did_not_land_as_asked_keeps_its_result(
    run: _Run, status: int, out: str, result: NodeResult
) -> None:
    run.test_1_passed()
    held = run.store.read()
    run.answer_with(status, out)
    assert _twice(run, "commit_test_pass") == result
    assert run.store.read() == held


# --- conclude_test_round -------------------------------------------------------------------------


def test_a_round_of_blocked_tests_passes_and_leaves_them_open(run: _Run) -> None:
    run.landed({_PLAN: _plan("x  ")})
    blocked = run.result("blocked", cause="No account.")
    run.hold({2: blocked, 3: blocked}, passed=(1,))
    assert _twice(run, "conclude_test_round") == Completed("passed")
    assert run.read(_PLAN) == _plan("x  ")
    assert not (run.root / _FOLDER).exists()
    assert run.observations.added == [
        "UI test 2 was blocked: No account.",
        "UI test 3 was blocked: No account.",
    ]


def test_a_round_with_a_failed_test_writes_its_list_once(run: _Run) -> None:
    run.test_2_failed()
    assert _twice(run, "conclude_test_round") == Completed("failed")
    assert run.read(_MERGED) == _MERGED_TEXT
    assert not (run.root / "state/scratch").exists()
    assert run.commits() == []


def test_a_file_in_the_lists_place_is_kept_as_a_copy(run: _Run) -> None:
    run.test_2_failed()
    run.write(_MERGED, "the user's\n")
    assert run.run("conclude_test_round") == Completed("failed")
    assert run.read(_MERGED) == _MERGED_TEXT
    (copies,) = (run.root / "state/scratch/set-aside-feat_x").iterdir()
    assert (copies / _MERGED).read_text(encoding="utf-8") == "the user's\n"
    assert run.lines == [
        f"E: {_MERGED} was in the way and no commit holds it; it is kept in "
        f"{copies.relative_to(run.root).as_posix()}"
    ]


def test_a_round_with_an_open_test_that_has_no_result_does_not_pass(run: _Run) -> None:
    run.test_2_failed()
    run.write(_FINDING_2, "the user's\n")
    assert _twice(run, "conclude_test_round") == Failed(
        "agent",
        "conclude_test_round at 'node': these UI tests are open and have no result that counts: "
        "1, 2, 3. A file their tester wrote was changed, or they are new. Put the file back, or "
        "take the new test out, then answer.",
    )
    assert not (run.root / _MERGED).exists()


def test_the_server_is_stopped_first_and_what_is_left_is_said(run: _Run) -> None:
    servers.DevServerStore(run.root, "state", "feat_x").write(
        servers.DevServerRecord(3007, 99, (servers.KnownProcess(99, 5),), 6, "state/log")
    )
    run.write(_PLAN, "no section\n")
    assert isinstance(run.run("conclude_test_round"), Failed)
    assert run.lines == [
        "E: the run's dev server on port 3007 may still be running (process ids: 99): "
        "the process table cannot be read"
    ]


# --- commit_test_findings ------------------------------------------------------------------------


def test_a_rounds_findings_are_committed_once_and_nothing_else_is(run: _Run) -> None:
    run.landed({f"{_FOLDER}/old.md": "old\n"})
    run.test_2_failed()
    held = run.store.read()
    assert held is not None
    run.run("conclude_test_round")
    others = {
        "src/app.py": "the user's\n",
        f"{_FOLDER}/old.md": "the user's\n",
        f"{_FOLDER}/finding_t2_2.md": "a cut tester's\n",
        f"{_FOLDER}/a b\n.md": "the user's\n",
    }
    for rel, text in others.items():
        run.write(rel, text)
    assert _twice(run, "commit_test_findings") == Completed("committed")
    assert run.commits() == [(_FINDINGS_SUBJECT, [_FINDING_2, _MERGED, _INDEX_2])]
    assert {rel: run.read(rel) for rel in others} == others
    assert run.lines == [f"E: round 1's findings committed: 1234567 {_FINDINGS_SUBJECT}"]
    assert run.store.read() is None

    # A call killed between the commit and the record.
    run.store.write(held)
    assert run.run("commit_test_findings") == Completed("committed")
    assert run.store.read() is None
    assert len(run.wrapper_calls()) == 1


def test_with_nothing_to_leave_out_no_list_is_named(run: _Run) -> None:
    run.test_2_failed()
    run.run("conclude_test_round")
    assert run.run("commit_test_findings") == Completed("committed")
    assert run.wrapper_calls() == [f"--unit review_plan_file --plan {_MERGED}"]


def test_a_finding_the_user_changed_is_not_committed_as_the_testers(run: _Run) -> None:
    run.test_2_failed()
    run.run("conclude_test_round")
    run.write(_FINDING_2, "the user's\n")
    refusal = Failed(
        "agent",
        "commit_test_findings at 'node': these files are not as their tester left them, and no "
        f"commit holds them: {_FINDING_2}. Commit them or put them back, then answer.",
    )
    assert _twice(run, "commit_test_findings") == refusal
    (run.root / _FINDING_2).unlink()
    assert run.run("commit_test_findings") == refusal
    assert run.wrapper_calls() == []
    run.landed({_FINDING_2: "the user's\n"})
    assert run.run("commit_test_findings") == Completed("committed")
    assert run.commits() == [(_FINDINGS_SUBJECT, [_MERGED, _INDEX_2])]


def test_without_the_rounds_results_nothing_is_committed(run: _Run) -> None:
    run.test_2_failed()
    run.run("conclude_test_round")
    run.store.clear()
    assert run.run("commit_test_findings") == Failed(
        "agent",
        "commit_test_findings at 'node': no failed test of round 1 is recorded, so there is no "
        "list",
    )
    assert run.wrapper_calls() == []


def test_findings_that_landed_wrong_keep_their_results(run: _Run) -> None:
    run.test_2_failed()
    held = run.store.read()
    run.run("conclude_test_round")
    run.answer_with(0, "commit_sha: 1234567\nfiles_committed: 0")
    assert _twice(run, "commit_test_findings") == Completed(
        "landed_wrong", "commit_sha: 1234567 — files_committed: 0"
    )
    assert run.store.read() == held


# --- tick_interactive_tests ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("failed", "noted"),
    [(2, []), (3, ["The interactive tests needed three or more QA rounds: 3 failed rounds"])],
)
def test_e_is_ticked_in_one_commit_and_many_rounds_are_noted(
    run: _Run, failed: int, noted: list[str]
) -> None:
    _failed_rounds(run, failed, last="xx")
    assert _twice(run, "tick_interactive_tests") == Completed("committed")
    assert run.commits() == [(_LEDGER_SUBJECT, [_LEDGER])]
    assert run.read(_LEDGER) == (
        "# Flow progress\n\n- [x] E. QA testing passed\n- [ ] G. Run gates\n"
    )
    assert run.wrapper_calls()[0] == "--artifact ledger-flip --entry E"
    assert run.lines == [f"E: ledger entry E ticked: 1234567 {_LEDGER_SUBJECT}"]
    assert run.observations.added == noted


def test_a_blocked_result_does_not_outlive_the_tick(run: _Run) -> None:
    blocked = run.result("blocked", cause="No account.")
    run.hold({1: blocked, 2: blocked, 3: blocked})
    held = run.store.read()
    assert held is not None
    assert run.run("tick_interactive_tests") == Completed("committed")
    assert run.store.read() is None

    # A call killed between the commit and the clearing.
    run.store.write(held)
    assert run.run("tick_interactive_tests") == Completed("committed")
    assert run.store.read() is None
    assert run.commits() == [(_LEDGER_SUBJECT, [_LEDGER])]
    assert run.run("pick_test") == Completed("next")


def test_a_tick_that_landed_wrong_is_said(run: _Run) -> None:
    blocked = run.result("blocked", cause="No account.")
    run.hold({1: blocked, 2: blocked, 3: blocked})
    held = run.store.read()
    assert held is not None
    run.answer_with(0, "files_committed: 1")
    assert _twice(run, "tick_interactive_tests") == Completed(
        "landed_wrong", "commit_sha: not reported — no commit_sha: line"
    )
    assert run.store.read() == held


# --- a user-review round -------------------------------------------------------------------------

_FOLDER_4: Final = f"{_FOLDER}_4"
_ROUND_LEDGER: Final = (
    "# Flow progress — feat_x   (engine: user_review, round 1)\n\n"
    "- [ ] RU. UI-test plan updated\n- [ ] R4. QA testing passed\n- [ ] RG. Run gates\n"
)


@pytest.fixture
def review(tmp_path: Path) -> _Run:
    """User-review round 1 of a branch whose task run left three failed test rounds, all fixed."""
    run = _Run(tmp_path, round_qa(1))
    _failed_rounds(run, 3, last="xx")
    run.landed({_LEDGER: _ROUND_LEDGER})
    return run


def _report(run: _Run) -> RoundTestReport:
    return RoundTestReportStore(run.root, "state", "feat_x", 1).read()


def _test_2_failed_in_round_4(run: _Run) -> kept.TestResult:
    index, finding = f"{_FOLDER_4}/qa_review_0_t2.md", f"{_FOLDER_4}/finding_t2_1.md"
    run.write(index, _FAILED_INDEX.replace("feat_x_qa_review/", "feat_x_qa_review_4/"))
    run.write(finding, "the finding\n")
    return run.result("FAIL", index, finding)


def test_a_review_rounds_first_list_is_in_the_folder_after_the_task_runs(review: _Run) -> None:
    assert review.run("resolve_test_round") == Completed("run")
    review.store.write(kept.RoundResults(4, {2: _test_2_failed_in_round_4(review)}, (), None))
    assert _twice(review, "conclude_test_round") == Completed("failed")
    assert review.read(f"{_FOLDER_4}/qa_review_0.md") == _MERGED_TEXT.replace(
        "Interactive-test round 1:", "Interactive-test round 4:"
    ).replace("feat_x_qa_review/", "feat_x_qa_review_4/")

    review.write(f"{_FOLDER_4}/notes.md", "the user's\n")
    assert _twice(review, "commit_test_findings") == Completed("committed")
    assert review.commits() == [
        (
            _FINDINGS_SUBJECT,
            [
                f"{_FOLDER_4}/finding_t2_1.md",
                f"{_FOLDER_4}/qa_review_0.md",
                f"{_FOLDER_4}/qa_review_0_t2.md",
            ],
        )
    ]
    assert review.wrapper_calls() == [
        f"--unit review_plan_file --plan {_FOLDER_4}/qa_review_0.md "
        "--leave-out state/.flow_walker_state/test_results/user_review_1/feat_x.leave-out"
    ]
    assert review.lines == [
        "R4: round 4 runs the open interactive tests",
        f"R4: round 4's findings committed: 1234567 {_FINDINGS_SUBJECT}",
    ]


def test_a_review_rounds_pass_is_committed_with_its_own_index(review: _Run) -> None:
    index = f"{_FOLDER_4}/qa_review_0_t1.md"
    review.write(index, _PASSED_INDEX)
    review.store.write(kept.RoundResults(4, {1: review.result("PASS", index)}, (), None))
    assert _twice(review, "commit_test_pass") == Completed("committed")
    assert review.commits() == [(_PASS_SUBJECT, [index, _PLAN])]
    assert review.lines == [f"R4: UI test 1 marked passing: 1234567 {_PASS_SUBJECT}"]


@pytest.mark.parametrize(
    ("last", "outcome", "line"),
    [
        (
            4,
            "fix",
            "R4: round 4 has open findings; they are fixed one by one, then the open tests run "
            "again",
        ),
        (6, "round_cap", "R4: 3 rounds failed; the run asks before the next fixes"),
    ],
)
def test_the_cap_counts_the_review_rounds_own_failed_rounds(
    review: _Run, last: int, outcome: str, line: str
) -> None:
    _failed_rounds(review, last, first=4)
    assert review.run("resolve_test_round") == Completed(outcome)
    assert review.lines == [line]


@pytest.mark.parametrize(
    ("flow", "outcome"),
    [("user_review_interactive_tests", "fix"), ("task_interactive_tests", "round_cap")],
)
def test_only_an_answer_in_the_review_rounds_flow_lifts_its_cap(
    review: _Run, flow: str, outcome: str
) -> None:
    _failed_rounds(review, 6, first=4)
    _question(review, "", _merged(6), flow=flow)
    assert review.run("resolve_test_round") == Completed(outcome)


def test_the_tick_of_a_review_round_commits_r4_alone_and_clears_its_results(review: _Run) -> None:
    _failed_rounds(review, 6, first=4, last="xx")
    blocked = review.result("blocked", cause="No account.")
    held = kept.RoundResults(7, {1: blocked, 2: blocked, 3: blocked}, (), None)
    review.store.write(held)
    of_the_task = kept.RoundResultsStore(review.root, "state", "feat_x")
    of_the_task.write(held)
    assert _twice(review, "tick_interactive_tests") == Completed("committed")
    assert review.commits() == [("chore: Flow progress R4 for feat_x", [_LEDGER])]
    assert review.read(_LEDGER) == _ROUND_LEDGER.replace("- [ ] R4.", "- [x] R4.")
    assert review.wrapper_calls()[0] == "--artifact ledger-flip --entry R4"
    assert review.lines == [
        "R4: ledger entry R4 ticked: 1234567 chore: Flow progress R4 for feat_x"
    ]
    assert review.observations.added == []
    assert review.store.read() is None
    assert of_the_task.read() == held


def test_the_report_holds_the_blocked_tests_of_the_last_test_round_alone(review: _Run) -> None:
    blocked = review.result("blocked", cause=f"No account in {review.root}/users.json")
    results = {1: blocked, 2: _test_2_failed_in_round_4(review)}
    review.store.write(kept.RoundResults(4, results, (), None))
    assert _twice(review, "conclude_test_round") == Completed("failed")
    assert _report(review) == RoundTestReport({1: "No account in users.json"}, False)
    assert [added.split(": ")[0] for added in review.observations.added] == [
        "UI test 1 was blocked in user-review round 1"
    ]

    review.landed({_PLAN: _plan("xxx")})
    review.store.write(kept.RoundResults(4, {}, (1, 2, 3), None))
    assert _twice(review, "conclude_test_round") == Completed("passed")
    assert _report(review) == RoundTestReport({}, False)


def test_an_unchecked_server_is_in_the_review_rounds_report(
    review: _Run, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def ensure(*_args: object, **_options: object) -> object:
        return dev_server.Ready("http://localhost:1", checked=False)

    monkeypatch.setattr(rounds, "ensure_dev_server", ensure)
    assert _twice(review, "start_dev_server") == Completed("ready")
    assert _report(review) == RoundTestReport({}, True)
    assert review.observations.added == [
        "The dev server of the interactive tests could not be checked in user-review round 1: "
        "the process table could not be read"
    ]
