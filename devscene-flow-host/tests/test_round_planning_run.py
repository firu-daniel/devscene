"""The rule this file exists to enforce: the round `round_planning_run.py` plants can go through its
gates, headless and typed in a terminal, from a resolved `R4` to the tick of `RG`.

- A failed gate round, its test fix plan, two reviewed fixes and the round that passes leave the
  same `Outcome` on both routes, and the commits the real `unit-commit-lib.sh` names. So does the
  second round of a branch, under its own gate key.
- The planted wrapper's commits of a test fix plan and of a fix leave out what `--leave-out` lists.
  It refuses the task run's test fix plan.
- A gate round is started once: while a session waits for it, when a session ends during it and when
  the driver that started it is killed. The case ends the round. One nobody scripted is asked about.
- A kill at a plan's commit, at a fix's and at the tick of `RG`, at each of its points, leaves the
  tick and the commits that point has. A refusal, a held push and a lost branch each reach the one
  commit they name.
- The session plays the interactive tests once, at `R4`, and the gates follow in the same drive.
- `stops_before_gates` ends a typed drive there, and its `STOP` file is gone afterwards.

Every expected value is a literal written from the graph, the ledger's template and the
commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- What a killed round does next, and every other way the two routes could differ.
"""

import subprocess
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from fake_launcher import ends, runs_on
from fix_plan_drive_run import LEDGER
from round_fixtures import git
from round_planning_run import (
    LAYER_REVIEWER,
    GateCommit,
    RoundPlanningRun,
    assert_same_outcome,
    gate_fix_review_file,
    gate_key,
    outcome_of,
    reviews_test_fix,
    updates_ui_tests,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    UI_INDEX,
    UI_WRITER,
    Finding,
    Outcome,
    Script,
    answers_in_a_terminal,
    checks_fix_plan,
    fix_plan,
    fix_plan_finding,
    fix_plan_review,
    forbid_agent_cli,
    implements,
    marked,
    writes_fix_plan,
)
from terminal_docs_run import WaitCut, drive_session, drive_session_until_killed, hand_back

_STOPPED: Final = (3, "stopped: stop\n", "")
_ROUND_1: Final = "review_1_round_1"
_ROUND_2: Final = "review_1_round_2"
_INDEX: Final = "state/test_fix_plans/feat_x_review_1_round_1.md"
_FINDING: Final = "state/test_fix_plans/feat_x_review_1_round_1/finding_{k}.md"
_PLAN_REVIEW: Final = "state/test_fix_plan_reviews/feat_x_review_1_round_1/review_0.md"
_FIX_REVIEW: Final = "state/test_fix_point_reviews/feat_x_review_1_round_1/item_{k}/review_{n}.md"
_LANE: Final = "state/test_run_logs/feat_x"
_FINDINGS: Final = (Finding(1, "fix"), Finding(2, "both", ("app", "general")))

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]
_PLANNED: Final[_Commit] = (
    "chore: add code review for feat_x",
    (_PLAN_REVIEW, _INDEX, _FINDING.format(k=1), _FINDING.format(k=2)),
)
_FIX_1: Final[_Commit] = (
    "fix: Test fix 1 — fix",
    ("one.txt", _INDEX, _FIX_REVIEW.format(k=1, n=0)),
)
_FIX_2: Final[_Commit] = (
    "fix: Test fix 2 — both",
    ("src/two.txt", _INDEX, _FIX_REVIEW.format(k=2, n=0), _FIX_REVIEW.format(k=2, n=1), "two.txt"),
)
_PASSED: Final[_Commit] = ("chore: Flow progress RG for feat_x", (LEDGER,))


def _fails_once(number: int = 1) -> Script:
    """What the agents of round `number` answer after a first gate round that fails."""
    key = gate_key(number)
    return {
        FIX_PLAN_WRITER: [writes_fix_plan(_FINDINGS, gate_key=key)],
        ARCHITECTURE_REVIEWER: [checks_fix_plan(gate_key=key)],
        IMPLEMENTER: [
            implements({"one.txt": "one\n"}),
            implements({"src/two.txt": "two\n"}),
            implements({"two.txt": "two\n"}),
        ],
        LAYER_REVIEWER: [
            reviews_test_fix(1, number=number),
            reviews_test_fix(2, number=number),
            reviews_test_fix(2, 1, number=number),
        ],
    }


def _planted(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, number: int = 1, main_checkout: bool = False
) -> RoundPlanningRun:
    root.mkdir(exist_ok=True)
    run = RoundPlanningRun(root, monkeypatch, layers=True, main_checkout=main_checkout)
    run.restore_at_start()
    run.plant_updated(number=number)
    return run


