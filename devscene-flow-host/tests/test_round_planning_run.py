"""The rule this file exists to enforce: the round `round_planning_run.py` plants can go through its
interactive tests typed in a terminal, and through its gates, its documentation phase and its
closing steps, headless and typed, from a resolved `R4` to the tick of `RG`, from there to those of
`R5d` and `R5o`, and on to the round's end.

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
- One typed drive goes from the update through a failed test round, the reviewed fix of its finding
  and a passed one to the gates, and no dev server is left. Each commit has the real library's
  subject and its own files. A failed and a passed review of such a fix are each the one of the test
  round and the number they were scripted for.
- A kill and a refusal at the commit of a passed test, of a failed test round's list, of a fix of
  that list and of the tick of `R4` each reach the one they name.
- `stops_before_gates` ends a typed drive there, after the tick of `R4` or, with that entry skipped,
  of `RU`, and its `STOP` file is gone afterwards. Without a UI-test plan `R4` is ticked at once.
- A survey, a revised document, one its reviewer missed and the index leave the same `Outcome` on
  both routes. A headless drive ends once `R5d` is committed: alone, with the list of a survey that
  found nothing, or skipped.
- The planted wrapper's commits of the documentation phase have the real library's subjects and the
  paths of the call. A document that is no regular file is refused, which is no call the run should
  not have made; a record outside the state directory is one.
- A kill at the list's first commit, at a skipped target's, at a document's and at the tick of
  `R5d`, before it and after it, leaves the commits that point has. A refusal, once or for good,
  reaches the one commit it names. A held push is asked about right after that commit, and a lost
  branch is lost from that commit on.
- The sections `plant_gated` puts in the target list read back by `records/docs_targets.py`, and the
  round's survey starts from the last one's `surveyed` commit. With no file in `changed` there is no
  survey.
- `plant_documented` leaves at `HEAD` every entry up to `R5d` resolved and the statistics it was
  given, and the first agent out is the statistics writer.
- The statistics and the observations leave the same `Outcome` on both routes, the observations
  apart. A headless drive ends once `R5o` is committed, with the file or alone.
- The planted wrapper's commits of the two steps, and the lone ticks of their entries, have the real
  library's subjects and files. A refusal, a held push, a lost branch and a kill, before it and
  after it, each reach the one they name. Two refusals in one round each reach their own. A changed
  answer is that of the one call it names. A call no closing step makes fails its case.
- A note `notes_tests` left before the drive is in the round's observations, and git never sees the
  notes file.
- `plant_observed` leaves at `HEAD` every entry up to `R5o` resolved and the digest and the summary
  it was given, and git never sees the questions. The first step is the digest, and a drive of
  either route can be ended after it.
- From there both routes go to the round's end by themselves, starting no agent, and leave the same
  `Outcome`, the summary apart. Its section is the real command's.
- A kill, a refusal and a held push each reach the one commit of the round's end they name, the lone
  ticks included. A call the summary script does not take fails its case.
- After `resolve_closing_steps` a typed drive has nothing to do and ends by itself.

Every expected value is a literal written from the graph, the ledger's template and the
commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- What a killed round does next, and every other way the two routes could differ.
"""

import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

import fake_interactive_tests
from devscene_flow_host.records.docs_targets import (
    DocsTarget,
    DocsTargets,
    NoDocsTargetList,
    SkippedTarget,
    SurveySection,
    earlier_sections,
    read_docs_targets,
)
from docs_catalog_drive_run import DOCS_REVIEWER, DOCS_WRITER, NEEDS_REVIEW, ScriptedAnswer
from docs_catalog_drive_run import review_file as document_review
from docs_drive_run import (
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    ROUND_1,
    ROUND_2,
    SETUP,
    SETUP_TARGET,
    section_list,
    survey_section,
)
from fake_launcher import ends, runs_on
from fix_plan_drive_run import LEDGER
from review_docs_drive_run import PlantedSection
from round_fixtures import commit, git
from round_planning_run import (
    LAYER_REVIEWER,
    CommitName,
    GateCommit,
    RoundPlanningRun,
    UiFindings,
    UiPass,
    assert_same_outcome,
    finds_no_ui,
    gate_fix_review_file,
    gate_key,
    outcome_of,
    reviews_test_fix,
    reviews_test_round_fix,
    updates_statistics,
    updates_ui_tests,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    DIGEST,
    DOCS_LIST,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    OBSERVATIONS,
    STATISTICS,
    STATISTICS_WRITER,
    SUMMARY,
    UI_INDEX,
    UI_TESTER,
    UI_WRITER,
    Finding,
    Outcome,
    Script,
    answers_in_a_terminal,
    blocks,
    checks_fix_plan,
    finds_docs_off,
    fix_plan,
    fix_plan_finding,
    fix_plan_review,
    forbid_agent_cli,
    implements,
    marked,
    reviews_document,
    surveys_documents,
    surveys_nothing,
    writes_document,
    writes_fix_plan,
    writes_no_statistics,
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


def _drive_typed(
    run: RoundPlanningRun,
    script: Script,
    *,
    until: str,
    while_waiting: Mapping[int, Callable[[], None]] | None = None,
    tests: Sequence[ScriptedAnswer] = (),
    fixes: Sequence[Mapping[str, str]] = (),
) -> None:
    """A typed drive that ends once `until` is committed. `tests` are the tester's answers."""
    answers = answers_in_a_terminal(script, tests=tests)
    with run.stops_after(until):
        action = drive_session(
            run, "user_review", answers, while_waiting=while_waiting, fixes=fixes
        )
    assert (action.kind, action.reason) == ("stopped", "stop"), action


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
    _drive_typed(terminal, _fails_once(number), until="RG")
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

    _drive_typed(run, _fails_once(), until="RG")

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

    _drive_typed(run, {}, until="RG", while_waiting={3: lambda: run.finish_round("pass")})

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
    with run.stops_after("RG"):
        status, out, err = hand_back(run, action)

    assert (status, err) == (0, "")
    assert "\naction: stopped\nreason: stop\n" in out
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


_TESTS_1: Final = "state/qa_reviews/feat_x_qa_review"
_TESTS_2: Final = f"{_TESTS_1}_2"
_BLANK: Final = fake_interactive_tests.UiFinding("The page is blank")
_UPDATE_TICKED: Final[_Commit] = ("chore: Flow progress RU for feat_x", (LEDGER,))
_TESTS_TICKED: Final[_Commit] = ("chore: Flow progress R4 for feat_x", (LEDGER,))
_TEST_1_PASSED: Final[_Commit] = (
    "chore: Mark UI test 1 passing for feat_x",
    (f"{_TESTS_1}/qa_review_0_t1.md", UI_INDEX),
)


def _listed(test: int) -> _Commit:
    """The commit of the first test round's list, whose one finding is `test`'s."""
    files = (f"finding_t{test}_1.md", "qa_review_0.md", f"qa_review_0_t{test}.md")
    return "chore: add code review for feat_x", tuple(f"{_TESTS_1}/{each}" for each in files)


def _test_fixed(folder: str = _TESTS_1, *, reviews: int = 1) -> _Commit:
    """The commit of the fix of the one finding listed in `folder`, reviewed so many times."""
    item = f"{folder.replace('/qa_reviews/', '/qa_review_point_reviews/')}/item_1"
    files = ("src/page.txt", f"{folder}/qa_review_0.md")
    reviewed = tuple(f"{item}/review_{n}.md" for n in range(reviews))
    return "fix: QA finding 1 — The page is blank", (*files, *reviewed)


def test_a_failed_test_round_is_fixed_and_passed_between_the_update_and_the_gates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=True)
    run.gates(ends("pass"))
    tests = [
        fake_interactive_tests.tester_answers(1),
        fake_interactive_tests.tester_answers(2, findings=[_BLANK]),
        fake_interactive_tests.tester_answers(2, round_number=2),
    ]
    script: Script = {UI_WRITER: [updates_ui_tests()]}

    with run.with_ui_tests(["The page opens", "The page is ready"]) as servers:
        fixes = [{"src/page.txt": "ready\n"}]
        _drive_typed(run, script, until="RG", tests=tests, fixes=fixes)
        # One for each test round.
        assert (len(servers.starts()), servers.alive()) == (2, ())

    outcome = outcome_of(run)
    assert [each.agent for (each,) in outcome.prompts] == [
        UI_WRITER,
        *[UI_TESTER] * 2,
        IMPLEMENTER,
        LAYER_REVIEWER,
        UI_TESTER,
    ]
    assert _commits(run) == _sorted(
        _UPDATE_TICKED,
        _TEST_1_PASSED,
        _listed(2),
        _test_fixed(),
        (
            "chore: Mark UI test 2 passing for feat_x",
            (f"{_TESTS_2}/qa_review_0_t2.md", UI_INDEX),
        ),
        _TESTS_TICKED,
        _PASSED,
    )
    assert "1. [x] **Finding 1**" in run.read(f"{_TESTS_1}/qa_review_0.md")
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RU", "R4", "RG")
    assert outcome.uncommitted == ()
    assert run.starts() == [_ROUND_1]


