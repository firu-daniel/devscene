"""The rule this file exists to enforce: the interactive tests of a task run typed in a terminal and
the fixes between their rounds, cut at any step, go on from there when the command is typed again.
No test whose pass is committed, no round whose findings are committed and no committed fix is done
again. Nothing an interrupted tester left is in any commit, and nothing an interrupted implementer
left is in another finding's.

Every run starts at a branch whose reviews are done, with `E` open. But for two cases, its plan has
three tests: in round 1 test 1 passes and the other two fail with one finding each, both are fixed,
and round 2 passes. The points it is cut at:
- a tester out, before it wrote and after. What it left is kept as a copy;
- a tester out with a failed test before it, whose result counts unless the user changed its file;
- a process killed between the tick of a pass, the written list of findings, the tick of the last
  fix or the tick of `E` and its commit, and right after that commit landed;
- the second fix's implementer out, after it wrote. What it left is kept as a copy;
- a blocker of the second finding and a held push of the last fix, each left open and answered in
  the next session;
- a PAUSE placed while the first fix's implementer is out;
- the question after the third failed round, left open and then answered, and a cut in the fixes
  that follow, after which it is not asked again;
- a session that ran the tests, or the first of the fixes too, from its instructions, whose branch
  holds no record of the flow host's. The run asks once about the changed graphs.

Every case ends with the commits, ticks, files and ledger marks of the uninterrupted run. These
differences are allowed, and each is asserted:
- the copies set aside;
- a commit a question adds: the screened answer's, and the graph hash's at the last point;
- the tick of `E` that no commit holds is not taken back. The next start commits the ledger as it is
  on disk, so that commit has another subject and none is called `Flow progress E`;
- what a session that made fixes from its instructions left uncommitted counts as the user's: it
  stays on disk, in no commit.

Every expected value is a literal written from the task plan's rules and the commit-message policy,
or a file as its tester wrote it, never taken from the output of the code under test.

Deliberately not covered:
- STOP, the kill switch and three overloaded returns during the fixes: the loop's own, which
  `test_terminal_implementation_interruptions.py` and `test_terminal_reviews_interruptions.py`
  prove.
- A refused return and a lost walk: the engine's, which the suites of the reviews and the gates
  prove.
- Which dev server a run uses, starts and stops, but that none is alive once a PAUSE stopped it.
- A change of the user's own but the one to a finding, and a headless drive in between.
"""

import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import ScriptedAnswer
from drive_scripts import PUSH_SCRIPT, drive_record
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import commit, git
from task_planning_run import (
    IMPLEMENTER,
    LEDGER,
    PAIRS,
    UI_INDEX,
    UI_TESTER,
    TaskPlanningRun,
    answers_in_a_terminal,
    implements,
    marked,
    outcome_of,
    set_aside_copies,
)
from terminal_docs_run import Action, SessionCut, drive_session, drive_session_until_killed

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]
# A test, or a finding, and its round.
_Sent: TypeAlias = tuple[int, int]

_TITLES: Final = ("It opens", "It lists", "It shares")
_PAGE: Final = "app/page.txt"
_QA_FOLDERS: Final = "state/qa_reviews"
_BLANK: Final = UiFinding("The page is blank")
_EMPTY: Final = UiFinding("The list is empty")
_FIXES: Final[Sequence[Mapping[str, str]]] = ({_PAGE: "fix 1\n"}, {_PAGE: "fix 2\n"})
# What an interrupted implementer leaves. No second run writes the second file.
_HALF_MADE: Final = {_PAGE: "half made\n", "app/left.txt": "left behind\n"}
_OLD_DIGEST: Final = "sha256:" + "0" * 64


def _folder(round_number: int) -> str:
    suffix = "" if round_number == 1 else f"_{round_number}"
    return f"{_QA_FOLDERS}/feat_x_qa_review{suffix}"


def _merged(round_number: int) -> str:
    return f"{_folder(round_number)}/qa_review_0.md"


# --- the uninterrupted run ------------------------------------------------------------------------