def _commits(run: RoundPlanningRun) -> list[_Commit]:
    """Those after the planted ones, each one's files sorted."""
    found = [(each.subject, tuple(sorted(each.files))) for each in outcome_of(run).commits]
    return [each for each in found if each[0] != "fixture"]


def _sorted(*commits: _Commit) -> list[_Commit]:
    return [(subject, tuple(sorted(files))) for subject, files in commits]


def _unobserved(outcome: Outcome) -> Outcome:
    return replace(outcome, observations=())


# --- both routes ----------------------------------------------------------------------------------


@pytest.mark.parametrize("number", [1, 2])
def test_a_failed_round_is_planned_fixed_and_passed_on_both_routes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, number: int
) -> None:
    headless = _planted(tmp_path / "headless", monkeypatch, number=number)
    headless.gates(ends("fail"), ends("pass"))
    headless.script(_fails_once(number))
    assert headless.drive_headless(until="RG") == _STOPPED

    terminal = _planted(tmp_path / "terminal", monkeypatch, number=number)
    terminal.gates(ends("fail"), ends("pass"))
    called = forbid_agent_cli(tmp_path / "terminal", monkeypatch)
    action = drive_session(terminal, "user_review", answers_in_a_terminal(_fails_once(number)))
    assert (action.kind, action.next_entry) == ("done", "R5s"), action
    assert not called.exists()

    outcome = outcome_of(terminal)
    assert_same_outcome(_unobserved(outcome_of(headless)), _unobserved(outcome))
    assert [each.agent for (each,) in outcome.prompts] == [
        FIX_PLAN_WRITER,
        ARCHITECTURE_REVIEWER,
        *[IMPLEMENTER, LAYER_REVIEWER] * 3,
    ]
    for run in (headless, terminal):
        assert run.starts() == [f"review_{number}_round_1", f"review_{number}_round_2"]
        own = [
            (subject, tuple(file.replace(f"review_{number}_", "review_1_") for file in files))
            for subject, files in _commits(run)
        ]
        assert own == _sorted(_PLANNED, _FIX_1, _FIX_2, _PASSED)
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RG")
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")
    assert outcome.uncommitted == ()


def test_the_paths_of_a_rounds_gate_files_are_its_own() -> None:
    key = gate_key(2)
    assert fix_plan(3, gate_key=key) == "state/test_fix_plans/feat_x_review_2_round_3.md"
    assert fix_plan_finding(1, j=3, gate_key=key) == (
        "state/test_fix_plans/feat_x_review_2_round_3/finding_1.md"
    )
    assert fix_plan_review(1, j=3, gate_key=key) == (
        "state/test_fix_plan_reviews/feat_x_review_2_round_3/review_1.md"
    )
    assert gate_fix_review_file(1, 2, j=3, number=2) == (
        "state/test_fix_point_reviews/feat_x_review_2_round_3/item_1/review_2.md"
    )


# --- the wrapper ----------------------------------------------------------------------------------


@pytest.mark.parametrize("main_checkout", [False, True], ids=["run-copy", "main-checkout"])
def test_the_commits_of_the_gates_leave_the_users_files_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout=main_checkout)
    run.gates(ends("fail"), ends("pass"))
    run.write("src/a.py", "MINE\n")
    run.write("mine.txt", "MINE\n")

    action = drive_session(run, "user_review", answers_in_a_terminal(_fails_once()))

    assert (action.kind, action.next_entry) == ("done", "R5s"), action
    assert _commits(run) == _sorted(_PLANNED, _FIX_1, _FIX_2, _PASSED)
    assert outcome_of(run).uncommitted == (" M src/a.py", "?? mine.txt")


def _called(run: RoundPlanningRun, *flags: str) -> tuple[int, str]:
    """The exit status and the first line of a call of the planted wrapper."""
    wrapper = run.main_repo / "bin" / "commit-on-branch.sh"
    argv = ["bash", str(wrapper), "--repo", str(run.copy), *flags]
    ended = subprocess.run(argv, capture_output=True, text=True, check=False)
    return ended.returncode, ended.stdout.split("\n", 1)[0]