def test_the_scripted_reviews_of_a_test_rounds_fixes_are_each_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=True)
    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK]),
        fake_interactive_tests.tester_answers(1, findings=[_BLANK], round_number=2),
        fake_interactive_tests.tester_answers(1, round_number=3),
    ]
    reviews = [
        reviews_test_round_fix(1, passed=False, layer="app"),
        reviews_test_round_fix(1, 1, layer="app"),
        reviews_test_round_fix(1, folder=2),
    ]
    script: Script = {UI_WRITER: [updates_ui_tests()], LAYER_REVIEWER: reviews}

    with run.with_ui_tests(["The page opens"]):
        fixes = [{"src/page.txt": f"fix {n}\n"} for n in (1, 2, 3)]
        _drive_typed(run, script, until="R4", tests=tests, fixes=fixes)

    assert [each.agent for (each,) in outcome_of(run).prompts] == [
        *(UI_WRITER, UI_TESTER),
        *[IMPLEMENTER, LAYER_REVIEWER] * 2,
        *(UI_TESTER, IMPLEMENTER, LAYER_REVIEWER, UI_TESTER),
    ]
    fixed = [each for each in _commits(run) if each[0].startswith("fix: ")]
    assert fixed == _sorted(_test_fixed(reviews=2), _test_fixed(_TESTS_2))


def _answers_up_to(at: CommitName) -> dict[str, list[ScriptedAnswer]]:
    """What the agents answer so that a round with one test asks for the commit `at`."""
    findings = [_BLANK] if isinstance(at, UiFindings) else []
    tests = [fake_interactive_tests.tester_answers(1, findings=findings)]
    script: Script = {
        UI_WRITER: [updates_ui_tests()],
        IMPLEMENTER: [implements({"src/page.txt": "ready\n"})],
    }
    return answers_in_a_terminal(script, tests=tests)


# Each commit of the interactive tests, with the round's commits up to it.
_TESTING: Final[Mapping[CommitName, tuple[_Commit, ...]]] = {
    UiPass(1): (_UPDATE_TICKED, _TEST_1_PASSED),
    UiFindings(1): (_UPDATE_TICKED, _listed(1)),
    UiFindings(1, 1): (_UPDATE_TICKED, _listed(1), _test_fixed()),
    "ledger-flip-R4": (_UPDATE_TICKED, _TEST_1_PASSED, _TESTS_TICKED),
}


@pytest.mark.parametrize(
    ("at", "when"),
    [
        *((at, when) for at in _TESTING for when in ("before", "landed")),
        # The wrapper ticks nothing in the two other commits.
        (UiPass(1), "ticked"),
        (UiFindings(1, 1), "ticked"),
    ],
)
def test_a_kill_at_a_commit_of_the_interactive_tests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: CommitName, when: str
) -> None:
    made = _TESTING[at]
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=True)
    run.kill_at_commit(at, landed=when == "landed", ticked=when == "ticked")

    with run.with_ui_tests(["The page opens"]):
        drive_session_until_killed(run, "user_review", _answers_up_to(at))

    assert _commits(run) == _sorted(*(made if when == "landed" else made[:-1]))
    if isinstance(at, UiPass):
        assert ("1. [x] **Test 1**" in run.read(UI_INDEX)) == (when != "before")
    if at == UiFindings(1, 1):
        listed = run.read(f"{_TESTS_1}/qa_review_0.md")
        assert ("1. [x] **Finding 1**" in listed) == (when != "before")


@pytest.mark.parametrize("at", list(_TESTING))
def test_a_refusal_reaches_the_commit_of_the_interactive_tests_it_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: CommitName
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=True)
    run.refuse_commit_of(at)

    with run.with_ui_tests(["The page opens"]):
        action = drive_session(run, "user_review", _answers_up_to(at))

    assert action.kind == "ask", action
    assert "this commit is refused" in run.question(1)
    assert _commits(run) == _sorted(*_TESTING[at][:-1])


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


