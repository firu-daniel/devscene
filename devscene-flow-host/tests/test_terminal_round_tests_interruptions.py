"""The rule this file exists to enforce: a user-review round typed in a terminal and cut during its
interactive tests goes on from there when the command is typed again. No test whose pass is
committed runs again, no list of findings is committed twice, and no test round of an earlier run is
counted, reused or changed.

Every case starts at a round whose UI-test plan is updated, with `R4` open, on a branch that holds
older test rounds. But for two cases the plan has three tests: in the round's first test round test
1 passes and the other two fail with one finding each, the session fixes both, and the second test
round passes. The points it is cut at:
- a tester out, after it wrote. The next `run` stops the dev server that was left and starts one;
- a process killed between the tick of `R4` and its commit. The tick is taken back and the round
  makes the commit itself;
- the session's fixes, with the first of two committed and the second half made;
- the question after the third failed test round, left open, then answered, then cut in the fixes.
  The next user-review round asks a question of its own after as many;
- a session that began the tests by the older instructions, whose branch holds no record of the flow
  host's: with a tester out in a folder that leaves a number out, and with one finding still open.
  The run asks once about the changed graphs.

Every case ends with the commits, ticks, files and ledger marks of the uninterrupted round. Two
differences are allowed, and each is asserted: the copies of what a cut tester left, and the commits
a question adds, of the screened answer and of the new graph hash.

Every expected value is a literal written from the task plan's rules and the commit-message policy,
or a file as its tester wrote it, never taken from the output of the code under test.

Deliberately not covered:
- What a round shares with a task run, whose suite proves it: a cut at the commit of a pass or of a
  list, a tester that wrote nothing, and a PAUSE. `test_terminal_tests_interruptions.py` has those.
- STOP, the kill switch and three overloaded returns: `test_interactive_tests_row.py`.
- A change of the user's own, and a headless drive in between.
"""

import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import ScriptedAnswer
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import PASS_BODY, commit, git
from round_planning_run import (
    OLD_DIGEST,
    ROUND_WRITER,
    RoundPlanningRun,
    gate,
    outcome_of,
    updates_statistics,
    updates_ui_tests,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    LEDGER,
    PAIRS,
    STATISTICS_WRITER,
    UI_INDEX,
    UI_TESTER,
    UI_WRITER,
    answers_in_a_terminal,
    marked,
    set_aside_copies,
)
from terminal_docs_run import Action, SessionCut, drive_session, drive_session_until_killed

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]
# A test and the number of its test round's folder, which counts on over the whole branch.
_Sent: TypeAlias = tuple[int, int]

_TITLES: Final = ("It opens", "It lists", "It shares")
_PAGE: Final = "src/page.txt"
_QA_FOLDERS: Final = "state/qa_reviews/"
_BLANK: Final = UiFinding("The page is blank")
_EMPTY: Final = UiFinding("The list is empty")
_FIXES: Final[Sequence[Mapping[str, str]]] = ({_PAGE: "fix 1\n"}, {_PAGE: "fix 2\n"})


def _name(folder: int) -> str:
    return "feat_x_qa_review" + ("" if folder == 1 else f"_{folder}")


def _merged(folder: int) -> str:
    return f"{_QA_FOLDERS}{_name(folder)}/qa_review_0.md"


def _review(finding: int, folder: int) -> str:
    return f"state/qa_review_point_reviews/{_name(folder)}/item_{finding}/review_0.md"


# --- the uninterrupted round ----------------------------------------------------------------------


def _passed(test: int, folder: int) -> _Commit:
    files = (f"{_QA_FOLDERS}{_name(folder)}/qa_review_0_t{test}.md", UI_INDEX)
    return f"chore: Mark UI test {test} passing for feat_x", files


def _found(folder: int, *names: str) -> _Commit:
    """The commit of a failed test round's merged list and of the files `names` in its folder."""
    files = (f"{_QA_FOLDERS}{_name(folder)}/{name}" for name in names)
    return "chore: add code review for feat_x", tuple(sorted((_merged(folder), *files)))


def _fixed(finding: int, title: str, folder: int) -> _Commit:
    files = (_PAGE, _review(finding, folder), _merged(folder))
    return f"fix: QA finding {finding} — {title}", files


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


