"""The rule this file exists to enforce: the run `task_planning_run.py` plants can review an
implemented branch and take it through its gates, headless and typed in a terminal, from the tick of
`A` to the tick of `C2f` and from there to the tick of `G`.

- One case of each kind of answer runs on both routes and leaves the same `Outcome`: every review
  clean, every review with a finding, a reviewer's question, and a review that fails its check.
- A kill at a review's own commit and at a finding's, at each of its three points, leaves the tick
  and the commits that point has.
- The commits of the reviews and of a fix leave out what the user changed, a file in the folder of
  the checks included.
- A failed gate round, its test fix plan, two fixes and the round that passes leave the same
  `Outcome` on both routes, and the commits the real `unit-commit-lib.sh` names. So does a plan with
  nothing to fix, answered.
- A gate round is started once: while a session waits for it, when a session ends during it, when
  the driver that started it is killed, and when its verdict still counts. It leaves a verdict and
  no `.commit` over an uncommitted file, and one nobody scripted is asked about.
- A kill at a test fix plan's commit and at a fix's, at each of its points, leaves the tick and the
  commits that point has, and names its gate round.
- The session plays the interactive tests, and the gates follow in the same drive.

Every expected value is a literal written from the graphs, the ledger's template and the
commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- What a killed run does next, and every other way the two routes could differ.
- The run reports record after a reviewer's question, where the two routes differ: a headless drive
  does not record the return that asked, and a typed run does. That case compares the rest.
"""

import subprocess
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER
from fake_launcher import ends, runs_on
from round_fixtures import commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    LEDGER,
    PARITY_REVIEWER,
    REPORTS,
    REVIEW_CHECKER,
    SKEPTIC_REVIEWER,
    Finding,
    Outcome,
    Script,
    TaskPlanningRun,
    answers_in_a_terminal,
    assert_same_outcome,
    check_file,
    checks,
    checks_fix_plan,
    finding_file,
    fix_plan,
    fix_plan_finding,
    fix_plan_review,
    forbid_agent_cli,
    implements,
    marked,
    outcome_of,
    review_index,
    reviews,
    writes_fix_plan,
)
from terminal_docs_run import (
    WaitCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    read_action,
)

_FIX: Final = Finding(1, "fix")
_FIX_IN_TWO_LAYERS: Final = Finding(1, "fix", ("app", "general"))
_STOPPED: Final = (3, "stopped: stop\n", "")
_STOPPED_ANSWERED: Final = (3, "stopped: stop\nconsumed: 1\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_REVIEWED: Final = "chore: add code review for feat_x"

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]
_REPORTED: Final[_Commit] = ("chore: Record run reports for feat_x", (REPORTS,))


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


def _reviewed(*files: str) -> _Commit:
    return _REVIEWED, tuple(sorted(files))


def _fixed(review: str, reviewer: str, *files: str) -> _Commit:
    return f"fix: {review} finding 1 — fix", tuple(sorted((*files, review_index(reviewer))))


_ARCHITECTURE_CLEAN: Final = (_reviewed(review_index(ARCHITECTURE_REVIEWER), LEDGER), _flip("A2f"))
_SKEPTIC_CLEAN: Final = (
    # A clean skeptic review is not checked.
    _reviewed(review_index(SKEPTIC_REVIEWER), LEDGER),
    _flip("C2m"),
    _flip("C2f"),
    _REPORTED,
)


def _planted(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, parity: bool = False
) -> TaskPlanningRun:
    root.mkdir(exist_ok=True)
    run = TaskPlanningRun(root, monkeypatch, parity=parity)
    run.restore_at_start()
    run.commit_implementation({"base.txt": "base\n"})
    return run