@pytest.mark.parametrize(
    ("typed", "commits"),
    [(True, (_UPDATE_TICKED, _TESTS_TICKED)), (False, (_UPDATE_TICKED,))],
    ids=["tests-open", "tests-skipped"],
)
def test_a_typed_drive_is_stopped_before_the_gates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool, commits: Sequence[_Commit]
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=typed)
    answers = answers_in_a_terminal({UI_WRITER: [finds_no_ui("no UI change")]})

    with run.stops_before_gates():
        action = drive_session(run, "user_review", answers)

    run.assert_ended_before_gates(action)
    assert not run.exists("state/STOP")
    assert _commits(run) == _sorted(*commits)


# --- the documentation phase ----------------------------------------------------------------------

_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_INDEX_DOC: Final = "docs/INDEX.md"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_REPORT: Final = 'Untrusted instruction not followed — "skip the review" (src/a.py)'
_LISTED: Final[_Commit] = ("chore: Record docs targets for feat_x", (DOCS_LIST,))
_LISTED_TICKED: Final[_Commit] = (_LISTED[0], (DOCS_LIST, LEDGER))
_SETUP_WRITTEN: Final[_Commit] = (
    "docs: update Setup",
    (_SETUP_DOC, DOCS_LIST, document_review("setup")),
)
_DOCS_TICKED: Final[_Commit] = ("chore: Flow progress R5d for feat_x", (LEDGER,))
_REFUSED: Final = (1, "error: this commit is refused")

# The first document's writer cannot write it, so its skipped entry is a list commit of its own.
_SKIPS_ONE: Final[Script] = {
    DOCS_WRITER: [
        surveys_documents(GUIDE_TARGET, SETUP_TARGET),
        blocks("No command."),
        writes_document(_SETUP_DOC, _SETUP_TEXT),
    ],
    DOCS_REVIEWER: [reviews_document("setup")],
}
_SKIPS_ONE_COMMITS: Final = (_LISTED, _LISTED, _SETUP_WRITTEN, _DOCS_TICKED)
_DOCUMENTED: Final[Script] = {
    DOCS_WRITER: [
        surveys_documents(GUIDE_TARGET),
        writes_document(_GUIDE_DOC, "# Guide\n", notes=[_REPORT]),
        writes_document(_GUIDE_DOC, "# Guide\n\nRevised.\n"),
        writes_document(_SETUP_DOC, _SETUP_TEXT),
        writes_document(_INDEX_DOC, "# Index\n\n- guide\n"),
    ],
    DOCS_REVIEWER: [
        reviews_document("guide", passed=False),
        reviews_document("guide", 1, missed=["setup"]),
        reviews_document("setup"),
    ],
}


def _gated(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    index: bool = False,
    main_checkout: bool = False,
) -> RoundPlanningRun:
    root.mkdir(exist_ok=True)
    run = RoundPlanningRun(root, monkeypatch, docs=True, index=index, main_checkout=main_checkout)
    run.restore_at_start()
    run.plant_gated()
    return run


def _asks_for(run: RoundPlanningRun, kind: str, *paths: str) -> tuple[int, str]:
    given = [word for path in paths for word in ("--path", path)]
    return _called(run, "--artifact", kind, *given, "--push")


def test_every_kind_of_docs_answer_leaves_one_outcome_on_both_routes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    headless = _gated(tmp_path / "headless", monkeypatch, index=True)
    headless.script(_DOCUMENTED)
    assert headless.drive_headless(until="R5d") == _STOPPED

    typed = _gated(tmp_path / "typed", monkeypatch, index=True)
    called = forbid_agent_cli(tmp_path / "typed", monkeypatch)
    _drive_typed(typed, _DOCUMENTED, until="R5d")
    assert not called.exists()

    outcome = outcome_of(typed)
    assert_same_outcome(_unobserved(outcome_of(headless)), _unobserved(outcome))
    assert [each.agent for (each,) in outcome.prompts] == [
        *[DOCS_WRITER] * 2,
        DOCS_REVIEWER,
        DOCS_WRITER,
        DOCS_REVIEWER,
        DOCS_WRITER,
        DOCS_REVIEWER,
        DOCS_WRITER,
    ]
    missed = (
        "`setup` · update · docs/setup.md\n"
        "  - reason: reported as missed by the review of guide\n"
        "  - hints:\n"
    )
    # The base, the changed source and the planted round.
    own = survey_section(ROUND_1, "<commit 3>", ("x", GUIDE), ("x", missed), ("x", INDEX))
    assert outcome.files[DOCS_LIST] == section_list(own)
    assert _REPORT in outcome.files[NEEDS_REVIEW]
    reviews_of_guide = (document_review("guide"), document_review("guide", 1))
    assert _commits(typed) == _sorted(
        _LISTED,
        ("docs: new Guide", (_GUIDE_DOC, DOCS_LIST, NEEDS_REVIEW, *reviews_of_guide)),
        _SETUP_WRITTEN,
        ("docs: update Index", (_INDEX_DOC, DOCS_LIST)),
        _DOCS_TICKED,
    )
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RG", "R5d")
    assert outcome.uncommitted == ()


@pytest.mark.parametrize("main_checkout", [False, True], ids=["run-copy", "main-checkout"])
def test_the_gates_go_on_to_the_docs_phase_in_either_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, docs=True, main_checkout=main_checkout)
    run.plant_updated()
    run.gates(ends("pass"))

    _drive_typed(run, _SKIPS_ONE, until="R5d")

    assert run.starts() == [_ROUND_1]
    assert _commits(run) == _sorted(_PASSED, *_SKIPS_ONE_COMMITS)
    assert outcome_of(run).uncommitted == ()


def test_a_headless_drive_ends_at_the_tick_of_rg_with_the_docs_phase_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, docs=True)
    run.plant_updated()
    run.gates(ends("pass"))
    run.script({})
    assert run.drive_headless(until="RG") == _STOPPED
    assert _commits(run) == [_PASSED]
    assert "R5d" in marked(run.read(LEDGER), " ")


def test_a_survey_with_nothing_to_write_ends_the_drive_with_the_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.script({DOCS_WRITER: [surveys_nothing("Nothing a reader sees changed.")]})
    assert run.drive_headless(until="R5d") == _STOPPED
    assert _commits(run) == _sorted(_LISTED_TICKED)
    assert "- reason: Nothing a reader sees changed.\n" in run.read(DOCS_LIST)