_GRAPHS_RECORDED: Final[_Commit] = ("chore: Record graph hash for feat_x", (LEDGER,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _flip("R0")
# The round's first test round has folder 3, its second one folder 4.
_WHOLE: Final[tuple[_Commit, ...]] = (
    _passed(1, 3),
    _found(3, "finding_t2_1.md", "finding_t3_1.md", "qa_review_0_t2.md", "qa_review_0_t3.md"),
    _fixed(1, "The page is blank", 3),
    _fixed(2, "The list is empty", 3),
    _passed(2, 4),
    _passed(3, 4),
    _flip("R4"),
    _flip("RG"),
)
_ROUND_1: Final[tuple[_Sent, ...]] = ((1, 3), (2, 3), (3, 3))
_ROUND_2: Final[tuple[_Sent, ...]] = ((2, 4), (3, 4))


def _answer(sent: _Sent) -> ScriptedAnswer:
    test, folder = sent
    findings = {(2, 3): [_BLANK], (3, 3): [_EMPTY]}.get(sent, [])
    return fake_interactive_tests.tester_answers(test, findings=findings, round_number=folder)


def _answers(*sent: _Sent) -> dict[str, list[ScriptedAnswer]]:
    return answers_in_a_terminal({}, tests=[_answer(each) for each in sent])


def _written(answers: Sequence[ScriptedAnswer]) -> dict[str, str]:
    return {path: text for answer in answers for path, text in answer.writes.items()}


_FILES: Final = _written([_answer(each) for each in (*_ROUND_1, *_ROUND_2)])
# What an interrupted tester of test 2 leaves. No second run writes the second finding's file.
_CUT: Final = fake_interactive_tests.tester_answers(
    2, findings=[_BLANK, UiFinding("The page is slow")], round_number=3
)

# --- the planted round ----------------------------------------------------------------------------

# A failed test round of an earlier run, whose finding was never fixed.
_OLDER_FAILURE: Final[Mapping[str, str]] = {
    **fake_interactive_tests.tester_answers(1, findings=[_BLANK]).writes,
    _merged(1): (
        "## Context\n\nAn older test round.\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [ ] **Finding 1** — The page is blank _(layer: app)_\n\n"
        "## Must Fix\n\n### 1. The page is blank\n"
        "→ [finding_t1_1.md](feat_x_qa_review/finding_t1_1.md)\n"
    ),
}
# And one that passed, which has a folder and no list.
_OLDER: Final[Mapping[str, str]] = {
    **_OLDER_FAILURE,
    **fake_interactive_tests.tester_answers(1, round_number=2).writes,
}


def _planted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, older: Mapping[str, str] = _OLDER
) -> RoundPlanningRun:
    """`older` is the files of the test rounds committed before the round began."""
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    for path, text in older.items():
        run.write(path, text)
    run.commit(*older)
    run.plant_fixed(typed=True)
    ledger = run.read(LEDGER)
    assert ledger.count("- [ ] RU. ") == 1, ledger
    run.write(LEDGER, ledger.replace("- [ ] RU. ", "- [x] RU. "))
    run.commit(LEDGER)
    run.gates(ends("pass"))
    return run


def _head(run: RoundPlanningRun) -> str:
    return git(run.copy, "rev-parse", "HEAD").strip()


def _commits(run: RoundPlanningRun, before: str) -> list[_Commit]:
    """Those after the commit `before`."""
    run.assert_no_refused_commit()
    found = []
    for sha in git(run.copy, "rev-list", "--reverse", f"{before}..HEAD").splitlines():
        files = git(run.copy, "show", "--no-renames", "--format=", "--name-only", sha)
        subject = git(run.copy, "show", "--no-patch", "--format=%s", sha).strip()
        found.append((subject, tuple(files.splitlines())))
    return found


def _sent(run: RoundPlanningRun) -> list[_Sent]:
    """Each tester sent out, read from its prompt."""
    sent = []
    for each in run.started:
        if each.agent != UI_TESTER:
            continue
        test = re.search(r"^test_ids: (\d+)$", each.prompt, re.MULTILINE)
        folder = re.search(
            r"^findings_folder: \S+/feat_x_qa_review(?:_(\d+))?/$", each.prompt, re.MULTILINE
        )
        assert test is not None and folder is not None, each.prompt
        sent.append((int(test[1]), int(folder[1] or "1")))
    return sent


def _open_entries(index: str) -> list[str]:
    return re.findall(r"^\d+\. \[ \] .*$", index, re.MULTILINE)


def _assert_handed_over(run: RoundPlanningRun, action: Action, folder: int) -> None:
    assert (action.kind, action.next_entry) == ("done", "R4"), action
    assert action.findings == run.copy / _merged(folder)


def _assert_ended_whole(
    run: RoundPlanningRun,
    action: Action,
    before: str,
    *,
    sent: Sequence[_Sent],
    commits: Sequence[_Commit] = _WHOLE,
    files: Mapping[str, str] = _FILES,
    failed: Sequence[int] = (3,),
    older: Mapping[str, str] = _OLDER,
    copies: Mapping[str, str] | None = None,
) -> None:
    """`action` is what the last drive inside `stops_after("RG")` ended in. `sent` is every tester
    of the case, `commits` those since `before`, `files` what the round's testers' files hold,
    `failed` the folders of its failed test rounds, and `copies` what was set aside."""
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    assert run.starts() == ["review_1_round_1"]
    assert _sent(run) == list(sent)
    assert _commits(run, before) == list(commits)
    assert set_aside_copies(run) == dict(copies or {})
    assert _open_entries(run.read(UI_INDEX)) == []

    outcome = outcome_of(run)
    found = {path: text for path, text in outcome.files.items() if path.startswith(_QA_FOLDERS)}
    assert [_open_entries(found.pop(_merged(folder))) for folder in failed] == [[] for _ in failed]
    assert found == {**older, **files}
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RU", "R4", "RG")
    assert marked(outcome.ledger, "-") == ("R5d",)
    assert outcome.uncommitted == ()


# --- a tester out ---------------------------------------------------------------------------------


def test_a_session_cut_at_a_tester_runs_that_test_again_in_the_same_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES) as servers, run.stops_after("RG"):
        before = _head(run)
        answers = answers_in_a_terminal({}, tests=[_answer((1, 3)), _CUT])
        drive_session(run, "user_review", answers, cut=SessionCut(2, wrote=True))
        [left] = servers.alive()

        def has_a_server_of_its_own() -> None:
            [alive] = servers.alive()
            assert servers.starts() == (left, alive)

        again: list[_Sent] = [(2, 3), (3, 3), *_ROUND_2]
        action = drive_session(
            run,
            "user_review",
            _answers(*again),
            while_out={1: has_a_server_of_its_own},
            fixes=_FIXES,
        )
        assert servers.alive() == ()

    _assert_ended_whole(run, action, before, sent=[(1, 3), (2, 3), *again], copies=_CUT.writes)


