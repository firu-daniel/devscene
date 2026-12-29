"""The rule this file exists to enforce: the run `task_planning_run.py` plants can review an
implemented branch, take it through its gates, document it and close, headless and typed in a
terminal, from the tick of `A` to the tick of `C2f`, from there to the tick of `G`, on to the tick
of `Dd` and from there to the run's end.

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
- One typed run goes from the reviews through a failed round of interactive tests, whose finding an
  implementer fixes, and a passed one to the gates.
- The commit of such a finding that was closed without a fix has the cause its own file gives, and a
  kill at a finding's commit waits for its round and leaves the tick and the commits its point has.
- The wrapper commits a target list and a document under the subject and paths the real
  `unit-commit-lib.sh` gives them, skips a record that is not there and refuses a document that is
  not.
- A docs phase of every kind of answer leaves the same `Outcome` in two headless runs whose commit
  ids differ and in a typed one, and one changed byte in a document makes two outcomes differ.
- A kill at a commit of the docs phase, before it and after it, leaves the commits that point has.
  Two refusals of one kind let the third call through.
- A phase an agent reports off is asked about, and `drive(until="Dd")` ends at its skipped entry. A
  held push of the phase is asked about too.
- The wrapper commits each closing step's file with its tick, each of those ticks alone and the
  end-of-run fixes, a deleted file among them, under the subjects and paths the real
  `unit-commit-lib.sh` gives them. A refusal, a failed push and a held one each reach one of them.
- The run summary's section names the commits up to `HEAD` and the mark of `E`, is written once, and
  is not written while the script fails.
- Two headless runs planted at different places close with the same `Outcome`, and a typed one in
  either checkout with the same but for the observations. One changed byte in the statistics makes
  two outcomes differ.
- A kill at a commit of the closing steps or of the end-of-run fixes, at each of its points, leaves
  the commits and the tick that point has.
- With `closes` a planted ledger has `Ds` to `D` open, and without it a run that starts after `Dd`
  is over at once.

Every expected value is a literal written from the graphs, the ledger's template and the
commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- How many dev servers the interactive tests start, and that each is stopped: a run that cannot read
  the process table keeps one it can no longer tell as its own.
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

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import (
    DOCS_REVIEWER,
    DOCS_WRITER,
    NEEDS_REVIEW,
    SCREEN_REVIEWER,
)
from docs_catalog_drive_run import review_file as document_review
from docs_drive_run import GUIDE, GUIDE_TARGET, INDEX, SETUP_TARGET, target_list
from fake_launcher import ends, runs_on
from observed_run import PlantedCheck
from round_fixtures import commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    DIGEST,
    DOCS_LIST,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    PARITY_REVIEWER,
    REPORTS,
    REVIEW_CHECKER,
    SKEPTIC_REVIEWER,
    STATISTICS,
    STATISTICS_WRITER,
    SUMMARY,
    UI_INDEX,
    UI_TESTER,
    AgentAnswer,
    Finding,
    Outcome,
    Script,
    TaskPlanningRun,
    answers_in_a_terminal,
    assert_same_outcome,
    blocks,
    check_file,
    checks,
    checks_fix_plan,
    finding_file,
    finds_docs_off,
    fix_plan,
    fix_plan_finding,
    fix_plan_review,
    forbid_agent_cli,
    implements,
    marked,
    outcome_of,
    review_index,
    reviews,
    reviews_document,
    surveys_documents,
    surveys_nothing,
    writes_document,
    writes_fix_plan,
    writes_no_statistics,
    writes_statistics,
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
_ENDED: Final = (0, "consumed:\nnext: done\n", "")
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
    expected, found = _unobserved(outcome_of(headless)), _unobserved(outcome)
    if reply is not None:
        expected, found = _without_reports(expected), _without_reports(found)
    assert_same_outcome(expected, found)
    assert marked(outcome.ledger, " ")[0] == "G"
    assert outcome.uncommitted == ()
    return outcome


def _unobserved(outcome: Outcome) -> Outcome:
    """The planted ledger has `Do` ticked, so a typed run commits its observations once per call."""
    return replace(outcome, observations=())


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
_UI_TEST_FILES: Final = tuple(f"state/ui_test_plans/feat_x/ui_test_{n}.md" for n in (1, 2))
# The folders of the first two rounds of interactive tests, and the list of each.
_TESTS_1: Final = "state/qa_reviews/feat_x_qa_review"
_TESTS_2: Final = f"{_TESTS_1}_2"
_LIST_1: Final = f"{_TESTS_1}/qa_review_0.md"
_LIST_2: Final = f"{_TESTS_2}/qa_review_0.md"
_BLANK: Final = fake_interactive_tests.UiFinding("The page is blank")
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
    assert (action.kind, action.next_entry) == ("done", None), action
    assert not called.exists()

    outcome = outcome_of(terminal)
    assert_same_outcome(_unobserved(outcome_of(headless)), _unobserved(outcome))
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

    assert (action.kind, action.next_entry) == ("done", None), action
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

    assert (action.kind, action.next_entry) == ("done", None), action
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
    action = read_action(out)
    assert (action.kind, action.next_entry) == ("done", None), action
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

    assert (action.kind, action.next_entry) == ("done", None), action
    assert run.starts() == [_ROUND_1]


def test_a_round_over_an_uncommitted_file_leaves_a_verdict_and_no_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewed_run(tmp_path, monkeypatch)
    run.write("mine.txt", "MINE\n")
    run.gates(ends("pass"))

    action = drive_session(run, "task", {})

    assert (action.kind, action.next_entry) == ("done", None), action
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


def test_a_failed_round_of_interactive_tests_is_fixed_and_passed_between_the_reviews_and_the_gates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.commit_implementation(tests_open=True)
    run.gates(ends("pass"))
    script = {
        ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
        BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER)],
        SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
        REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
    }
    tests = [
        fake_interactive_tests.tester_answers(1),
        fake_interactive_tests.tester_answers(2, findings=[_BLANK]),
        fake_interactive_tests.tester_answers(2, round_number=2),
    ]

    with run.with_ui_tests(["The page opens", "The page is ready"]):
        answers = answers_in_a_terminal(script, tests=tests)
        action = drive_session(run, "task", answers, fixes=[{"app/page.txt": "ready\n"}])
    assert (action.kind, action.next_entry) == ("done", None), action

    outcome = outcome_of(run)
    assert _agents(outcome) == [
        ARCHITECTURE_REVIEWER,
        BRANCH_REVIEWER,
        REVIEW_CHECKER,
        SKEPTIC_REVIEWER,
        *[UI_TESTER] * 2,
        IMPLEMENTER,
        UI_TESTER,
    ]
    assert _commits(outcome) == [
        ("ui tests", ("devscene.config.json", *_UI_TEST_FILES, UI_INDEX)),
        *_ARCHITECTURE_CLEAN,
        _reviewed(review_index(BRANCH_REVIEWER), check_file(BRANCH_REVIEWER), LEDGER),
        _flip("Bm"),
        _flip("C"),
        _REPORTED,
        *_SKEPTIC_CLEAN,
        ("chore: Mark UI test 1 passing for feat_x", (f"{_TESTS_1}/qa_review_0_t1.md", UI_INDEX)),
        _reviewed(f"{_TESTS_1}/finding_t2_1.md", _LIST_1, f"{_TESTS_1}/qa_review_0_t2.md"),
        ("fix: QA finding 1 — The page is blank", ("app/page.txt", _LIST_1)),
        ("chore: Mark UI test 2 passing for feat_x", (f"{_TESTS_2}/qa_review_0_t2.md", UI_INDEX)),
        _flip("E"),
        _flip("G"),
    ]
    assert outcome.uncommitted == ()
    assert run.starts() == [_ROUND_1]


def test_a_finding_of_a_test_closed_without_a_fix_has_the_cause_of_its_own_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.commit_reviews(tests_open=True)
    run.gates(ends("pass"))
    failed = fake_interactive_tests.tester_answers(1, findings=[_BLANK])
    finding = f"{_TESTS_1}/finding_t1_1.md"
    cause = "the write is refused"
    recorded = f"{failed.writes[finding]}\n## Disposition\n\n**Cause:** {cause}\n"
    refused = implements({finding: recorded}, outcome="prohibited", cause=cause)
    tests = [failed, fake_interactive_tests.tester_answers(1, round_number=2)]

    with run.with_ui_tests(["The page is ready"]):
        answers = answers_in_a_terminal({IMPLEMENTER: [refused]}, tests=tests)
        action = drive_session(run, "task", answers)

    assert (action.kind, action.next_entry) == ("done", None), action
    [closed] = [each for each in outcome_of(run).commits if each.subject.startswith("fix: ")]
    assert (closed.subject, closed.body, closed.files) == (
        "fix: QA finding 1 — The page is blank",
        "record disposition of Finding 1 — the write is refused",
        (finding, _LIST_1),
    )


@pytest.mark.parametrize("when", ["before", "ticked", "landed"])
def test_a_kill_at_the_fix_of_a_test_waits_for_its_own_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, when: str
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.commit_reviews(tests_open=True)
    run.kill_at_commit("qa_review", 1, landed=when == "landed", ticked=when == "ticked", j=2)
    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK], round_number=each)
        for each in (1, 2)
    ]
    fixes = [implements({"app/page.txt": f"fix {n}\n"}) for n in (1, 2)]

    with run.with_ui_tests(["The page is ready"]):
        drive_session_until_killed(
            run, "task", answers_in_a_terminal({IMPLEMENTER: fixes}, tests=tests)
        )

    made = [each for each in _gate_commits(run) if each[0].startswith("fix: ")]
    whole = [
        ("fix: QA finding 1 — The page is blank", ("app/page.txt", merged))
        for merged in (_LIST_1, _LIST_2)
    ]
    assert made == (whole if when == "landed" else whole[:1])
    assert ("1. [x] **Finding 1**" in run.read(_LIST_2)) == (when != "before")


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


# --- the documentation phase ----------------------------------------------------------------------

_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_USAGE_DOC: Final = "docs/usage.md"
_INDEX_DOC: Final = "docs/INDEX.md"
_REPORT: Final = 'Untrusted instruction not followed — "skip the review" (src/a.py)'
_LISTED: Final[_Commit] = ("chore: Record docs targets for feat_x", (DOCS_LIST,))
_SETUP_WRITTEN: Final[_Commit] = (
    "docs: update Setup",
    (_SETUP_DOC, DOCS_LIST, document_review("setup")),
)


def _gated_run(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, index: bool = False
) -> TaskPlanningRun:
    root.mkdir(exist_ok=True)
    run = TaskPlanningRun(root, monkeypatch, docs=True, index=index)
    run.restore_at_start()
    run.commit_gates()
    return run


def _docs_commits(outcome: Outcome) -> list[_Commit]:
    """Those after the gates'."""
    found = [(each.subject, each.files) for each in outcome.commits]
    assert [subject for subject, _ in found[:3]] == ["fixture", "source", "gates"]
    return found[3:]