def _passed(test: int, round_number: int) -> _Commit:
    files = (f"{_folder(round_number)}/qa_review_0_t{test}.md", UI_INDEX)
    return f"chore: Mark UI test {test} passing for feat_x", files


def _found(round_number: int, *names: str) -> _Commit:
    """The commit of a failed round's merged index and of the files `names` in its folder."""
    files = (_merged(round_number), *(f"{_folder(round_number)}/{name}" for name in names))
    return "chore: add code review for feat_x", tuple(sorted(files))


def _fixed(number: int, title: str, round_number: int) -> _Commit:
    return f"fix: QA finding {number} — {title}", (_PAGE, _merged(round_number))


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


_GRAPHS_RECORDED: Final[_Commit] = ("chore: Record graph hash for feat_x", (LEDGER,))
_TICKED_AT_THE_START: Final[_Commit] = ("chore: Add flow-progress ledger for feat_x", (LEDGER,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _flip("P0")
_FOUND_1: Final = _found(
    1, "finding_t2_1.md", "finding_t3_1.md", "qa_review_0_t2.md", "qa_review_0_t3.md"
)
_WHOLE: Final[tuple[_Commit, ...]] = (
    _passed(1, 1),
    _FOUND_1,
    _fixed(1, "The page is blank", 1),
    _fixed(2, "The list is empty", 1),
    _passed(2, 2),
    _passed(3, 2),
    _flip("E"),
    _flip("G"),
)
_ROUND_1: Final[tuple[_Sent, ...]] = ((1, 1), (2, 1), (3, 1))
_ROUND_2: Final[tuple[_Sent, ...]] = ((2, 2), (3, 2))
_FIXED_ONCE: Final[tuple[_Sent, ...]] = ((1, 1), (2, 1))


def _answer(sent: _Sent) -> ScriptedAnswer:
    test, round_number = sent
    findings = {(2, 1): [_BLANK], (3, 1): [_EMPTY]}.get(sent, [])
    return fake_interactive_tests.tester_answers(test, findings=findings, round_number=round_number)


def _answers(*sent: _Sent) -> dict[str, list[ScriptedAnswer]]:
    return answers_in_a_terminal({}, tests=[_answer(each) for each in sent])


def _written(answers: Sequence[ScriptedAnswer]) -> dict[str, str]:
    return {path: text for answer in answers for path, text in answer.writes.items()}


# What an interrupted tester of test 2 leaves. No second run writes the second finding's file.
_CUT: Final = fake_interactive_tests.tester_answers(
    2, findings=[_BLANK, UiFinding("The page is slow")]
)
_FILES: Final = _written([_answer(each) for each in (*_ROUND_1, *_ROUND_2)])


# --- the run, and the end every case shares -------------------------------------------------------


def _planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.commit_reviews(tests_open=True)
    run.gates(ends("pass"))
    return run


def _commits(run: TaskPlanningRun) -> list[_Commit]:
    """Those after the UI-test plan's."""
    found = [(each.subject, each.files) for each in outcome_of(run).commits]
    assert [subject for subject, _ in found[:3]] == ["fixture", "reviews", "ui tests"]
    return found[3:]


def _sent(run: TaskPlanningRun) -> list[_Sent]:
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


def _fixers(run: TaskPlanningRun) -> list[_Sent]:
    """The finding and the round of each implementer sent out, read from its prompt."""
    fixers = []
    for each in run.started:
        if each.agent != IMPLEMENTER:
            continue
        found = re.match(
            r"Implement (\d+)\. .* from \S+/feat_x_qa_review(?:_(\d+))?/finding_\S+\.md\.\n",
            each.prompt,
        )
        assert found is not None, each.prompt
        fixers.append((int(found[1]), int(found[2] or "1")))
    return fixers


def _pushes(run: TaskPlanningRun) -> int:
    record = drive_record(run.copy.parent / "records")
    return len([line for line in record if line.startswith(PUSH_SCRIPT)])


def _open_entries(index: str) -> list[str]:
    return re.findall(r"^\d+\. \[ \] .*$", index, re.MULTILINE)


def _assert_ended_whole(
    run: TaskPlanningRun,
    action: Action,
    *,
    sent: Sequence[_Sent],
    fixers: Sequence[_Sent] = _FIXED_ONCE,
    commits: Sequence[_Commit] = _WHOLE,
    files: Mapping[str, str] = _FILES,
    failed: int = 1,
    copies: Mapping[str, str] | None = None,
    uncommitted: Sequence[str] = (),
) -> None:
    """`sent` is every tester of the case, `fixers` every implementer, `files` what the testers'
    files hold, `failed` the number of failed rounds, and `copies` what was set aside."""
    assert (action.kind, action.next_entry) == ("done", None), action
    assert _sent(run) == list(sent)
    assert _fixers(run) == list(fixers)
    assert _commits(run) == list(commits)
    assert set_aside_copies(run) == dict(copies or {})
    assert _open_entries(run.read(UI_INDEX)) == []

    merged = {_merged(n) for n in range(1, failed + 1)}
    outcome = outcome_of(run)
    found = {path: text for path, text in outcome.files.items() if path.startswith(_QA_FOLDERS)}
    assert merged <= found.keys()
    assert [_open_entries(found.pop(path)) for path in merged] == [[]] * failed
    assert found == dict(files)
    assert marked(outcome.ledger, " ") == ()
    assert "E" in marked(outcome.ledger, "x")
    assert outcome.uncommitted == tuple(uncommitted)
    assert run.starts() == ["task_round_1"]


# --- a tester out ---------------------------------------------------------------------------------


@pytest.mark.parametrize("wrote", [False, True], ids=["out", "wrote"])
def test_a_session_cut_at_a_tester_runs_that_test_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wrote: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        answers = answers_in_a_terminal({}, tests=[_answer((1, 1)), _CUT])
        drive_session(run, "task", answers, cut=SessionCut(2, wrote))
        assert run.exists(f"{_folder(1)}/finding_t2_2.md") == wrote

        left: list[_Sent] = [(2, 1), (3, 1), *_ROUND_2]
        action = drive_session(run, "task", _answers(*left), fixes=_FIXES)

    _assert_ended_whole(
        run, action, sent=[(1, 1), (2, 1), *left], copies=_CUT.writes if wrote else {}
    )


@pytest.mark.parametrize("edited", [False, True], ids=["as-left", "edited"])
def test_a_failed_test_is_run_again_only_after_its_finding_was_changed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, edited: bool
) -> None:
    finding = f"{_folder(1)}/finding_t2_1.md"
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        drive_session(run, "task", _answers(*_ROUND_1), cut=SessionCut(3, wrote=False))
        copies: dict[str, str] = {}
        if edited:
            changed = run.read(finding) + "\nA note of the user's.\n"
            run.write(finding, changed)
            copies = {**_answer((2, 1)).writes, finding: changed}

        left: list[_Sent] = [*([(2, 1)] if edited else []), (3, 1), *_ROUND_2]
        action = drive_session(run, "task", _answers(*left), fixes=_FIXES)

    _assert_ended_whole(run, action, sent=[*_ROUND_1, *left], copies=copies)


# --- a kill at a commit ---------------------------------------------------------------------------

_whens: Final = pytest.mark.parametrize("landed", [False, True], ids=["uncommitted", "landed"])


@_whens
def test_a_run_killed_at_the_commit_of_a_pass_does_not_run_the_test_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        run.kill_at_commit("ui_test_pass", 1, landed=landed, ticked=not landed)
        drive_session_until_killed(run, "task", _answers((1, 1)))
        assert "1. [x] **Test 1**" in run.read(UI_INDEX)
        assert _commits(run) == list(_WHOLE[: int(landed)])

        left: list[_Sent] = [(2, 1), (3, 1), *_ROUND_2]
        action = drive_session(run, "task", _answers(*left), fixes=_FIXES)

    _assert_ended_whole(run, action, sent=[*_ROUND_1, *_ROUND_2])


@_whens
def test_a_run_killed_at_the_commit_of_the_findings_does_not_run_the_round_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        run.kill_at_commit("qa_review", landed=landed, j=1)
        drive_session_until_killed(run, "task", _answers(*_ROUND_1))
        assert len(_open_entries(run.read(_merged(1)))) == 2
        assert _commits(run) == list(_WHOLE[: 1 + int(landed)])

        action = drive_session(run, "task", _answers(*_ROUND_2), fixes=_FIXES)

    _assert_ended_whole(run, action, sent=[*_ROUND_1, *_ROUND_2])


@_whens
def test_a_run_killed_at_the_tick_of_e_runs_no_test_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool
) -> None:
    whole = [_passed(1, 1), _flip("E") if landed else _TICKED_AT_THE_START, _flip("G")]
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES[:1]):
        # The host ticks the entry before it asks for the commit.
        run.kill_at_commit("ledger-flip", "E", landed=landed)
        drive_session_until_killed(run, "task", _answers((1, 1)))
        assert "E" in marked(run.read(LEDGER), "x")
        assert _commits(run) == whole[: 1 + int(landed)]

        action = drive_session(run, "task", {})

    files = _answer((1, 1)).writes
    _assert_ended_whole(run, action, sent=[(1, 1)], fixers=(), commits=whole, files=files, failed=0)