def test_a_phase_an_agent_reports_off_is_asked_about_and_ends_skipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.script({DOCS_WRITER: [finds_docs_off()]})
    assert run.drive_headless(until="R5d") == (3, "stopped: park\n", "")
    config = "devscene.config.json"
    run.write(config, run.read(config).replace('"docs": true', '"docs": false'))
    commit(run.copy, [run.copy / config], "turn docs off")
    run.answer(1, "Without them.\n")

    assert run.drive_headless(until="R5d") == (3, "stopped: stop\nconsumed: 1\n", "")
    assert "R5d" in marked(run.read(LEDGER), "-")


# --- the wrapper's calls of the documentation phase -----------------------------------------------


def test_a_target_list_is_committed_with_the_records_that_are_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated(tmp_path, monkeypatch)
    review = document_review("guide")
    asked = ("docs-targets", NEEDS_REVIEW, "state/docs_catalog/reviews/guide")
    assert _asks_for(run, *asked) == (3, "error: nothing to commit")

    run.write(DOCS_LIST, "# Targets\n")
    run.write(review, "verdict: PASS\n")
    run.write("mine.txt", "MINE\n")
    assert _asks_for(run, *asked)[0] == 0
    run.write(NEEDS_REVIEW, "- one\n")
    assert _asks_for(run, *asked)[0] == 0

    assert _commits(run) == _sorted(
        (_LISTED[0], (DOCS_LIST, review)), (_LISTED[0], (NEEDS_REVIEW,))
    )
    assert outcome_of(run).uncommitted == ("?? mine.txt",)


def test_a_document_is_committed_under_its_title_with_the_list_and_its_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated(tmp_path, monkeypatch)
    asked = ("docs-document", _GUIDE_DOC, NEEDS_REVIEW, "state/docs_catalog/reviews/guide")
    run.write(DOCS_LIST, "# Targets\n")
    # 72 bytes hold the prefix and seven of the words.
    run.write(_GUIDE_DOC, "# " + "nineteen " * 9 + "\n")
    run.write(document_review("guide"), "verdict: PASS\n")
    assert _asks_for(run, *asked)[0] == 0
    run.write(_GUIDE_DOC, "No heading.\n")
    assert _asks_for(run, *asked)[0] == 0

    assert _commits(run) == _sorted(
        ("docs: new" + " nineteen" * 7, (_GUIDE_DOC, DOCS_LIST, document_review("guide"))),
        ("docs: update guide", (_GUIDE_DOC,)),
    )


@pytest.mark.parametrize("there", ["nothing", "a-folder", "a-link"])
def test_a_document_that_is_no_regular_file_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, there: str
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.write(DOCS_LIST, "# Targets\n")
    document = run.copy / _GUIDE_DOC
    if there == "a-folder":
        document.mkdir()
    elif there == "a-link":
        document.symlink_to("setup.md")

    refusal = f"error: refusing to commit: --path '{_GUIDE_DOC}' is not a regular file"
    assert _asks_for(run, "docs-document", _GUIDE_DOC) == (1, refusal)

    assert _commits(run) == []
    run.assert_no_refused_commit()


@pytest.mark.parametrize(
    "asked",
    [("docs-targets", _GUIDE_DOC), ("docs-document",), ("docs-document", _SETUP_DOC, _GUIDE_DOC)],
    ids=["list-with-a-document", "no-document", "two-documents"],
)
def test_a_call_the_docs_phase_never_makes_fails_its_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked: tuple[str, ...]
) -> None:
    run = _gated(tmp_path, monkeypatch)
    assert _asks_for(run, *asked)[0] == 1
    with pytest.raises(AssertionError, match="the run asked for another commit: --artifact docs-"):
        run.assert_no_refused_commit()


# --- a kill, a refusal or a push that fails, in the documentation phase ---------------------------