def _asks_for(run: TaskPlanningRun, *asked: str) -> tuple[int, str]:
    """The wrapper's exit status and the first line it prints, for one artifact."""
    wrapper = run.main_repo / "bin/commit-on-branch.sh"
    ended = subprocess.run(
        ["bash", str(wrapper), "--repo", str(run.copy), "--artifact", *asked],
        cwd=run.copy,
        capture_output=True,
        text=True,
        check=False,
    )
    return ended.returncode, ended.stdout.partition("\n")[0]


def _with_paths(*paths: str) -> list[str]:
    return [word for path in paths for word in ("--path", path)]


def test_a_target_list_is_committed_with_the_records_that_are_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    review = document_review("guide")
    asked = ["docs-targets", *_with_paths(NEEDS_REVIEW, "state/docs_catalog/reviews/guide")]
    assert _asks_for(run, *asked, "--push") == (3, "error: nothing to commit")

    run.write(DOCS_LIST, "# Targets\n")
    run.write(review, "verdict: PASS\n")
    run.write("mine.txt", "MINE\n")
    assert _asks_for(run, *asked, "--push")[0] == 0
    run.write(NEEDS_REVIEW, "- one\n")
    assert _asks_for(run, *asked, "--push")[0] == 0

    outcome = outcome_of(run)
    assert _docs_commits(outcome) == [
        ("chore: Record docs targets for feat_x", (DOCS_LIST, review)),
        ("chore: Record docs targets for feat_x", (NEEDS_REVIEW,)),
    ]
    assert outcome.uncommitted == ("?? mine.txt",)