@_whens
def test_a_run_killed_at_the_commit_of_the_last_fix_makes_no_committed_fix_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    pushes_at_round_2: list[int] = []
    with run.with_ui_tests(_TITLES):
        run.kill_at_commit("qa_review", 2, landed=landed, ticked=not landed, j=1)
        answers = answers_in_a_terminal(
            {IMPLEMENTER: [implements(each) for each in _FIXES]},
            tests=[_answer(each) for each in _ROUND_1],
        )
        drive_session_until_killed(run, "task", answers)
        assert _open_entries(run.read(_merged(1))) == []
        assert _commits(run) == list(_WHOLE[: 3 + int(landed)])
        pushes = _pushes(run)

        action = drive_session(
            run,
            "task",
            _answers(*_ROUND_2),
            # The first agent of round 2.
            while_out={1 if landed else 2: lambda: pushes_at_round_2.append(_pushes(run))},
            fixes=() if landed else _FIXES[1:],
        )

    [pushed] = pushes_at_round_2
    assert pushed > pushes
    _assert_ended_whole(
        run,
        action,
        sent=[*_ROUND_1, *_ROUND_2],
        fixers=_FIXED_ONCE if landed else [*_FIXED_ONCE, (2, 1)],
        copies={} if landed else _FIXES[1],
    )