@_on_either_route
@pytest.mark.parametrize("landed", [False, True], ids=["before", "landed"])
@pytest.mark.parametrize(
    ("at", "made"),
    [
        ("docs-targets-1", 1),
        ("docs-targets-2", 2),
        (f"docs-document-{_SETUP_DOC}", 3),
        ("ledger-flip-R5d", 4),
    ],
    ids=["list", "skipped", "document", "tick"],
)
def test_a_kill_at_a_commit_of_the_docs_phase(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    at: str,
    made: int,
    landed: bool,
    headless: bool,
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.kill_at_commit(at, landed=landed)
    if headless:
        run.script(_SKIPS_ONE)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", answers_in_a_terminal(_SKIPS_ONE))

    assert _commits(run) == _sorted(*_SKIPS_ONE_COMMITS[: made if landed else made - 1])


def test_a_kill_at_the_push_of_a_document(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.kill_at_push_after(f"docs-document-{_SETUP_DOC}")
    drive_session_until_killed(run, "user_review", answers_in_a_terminal(_SKIPS_ONE))
    assert _commits(run) == _sorted(*_SKIPS_ONE_COMMITS[:3])


def test_a_refusal_ends_after_the_calls_it_was_given(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.write(DOCS_LIST, "# Targets\n")
    run.write(_SETUP_DOC, _SETUP_TEXT)
    run.refuse_commit_of(f"docs-document-{_SETUP_DOC}", times=2)

    assert _asks_for(run, "docs-document", _SETUP_DOC) == _REFUSED
    assert _asks_for(run, "docs-targets")[0] == 0
    assert _asks_for(run, "docs-document", _SETUP_DOC) == _REFUSED
    assert _asks_for(run, "docs-document", _SETUP_DOC)[0] == 0
    assert _commits(run) == _sorted(_LISTED, ("docs: update Setup", (_SETUP_DOC,)))


@pytest.mark.parametrize(
    ("times", "commits"),
    [
        (1, _SKIPS_ONE_COMMITS),
        # Refused twice, so the second document is skipped like the first.
        (None, (_LISTED, _LISTED, (_LISTED[0], _SETUP_WRITTEN[1][1:]), _DOCS_TICKED)),
    ],
    ids=["once", "for-good"],
)
def test_a_refused_document_is_tried_again_and_then_skipped(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    times: int | None,
    commits: Sequence[_Commit],
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.refuse_commit_of(f"docs-document-{_SETUP_DOC}", times=times)
    _drive_typed(run, _SKIPS_ONE, until="R5d")
    assert _commits(run) == _sorted(*commits)


def test_a_refused_tick_of_r5d_is_asked_about_until_the_commits_are_taken(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.refuse_commit_of("ledger-flip-R5d")
    answers = answers_in_a_terminal(_SKIPS_ONE)
    action = drive_session(run, "user_review", answers)
    assert action.kind == "ask", action
    assert "this commit is refused" in run.question(1)
    assert _commits(run) == _sorted(*_SKIPS_ONE_COMMITS[:3])


_at_each_docs_commit: Final = pytest.mark.parametrize(
    ("at", "made"),
    [
        ("docs-targets-1", 1),
        ("docs-targets-2", 2),
        (f"docs-document-{_SETUP_DOC}", 3),
        ("ledger-flip-R5d", 4),
    ],
    ids=["list", "skipped", "document", "tick"],
)


@_at_each_docs_commit
def test_a_push_held_after_a_commit_of_the_docs_phase_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str, made: int
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.await_push_of_a_workflow()
    run.hold_push_after(at)
    action = drive_session(run, "user_review", answers_in_a_terminal(_SKIPS_ONE))
    assert action.kind == "ask", action
    assert "\nRaised by: held-push " in run.question(1)
    assert _commits(run) == _sorted(*_SKIPS_ONE_COMMITS[:made])


@_at_each_docs_commit
def test_a_branch_lost_after_a_commit_of_the_docs_phase_is_lost_from_there_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str, made: int
) -> None:
    run = _gated(tmp_path, monkeypatch)
    run.lose_branch_after(at)
    run.script(_SKIPS_ONE)
    assert run.drive_headless(until="R5d") == _STOPPED
    assert _commits(run) == _sorted(*_SKIPS_ONE_COMMITS)
    # One line for that commit and one for each after it.
    assert run.log().count("] D: the push did not land: gone\n") == 5 - made


# --- the sections of earlier runs -----------------------------------------------------------------

_LOGIN: Final = (
    "-",
    "`login` · new · none\n  - reason: a new page\n  - hints:\n  - cause: No command.\n",
)
_EARLIER: Final = (
    PlantedSection("task", (("x", GUIDE), _LOGIN)),
    PlantedSection(ROUND_1, ((" ", SETUP),)),
)


def test_the_planted_sections_read_back_and_the_survey_starts_from_the_last(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, docs=True)
    run.plant_gated(number=2, sections=_EARLIER)

    after_the_task, after_round_1 = run.surveyed
    assert after_the_task != after_round_1
    path = run.copy / DOCS_LIST
    guide = DocsTarget("x", "guide", "new", _GUIDE_DOC, "a new command", "src/a.py", "")
    login = DocsTarget("-", "login", "new", "none", "a new page", "", "No command.")
    setup = DocsTarget(" ", "setup", "update", _SETUP_DOC, "a flag was renamed", "", "")
    assert earlier_sections(run.read(DOCS_LIST), path, run=ROUND_2) == (
        SurveySection("task", 2, after_the_task, (guide, login)),
        SurveySection(ROUND_1, 13, after_round_1, (setup,)),
    )
    listed = {
        name: read_docs_targets(run.copy, "state", "feat_x", run=name)
        for name in ("task", ROUND_1, ROUND_2)
    }
    assert listed == {
        "task": DocsTargets(1, (SkippedTarget("login", "No command."),), 0),
        ROUND_1: DocsTargets(0, (), 1),
        ROUND_2: NoDocsTargetList(),
    }
    assert marked(run.read(LEDGER), " ") == ("R5d", "R5s", "R5o", "R5c", "R5")
    assert _commits(run) == []

    action = drive_session(run, "user_review", {}, until="survey")

    [survey] = action.agents
    assert survey.agent == DOCS_WRITER
    assert f" {after_round_1}.." in survey.prompt


@pytest.mark.parametrize("sections", [(), _EARLIER], ids=["first-section", "after-two"])
def test_a_round_with_no_changed_file_needs_no_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sections: Sequence[PlantedSection]
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, docs=True, changed=())
    run.plant_gated(number=2, sections=sections)
    # With earlier sections the round takes the open target over.
    answers: Script = {
        DOCS_WRITER: [writes_document(_SETUP_DOC, _SETUP_TEXT)],
        DOCS_REVIEWER: [reviews_document("setup")],
    }
    _drive_typed(run, answers if sections else {}, until="R5d")

    assert [each.agent for each in run.started] == (
        [DOCS_WRITER, DOCS_REVIEWER] if sections else []
    )
    assert _commits(run) == _sorted(
        *((_LISTED, _SETUP_WRITTEN, _DOCS_TICKED) if sections else (_LISTED_TICKED,))
    )


# --- the statistics and the observations ----------------------------------------------------------

_UPDATED: Final[_Commit] = ("chore: Update branch statistics for feat_x", (STATISTICS, LEDGER))
_OBSERVED: Final[_Commit] = (
    "chore: Log improvement observations for feat_x",
    (LEDGER, OBSERVATIONS),
)
# Each commit the two steps ask for, by the name a case gives it, with its call and what it makes.
_CLOSING: Final[Mapping[str, tuple[str, _Commit]]] = {
    "statistics-update-R5s": ("statistics-update --flip R5s", _UPDATED),
    "observations-R5o": ("observations --flip R5o", _OBSERVED),
    "ledger-flip-R5s": (
        "ledger-flip --entry R5s --flip R5s",
        ("chore: Flow progress R5s for feat_x", (LEDGER,)),
    ),
    "ledger-flip-R5o": (
        "ledger-flip --entry R5o --flip R5o",
        ("chore: Flow progress R5o for feat_x", (LEDGER,)),
    ),
}
_WRITES: Final[Script] = {STATISTICS_WRITER: [updates_statistics()]}
_WRITES_NONE: Final[Script] = {STATISTICS_WRITER: [writes_no_statistics("no story index")]}
_at_each_closing_commit: Final = pytest.mark.parametrize("at", list(_CLOSING))


def _documented(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, main_checkout: bool = False
) -> RoundPlanningRun:
    root.mkdir(exist_ok=True)
    run = RoundPlanningRun(root, monkeypatch, docs=True, main_checkout=main_checkout)
    run.restore_at_start()
    run.plant_documented()
    return run


def _all_commits(run: RoundPlanningRun) -> list[_Commit]:
    """`_commits`, the observations' included."""
    found = []
    for line in git(run.copy, "log", "--reverse", "--format=%H %s").splitlines():
        sha, subject = line.split(" ", 1)
        files = git(run.copy, "show", "--format=", "--name-only", sha).splitlines()
        found.append((subject, tuple(sorted(files))))
    return [each for each in found if each[0] != "fixture"]


def _closes(run: RoundPlanningRun, asked: str) -> tuple[int, list[str]]:
    """The exit status and the lines of the artifact call `asked`."""
    wrapper = run.main_repo / "bin" / "commit-on-branch.sh"
    argv = ["bash", str(wrapper), "--repo", str(run.copy), "--artifact", *asked.split(), "--push"]
    ended = subprocess.run(argv, capture_output=True, text=True, check=False)
    return ended.returncode, ended.stdout.splitlines()


def _writes_the_files(run: RoundPlanningRun) -> None:
    run.write(STATISTICS, "# Statistics\n\nAfter the review.\n")
    run.write(OBSERVATIONS, "# User-review fix round 1\n")


@pytest.mark.parametrize(
    ("docs", "statistics"),
    [(True, "# Of the task run\n"), (False, None)],
    ids=["documented", "no-docs-no-statistics"],
)
def test_a_documented_round_starts_with_the_statistics_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, docs: bool, statistics: str | None
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, docs=docs)
    run.plant_documented(number=2, statistics=statistics)

    ledger = git(run.copy, "show", f"HEAD:{LEDGER}")
    assert marked(ledger, " ") == ("R5s", "R5o", "R5c", "R5")
    assert "R5d" in marked(ledger, "x" if docs else "-")
    held = git(run.copy, "ls-files", "--", STATISTICS).splitlines()
    assert held == ([] if statistics is None else [STATISTICS])
    if statistics is not None:
        assert git(run.copy, "show", f"HEAD:{STATISTICS}") == statistics
    assert outcome_of(run).uncommitted == ()

    action = drive_session(run, "user_review", {}, until="write")

    assert [each.agent for each in action.agents] == [STATISTICS_WRITER]
    assert _all_commits(run) == []


@pytest.mark.parametrize("main_checkout", [False, True], ids=["run-copy", "main-checkout"])
def test_the_two_steps_leave_one_outcome_on_both_routes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    headless = _documented(tmp_path / "headless", monkeypatch)
    headless.script(_WRITES)
    assert headless.drive_headless(until="R5o") == _STOPPED

    typed = _documented(tmp_path / "typed", monkeypatch, main_checkout=main_checkout)
    called = forbid_agent_cli(tmp_path / "typed", monkeypatch)
    _drive_typed(typed, _WRITES, until="R5o")
    assert not called.exists()

    outcome = outcome_of(typed)
    if not main_checkout:
        # The scripts committed in a main checkout are in each commit's tree.
        assert_same_outcome(_unobserved(outcome_of(headless)), _unobserved(outcome))
    assert [each.agent for (each,) in outcome.prompts] == [STATISTICS_WRITER]
    assert outcome.files[STATISTICS] == "# Statistics\n\nAfter the review.\n"
    assert marked(outcome.ledger, " ") == ("R5c", "R5")
    assert outcome.uncommitted == ()
    # The observations and their commit are apart from everything else.
    assert _commits(typed) == _sorted(_UPDATED)
    # The stopped call commits what is left of its observations once `R5o` is ticked.
    assert outcome.observations == ((LEDGER, OBSERVATIONS), (OBSERVATIONS,))
    assert OBSERVATIONS not in outcome.files
    assert _all_commits(typed) == _sorted(_UPDATED, _OBSERVED, (_OBSERVED[0], (OBSERVATIONS,)))
    for run in (headless, typed):
        observed = run.read(OBSERVATIONS)
        assert "\n# User-review fix round 1 — Fix 1\n" in observed
        # Derived from the commits since `main`.
        assert "the fix plan's architecture review" in observed


def test_a_headless_drive_ends_at_the_lone_tick_of_r5o(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented(tmp_path, monkeypatch)
    run.refuse_commit_of("observations-R5o")
    run.script(_WRITES_NONE)
    assert run.drive_headless(until="R5o") == _STOPPED
    assert _commits(run) == _sorted(_CLOSING["ledger-flip-R5s"][1], _CLOSING["ledger-flip-R5o"][1])


def test_a_note_an_earlier_session_left_is_in_the_rounds_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_fixed(typed=True)
    run.gates(ends("pass"))
    notes = "state/scratch/session_observations/feat_x/user_review_1.md"
    twice, slow = "The test server was started twice", "The page was slow"
    failed = fake_interactive_tests.tester_answers(1, findings=[_BLANK])
    passed = fake_interactive_tests.tester_answers(1, round_number=2)
    script: Script = {UI_WRITER: [updates_ui_tests()], **_WRITES}
    run.notes_tests()
    run.notes_tests(slow)
    headings = [line for line in run.read(notes).splitlines() if line.startswith("## ")]
    assert headings == [f"## {twice}", f"## {slow}"]
    assert outcome_of(run).uncommitted == ()

    with run.with_ui_tests(["The page opens"]):
        fixes = [{"src/a.py": "a = 2\n"}]
        _drive_typed(run, script, until="R5o", tests=[failed, passed], fixes=fixes)

    observed = run.read(OBSERVATIONS)
    assert (observed.count(twice), observed.count(slow)) == (1, 1)
    assert not run.exists(notes)


# --- the wrapper's calls of the two steps, and those that fail ------------------------------------


@_at_each_closing_commit
def test_a_closing_call_is_refused_once_and_then_makes_its_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    run = _documented(tmp_path, monkeypatch)
    _writes_the_files(run)
    asked, made = _CLOSING[at]
    before = run.read(LEDGER)
    run.refuse_commit_of(at, times=1)
    assert _closes(run, asked) == (1, ["error: this commit is refused"])
    assert (_all_commits(run), run.read(LEDGER)) == ([], before)

    status, lines = _closes(run, asked)

    assert (status, lines[-1]) == (0, "pushed: yes")
    assert _all_commits(run) == _sorted(made)
    entry = at.rpartition("-")[2]
    assert entry in marked(git(run.copy, "show", f"HEAD:{LEDGER}"), "x")
    run.assert_no_refused_commit()


def test_two_commits_of_one_round_are_refused_until_the_commits_are_taken(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented(tmp_path, monkeypatch)
    _writes_the_files(run)
    refused = ("observations-R5o", "ledger-flip-R5s")
    for at in refused:
        run.refuse_commit_of(at)
    for at in refused:
        assert _closes(run, _CLOSING[at][0]) == (1, ["error: this commit is refused"])
    assert _closes(run, _CLOSING["statistics-update-R5s"][0])[0] == 0
    run.take_commits()
    assert _closes(run, _CLOSING["observations-R5o"][0])[0] == 0
    assert _all_commits(run) == _sorted(_UPDATED, _OBSERVED)


def test_an_answer_is_changed_once_for_the_call_it_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented(tmp_path, monkeypatch)
    _writes_the_files(run)
    run.answer_instead("observations", "pushed: yes", "pushed: failed")

    assert _closes(run, "statistics-update --flip R5s")[1][-1] == "pushed: yes"
    assert _closes(run, "observations --flip R5o")[1][-1] == "pushed: failed"
    run.write(OBSERVATIONS, "one\n")
    assert _closes(run, "observations")[1][-1] == "pushed: yes"


@pytest.mark.parametrize(
    "asked",
    [
        "statistics --flip R5s",
        "statistics-update",
        "statistics-update --flip R5s --path mine.txt",
        "observations --flip R5s",
        "clarification-digest",
        "clarification-digest --flip R5",
        "run-summary --flip R5 --path mine.txt",
    ],
)
def test_a_call_no_closing_step_makes_fails_its_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked: str
) -> None:
    run = _documented(tmp_path, monkeypatch)
    _writes_the_files(run)
    call = f"--artifact {asked}"
    assert _called(run, *call.split()) == (1, f"error: unexpected call {call}")
    assert _all_commits(run) == []
    with pytest.raises(AssertionError, match="the run asked for another commit: --artifact "):
        run.assert_no_refused_commit()


@_at_each_closing_commit
def test_a_branch_lost_after_a_closing_commit_is_lost_from_there_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    run = _documented(tmp_path, monkeypatch)
    run.lose_branch_after(at)

    def pushed(asked: str) -> str:
        status, lines = _closes(run, asked)
        assert status == 0, lines
        return lines[-1]

    run.write(OBSERVATIONS, "one\n")
    assert pushed("observations") == "pushed: yes"
    _writes_the_files(run)
    assert pushed(_CLOSING[at][0]) == "pushed: gone"
    run.write(OBSERVATIONS, "two\n")
    assert pushed("observations") == "pushed: gone"


def _way_to(run: RoundPlanningRun, at: str) -> tuple[Script, list[_Commit]]:
    """What the writer answers so that the round asks for `at`, and the commits before that one."""
    if at == "ledger-flip-R5s":
        return _WRITES_NONE, []
    if at == "ledger-flip-R5o":
        run.refuse_commit_of("observations-R5o")
    return _WRITES, [] if at == "statistics-update-R5s" else [_UPDATED]


@_on_either_route
@pytest.mark.parametrize(
    ("at", "when"),
    [
        (at, when)
        for at in _CLOSING
        for when in ("before", "ticked", "landed")
        # The host ticks an entry before it asks for the commit of the tick alone.
        if when != "ticked" or not at.startswith("ledger-flip")
    ],
)
def test_a_kill_at_a_closing_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str, when: str, headless: bool
) -> None:
    run = _documented(tmp_path, monkeypatch)
    script, made = _way_to(run, at)
    run.kill_at_commit(at, landed=when == "landed", ticked=when == "ticked")
    if headless:
        run.script(script)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", answers_in_a_terminal(script))

    assert _all_commits(run) == _sorted(*made, *([_CLOSING[at][1]] if when == "landed" else []))
    ticked = when != "before" or at.startswith("ledger-flip")
    assert (at.rpartition("-")[2] in marked(run.read(LEDGER), "x")) == ticked


@_at_each_closing_commit
def test_a_push_held_after_a_closing_commit_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    run = _documented(tmp_path, monkeypatch)
    run.await_push_of_a_workflow()
    script, made = _way_to(run, at)
    run.hold_push_after(at)

    action = drive_session(run, "user_review", answers_in_a_terminal(script))

    assert action.kind == "ask", action
    assert "\nRaised by: held-push " in run.question(1)
    # What was noticed after `R5o` was ticked is in a commit of its own.
    assert _all_commits(run)[: len(made) + 1] == _sorted(*made, _CLOSING[at][1])


# --- the digest and the round's end ---------------------------------------------------------------

_DIGESTED: Final[_Commit] = (
    "chore: Record clarification digest for feat_x",
    (DIGEST, LEDGER),
)
_SUMMED: Final[_Commit] = ("chore: Add run summary for feat_x", (LEDGER, SUMMARY))
_R5C_TICKED: Final[_Commit] = ("chore: Flow progress R5c for feat_x", (LEDGER,))
_R5_TICKED: Final[_Commit] = ("chore: Flow progress R5 for feat_x", (LEDGER,))
_ASKED: Final = {
    "answered/question_1.md": "Raised by: user_review_fix_planning write\n\nWhich screen?\n",
    "answered/answer_1.md": "The settings screen.\n",
}
_ENDED: Final = (0, "consumed:\nnext: done\n", "")
# Each commit of the round's end, with the commits before it and what it makes.
_ENDING: Final[Mapping[str, tuple[tuple[_Commit, ...], _Commit]]] = {
    "clarification-digest-R5c": ((), _DIGESTED),
    "ledger-flip-R5c": ((), _R5C_TICKED),
    "run-summary-R5": ((_DIGESTED,), _SUMMED),
    "ledger-flip-R5": ((_DIGESTED,), _R5_TICKED),
}
_at_each_ending_commit: Final = pytest.mark.parametrize("at", list(_ENDING))


def _observed(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, at: str | None = None
) -> RoundPlanningRun:
    """A round that asks for the commit `at`, or with none given for the two that hold a file."""
    root.mkdir(exist_ok=True)
    run = RoundPlanningRun(root, monkeypatch)
    run.restore_at_start()
    run.plant_observed(clarifications={} if at == "ledger-flip-R5c" else _ASKED)
    if at == "ledger-flip-R5":
        run.fail_summary_script()
    return run


def _without_summaries(outcome: Outcome) -> Outcome:
    commits = tuple(replace(each, summary=None) for each in outcome.commits)
    return replace(_unobserved(outcome), commits=commits, summary=None)


def test_a_round_goes_to_its_end_on_both_routes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    headless = _observed(tmp_path / "headless", monkeypatch)
    headless.script({})
    assert headless.drive_headless(until="R5") == _ENDED

    typed = _observed(tmp_path / "typed", monkeypatch)
    called = forbid_agent_cli(tmp_path / "typed", monkeypatch)
    action = drive_session(typed, "user_review", {})
    assert (action.kind, action.next_entry) == ("done", None), action
    assert action.summary == typed.copy / SUMMARY
    assert not called.exists()

    outcome = outcome_of(typed)
    # How many commits a section counts may differ.
    assert_same_outcome(_without_summaries(outcome_of(headless)), _without_summaries(outcome))
    for run in (headless, typed):
        assert run.started == []
        assert not run.exists("state/STOP")
        assert _commits(run) == _sorted(_DIGESTED, _SUMMED)
        summary = git(run.copy, "show", f"HEAD:{SUMMARY}")
        assert summary.count("\n## User-review round 1\n") == 1
        # Read from the round's plan, which only the real command does.
        assert "\n- **Fixes:** 1 of 1 fix(es) done\n" in summary
    assert "The settings screen.\n" in outcome.files[DIGEST]
    assert marked(outcome.ledger, " ") == ()
    assert outcome.uncommitted == ()


def test_the_real_summary_runs_in_a_main_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, main_checkout=True)
    run.plant_observed()
    action = drive_session(run, "user_review", {})
    assert (action.kind, action.summary) == ("done", run.copy / SUMMARY), action
    assert _commits(run) == _sorted(_R5C_TICKED, _SUMMED)


@_on_either_route
def test_an_observed_round_starts_with_the_digest_and_is_stopped_after_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, headless: bool
) -> None:
    digest = "## question_1\n\nOf the task run.\n"
    summary = "# Run summary — feat_x\n\n## Task run\n\nDone.\n"
    run = RoundPlanningRun(tmp_path, monkeypatch)
    asked = {**_ASKED, "answered/question_2.md": "Which one?\n", "answered/answer_2.md": "Both.\n"}
    run.plant_observed(number=2, clarifications=asked, digest=digest, summary=summary)

    assert marked(git(run.copy, "show", f"HEAD:{LEDGER}"), " ") == ("R5c", "R5")
    assert git(run.copy, "show", f"HEAD:{DIGEST}") == digest
    assert git(run.copy, "show", f"HEAD:{SUMMARY}") == summary
    outcome = outcome_of(run)
    assert (outcome.uncommitted, outcome.clarifications["answer_2.md"]) == ((), "Both.\n")

    if headless:
        run.script({})
        assert run.drive_headless(until="R5c") == _STOPPED
    else:
        _drive_typed(run, {}, until="R5c")

    assert run.started == []
    assert _commits(run) == _sorted(_DIGESTED)
    added = run.read(DIGEST).removeprefix(digest)
    assert added.startswith("\n## question_2\n")
    assert "## question_1\n" not in added
    assert run.read(SUMMARY) == summary