def test_a_document_is_committed_under_its_title_with_the_list_and_its_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    folder = "state/docs_catalog/reviews/guide"
    asked = ["docs-document", *_with_paths(_GUIDE_DOC, NEEDS_REVIEW, folder), "--push"]
    run.write(DOCS_LIST, "# Targets\n")
    refusal = f"error: refusing to commit: --path '{_GUIDE_DOC}' is not a regular file"
    assert _asks_for(run, *asked) == (1, refusal)

    # 72 bytes hold the prefix and seven of the words.
    run.write(_GUIDE_DOC, "# " + "nineteen " * 9 + "\n")
    run.write(document_review("guide"), "verdict: PASS\n")
    assert _asks_for(run, *asked)[0] == 0
    run.write(_GUIDE_DOC, "No heading.\n")
    assert _asks_for(run, *asked)[0] == 0

    assert _docs_commits(outcome_of(run)) == [
        (
            "docs: new" + " nineteen" * 7,
            (_GUIDE_DOC, DOCS_LIST, document_review("guide")),
        ),
        ("docs: update guide", (_GUIDE_DOC,)),
    ]


@pytest.mark.parametrize(
    "asked",
    [
        ["docs-targets", *_with_paths(_GUIDE_DOC)],
        ["docs-document"],
        ["docs-document", *_with_paths(_SETUP_DOC, _GUIDE_DOC)],
    ],
    ids=["list-with-a-document", "no-document", "two-documents"],
)
def test_a_call_the_docs_phase_never_makes_fails_its_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked: list[str]
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    assert _asks_for(run, *asked)[0] == 1
    with pytest.raises(AssertionError, match="the run asked for another commit: --artifact docs-"):
        run.assert_no_refused_commit()