# --- the fixes ------------------------------------------------------------------------------------


def test_a_session_cut_at_the_second_fix_makes_that_one_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        fixes = [_FIXES[0], _HALF_MADE]
        # The fifth agent out is the second implementer.
        cut = SessionCut(5, wrote=True)
        drive_session(run, "task", _answers(*_ROUND_1), cut=cut, fixes=fixes)
        assert run.read("app/left.txt") == "left behind\n"
        assert _commits(run) == list(_WHOLE[:3])

        action = drive_session(run, "task", _answers(*_ROUND_2), fixes=_FIXES[1:])

    _assert_ended_whole(
        run,
        action,
        sent=[*_ROUND_1, *_ROUND_2],
        fixers=[*_FIXED_ONCE, (2, 1)],
        copies=_HALF_MADE,
    )


def test_a_pause_placed_while_a_fix_is_out_stops_before_the_next_finding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path, monkeypatch)
    pause = run.copy / "state" / "PAUSE"
    with run.with_ui_tests(_TITLES) as servers:
        action = drive_session(
            run, "task", _answers(*_ROUND_1), while_out={4: pause.touch}, fixes=_FIXES
        )
        assert (action.kind, action.reason) == ("stopped", "pause"), action
        assert _fixers(run) == [(1, 1)]
        assert _commits(run) == list(_WHOLE[:3])
        assert servers.starts() != ()
        assert servers.alive() == ()

        pause.unlink()
        action = drive_session(run, "task", _answers(*_ROUND_2), fixes=_FIXES[1:])

    _assert_ended_whole(run, action, sent=[*_ROUND_1, *_ROUND_2])


# --- the questions --------------------------------------------------------------------------------