def test_a_plans_commit_leaves_out_what_the_list_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    mine = f"{_INDEX.removesuffix('.md')}/mine.md"
    left_out = "state/scratch/left-out"
    for relative, text in writes_fix_plan(_FINDINGS, gate_key=gate_key()).writes.items():
        run.write(relative, text)
    run.write(_PLAN_REVIEW, "verdict: PASS\n")
    run.write(mine, "MINE\n")
    run.write(left_out, f"{mine}\0")
    flags = ("--unit", "review_plan_file", "--plan", _INDEX, "--leave-out", left_out)
    extra = ("--extra", _PLAN_REVIEW.removesuffix("review_0.md"))

    status, line = _called(run, *flags, *extra)

    assert (status, line) == (0, f"commit_sha: {git(run.copy, 'rev-parse', 'HEAD').strip()}")
    assert _commits(run) == _sorted(_PLANNED)
    assert outcome_of(run).uncommitted == (f"?? {mine}",)
    # Nothing is left to commit.
    assert _called(run, *flags, *extra) == (3, "error: nothing to commit")


@pytest.mark.parametrize("fix", [False, True], ids=["plan", "fix"])
def test_the_task_runs_test_fix_plan_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fix: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    for relative, text in writes_fix_plan(_FINDINGS).writes.items():
        run.write(relative, text)
    asked = f"--unit {'review_item' if fix else 'review_plan_file'} --plan {fix_plan()}"
    asked += " --id 1" if fix else ""

    assert _called(run, *asked.split()) == (1, f"error: unexpected call {asked}")

    with pytest.raises(AssertionError, match="the run asked for another commit"):
        run.assert_no_refused_commit()


# --- a round that runs on -------------------------------------------------------------------------


def _lane(run: RoundPlanningRun) -> set[str]:
    return {path.name for path in (run.copy / _LANE).iterdir()}


def test_a_session_waits_for_a_round_that_is_started_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.gates(runs_on())

    action = drive_session(
        run, "user_review", {}, while_waiting={3: lambda: run.finish_round("pass")}
    )

    assert (action.kind, action.next_entry) == ("done", "R5s"), action
    assert run.starts() == [_ROUND_1]
    assert _commits(run) == [_PASSED]


def test_a_round_is_joined_after_the_session_that_started_it_ended(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.gates(runs_on())
    action = drive_session(run, "user_review", {}, cut=WaitCut(1))
    assert action.kind == "wait"
    assert f"{_ROUND_1}.running" in _lane(run)

    run.finish_round("pass")
    status, out, err = hand_back(run, action)

    assert (status, err) == (0, "")
    assert out.endswith("action: done\nnext: R5s\n")
    assert run.starts() == [_ROUND_1]


def test_a_round_whose_driver_was_killed_is_started_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch, number=2)
    run.gates(runs_on(kills_driver=True))
    run.script({})
    run.drive_until_killed()
    assert "review_2_round_1.running" in _lane(run)

    run.finish_round("pass", number=2)

    assert run.drive_headless(until="RG") == _STOPPED
    assert run.starts() == ["review_2_round_1"]
    assert _commits(run) == [_PASSED]


def test_a_round_nobody_scripted_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)

    action = drive_session(run, "user_review", {})

    assert action.kind == "ask", action
    assert "fake_launcher: no step left" in run.question(1)
    assert run.starts() == []


# --- a kill at a commit ---------------------------------------------------------------------------


def _drive_until_killed(run: RoundPlanningRun, *, headless: bool) -> None:
    run.gates(ends("fail"), ends("pass"))
    if headless:
        run.script(_fails_once())
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", answers_in_a_terminal(_fails_once()))


_on_either_route: Final = pytest.mark.parametrize(
    "headless", [False, True], ids=["session", "headless"]
)


@_on_either_route
@pytest.mark.parametrize("when", ["before", "ticked", "landed"])
@pytest.mark.parametrize(("k", "made"), [(1, (_PLANNED, _FIX_1)), (2, (_PLANNED, _FIX_1, _FIX_2))])
def test_a_kill_at_a_test_fixs_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    k: int,
    made: Sequence[_Commit],
    when: str,
    headless: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit(GateCommit(1, k), landed=when == "landed", ticked=when == "ticked")
    _drive_until_killed(run, headless=headless)

    assert _commits(run) == _sorted(*(made if when == "landed" else made[:-1]))
    assert (f"{k}. [x] **Finding {k}**" in run.read(_INDEX)) == (when != "before")
    assert run.starts() == [_ROUND_1]


@_on_either_route
@pytest.mark.parametrize("landed", [False, True], ids=["before", "landed"])
def test_a_kill_at_a_test_fix_plans_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool, headless: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit(GateCommit(1), landed=landed)
    _drive_until_killed(run, headless=headless)

    assert _commits(run) == _sorted(*([_PLANNED] if landed else []))
    assert run.exists(_INDEX)