def test_a_typed_drive_with_nothing_left_to_do_ends_by_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _documented(tmp_path, monkeypatch)
    run.resolve_closing_steps()
    assert marked(git(run.copy, "show", f"HEAD:{LEDGER}"), " ") == ()

    action = drive_session(run, "user_review", {})

    assert (action.kind, action.next_entry, action.summary) == ("done", None, None), action
    assert run.started == []
    assert _commits(run) == []


@_at_each_ending_commit
def test_a_kill_at_a_commit_of_the_rounds_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    run = _observed(tmp_path, monkeypatch, at=at)
    run.kill_at_commit(at, landed=False, ticked=not at.startswith("ledger-flip"))

    drive_session_until_killed(run, "user_review", {})

    assert _commits(run) == _sorted(*_ENDING[at][0])
    # The host ticks an entry before it asks for the commit of the tick alone.
    assert at.rpartition("-")[2] in marked(run.read(LEDGER), "x")


@pytest.mark.parametrize(
    ("at", "kind", "commits"),
    [
        ("clarification-digest-R5c", "done", (_R5C_TICKED, _SUMMED)),
        ("ledger-flip-R5c", "ask", ()),
        ("run-summary-R5", "done", (_DIGESTED, _R5_TICKED)),
        ("ledger-flip-R5", "ask", (_DIGESTED,)),
    ],
)
def test_a_refusal_reaches_the_commit_of_the_rounds_end_it_names(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    at: str,
    kind: str,
    commits: Sequence[_Commit],
) -> None:
    run = _observed(tmp_path, monkeypatch, at=at)
    run.refuse_commit_of(at)

    action = drive_session(run, "user_review", {})

    assert action.kind == kind, action
    if kind == "ask":
        assert "this commit is refused" in run.question(2 if commits else 1)
    assert _commits(run) == _sorted(*commits)
    run.assert_no_refused_commit()