def _asks_the_first_question(run: TaskPlanningRun, action: Action) -> None:
    question, answer = (run.copy / PAIRS / f"{name}_1.md" for name in ("question", "answer"))
    assert (action.kind, action.questions) == ("ask", ((question, answer),)), action


def test_a_blocker_of_the_second_finding_is_asked_again_and_its_answer_reaches_that_finding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reply = "Show the empty text.\n"
    blocked = implements(_HALF_MADE, outcome="blocker", blocker="Which text?")
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        answers = answers_in_a_terminal(
            {IMPLEMENTER: [implements(_FIXES[0]), blocked]},
            tests=[_answer(each) for each in _ROUND_1],
        )
        _asks_the_first_question(run, drive_session(run, "task", answers))
        assert _commits(run) == list(_WHOLE[:3])

        action = drive_session(run, "task", _answers(*_ROUND_2), replies=[reply], fixes=_FIXES[1:])

    clarifications = outcome_of(run).clarifications
    assert set(clarifications) == {"question_1.md", "answer_1.md"}
    assert "\nWhich text?\n" in clarifications["question_1.md"]
    prompts = [each.prompt for each in run.started if each.agent == IMPLEMENTER]
    assert [reply in prompt for prompt in prompts] == [False, False, True]
    _assert_ended_whole(
        run,
        action,
        sent=[*_ROUND_1, *_ROUND_2],
        fixers=[*_FIXED_ONCE, (2, 1)],
        commits=[*_WHOLE[:3], _SCREENED, *_WHOLE[3:]],
        copies=_HALF_MADE,
    )


def test_a_held_push_of_the_last_fix_is_finished_before_the_next_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    pushes: list[int] = []

    def released() -> None:
        run.hold_pushes(False)
        pushes.append(_pushes(run))

    with run.with_ui_tests(_TITLES):
        held = drive_session(
            run, "task", _answers(*_ROUND_1), while_out={5: run.hold_pushes}, fixes=_FIXES
        )
        _asks_the_first_question(run, held)
        assert _sent(run) == list(_ROUND_1)
        assert _commits(run) == list(_WHOLE[:4])

        action = drive_session(
            run,
            "task",
            _answers(*_ROUND_2),
            replies=["Pushed.\n"],
            before_reply={1: released},
            # The first agent out is the one that screens the answer.
            while_out={2: lambda: pushes.append(_pushes(run))},
        )

    clarifications = outcome_of(run).clarifications
    assert set(clarifications) == {"question_1.md", "answer_1.md"}
    assert "\nRaised by: task_interactive_test_fixes push " in clarifications["question_1.md"]
    at_the_answer, at_round_2 = pushes
    assert at_round_2 > at_the_answer
    _assert_ended_whole(
        run,
        action,
        sent=[*_ROUND_1, *_ROUND_2],
        commits=[*_WHOLE[:4], _SCREENED, *_WHOLE[4:]],
    )


def test_the_question_after_the_third_failed_round_is_asked_until_it_is_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    failures = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK], round_number=n)
        for n in (1, 2, 3)
    ]
    passes = fake_interactive_tests.tester_answers(1, round_number=4)
    commits: list[_Commit] = []
    for n in (1, 2, 3):
        commits += [
            _found(n, "finding_t1_1.md", "qa_review_0_t1.md"),
            _fixed(1, "The page is blank", n),
        ]
    # Before the last fix.
    commits.insert(5, _SCREENED)

    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES[:1]):
        script = answers_in_a_terminal({}, tests=failures)
        # The question left open, then asked again.
        for each in (script, {}):
            _asks_the_first_question(run, drive_session(run, "task", each, fixes=_FIXES))
            assert _sent(run) == [(1, 1), (1, 2), (1, 3)]
            assert _commits(run) == commits[:5]

        # Cut once the answer is written, then in the fixes: the first agent out is the one that
        # screens the answer.
        run.answer(1, "Once more.\n")
        cut = SessionCut(2, wrote=True)
        drive_session(run, "task", answers_in_a_terminal({}), cut=cut, fixes=[_HALF_MADE])
        assert _sent(run) == [(1, 1), (1, 2), (1, 3)]
        assert _commits(run) == commits[:6]

        last = answers_in_a_terminal({}, tests=[passes])
        action = drive_session(run, "task", last, fixes=[{_PAGE: "fix 3\n"}])

    assert set(outcome_of(run).clarifications) == {"question_1.md", "answer_1.md"}
    _assert_ended_whole(
        run,
        action,
        sent=[(1, 1), (1, 2), (1, 3), (1, 4)],
        fixers=[(1, 1), (1, 2), (1, 3), (1, 3)],
        commits=[*commits, _passed(1, 4), _flip("E"), _flip("G")],
        files=_written([*failures, passes]),
        failed=3,
        copies=_HALF_MADE,
    )


