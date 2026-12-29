"""The rule this file exists to enforce: for one UI-test plan and the same answers of the tester,
the interactive tests of a task run typed in a terminal leave the ticks, review files, commits and
ledger entries that a session leaves which follows the instructions by itself.

- No other route runs these steps in code, so every expected value is a literal written from
  `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing`, from
  `## Override G` of `plugin/instructions/plan_orchestration_instructions_autonomous.md` as that
  file's history holds it from when the session itself ticked `E`, and from the commit-message
  policy. None is taken from the output of the code under test.
- Each case starts at a branch whose reviews are done, with `E` open. A run that is asked nothing
  goes on to its gates in the same session.
- These differences from the session's steps are allowed, and each is asserted:
  - the merged findings have a fixed order, by group and then by test, where a session chooses one:
    `test_three_rounds_leave_what_the_sessions_steps_leave`;
  - what a cut tester left stays out of the findings' commit, where a session commits the round's
    whole folder: `test_a_cut_testers_leftovers_stay_out_of_the_findings_commit`;
  - a commit is pushed in a step of its own, where a session's call commits and pushes:
    `test_a_held_push_is_asked_about_after_its_commit`;
  - the flow host ticks `E`, with no dispatch-additions commit of the session before it: the whole
    list of commits in `test_three_rounds_leave_what_the_sessions_steps_leave`.
- The task prompt itself asks for one more: after the third failed round, and each one after it, the
  user is asked where a session halts.

Deliberately not covered:
- A run interrupted anywhere but at the cut tester above, and a change of the user's own.
- When a dev server is started and stopped: only that none is when there is nothing to test.
- The observations: `outcome_of` keeps their commits apart.
"""

import re
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import git
from task_planning_run import (
    LEDGER,
    UI_INDEX,
    UI_TESTER,
    TaskPlanningRun,
    answers_in_a_terminal,
    marked,
    outcome_of,
    set_aside_copies,
)
from terminal_docs_run import SessionCut, drive_session

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

_PAGE: Final = "app/page.txt"
_GATE_ROUND: Final = "task_round_1"
_BLANK: Final = UiFinding("The page is blank")


def _folder(round_number: int) -> str:
    suffix = "" if round_number == 1 else f"_{round_number}"
    return f"state/qa_reviews/feat_x_qa_review{suffix}"


def _merged(round_number: int) -> str:
    return f"{_folder(round_number)}/qa_review_0.md"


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


def _test_marks(index: str) -> str:
    return "".join(re.findall(r"^\d+\. \[(.)\] \*\*Test \d+\*\* — ", index, re.MULTILINE))


def _as_committed_first(run: TaskPlanningRun, path: str) -> tuple[str, str]:
    """The text of `path` in the commit that added it, its date replaced, and the marks of the
    UI-test index there."""
    sha = git(run.copy, "log", "--diff-filter=A", "--format=%H", "--", path).strip()
    text = git(run.copy, "show", f"{sha}:{path}")
    dated = re.sub(r"\*\*Date:\*\* \d{4}-\d{2}-\d{2}\.", "**Date:** <today>.", text)
    return dated, _test_marks(git(run.copy, "show", f"{sha}:{UI_INDEX}"))


def _prompt(test: int, round_number: int, url: str) -> str:
    return (
        "ui_test_index: state/ui_test_plans/feat_x_ui_test_plan.md\n"
        "ui_test_files_dir: state/ui_test_plans/feat_x/\n"
        f"test_ids: {test}\n"
        f"base_url: {url}\n"
        f"findings_folder: {_folder(round_number)}/\n"
        "iteration: 0"
    )


# --- a run from its first round to its gates ------------------------------------------------------

# Each tester sent out, as its test and its round.
_SENT: Final = ((1, 1), (2, 1), (3, 1), (4, 1), (2, 2), (3, 2), (4, 2), (3, 3))

_ROUND_1: Final = """\
## Context

**Branch:** `feat_x`. **Date:** <today>. Interactive-test round 1: 1 passed, 2 failed, 1 blocked. \
Blocked: Test 4 — No second account.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The page is blank _(layer: app)_
2. [ ] **Finding 2** — The list is empty _(layer: app, general)_
3. [ ] **Finding 3** — The label is grey _(layer: app)_

## Must Fix

### 1. The page is blank
→ [finding_t2_2.md](feat_x_qa_review/finding_t2_2.md)

### 2. The list is empty
→ [finding_t3_1.md](feat_x_qa_review/finding_t3_1.md)

## Should Fix

### 3. The label is grey
→ [finding_t2_1.md](feat_x_qa_review/finding_t2_1.md)
"""
_ROUND_2: Final = """\
## Context

**Branch:** `feat_x`. **Date:** <today>. Interactive-test round 2: 2 passed, 1 failed, 0 blocked.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The list is short _(layer: app)_

## Must Fix

### 1. The list is short
→ [finding_t3_1.md](feat_x_qa_review_2/finding_t3_1.md)
"""