# --- a kill at the tick of `R4` -------------------------------------------------------------------


def test_a_round_killed_between_the_tick_of_r4_and_its_commit_makes_that_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES[:1]) as servers:
        before = _head(run)
        # The host ticks the entry before it asks for the commit.
        run.kill_at_commit("ledger-flip-R4", landed=False)
        drive_session_until_killed(run, "user_review", _answers((1, 3)))
        assert "R4" in marked(run.read(LEDGER), "x")
        assert "R4" in marked(git(run.copy, "show", f"HEAD:{LEDGER}"), " ")
        assert _commits(run, before) == [_passed(1, 3)]
        started = servers.starts()

        with run.stops_after("RG"):
            action = drive_session(run, "user_review", {})
        assert servers.starts() == started

    _assert_ended_whole(
        run,
        action,
        before,
        sent=[(1, 3)],
        commits=[_passed(1, 3), _flip("R4"), _flip("RG")],
        files=_answer((1, 3)).writes,
        failed=(),
    )


# --- the session's fixes --------------------------------------------------------------------------


def test_a_session_cut_in_its_fixes_gets_the_same_list_until_the_last_one_is_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at_round_2: list[list[_Commit]] = []
    with run.with_ui_tests(_TITLES) as servers, run.stops_after("RG"):
        before = _head(run)
        action = drive_session(run, "user_review", _answers(*_ROUND_1), fixes=_FIXES[:1])
        _assert_handed_over(run, action, 3)
        run.write(_PAGE, "half made\n")
        started = servers.starts()

        action = drive_session(run, "user_review", {})
        _assert_handed_over(run, action, 3)
        assert _open_entries(run.read(_merged(3))) == [
            "2. [ ] **Finding 2** — The list is empty _(layer: app)_"
        ]
        assert _commits(run, before) == list(_WHOLE[:3])
        assert _sent(run) == list(_ROUND_1)
        assert servers.starts() == started
        assert run.read(_PAGE) == "half made\n"

        action = drive_session(
            run,
            "user_review",
            _answers(*_ROUND_2),
            while_out={1: lambda: at_round_2.append(_commits(run, before))},
            fixes=_FIXES[1:],
        )

    assert at_round_2 == [list(_WHOLE[:4])]
    _assert_ended_whole(run, action, before, sent=[*_ROUND_1, *_ROUND_2])