# --- a branch whose tests a session began from its instructions -----------------------------------

# As `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing` has
# the session merge a round.
_SESSIONS_LIST: Final = """\
## Context

Round 1 of the interactive tests on feat_x.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The page is blank _(layer: app)_
2. [ ] **Finding 2** — The list is empty _(layer: app)_

## Must Fix

### 1. The page is blank
→ [finding_t2_1.md](feat_x_qa_review/finding_t2_1.md)

### 2. The list is empty
→ [finding_t3_1.md](feat_x_qa_review/finding_t3_1.md)
"""


def _commit_by_the_session(run: TaskPlanningRun, subject: str, files: Mapping[str, str]) -> None:
    for path, text in files.items():
        run.write(path, text)
    commit(run.copy, [run.copy / path for path in files], subject)


@pytest.mark.parametrize("at", ["a-tester-out", "a-finding-open", "a-fix-half-made"])
def test_tests_a_session_began_from_its_instructions_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: str
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(_TITLES):
        recorded, count = re.subn(
            r"^- graph-hash: .*$", f"- graph-hash: {_OLD_DIGEST}", run.read(LEDGER), flags=re.M
        )
        assert count == 1
        run.write(LEDGER, recorded)
        git(run.copy, "commit", "-q", "--amend", "--no-edit", "--", LEDGER)

        ticked = run.read(UI_INDEX).replace("1. [ ] **Test 1**", "1. [x] **Test 1**")
        passed = {**_answer((1, 1)).writes, UI_INDEX: ticked}
        _commit_by_the_session(run, _WHOLE[0][0], passed)
        fixers = _FIXED_ONCE
        uncommitted: list[str] = []
        if at == "a-tester-out":
            for path, text in _CUT.writes.items():
                run.write(path, text)
            landed, copies = 1, dict(_CUT.writes)
            left: list[_Sent] = [(2, 1), (3, 1), *_ROUND_2]
        else:
            found = _written([_answer((2, 1)), _answer((3, 1))])
            _commit_by_the_session(run, _FOUND_1[0], {**found, _merged(1): _SESSIONS_LIST})
            landed, copies = 2, {}
            left = [*_ROUND_2]
        if at == "a-fix-half-made":
            first_ticked = _SESSIONS_LIST.replace("1. [ ] **Finding 1**", "1. [x] **Finding 1**")
            _commit_by_the_session(run, _WHOLE[2][0], {**_FIXES[0], _merged(1): first_ticked})
            run.write("app/left.txt", "left behind\n")
            landed, fixers, uncommitted = 3, _FIXED_ONCE[1:], ["?? app/left.txt"]
        assert _commits(run) == list(_WHOLE[:landed])
        assert not run.exists("state/.flow_walker_state")

        # One reply: a second question would end the drive.
        action = drive_session(
            run,
            "task",
            _answers(*left),
            replies=["continue\n"],
            fixes=_FIXES[-len(fixers) :],
        )

    question = outcome_of(run).clarifications["question_1.md"]
    assert "The run's graphs changed since this run recorded them" in question
    commits = [*_WHOLE[:landed], _GRAPHS_RECORDED, _SCREENED, *_WHOLE[landed:]]
    _assert_ended_whole(
        run,
        action,
        sent=left,
        fixers=fixers,
        commits=commits,
        copies=copies,
        uncommitted=uncommitted,
    )
    if uncommitted:
        assert run.read("app/left.txt") == "left behind\n"