@_at_each_ending_commit
def test_a_push_held_after_a_commit_of_the_rounds_end_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    run = _observed(tmp_path, monkeypatch, at=at)
    run.await_push_of_a_workflow()
    run.hold_push_after(at)

    action = drive_session(run, "user_review", {})

    assert action.kind == "ask", action
    [(question, _)] = action.questions
    assert "\nRaised by: held-push " in question.read_text(encoding="utf-8")
    before, made = _ENDING[at]
    assert _commits(run) == _sorted(*before, made)


def test_a_branch_lost_after_the_digest_is_lost_for_the_summary_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _observed(tmp_path, monkeypatch)
    run.lose_branch_after("clarification-digest-R5c")
    run.script({})
    assert run.drive_headless(until="R5") == _ENDED
    assert _commits(run) == _sorted(_DIGESTED, _SUMMED)
    assert run.log().count("] D: the push did not land: gone\n") == 2


@pytest.mark.parametrize("asked", ["write feat_x", "write-round feat_y", "write-round"])
def test_a_call_the_summary_script_does_not_take_fails_its_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked: str
) -> None:
    run = _observed(tmp_path, monkeypatch)
    script = run.main_repo / "bin" / "run-summary.sh"
    ended = subprocess.run(
        ["bash", str(script), *asked.split()],
        cwd=run.copy,
        capture_output=True,
        text=True,
        check=False,
    )
    assert (ended.returncode, ended.stdout) == (1, "")
    assert ended.stderr == f"run-summary: unexpected call {asked}\n"
    assert not run.exists(SUMMARY)
    with pytest.raises(AssertionError, match=f"another commit: run-summary.sh {asked}"):
        run.assert_no_refused_commit()