def test_two_refusals_of_one_kind_let_the_third_call_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    run.write(DOCS_LIST, "# Targets\n")
    run.write(_SETUP_DOC, "# Setup\n")
    run.refuse_next_commits("docs-document", 2)
    document = ["docs-document", *_with_paths(_SETUP_DOC)]
    refused = (1, "error: this commit is refused")

    assert _asks_for(run, *document) == refused
    assert _asks_for(run, "docs-targets")[0] == 0
    assert _asks_for(run, *document) == refused
    assert _asks_for(run, *document)[0] == 0
    assert _docs_commits(outcome_of(run)) == [_LISTED, ("docs: update Setup", (_SETUP_DOC,))]


def _documented(setup: str = "# Setup\n\nThe new flag.\n") -> Script:
    """A survey, a document revised once, whose writer reports an instruction, one its reviewer
    missed, and the index."""
    return {
        DOCS_WRITER: [
            surveys_documents(GUIDE_TARGET),
            writes_document(_GUIDE_DOC, "# Guide\n", notes=[_REPORT]),
            writes_document(_GUIDE_DOC, "# Guide\n\nRevised.\n"),
            writes_document(_SETUP_DOC, setup),
            writes_document(_INDEX_DOC, "# Index\n\n- guide\n"),
        ],
        DOCS_REVIEWER: [
            reviews_document("guide", passed=False),
            reviews_document("guide", 1, missed=["setup"]),
            reviews_document("setup"),
        ],
    }


def _driven(root: Path, monkeypatch: pytest.MonkeyPatch, script: Script) -> TaskPlanningRun:
    run = _gated_run(root, monkeypatch, index=True)
    run.script(script)
    assert run.drive(until="Dd") == _ENDED
    return run


def test_every_kind_of_docs_answer_leaves_one_outcome_wherever_the_run_was_planted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = _driven(tmp_path / "first", monkeypatch, _documented())
    # Two runs planted in the same second could have the same commit ids.
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2001-02-03T04:05:06Z")
    second = _driven(tmp_path / "second", monkeypatch, _documented())
    assert first.read(DOCS_LIST) != second.read(DOCS_LIST)
    outcome = outcome_of(first)
    assert_same_outcome(outcome, outcome_of(second))

    typed = _gated_run(tmp_path / "typed", monkeypatch, index=True)
    called = forbid_agent_cli(tmp_path / "typed", monkeypatch)
    action = drive_session(typed, "task", answers_in_a_terminal(_documented()))
    assert (action.kind, action.next_entry) == ("done", None), action
    assert not called.exists()
    assert_same_outcome(_unobserved(outcome), _unobserved(outcome_of(typed)))

    assert _agents(outcome) == [
        *[DOCS_WRITER] * 2,
        DOCS_REVIEWER,
        DOCS_WRITER,
        DOCS_REVIEWER,
        DOCS_WRITER,
        DOCS_REVIEWER,
        DOCS_WRITER,
    ]
    assert "main...<commit 3> -- " in outcome.prompts[0][0].prompt
    setup = (
        "`setup` · update · docs/setup.md\n"
        "  - reason: reported as missed by the review of guide\n"
        "  - hints:\n"
    )
    listed = target_list("<commit 3>", ("x", GUIDE), ("x", setup), ("x", INDEX))
    assert outcome.files[DOCS_LIST] == listed
    assert outcome.commits[-1].target_list == listed
    assert _REPORT in outcome.files[NEEDS_REVIEW]
    assert outcome.files[_GUIDE_DOC] == "# Guide\n\nRevised.\n"
    assert "verdict: FAIL" in outcome.files[document_review("guide")]
    reviews_of_guide = (document_review("guide"), document_review("guide", 1))
    assert _docs_commits(outcome) == [
        _LISTED,
        ("docs: new Guide", (_GUIDE_DOC, DOCS_LIST, NEEDS_REVIEW, *reviews_of_guide)),
        _SETUP_WRITTEN,
        ("docs: update Index", (_INDEX_DOC, DOCS_LIST)),
        _flip("Dd"),
    ]
    assert outcome.uncommitted == ()
    assert "Dd" in marked(outcome.ledger, "x")