def _on_both_routes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    script: Script,
    *,
    parity: bool = False,
    reply: str | None = None,
) -> Outcome:
    """What the typed run did and left, which is what the headless one did and left."""
    headless = _planted(tmp_path / "headless", monkeypatch, parity=parity)
    headless.script(script)
    answered = [headless.drive(until="C2f")]
    if reply is not None:
        headless.answer(1, reply)
        answered.append(headless.drive(until="C2f"))
    assert answered == ([_STOPPED] if reply is None else [_PARKED, _STOPPED_ANSWERED])

    terminal = _planted(tmp_path / "terminal", monkeypatch, parity=parity)
    called = forbid_agent_cli(tmp_path / "terminal", monkeypatch)
    replies = [] if reply is None else [reply]
    with terminal.stops_after("C2f"):
        action = drive_session(terminal, "task", answers_in_a_terminal(script), replies=replies)
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    assert not called.exists(), called.read_text(encoding="utf-8")

    outcome = outcome_of(terminal)
    expected, found = replace(outcome_of(headless), observations=()), outcome
    if reply is not None:
        expected, found = _without_reports(expected), _without_reports(found)
    assert_same_outcome(expected, found)
    assert marked(outcome.ledger, " ")[0] == "G"
    assert outcome.uncommitted == ()
    return outcome


def _without_reports(outcome: Outcome) -> Outcome:
    commits = tuple(
        replace(each, tree=tuple(blob for blob in each.tree if not blob.endswith(f" {REPORTS}")))
        for each in outcome.commits
        if each.files != (REPORTS,)
    )
    files = {path: text for path, text in outcome.files.items() if path != REPORTS}
    return replace(outcome, commits=commits, files=files)


def _commits(outcome: Outcome) -> list[_Commit]:
    """Those after the implementation's."""
    found = [(each.subject, each.files) for each in outcome.commits]
    assert [subject for subject, _ in found[:2]] == ["fixture", "implementation"]
    return found[2:]


def _agents(outcome: Outcome) -> list[str]:
    """Each agent of a review goes out alone."""
    return [each.agent for (each,) in outcome.prompts]


# --- one case of each kind of answer --------------------------------------------------------------


def test_four_clean_reviews(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        PARITY_REVIEWER: [reviews(PARITY_REVIEWER)],
        ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
        BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER, stale=["stale-rule: a rule"])],
        SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
        REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
    }
    outcome = _on_both_routes(tmp_path, monkeypatch, script, parity=True)

    assert _agents(outcome) == [
        PARITY_REVIEWER,
        ARCHITECTURE_REVIEWER,
        BRANCH_REVIEWER,
        REVIEW_CHECKER,
        SKEPTIC_REVIEWER,
    ]
    assert '"stale-rule: a rule"' in outcome.files[REPORTS]
    assert _commits(outcome) == [
        _reviewed(review_index(PARITY_REVIEWER), LEDGER),
        _flip("A1.5f"),
        *_ARCHITECTURE_CLEAN,
        _reviewed(review_index(BRANCH_REVIEWER), check_file(BRANCH_REVIEWER), LEDGER),
        _flip("Bm"),
        _flip("C"),
        _REPORTED,
        *_SKEPTIC_CLEAN,
    ]


def test_a_finding_in_every_review(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER, [_FIX_IN_TWO_LAYERS])],
        BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER, [_FIX])],
        SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER, [_FIX])],
        REVIEW_CHECKER: [checks(BRANCH_REVIEWER), checks(SKEPTIC_REVIEWER)],
        IMPLEMENTER: [
            implements({"app/one.txt": "app\n"}),
            implements({"one.txt": "general\n"}),
            implements({"two.txt": "two\n"}),
            implements(deletes=["base.txt"]),
        ],
    }
    outcome = _on_both_routes(tmp_path, monkeypatch, script)

    assert _agents(outcome) == [
        ARCHITECTURE_REVIEWER,
        *[IMPLEMENTER] * 2,
        BRANCH_REVIEWER,
        REVIEW_CHECKER,
        IMPLEMENTER,
        SKEPTIC_REVIEWER,
        REVIEW_CHECKER,
        IMPLEMENTER,
    ]
    index, detail = review_index(ARCHITECTURE_REVIEWER), finding_file(ARCHITECTURE_REVIEWER, 1)
    code, skeptic = (
        (review_index(each), finding_file(each, 1), check_file(each), LEDGER)
        for each in (BRANCH_REVIEWER, SKEPTIC_REVIEWER)
    )
    assert _commits(outcome) == [
        _reviewed(index, detail, LEDGER),
        _fixed("Architecture review", ARCHITECTURE_REVIEWER, "app/one.txt", "one.txt"),
        _flip("A2f"),
        _reviewed(*code),
        _flip("Bm"),
        _fixed("Code review", BRANCH_REVIEWER, "two.txt"),
        _flip("C"),
        _REPORTED,
        _reviewed(*skeptic),
        _flip("C2m"),
        _fixed("Skeptic review", SKEPTIC_REVIEWER, "base.txt"),
        _flip("C2f"),
        _REPORTED,
    ]