# --- the question after the third failed test round -----------------------------------------------


def _fails(test: int, folder: int) -> ScriptedAnswer:
    return fake_interactive_tests.tester_answers(test, findings=[_BLANK], round_number=folder)


def _failed_rounds(test: int, *folders: int) -> list[_Commit]:
    """The commits of failed test rounds of `test`, each with its fix."""
    commits = []
    for folder in folders:
        commits.append(_found(folder, f"finding_t{test}_1.md", f"qa_review_0_t{test}.md"))
        commits.append(_fixed(1, "The page is blank", folder))
    return commits


def _assert_asks(run: RoundPlanningRun, action: Action, n: int, *, number: int, last: int) -> None:
    """Question `n`, of user-review round `number`, whose third failed test round has folder
    `last`."""
    question, answer = (run.copy / PAIRS / f"{name}_{n}.md" for name in ("question", "answer"))
    assert (action.kind, action.questions) == ("ask", ((question, answer),)), action
    text = run.question(n)
    assert text.startswith(
        f"# Interactive tests of user-review round {number}: 3 rounds of the interactive tests "
        "failed\n"
    )
    assert f"\nTest round: {_merged(last)}\n" in text


def test_an_answered_question_does_not_come_back_and_the_next_review_round_asks_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    failures = [_fails(1, folder) for folder in (3, 4, 5)]
    passes = fake_interactive_tests.tester_answers(1, round_number=6)
    sent: list[_Sent] = [(1, 3), (1, 4), (1, 5)]
    # Up to the third list, the screened answer and the last fix.
    commits = _failed_rounds(1, 3, 4, 5)
    commits.insert(5, _SCREENED)

    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES[:1]) as servers:
        with run.stops_after("RG"):
            before = _head(run)
            script = answers_in_a_terminal({}, tests=failures)
            action = drive_session(run, "user_review", script, fixes=_FIXES)
            _assert_asks(run, action, 1, number=1, last=5)
            started, agents = servers.starts(), len(run.started)

            action = drive_session(run, "user_review", {})
            _assert_asks(run, action, 1, number=1, last=5)
            assert len(run.started) == agents
            assert _commits(run, before) == commits[:5]

            run.answer(1, "Once more.\n")
            # The session ends each time before it commits a fix.
            for _ in range(2):
                action = drive_session(run, "user_review", answers_in_a_terminal({}))
                _assert_handed_over(run, action, 5)
                assert _commits(run, before) == commits[:6]
            # One agent screened the answer.
            assert len(run.started) == agents + 1
            assert (_sent(run), servers.starts()) == (sent, started)

            last = answers_in_a_terminal({}, tests=[passes])
            action = drive_session(run, "user_review", last, fixes=[{_PAGE: "fix 3\n"}])

        assert set(outcome_of(run).clarifications) == {"question_1.md", "answer_1.md"}
        _assert_ended_whole(
            run,
            action,
            before,
            sent=[*sent, (1, 6)],
            commits=[*commits, _passed(1, 6), _flip("R4"), _flip("RG")],
            files=_written([*failures, passes]),
            failed=(3, 4, 5),
        )

        closing = answers_in_a_terminal({STATISTICS_WRITER: [updates_statistics()]})
        action = drive_session(run, "user_review", closing)
        assert (action.kind, action.next_entry) == ("done", None), action

        run.write("state/user_reviews/feat_x_review_2.md", "1. The label is cut\n")
        plan = {
            UI_INDEX: f"{run.read(UI_INDEX)}2. [ ] **Test 2** — It lists _(layer: app)_\n",
            "state/ui_test_plans/feat_x/ui_test_2.md": "### Test 2 — It lists\n",
        }
        script = answers_in_a_terminal(
            {
                ROUND_WRITER: [writes_round_plan(number=2)],
                ARCHITECTURE_REVIEWER: [gate(ARCHITECTURE_REVIEWER, number=2)],
                UI_WRITER: [updates_ui_tests(plan)],
            },
            tests=[_fails(2, folder) for folder in (7, 8, 9)],
        )
        fixes = [{_PAGE: f"fix {n}\n"} for n in (4, 5)]
        action = drive_session(run, "user_review", script, fixes=fixes)

    _assert_asks(run, action, 2, number=2, last=9)
    assert _sent(run) == [*sent, (1, 6), (2, 7), (2, 8), (2, 9)]
    assert _commits(run, before)[-5:] == _failed_rounds(2, 7, 8, 9)[:5]