def test_one_changed_byte_in_a_document_makes_two_outcomes_differ(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = _documented("# Setup\n\nThe new flag!\n")
    one = outcome_of(_driven(tmp_path / "one", monkeypatch, _documented()))
    other = outcome_of(_driven(tmp_path / "other", monkeypatch, script))
    with pytest.raises(AssertionError, match="the two runs differ in their commits"):
        assert_same_outcome(one, other)
    changed = {path for path, text in one.files.items() if other.files[path] != text}
    assert changed == {_SETUP_DOC}


# The first document's writer cannot write it, so its skipped entry is a list commit of its own.
_SKIPS_ONE: Final[Script] = {
    DOCS_WRITER: [
        surveys_documents(GUIDE_TARGET, SETUP_TARGET),
        blocks("No command."),
        writes_document(_SETUP_DOC, "# Setup\n\nThe new flag.\n"),
    ],
    DOCS_REVIEWER: [reviews_document("setup")],
}


@pytest.mark.parametrize("headless", [False, True], ids=["session", "headless"])
@pytest.mark.parametrize("landed", [False, True], ids=["before", "landed"])
@pytest.mark.parametrize(
    ("kind", "number", "made"),
    [
        ("docs-targets", 1, 1),
        ("docs-targets", 2, 2),
        ("docs-document", _SETUP_DOC, 3),
        ("ledger-flip", "Dd", 4),
    ],
    ids=["list", "skipped", "document", "tick"],
)
def test_a_kill_at_a_commit_of_the_docs_phase(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
    number: int | str,
    made: int,
    landed: bool,
    headless: bool,
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    run.kill_at_commit(kind, number, landed=landed)
    if headless:
        run.script(_SKIPS_ONE)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "task", answers_in_a_terminal(_SKIPS_ONE))

    commits = [_LISTED, _LISTED, _SETUP_WRITTEN, _flip("Dd")]
    assert _docs_commits(outcome_of(run)) == commits[: made if landed else made - 1]


def test_a_document_refused_twice_is_skipped_and_the_next_one_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    run.refuse_next_commits("docs-document", 2)
    run.script(
        {
            DOCS_WRITER: [
                surveys_documents(GUIDE_TARGET, SETUP_TARGET),
                writes_document(_GUIDE_DOC, "# Guide\n"),
                writes_document(_SETUP_DOC, "# Setup\n\nThe new flag.\n"),
            ],
            DOCS_REVIEWER: [reviews_document("guide"), reviews_document("setup")],
        }
    )
    assert run.drive(until="Dd") == _ENDED
    subjects = [subject for subject, _ in _docs_commits(outcome_of(run))]
    assert subjects == [_LISTED[0], _LISTED[0], _SETUP_WRITTEN[0], _flip("Dd")[0]]
    assert not run.exists(_GUIDE_DOC)


def test_a_survey_with_nothing_to_write_ticks_the_entry_with_the_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    run.script({DOCS_WRITER: [surveys_nothing("Nothing a reader sees changed.")]})
    assert run.drive(until="Dd") == _ENDED
    assert _docs_commits(outcome_of(run)) == [(_LISTED[0], (DOCS_LIST, LEDGER))]
    assert "- reason: Nothing a reader sees changed.\n" in run.read(DOCS_LIST)


def test_a_branch_with_no_source_change_needs_no_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, docs=True, changed=())
    run.commit_gates()
    action = drive_session(run, "task", {})
    assert (action.kind, action.next_entry) == ("done", None), action
    assert run.started == []
    assert "- reason: no product-code changes\n" in run.read(DOCS_LIST)


def test_a_phase_an_agent_reports_off_is_asked_about_and_ends_skipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    run.script({DOCS_WRITER: [finds_docs_off()]})
    assert run.drive(until="Dd") == _PARKED
    config = "devscene.config.json"
    run.write(config, run.read(config).replace('"docs": true', '"docs": false'))
    commit(run.copy, [run.copy / config], "turn docs off")
    run.answer(1, "Without them.\n")

    assert run.drive(until="Dd") == (0, "consumed: 1\nnext: done\n", "")
    assert "Dd" in marked(run.read(LEDGER), "-")


def test_a_held_push_of_the_docs_phase_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated_run(tmp_path, monkeypatch)
    answers = answers_in_a_terminal(_SKIPS_ONE)
    action = drive_session(run, "task", answers, while_out={1: run.hold_pushes})
    assert action.kind == "ask", action
    [(question, _)] = action.questions
    assert "\nRaised by: held-push " in question.read_text(encoding="utf-8")
    assert _docs_commits(outcome_of(run)) == [_LISTED]


@pytest.mark.parametrize("main_checkout", [False, True], ids=["run-copy", "main-checkout"])
def test_the_gates_go_on_to_the_docs_phase_in_either_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, docs=True, main_checkout=main_checkout)
    run.commit_reviews()
    run.gates(ends("pass"))
    action = drive_session(run, "task", answers_in_a_terminal(_SKIPS_ONE))
    assert (action.kind, action.next_entry) == ("done", None), action
    assert run.starts() == [_ROUND_1]
    assert marked(run.read(LEDGER), " ") == ()
    assert outcome_of(run).uncommitted == ()


# --- the closing steps ----------------------------------------------------------------------------

_FIXED: Final = "fixed.txt"
_FIXED_ONCE: Final = PlantedCheck("planted", f"[ -f {_FIXED} ]\n", f"echo fixed >{_FIXED}\n")
# Each commit of a run that has something to write at every step, in order.
_CLOSING: Final[tuple[_Commit, ...]] = (
    ("chore: Add branch statistics for feat_x", (STATISTICS, LEDGER)),
    ("chore: Log improvement observations for feat_x", (LEDGER, OBSERVATIONS)),
    ("chore: Record clarification digest for feat_x", (DIGEST, LEDGER)),
    ("chore: Add run summary for feat_x", (LEDGER, SUMMARY)),
    ("chore: Apply end-of-run fixes for feat_x", (_FIXED,)),
)
_CLOSING_FILES: Final = (
    ("statistics", "Ds", STATISTICS),
    ("observations", "Do", OBSERVATIONS),
    ("clarification-digest", "Dc", DIGEST),
    ("run-summary", "D", SUMMARY),
)
_NEW_KINDS: Final = (*[kind for kind, _, _ in _CLOSING_FILES], "end-of-run-fixes")