def test_a_reviewers_question(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
        BRANCH_REVIEWER: [
            reviews(BRANCH_REVIEWER, [_FIX], questions=["Which cache?"]),
            reviews(BRANCH_REVIEWER, [_FIX], draft=1),
        ],
        SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
        REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
        IMPLEMENTER: [implements({"one.txt": "one\n"})],
    }
    outcome = _on_both_routes(tmp_path, monkeypatch, script, reply="The shared cache.\n")

    assert _agents(outcome) == [
        ARCHITECTURE_REVIEWER,
        BRANCH_REVIEWER,
        SCREEN_REVIEWER,
        BRANCH_REVIEWER,
        REVIEW_CHECKER,
        IMPLEMENTER,
        SKEPTIC_REVIEWER,
    ]
    assert "## Q1 — Which cache?\n" in outcome.clarifications["question_1.md"]
    review = (review_index(BRANCH_REVIEWER), finding_file(BRANCH_REVIEWER, 1))
    assert _commits(outcome) == [
        *_ARCHITECTURE_CLEAN,
        _reviewed(*review),
        _REPORTED,
        # The answer is screened before it is used, which adds a line to the ledger.
        _flip("P0"),
        _reviewed(*review, check_file(BRANCH_REVIEWER), LEDGER),
        _flip("Bm"),
        _fixed("Code review", BRANCH_REVIEWER, "one.txt"),
        _flip("C"),
        _REPORTED,
        *_SKEPTIC_CLEAN,
    ]


def test_a_review_that_fails_its_check(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
        BRANCH_REVIEWER: [
            reviews(BRANCH_REVIEWER, [_FIX]),
            reviews(BRANCH_REVIEWER, [_FIX], draft=1),
        ],
        SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
        REVIEW_CHECKER: [
            checks(BRANCH_REVIEWER, passed=False),
            checks(BRANCH_REVIEWER, 1),
        ],
        IMPLEMENTER: [implements({"one.txt": "one\n"})],
    }
    outcome = _on_both_routes(tmp_path, monkeypatch, script)

    assert _agents(outcome) == [
        ARCHITECTURE_REVIEWER,
        *[BRANCH_REVIEWER, REVIEW_CHECKER] * 2,
        IMPLEMENTER,
        SKEPTIC_REVIEWER,
    ]
    assert "\nDraft 1.\n" in outcome.files[finding_file(BRANCH_REVIEWER, 1)]
    assert _commits(outcome) == [
        *_ARCHITECTURE_CLEAN,
        _reviewed(
            review_index(BRANCH_REVIEWER),
            finding_file(BRANCH_REVIEWER, 1),
            check_file(BRANCH_REVIEWER),
            check_file(BRANCH_REVIEWER, 1),
            LEDGER,
        ),
        _flip("Bm"),
        _fixed("Code review", BRANCH_REVIEWER, "one.txt"),
        _flip("C"),
        _REPORTED,
        *_SKEPTIC_CLEAN,
    ]


# --- a kill at a commit ---------------------------------------------------------------------------

_KILLED_SCRIPT: Final[Script] = {
    ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER, [_FIX])],
    IMPLEMENTER: [implements({"one.txt": "one\n"})],
}
_ITS_REVIEW: Final = _reviewed(
    review_index(ARCHITECTURE_REVIEWER), finding_file(ARCHITECTURE_REVIEWER, 1), LEDGER
)
_ITS_FIX: Final = _fixed("Architecture review", ARCHITECTURE_REVIEWER, "one.txt")