@_on_either_route
@pytest.mark.parametrize("landed", [False, True], ids=["ticked", "landed"])
def test_a_kill_at_the_tick_of_rg(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool, headless: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit("ledger-flip-RG", landed=landed)
    _drive_until_killed(run, headless=headless)

    made = [_PLANNED, _FIX_1, _FIX_2, *([_PASSED] if landed else [])]
    assert _commits(run) == _sorted(*made)
    # The host ticks the entry before it asks for the commit.
    assert "RG" in marked(run.read(LEDGER), "x")
    assert run.starts() == [_ROUND_1, _ROUND_2]


@pytest.mark.parametrize(
    ("at", "made"),
    [(GateCommit(1), (_PLANNED,)), (GateCommit(1, 1), (_PLANNED, _FIX_1))],
    ids=["plan", "fix"],
)
def test_a_kill_at_the_push_after_a_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: GateCommit, made: Sequence[_Commit]
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_push_after(at)
    _drive_until_killed(run, headless=False)
    assert _commits(run) == _sorted(*made)


# --- a commit or a push that fails ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("at", "before", "with_it"),
    [
        (GateCommit(1), (), (_PLANNED,)),
        (GateCommit(1, 2), (_PLANNED, _FIX_1), (_PLANNED, _FIX_1, _FIX_2)),
    ],
    ids=["plan", "fix"],
)
@pytest.mark.parametrize(
    ("fails", "landed", "cause"),
    [
        (RoundPlanningRun.refuse_commit_of, False, "this commit is refused"),
        (RoundPlanningRun.hold_push_after, True, ".github/workflows/ci.yml"),
        (RoundPlanningRun.lose_branch_after, True, "(branch_gone)"),
    ],
    ids=["refused", "held", "lost"],
)
def test_a_failure_reaches_the_commit_it_names(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fails: Callable[[RoundPlanningRun, GateCommit], None],
    landed: bool,
    cause: str,
    at: GateCommit,
    before: Sequence[_Commit],
    with_it: Sequence[_Commit],
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.gates(ends("fail"), ends("pass"))
    fails(run, at)

    action = drive_session(run, "user_review", answers_in_a_terminal(_fails_once()))

    assert action.kind == "ask", action
    assert cause in run.question(1)
    assert _commits(run) == _sorted(*(with_it if landed else before))


# --- the interactive tests, and the stop before the gates -----------------------------------------


def test_the_session_plays_the_interactive_tests_once_and_goes_on_to_the_gates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=True)
    run.gates(ends("pass"))
    answers = answers_in_a_terminal({UI_WRITER: [updates_ui_tests({UI_INDEX: "# UI tests\n"})]})
    played: list[list[str]] = []

    def tests() -> None:
        played.append(run.starts())
        run.tests_pass()

    action = drive_session(run, "user_review", answers, tests=tests)

    assert (action.kind, action.next_entry) == ("done", "R5s"), action
    # No gate round had started by then.
    assert played == [[]]
    assert run.starts() == [_ROUND_1]
    assert _commits(run) == _sorted(
        ("chore: Add UI-test plan for feat_x", (LEDGER, UI_INDEX)),
        ("chore: Flow progress R4 for feat_x", (LEDGER,)),
        _PASSED,
    )
    assert marked(run.read(LEDGER), "x") == ("R0", "R1", "R2", "R3", "RU", "R4", "RG")


@pytest.mark.parametrize(
    ("typed", "ticked", "skipped"),
    [
        (True, ("R0", "R1", "R2", "R3", "RU", "R4"), ("R5d",)),
        (False, ("R0", "R1", "R2", "R3", "RU"), ("R4", "R5d")),
    ],
    ids=["typed", "headless"],
)
def test_an_updated_round_starts_with_a_gate_round(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    typed: bool,
    ticked: tuple[str, ...],
    skipped: tuple[str, ...],
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_updated(typed=typed)
    ledger = run.read(LEDGER)
    assert (marked(ledger, "x"), marked(ledger, "-")) == (ticked, skipped)
    run.gates(runs_on())

    assert drive_session(run, "user_review", {}, cut=WaitCut(1)).kind == "wait"

    assert run.starts() == [_ROUND_1]
    assert run.started == []


def test_a_typed_drive_is_stopped_before_the_gates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed()
    answers = answers_in_a_terminal({UI_WRITER: [updates_ui_tests({UI_INDEX: "# UI tests\n"})]})

    with run.stops_before_gates():
        action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "stop"), action
    run.assert_ended_before_gates(action)
    assert not run.exists("state/STOP")
    assert run.starts() == []
    assert _commits(run) == _sorted(("chore: Add UI-test plan for feat_x", (LEDGER, UI_INDEX)))