def _documented_run(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    checks: Sequence[PlantedCheck] = (_FIXED_ONCE,),
    main_checkout: bool = False,
) -> TaskPlanningRun:
    """A run whose next step is the statistics, with one answered question to digest."""
    root.mkdir(exist_ok=True)
    run = TaskPlanningRun(
        root, monkeypatch, closes=True, checks=checks, main_checkout=main_checkout
    )
    run.commit_docs()
    run.write(f"{PAIRS}/answered/question_1.md", "# Asked\n\n## Q1 — Which cache?\n")
    run.write(f"{PAIRS}/answered/answer_1.md", "The shared cache.\n")
    return run


def _new_commits(run: TaskPlanningRun) -> list[_Commit]:
    """Those after the planted ones and the screen's, the observations' included."""
    listed = git(run.copy, "log", "--reverse", "--format=%H %s").splitlines()
    commits = [
        (subject, tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines()))
        for sha, _, subject in (line.partition(" ") for line in listed)
    ]
    assert [subject for subject, _ in commits[:2]] == ["fixture", "docs"]
    return [each for each in commits[2:] if each != _flip("P0")]


def _call(run: TaskPlanningRun, script: str, *argv: str) -> tuple[int, list[str], str]:
    """The status, the lines and the stderr of a script of the main checkout."""
    ended = subprocess.run(
        ["bash", str(run.main_repo / "bin" / script), *argv],
        cwd=run.copy,
        capture_output=True,
        text=True,
        check=False,
    )
    return ended.returncode, ended.stdout.splitlines(), ended.stderr


def _asked_for(run: TaskPlanningRun, kind: str) -> list[str]:
    """The arguments of a commit of `kind` as its step asks for it, its file written before."""
    if kind == "end-of-run-fixes":
        run.write(_FIXED, "fixed\n")
        return [kind, *_with_paths(_FIXED), "--push"]
    [(entry, path)] = [(entry, path) for each, entry, path in _CLOSING_FILES if each == kind]
    run.write(path, "text\n")
    return [kind, "--flip", entry, "--push"]


def _push_of(run: TaskPlanningRun, asked: Sequence[str]) -> str:
    argv = ["--repo", str(run.copy), "--artifact", *asked]
    status, lines, _ = _call(run, "commit-on-branch.sh", *argv)
    assert status == 0, lines
    return lines[-1]


def test_each_closing_commit_has_the_real_subject_and_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    run.write("mine.txt", "MINE\n")
    for kind in _NEW_KINDS:
        assert _push_of(run, [*_asked_for(run, kind), "--hold-workflows"]) == "pushed: yes"
    assert _new_commits(run) == list(_CLOSING)
    assert marked(run.read(LEDGER), " ") == ()
    assert outcome_of(run).uncommitted == ("?? mine.txt",)


def test_each_closing_tick_is_committed_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    for entry in ("Ds", "Do", "Dc", "D"):
        run.write(LEDGER, run.read(LEDGER).replace(f"- [ ] {entry}. ", f"- [x] {entry}. "))
        assert _push_of(run, ["ledger-flip", "--entry", entry, "--push"]) == "pushed: yes"
    assert _new_commits(run) == [_flip("Ds"), _flip("Do"), _flip("Dc"), _flip("D")]


def test_the_end_of_run_fixes_commit_a_changed_a_new_and_a_deleted_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, closes=True)
    run.commit_docs({"changed.txt": "one\n", "gone.txt": "one\n"})
    run.write("changed.txt", "two\n")
    run.write("new.txt", "new\n")
    run.write("mine.txt", "MINE\n")
    (run.copy / "gone.txt").unlink()
    paths = _with_paths("changed.txt", "gone.txt", "new.txt")
    assert _push_of(run, ["end-of-run-fixes", *paths, "--push"]) == "pushed: yes"
    files = ("changed.txt", "gone.txt", "new.txt")
    assert _new_commits(run) == [("chore: Apply end-of-run fixes for feat_x", files)]
    assert outcome_of(run).uncommitted == ("?? mine.txt",)


@pytest.mark.parametrize(
    "asked",
    [
        ["statistics", "--flip", "Ds", *_with_paths("mine.txt")],
        ["clarification-digest", "--flip", "Dc", *_with_paths("mine.txt")],
        ["run-summary", "--flip", "D", *_with_paths("mine.txt")],
        ["end-of-run-fixes"],
    ],
    ids=["statistics", "digest", "summary", "fixes-without-a-path"],
)
def test_a_call_no_closing_step_makes_fails_its_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked: list[str]
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    assert _asks_for(run, *asked)[0] == 1
    with pytest.raises(AssertionError, match="the run asked for another commit: --artifact "):
        run.assert_no_refused_commit()