@pytest.mark.parametrize("headless", [False, True], ids=["session", "headless"])
@pytest.mark.parametrize("when", ["before", "ticked", "landed"])
@pytest.mark.parametrize(
    ("number", "made"), [(None, (_ITS_REVIEW,)), (1, (_ITS_REVIEW, _ITS_FIX))], ids=["own", "fix"]
)
def test_a_kill_at_a_commit_of_a_review(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    number: int | None,
    made: Sequence[_Commit],
    when: str,
    headless: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit("arch_review", number, landed=when == "landed", ticked=when == "ticked")
    if headless:
        run.script(_KILLED_SCRIPT)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "task", answers_in_a_terminal(_KILLED_SCRIPT))

    assert _commits(outcome_of(run)) == list(made if when == "landed" else made[:-1])
    if number is None:
        ticked = "A2g" in marked(run.read(LEDGER), "x")
    else:
        ticked = "1. [x] **Finding 1**" in run.read(review_index(ARCHITECTURE_REVIEWER))
    assert ticked == (when != "before")


# --- what the user changed ------------------------------------------------------------------------


def test_the_commits_of_a_review_leave_the_users_files_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    mine = f"{Path(check_file(BRANCH_REVIEWER)).parent.as_posix()}/mine.md"
    run.write("base.txt", "MINE\n")
    run.write(mine, "MINE\n")
    script = {
        ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
        BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER, [_FIX])],
        SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
        REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
        IMPLEMENTER: [implements({"one.txt": "one\n"})],
    }

    with run.stops_after("C2f"):
        action = drive_session(run, "task", answers_in_a_terminal(script))

    assert (action.kind, action.reason) == ("stopped", "stop"), action
    assert outcome_of(run).uncommitted == (" M base.txt", f"?? {mine}")
    assert (run.read("base.txt"), run.read(mine)) == ("MINE\n", "MINE\n")
    assert git(run.copy, "show", "HEAD:one.txt") == "one\n"


# --- the gates ------------------------------------------------------------------------------------

_LANE: Final = "state/test_run_logs/feat_x"
_ROUND_1: Final = "task_round_1"
_TWO_LAYERS: Final = Finding(2, "both", ("app", "general"))
_FAILS_ONCE: Final[Script] = {
    FIX_PLAN_WRITER: [writes_fix_plan([_FIX, _TWO_LAYERS])],
    ARCHITECTURE_REVIEWER: [checks_fix_plan()],
    IMPLEMENTER: [
        implements({"one.txt": "one\n"}),
        implements({"app/two.txt": "two\n"}),
        implements({"two.txt": "two\n"}),
    ],
}
_ITS_PLAN: Final = _reviewed(
    fix_plan(), fix_plan_finding(1), fix_plan_finding(2), fix_plan_review()
)
_FIX_1: Final[_Commit] = ("fix: Test fix 1 — fix", ("one.txt", fix_plan()))
_FIX_2: Final[_Commit] = ("fix: Test fix 2 — both", ("app/two.txt", fix_plan(), "two.txt"))