def _is_alone_and_open(run: TaskPlanningRun, number: int) -> None:
    """While the tester `number`, from 1, is out."""
    assert len(run.started) == number, "a second tester is out"
    test, _ = _SENT[number - 1]
    assert _test_marks(run.read(UI_INDEX))[test - 1] == " ", f"test {test} is ticked"
    assert run.starts() == [], "a gate round was started"


def test_three_rounds_leave_what_the_sessions_steps_leave(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer = fake_interactive_tests.tester_answers
    grey = UiFinding("The label is grey", group="Should Fix")
    empty = UiFinding("The list is empty", layers=("app", "general"))
    tests = [
        answer(1),
        answer(2, findings=[grey, _BLANK]),
        answer(3, findings=[empty]),
        answer(4, blocked="No second account."),
        answer(2, round_number=2),
        answer(3, findings=[UiFinding("The list is short")], round_number=2),
        answer(4, round_number=2),
        answer(3, round_number=3),
    ]
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens", "It is ready", "It lists", "It shares"]) as servers:
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal({}, tests=tests),
            while_out={n: partial(_is_alone_and_open, run, n) for n in range(1, len(_SENT) + 1)},
            fixes=[{_PAGE: f"fix {n}\n"} for n in range(1, 5)],
        )
        urls = {f"http://localhost:{start.port}" for start in servers.starts()}

    assert (action.kind, action.next_entry) == ("done", None), action
    assert run.starts() == [_GATE_ROUND]

    assert [each.agent for each in run.started] == [UI_TESTER] * len(_SENT)
    for (test, round_number), session in zip(_SENT, run.started, strict=True):
        [url] = re.findall(r"https?://\S+", session.prompt)
        assert url in urls
        assert session.prompt == _prompt(test, round_number, url)

    assert _commits(run) == [
        _passed(1, 1),
        _found(
            1,
            "finding_t2_1.md",
            "finding_t2_2.md",
            "finding_t3_1.md",
            "qa_review_0_t2.md",
            "qa_review_0_t3.md",
        ),
        _fixed(1, "The page is blank", 1),
        _fixed(2, "The list is empty", 1),
        _fixed(3, "The label is grey", 1),
        _passed(2, 2),
        _passed(4, 2),
        _found(2, "finding_t3_1.md", "qa_review_0_t3.md"),
        _fixed(1, "The list is short", 2),
        _passed(3, 3),
        _flip("E"),
        _flip("G"),
    ]
    assert _as_committed_first(run, _merged(1)) == (_ROUND_1, "x   ")
    assert _as_committed_first(run, _merged(2)) == (_ROUND_2, "xx x")

    outcome = outcome_of(run)
    assert _test_marks(run.read(UI_INDEX)) == "xxxx"
    assert "[ ]" not in run.read(_merged(1)) + run.read(_merged(2))
    assert not run.exists(_merged(3))
    ticked = ["E" in marked(each.ledger or "", "x") for each in outcome.commits]
    assert ticked == [False] * (len(ticked) - 2) + [True, True]
    assert marked(outcome.ledger, " ") == ()
    assert outcome.uncommitted == ()


# --- a phase that ends without a failure ----------------------------------------------------------


def test_a_round_with_only_blocked_tests_left_passes_and_leaves_them_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1),
        fake_interactive_tests.tester_answers(2, blocked="No second account."),
    ]
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens", "It shares"]):
        action = drive_session(run, "task", answers_in_a_terminal({}, tests=tests))

    assert (action.kind, action.next_entry) == ("done", None), action
    assert _commits(run) == [_passed(1, 1), _flip("E"), _flip("G")]
    assert _test_marks(run.read(UI_INDEX)) == "x "
    assert not run.exists(_merged(1))
    assert run.starts() == [_GATE_ROUND]