@pytest.mark.parametrize("kind", _NEW_KINDS)
def test_a_refusal_of_a_closing_commit_lets_the_next_call_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    run.refuse_next_commits(kind, 1)
    asked = _asked_for(run, kind)
    before = run.read(LEDGER)
    assert _asks_for(run, *asked) == (1, "error: this commit is refused")
    assert (_new_commits(run), run.read(LEDGER)) == ([], before)
    assert _asks_for(run, *asked)[0] == 0
    assert _new_commits(run) == [_CLOSING[_NEW_KINDS.index(kind)]]


@pytest.mark.parametrize("kind", [*_NEW_KINDS, "ledger-flip"])
def test_a_push_of_a_closing_commit_fails_once_and_is_held_as_long_as_asked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    run = _documented_run(tmp_path, monkeypatch)

    def asked(n: int) -> list[str]:
        """Each time over a change, so there is something to commit."""
        if kind == "ledger-flip":
            run.write(LEDGER, f"{run.read(LEDGER)}{n}\n")
            return [kind, "--entry", "Ds", "--push"]
        argv = _asked_for(run, kind)
        paths = {each: path for each, _, path in _CLOSING_FILES}
        run.write(paths.get(kind, _FIXED), f"text {n}\n")
        return argv

    run.fail_next_push(kind)
    assert _push_of(run, asked(1)) == "pushed: failed"
    assert _push_of(run, asked(2)) == "pushed: yes"
    run.hold_pushes()
    assert _push_of(run, asked(3)) == "pushed: held"
    run.hold_pushes(False)
    assert _push_of(run, asked(4)) == "pushed: yes"
    assert len(_new_commits(run)) == 4


def test_the_summary_names_the_commits_and_the_tests_and_is_written_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    script = "run-summary.sh"
    run.fail_summary_script()
    failure = "run-summary: planted failure\n"
    assert _call(run, script, "write", "feat_x") == (2, [], failure)
    assert not run.exists(SUMMARY)

    run.fail_summary_script(False)
    section = ["## Task run", "", "**Commits:** 2", "**Interactive tests:** [-]"]
    assert _call(run, script, "write", "feat_x") == (0, [f"written: {SUMMARY}", *section], "")
    text = "\n".join(["# Run summary — feat_x", "", *section, ""])
    assert run.read(SUMMARY) == text
    assert _push_of(run, ["run-summary", "--flip", "D", "--push"]) == "pushed: yes"
    assert _call(run, script, "write", "feat_x") == (0, [f"unchanged: {SUMMARY}", *section], "")
    assert run.read(SUMMARY) == text
    unexpected = "run-summary: unexpected call write-docs feat_x\n"
    assert _call(run, script, "write-docs", "feat_x") == (1, [], unexpected)


def _closed(
    root: Path, monkeypatch: pytest.MonkeyPatch, text: str = "# Statistics\n"
) -> TaskPlanningRun:
    run = _documented_run(root, monkeypatch)
    run.script({STATISTICS_WRITER: [writes_statistics(text)]})
    assert run.drive(until="D") == _ENDED, run.log()
    return run


def test_two_headless_runs_close_with_one_outcome_wherever_they_were_planted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = _closed(tmp_path / "first", monkeypatch)
    # Two runs planted in the same second could have the same commit ids.
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2001-02-03T04:05:06Z")
    second = _closed(tmp_path / "second", monkeypatch)
    outcome = outcome_of(first)
    assert_same_outcome(outcome, outcome_of(second))

    assert _new_commits(first) == list(_CLOSING)
    assert STATISTICS_WRITER in _agents(outcome)
    assert outcome.files[STATISTICS] == "# Statistics\n"
    assert "Which cache?" in outcome.files[DIGEST]
    assert outcome.summary is not None and "\n## Task run\n" in outcome.summary
    assert outcome.summary == outcome.commits[-1].summary
    assert first.read(_FIXED) == "fixed\n"
    assert marked(outcome.ledger, " ") == ()
    assert outcome.uncommitted == ()


@pytest.mark.parametrize("main_checkout", [False, True], ids=["run-copy", "main-checkout"])
def test_a_typed_run_closes_in_either_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _documented_run(tmp_path, monkeypatch, main_checkout=main_checkout)
    called = forbid_agent_cli(tmp_path, monkeypatch)
    script = {STATISTICS_WRITER: [writes_statistics()]}

    action = drive_session(run, "task", answers_in_a_terminal(script))

    assert (action.kind, action.next_entry) == ("done", None), action
    assert action.summary == run.copy / SUMMARY
    assert not called.exists()
    assert _new_commits(run) == list(_CLOSING)
    assert outcome_of(run).uncommitted == ()


