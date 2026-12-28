"""The rule this file exists to enforce: the round `round_planning_run.py` plants can go through its
gates and its documentation phase, headless and typed in a terminal, from a resolved `R4` to the
tick of `RG` and from there to the tick of `R5d`.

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

from devscene_flow_host.records.docs_targets import (
    DocsTarget,
    DocsTargets,
    NoDocsTargetList,
    SkippedTarget,
    SurveySection,
    earlier_sections,
    read_docs_targets,
)
from docs_catalog_drive_run import DOCS_REVIEWER, DOCS_WRITER, NEEDS_REVIEW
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
    DOCS_LIST,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    UI_INDEX,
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
    action = drive_session(typed, "user_review", answers_in_a_terminal(_DOCUMENTED))
    assert (action.kind, action.next_entry) == ("done", "R5s"), action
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

    action = drive_session(run, "user_review", answers_in_a_terminal(_SKIPS_ONE))

    assert (action.kind, action.next_entry) == ("done", "R5s"), action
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
    action = drive_session(run, "user_review", answers_in_a_terminal(_SKIPS_ONE))
    assert (action.kind, action.next_entry) == ("done", "R5s"), action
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
    action = drive_session(run, "user_review", answers_in_a_terminal(answers) if sections else {})

    assert (action.kind, action.next_entry) == ("done", "R5s"), action
    assert [each.agent for each in run.started] == (
        [DOCS_WRITER, DOCS_REVIEWER] if sections else []
    )
    assert _commits(run) == _sorted(
        *((_LISTED, _SETUP_WRITTEN, _DOCS_TICKED) if sections else (_LISTED_TICKED,))
    )