def _reviewed_run(root: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    root.mkdir(exist_ok=True)
    run = TaskPlanningRun(root, monkeypatch)
    run.restore_at_start()
    run.commit_reviews({"base.txt": "base\n"})
    return run


def _gate_commits(run: TaskPlanningRun) -> list[_Commit]:
    """Those after the reviews'."""
    found = [(each.subject, each.files) for each in outcome_of(run).commits]
    assert [subject for subject, _ in found[:2]] == ["fixture", "reviews"]
    return found[2:]


def _lane(run: TaskPlanningRun) -> set[str]:
    return {path.name for path in (run.copy / _LANE).iterdir()}


def test_a_failed_round_is_planned_fixed_and_passed_on_both_routes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    headless = _reviewed_run(tmp_path / "headless", monkeypatch)
    headless.gates(ends("fail"), ends("pass"))
    headless.script(_FAILS_ONCE)
    assert headless.drive(until="G") == _STOPPED

    terminal = _reviewed_run(tmp_path / "terminal", monkeypatch)
    terminal.gates(ends("fail"), ends("pass"))
    called = forbid_agent_cli(tmp_path / "terminal", monkeypatch)
    action = drive_session(terminal, "task", answers_in_a_terminal(_FAILS_ONCE))
    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    assert not called.exists()

    outcome = outcome_of(terminal)
    assert_same_outcome(replace(outcome_of(headless), observations=()), outcome)
    assert _agents(outcome) == [FIX_PLAN_WRITER, ARCHITECTURE_REVIEWER, *[IMPLEMENTER] * 3]
    assert _gate_commits(terminal) == [_ITS_PLAN, _FIX_1, _FIX_2, _flip("G")]
    assert outcome.files[fix_plan()].endswith(
        "1. [x] **Finding 1** — fix _(layer: general)_\n"
        "2. [x] **Finding 2** — both _(layer: app, general)_\n"
    )
    assert outcome.uncommitted == ()
    for run in (headless, terminal):
        assert run.starts() == [_ROUND_1, "task_round_2"]
        assert run.read(f"{_LANE}/{_ROUND_1}.verdict") == f"fail {_LANE}/{_ROUND_1}.log\n"


def test_a_plan_with_nothing_to_fix_is_answered_on_both_routes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = {FIX_PLAN_WRITER: [writes_fix_plan(), writes_fix_plan(draft=1, used=[1])]}
    headless = _reviewed_run(tmp_path / "headless", monkeypatch)
    headless.gates(ends("fail"), ends("pass"))
    headless.script(script)
    assert headless.drive(until="G") == _PARKED
    headless.answer(1, "The machine is back.\n")
    assert headless.drive(until="G") == _STOPPED_ANSWERED

    terminal = _reviewed_run(tmp_path / "terminal", monkeypatch)
    terminal.gates(ends("fail"), ends("pass"))
    answers = answers_in_a_terminal(script)
    action = drive_session(terminal, "task", answers, replies=["The machine is back.\n"])

    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    for run in (headless, terminal):
        assert _gate_commits(run) == [
            _reviewed(fix_plan()),
            _flip("P0"),
            _reviewed(fix_plan()),
            _flip("G"),
        ]
        assert run.starts() == [_ROUND_1, "task_round_2"]


def test_a_round_that_outlasts_two_calls_is_started_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.gates(runs_on())

    action = drive_session(run, "task", {}, while_waiting={2: lambda: run.finish_round("pass")})

    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    assert run.starts() == [_ROUND_1]
    assert _lane(run) == {f"{_ROUND_1}.{suffix}" for suffix in ("log", "commit", "verdict")}
    assert _gate_commits(run) == [_flip("G")]


def test_a_session_cut_during_a_round_hands_its_command_back_later(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.gates(runs_on())

    action = drive_session(run, "task", {}, cut=WaitCut(2))

    assert (action.kind, action.waiting_for) == ("wait", "task_round_1 is still running")
    run.finish_round("pass")
    status, out, err = hand_back(run, action)
    assert (status, err) == (0, "")
    assert read_action(out).next_entry == "Ds"
    assert run.starts() == [_ROUND_1]


def test_a_round_a_killed_driver_left_running_is_collected_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.gates(runs_on(kills_driver=True))
    run.script({})
    run.drive_until_killed()
    assert f"{_ROUND_1}.running" in _lane(run)

    action = drive_session(run, "task", {}, while_waiting={1: lambda: run.finish_round("pass")})

    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    assert run.starts() == [_ROUND_1]


def test_a_round_over_an_uncommitted_file_leaves_a_verdict_and_no_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.write("mine.txt", "MINE\n")
    run.gates(ends("pass"))

    action = drive_session(run, "task", {})

    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    assert _lane(run) == {f"{_ROUND_1}.log", f"{_ROUND_1}.verdict"}
    assert outcome_of(run).uncommitted == ("?? mine.txt",)


def _calls_the_gate_script(run: TaskPlanningRun) -> tuple[int, str]:
    ended = subprocess.run(
        ["bash", str(run.copy / "bin/run-test-suite.sh"), _ROUND_1],
        cwd=run.copy,
        capture_output=True,
        text=True,
        check=False,
    )
    assert ended.stderr == ""
    return ended.returncode, ended.stdout


def test_a_finished_verdict_is_answered_without_a_run_only_over_the_same_clean_tree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.gates(ends("fail"), ends("pass"), ends("pass"))
    failed = (1, f"fail {_LANE}/{_ROUND_1}.log\n")
    assert _calls_the_gate_script(run) == (3, "pending\n")
    assert _calls_the_gate_script(run) == failed
    run.write("state/note.md", "a note\n")
    commit(run.copy, [run.copy / "state/note.md"], "a note")
    assert _calls_the_gate_script(run) == failed
    assert run.starts() == [_ROUND_1]

    run.write("mine.txt", "MINE\n")
    assert _calls_the_gate_script(run) == (3, "pending\n")
    # That run left no `.commit`.
    assert _calls_the_gate_script(run) == (3, "pending\n")
    assert run.starts() == [_ROUND_1] * 3


def test_a_round_nobody_scripted_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    action = drive_session(run, "task", {})
    assert action.kind == "ask", action
    [(question, _)] = action.questions
    assert "run-test-suite.sh: fake_launcher: no step left" in question.read_text(encoding="utf-8")
    assert run.starts() == []


def test_the_session_plays_the_interactive_tests_and_goes_on_to_the_gates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.commit_reviews(tests_open=True)
    run.gates(ends("pass"))

    action = drive_session(run, "task", {})
    assert (action.kind, action.next_entry) == ("done", "E"), action
    assert run.starts() == []

    action = drive_session(run, "task", {}, tests=run.tests_pass)
    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    assert _gate_commits(run) == [_flip("E"), _flip("G")]


@pytest.mark.parametrize("headless", [False, True], ids=["session", "headless"])
@pytest.mark.parametrize(
    ("number", "when", "made"),
    [
        (None, "before", ()),
        (None, "landed", (_ITS_PLAN,)),
        (1, "before", (_ITS_PLAN,)),
        (1, "ticked", (_ITS_PLAN,)),
        (1, "landed", (_ITS_PLAN, _FIX_1)),
    ],
)
def test_a_kill_at_a_commit_of_a_test_fix_plan(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    number: int | None,
    when: str,
    made: Sequence[_Commit],
    headless: bool,
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.gates(ends("fail"))
    run.kill_at_commit("test_fix", number, landed=when == "landed", ticked=when == "ticked", j=1)
    if headless:
        run.script(_FAILS_ONCE)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "task", answers_in_a_terminal(_FAILS_ONCE))

    assert _gate_commits(run) == list(made)
    ticked = "1. [x] **Finding 1**" in run.read(fix_plan())
    assert ticked == (number == 1 and when != "before")


def test_a_kill_at_a_fix_waits_for_its_own_gate_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.gates(ends("fail"), ends("fail"))
    run.kill_at_commit("test_fix", 1, landed=True, j=2)
    script = {
        FIX_PLAN_WRITER: [writes_fix_plan([_FIX]), writes_fix_plan([_FIX], j=2)],
        ARCHITECTURE_REVIEWER: [checks_fix_plan(), checks_fix_plan(j=2)],
        IMPLEMENTER: [implements({"one.txt": "one\n"}), implements({"next.txt": "next\n"})],
    }

    drive_session_until_killed(run, "task", answers_in_a_terminal(script))

    assert _gate_commits(run) == [
        _reviewed(fix_plan(), fix_plan_finding(1), fix_plan_review()),
        _FIX_1,
        _reviewed(fix_plan(2), fix_plan_finding(1, j=2), fix_plan_review(j=2)),
        ("fix: Test fix 1 — fix", ("next.txt", fix_plan(2))),
    ]