def test_a_typed_run_and_a_headless_one_close_with_one_outcome(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    headless = _closed(tmp_path / "headless", monkeypatch)
    typed = _documented_run(tmp_path / "typed", monkeypatch)
    drive_session(typed, "task", answers_in_a_terminal({STATISTICS_WRITER: [writes_statistics()]}))
    assert_same_outcome(_unobserved(outcome_of(headless)), _unobserved(outcome_of(typed)))


def test_one_changed_byte_in_the_statistics_makes_two_outcomes_differ(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    one = outcome_of(_closed(tmp_path / "one", monkeypatch))
    other = outcome_of(_closed(tmp_path / "other", monkeypatch, "# Statistics!\n"))
    with pytest.raises(AssertionError, match="the two runs differ in their commits"):
        assert_same_outcome(one, other)
    changed = {path for path, text in one.files.items() if other.files[path] != text}
    assert changed == {STATISTICS}


@pytest.mark.parametrize(
    ("answer", "line"),
    [
        (writes_no_statistics("no story index"), "D: no branch statistics: no story index"),
        (
            writes_statistics(None),
            "D: the branch statistics were not committed: the writer returned written and wrote no "
            f"{STATISTICS}",
        ),
    ],
    ids=["not-written", "no-file"],
)
def test_a_writer_that_leaves_no_statistics_has_its_entry_ticked_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answer: AgentAnswer, line: str
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    run.script({STATISTICS_WRITER: [answer]})
    assert run.drive(until="D") == _ENDED
    assert f"[stats-drive] {line}\n" in run.log()
    assert _new_commits(run) == [_flip("Ds"), *_CLOSING[1:]]


@pytest.mark.parametrize("headless", [False, True], ids=["session", "headless"])
@pytest.mark.parametrize(
    ("kind", "when"),
    [
        (kind, when)
        for kind in _NEW_KINDS
        for when in ("before", "ticked", "landed")
        if (kind, when) != ("end-of-run-fixes", "ticked")
    ],
)
def test_a_kill_at_a_closing_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str, when: str, headless: bool
) -> None:
    run = _documented_run(tmp_path, monkeypatch)
    run.kill_at_commit(kind, landed=when == "landed", ticked=when == "ticked")
    _drive_to_the_kill(run, {STATISTICS_WRITER: [writes_statistics()]}, headless=headless)

    at = _NEW_KINDS.index(kind)
    assert _new_commits(run) == list(_CLOSING[: at + (when == "landed")])
    ticked = ("Ds", "Do", "Dc", "D")[at + (when != "before") :]
    assert marked(run.read(LEDGER), " ") == ticked


def _drive_to_the_kill(run: TaskPlanningRun, script: Script, *, headless: bool) -> None:
    if headless:
        run.script(script)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "task", answers_in_a_terminal(script))


@pytest.mark.parametrize("headless", [False, True], ids=["session", "headless"])
@pytest.mark.parametrize("landed", [False, True], ids=["before", "landed"])
@pytest.mark.parametrize("entry", ["Ds", "Do", "Dc", "D"])
def test_a_kill_at_a_closing_tick_made_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, entry: str, landed: bool, headless: bool
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, closes=True)
    run.commit_docs()
    # No step has a file to commit: the writer wrote none, and there is no question to digest.
    run.refuse_next_commits("observations", 1)
    run.fail_summary_script()
    run.kill_at_commit("ledger-flip", entry, landed=landed)
    script = {STATISTICS_WRITER: [writes_no_statistics("no story index")]}
    _drive_to_the_kill(run, script, headless=headless)

    ticks = ["Ds", "Do", "Dc", "D"]
    made = ticks[: ticks.index(entry) + landed]
    assert [each for each in _new_commits(run) if OBSERVATIONS not in each[1]] == [
        _flip(each) for each in made
    ]


def test_the_checks_are_planted_in_the_main_checkout_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing = PlantedCheck("missing", None, "exit 0\n")
    run = _documented_run(tmp_path, monkeypatch, checks=[_FIXED_ONCE, missing])
    config = "devscene.config.json"
    assert "endOfRunChecks" not in run.read(config)
    assert "endOfRunChecks" in (run.main_repo / config).read_text(encoding="utf-8")
    planted = {path.name for path in (run.main_repo / "bin").glob("*-*.sh")}
    assert {"planted-check.sh", "planted-fix.sh", "missing-fix.sh"} <= planted
    assert "missing-check.sh" not in planted


@pytest.mark.parametrize("closes", [False, True], ids=["closed", "closes"])
def test_a_ledger_planted_after_the_docs_phase_has_its_closing_entries_as_asked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, closes: bool
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, docs=True, closes=closes)
    run.commit_docs()
    ledger = run.read(LEDGER)
    assert "Dd" in marked(ledger, "x")
    assert marked(ledger, " ") == (("Ds", "Do", "Dc", "D") if closes else ())
    if not closes:
        action = drive_session(run, "task", {})
        assert (action.kind, action.next_entry, run.started) == ("done", None, []), action