# --- a branch whose tests a session began by the older instructions -------------------------------

# As `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing` has
# the session merge a test round.
_SESSIONS_LIST: Final = """\
## Context

Round 3 of the interactive tests on feat_x.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The page is blank _(layer: app)_
2. [ ] **Finding 2** — The list is empty _(layer: app)_

## Must Fix

### 1. The page is blank
→ [finding_t2_1.md](feat_x_qa_review_3/finding_t2_1.md)

### 2. The list is empty
→ [finding_t3_1.md](feat_x_qa_review_3/finding_t3_1.md)
"""


def _commit_by_the_session(run: RoundPlanningRun, subject: str, files: Mapping[str, str]) -> None:
    for path, text in files.items():
        run.write(path, text)
    commit(run.copy, [run.copy / path for path in files], subject)


@pytest.mark.parametrize("at", ["a-tester-out", "a-finding-open"])
def test_tests_a_session_began_by_the_older_instructions_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    # The branch has no folder 2: the session began at 3.
    run = _planted(tmp_path, monkeypatch, _OLDER_FAILURE)
    with run.with_ui_tests(_TITLES) as servers, run.stops_after("RG"):
        recorded, count = re.subn(
            r"^- graph-hash: .*$", f"- graph-hash: {OLD_DIGEST}", run.read(LEDGER), flags=re.M
        )
        assert count == 1
        run.write(LEDGER, recorded)
        run.commit(LEDGER)
        before = _head(run)

        ticked = run.read(UI_INDEX).replace("1. [ ] **Test 1**", "1. [x] **Test 1**")
        passed = {**_answer((1, 3)).writes, UI_INDEX: ticked}
        _commit_by_the_session(run, _WHOLE[0][0], passed)
        copies: Mapping[str, str] = {}
        if at == "a-tester-out":
            for path, text in _CUT.writes.items():
                run.write(path, text)
            landed, copies = 1, _CUT.writes
            left: list[_Sent] = [(2, 3), (3, 3), *_ROUND_2]
        else:
            found = _written([_answer((2, 3)), _answer((3, 3))])
            _commit_by_the_session(run, _WHOLE[1][0], {**found, _merged(3): _SESSIONS_LIST})
            first_ticked = _SESSIONS_LIST.replace("1. [ ] **Finding 1**", "1. [x] **Finding 1**")
            fix = {**_FIXES[0], _review(1, 3): PASS_BODY, _merged(3): first_ticked}
            _commit_by_the_session(run, _WHOLE[2][0], fix)
            landed, left = 3, [*_ROUND_2]
        assert _commits(run, before) == list(_WHOLE[:landed])
        assert not run.exists("state/.flow_walker_state")

        # One reply: a second question would end the drive.
        replies = ["continue\n"]
        if at == "a-finding-open":
            action = drive_session(run, "user_review", _answers(), replies=replies)
            _assert_handed_over(run, action, 3)
            assert (_sent(run), servers.starts()) == ([], ())
            replies, fixes = [], _FIXES[1:]
        else:
            fixes = _FIXES
        action = drive_session(run, "user_review", _answers(*left), replies=replies, fixes=fixes)

    clarifications = outcome_of(run).clarifications
    assert set(clarifications) == {"question_1.md", "answer_1.md"}
    question = clarifications["question_1.md"]
    assert "The run's graphs changed since this run recorded them" in question
    _assert_ended_whole(
        run,
        action,
        before,
        sent=left,
        commits=[*_WHOLE[:landed], _GRAPHS_RECORDED, _SCREENED, *_WHOLE[landed:]],
        older=_OLDER_FAILURE,
        copies=copies,
    )