@pytest.mark.parametrize("plan", ["none", "ticked"])
def test_with_nothing_to_test_e_is_ticked_in_one_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, plan: str
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens", "It shares"]) as servers:
        if plan == "none":
            git(run.copy, "rm", "-q", "-r", "state/ui_test_plans")
        else:
            run.write(UI_INDEX, run.read(UI_INDEX).replace(". [ ] **Test", ". [x] **Test"))
        git(run.copy, "commit", "-q", "-a", "-m", plan)
        action = drive_session(run, "task", {})
        assert servers.starts() == ()

    assert (action.kind, action.next_entry) == ("done", None), action
    assert run.started == []
    assert [subject for subject, _ in _commits(run)] == [plan, _flip("E")[0], _flip("G")[0]]
    assert run.starts() == [_GATE_ROUND]


# --- the third failed round -----------------------------------------------------------------------


def test_from_the_third_failed_round_on_the_user_is_asked_before_the_fixes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK], round_number=n)
        for n in range(1, 5)
    ]
    run = _planted(tmp_path, monkeypatch)
    at_the_question: list[_Commit] = []
    with run.with_ui_tests(["It opens"]):
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal({}, tests=tests),
            replies=["Once more.\n"],
            before_reply={1: lambda: at_the_question.extend(_commits(run))},
            fixes=[{_PAGE: f"fix {n}\n"} for n in range(1, 4)],
        )

    three_rounds = [
        _found(1, "finding_t1_1.md", "qa_review_0_t1.md"),
        _fixed(1, "The page is blank", 1),
        _found(2, "finding_t1_1.md", "qa_review_0_t1.md"),
        _fixed(1, "The page is blank", 2),
        _found(3, "finding_t1_1.md", "qa_review_0_t1.md"),
    ]
    assert at_the_question == three_rounds
    assert _commits(run) == [
        *three_rounds,
        # The answer is screened before it is used, which adds a line to the ledger.
        _flip("P0"),
        _fixed(1, "The page is blank", 3),
        _found(4, "finding_t1_1.md", "qa_review_0_t1.md"),
    ]
    assert action.kind == "ask", action
    [(second, _)] = action.questions
    first = outcome_of(run).clarifications["question_1.md"]
    for question, round_number in ((first, 3), (second.read_text(encoding="utf-8"), 4)):
        assert "\nRaised by: task_interactive_tests resolve " in question
        assert f"\nTest round: {_merged(round_number)}\n" in question
    assert marked(run.read(LEDGER), " ")[0] == "E"
    assert run.starts() == []


# --- the differences ------------------------------------------------------------------------------


def test_a_cut_testers_leftovers_stay_out_of_the_findings_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cut = fake_interactive_tests.tester_answers(1, findings=[_BLANK, UiFinding("It is slow")])
    again = fake_interactive_tests.tester_answers(1, findings=[_BLANK])
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens"]):
        answers = answers_in_a_terminal({}, tests=[cut, again])
        drive_session(run, "task", answers, cut=SessionCut(1, wrote=True))
        action = drive_session(run, "task", answers)

    assert (action.next_entry, action.findings) == ("E", run.copy / _merged(1)), action
    assert _commits(run) == [_found(1, "finding_t1_1.md", "qa_review_0_t1.md")]
    assert set_aside_copies(run) == dict(cut.writes)
    assert f"{_folder(1)}/finding_t1_2.md" in cut.writes
    assert outcome_of(run).uncommitted == ()


def test_a_held_push_is_asked_about_after_its_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1),
        fake_interactive_tests.tester_answers(2, blocked="No second account."),
    ]
    run = _planted(tmp_path, monkeypatch)
    landed: list[list[_Commit]] = []

    def released() -> None:
        landed.append(_commits(run))
        run.hold_pushes(False)

    before_reply: dict[int, Callable[[], None]] = {1: released, 2: released}
    with run.with_ui_tests(["It opens", "It shares"]):
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal({}, tests=tests),
            replies=["Pushed.\n"] * 2,
            before_reply=before_reply,
            # The second agent out is the one that screens the first answer.
            while_out={1: run.hold_pushes, 3: run.hold_pushes},
        )

    assert (action.kind, action.next_entry) == ("done", None), action
    questions = outcome_of(run).clarifications
    for n, node in ((1, "pass_push"), (2, "tick_push")):
        assert f"\nRaised by: task_interactive_tests {node} " in questions[f"question_{n}.md"]
    # The first answer is screened before it is used, which adds a line to the ledger.
    assert landed == [[_passed(1, 1)], [_passed(1, 1), _flip("P0"), _flip("E")]]
