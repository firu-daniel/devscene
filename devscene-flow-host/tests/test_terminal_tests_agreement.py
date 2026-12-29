"""The rule this file exists to enforce: for one UI-test plan and the same answers of the testers
and the implementers, the interactive tests of a task run typed in a terminal and the fixes between
their rounds leave the ticks, review files, commits and ledger entries that a session leaves which
follows the instructions by itself.

- No other route runs these steps in code, so every expected value is a literal written from the
  instructions and the commit-message policy, never taken from the output of the code under test:
  - the tests' from `plugin/instructions/plan_orchestration_instructions_core.md` →
    `## Phase E — QA testing`;
  - the fixes' from `plugin/instructions/unit_loop_core.md` → `## The unit loop` with row `E.3`;
  - what binds a session in both from
    `plugin/instructions/plan_orchestration_instructions_autonomous.md`, as that file's history
    holds it: its `## Override G` from when the session itself ticked `E`, the rest from when the
    session made the fixes.
- Each case starts at a branch whose reviews are done, with `E` open. A run that is asked nothing
  goes on to its gates in the same session.
- These differences from the session's steps are allowed, and each is asserted:
  - the merged findings have a fixed order, by group and then by test, where a session chooses one:
    `test_three_rounds_leave_what_the_sessions_steps_leave`;
  - what a cut tester left stays out of the findings' commit, where a session commits the round's
    whole folder, and a file uncommitted before the fixes, the user's or a cut tester's, stays out
    of theirs, where a session's take every changed file:
    `test_files_uncommitted_before_a_commit_stay_out_of_it`;
  - a commit is pushed in a step of its own, where a session's call commits and pushes, and a push
    that is held is asked about, where a session goes on:
    `test_a_held_push_is_asked_about_after_its_commit` for the tests, and
    `test_a_held_push_of_a_fix_is_asked_about_before_the_next_one` for the fixes. After a push that
    failed both go on;
  - a finding whose implementer changed no work file goes out a second time, and the run asks when
    that changes none either, where a session commits the tick alone:
    `test_a_finding_with_no_work_goes_out_once_more_before_the_run_asks`;
  - the flow host ticks `E`, and no dispatch-additions commit follows a round's fixes: the whole
    list of commits in `test_three_rounds_leave_what_the_sessions_steps_leave`.
- The task prompt itself asks for one more: after the third failed round, and each one after it, the
  user is asked where a session halts:
  `test_from_the_third_failed_round_on_the_user_is_asked_before_the_fixes`.

Deliberately not covered:
- What the loop does for every row, such as an unusable return, a blocker and its answer, or a park
  point that landed: `test_terminal_implementation_agreement.py` and
  `test_terminal_reviews_agreement.py`.
- A run interrupted anywhere but at the cut tester above, and what becomes of the user's own
  changes: `test_terminal_tests_interruptions.py` and `test_terminal_tests_users_changes.py`.
- When a dev server is started and stopped: only that none is when there is nothing to test, and
  that none is alive while an implementer is out.
- The observations: `outcome_of` keeps their commits apart.
"""

import re
from collections.abc import Callable
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import Session
from fake_interactive_tests import DevServers, UiFinding
from fake_launcher import ends
from round_fixtures import git
from task_planning_run import (
    IMPLEMENTER,
    LEDGER,
    UI_INDEX,
    UI_TESTER,
    TaskPlanningRun,
    answers_in_a_terminal,
    implements,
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


def _fix(number: int, title: str, file: str, layer: str = "app") -> Session:
    path, conventions = {"general": (".", "general.md"), "app": ("app", "app.md")}[layer]
    prompt = (
        f"Implement {number}. {title} from {file}.\n"
        f"layer: {layer}\n"
        f"layers[].path: {path}\n"
        f"layers[].conventions: {conventions}"
    )
    return Session(IMPLEMENTER, prompt)


def _has_no_server(run: TaskPlanningRun, servers: DevServers) -> None:
    """While an implementer is out."""
    assert run.started[-1].agent == IMPLEMENTER
    assert servers.starts() != ()
    assert servers.alive() == ()


# --- a run from its first round to its gates ------------------------------------------------------

# Each tester sent out, as its test and its round, by its place among all the agents.
_SENT: Final = {
    **{1: (1, 1), 2: (2, 1), 3: (3, 1), 4: (4, 1)},
    **{9: (2, 2), 10: (3, 2), 11: (4, 2)},
    13: (3, 3),
}
# Each implementer the same way.
_FIXERS: Final = {
    5: _fix(1, "The page is blank", f"{_folder(1)}/finding_t2_2.md"),
    6: _fix(2, "The list is empty", f"{_folder(1)}/finding_t3_1.md"),
    7: _fix(2, "The list is empty", f"{_folder(1)}/finding_t3_1.md", "general"),
    8: _fix(3, "The label is grey", f"{_folder(1)}/finding_t2_1.md"),
    12: _fix(1, "The list is short", f"{_folder(2)}/finding_t3_1.md"),
}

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
    """While the tester at the place `number` is out."""
    assert len(run.started) == number, "a second agent is out"
    test, _ = _SENT[number]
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
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens", "It is ready", "It lists", "It shares"]) as servers:
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal({}, tests=tests),
            while_out={
                **{n: partial(_is_alone_and_open, run, n) for n in _SENT},
                **{n: partial(_has_no_server, run, servers) for n in _FIXERS},
            },
            fixes=[{_PAGE: f"fix {n}\n"} for n in range(1, 6)],
        )
        urls = {f"http://localhost:{start.port}" for start in servers.starts()}

    assert (action.kind, action.next_entry) == ("done", None), action
    assert run.starts() == [_GATE_ROUND]

    out = dict(enumerate(run.started, start=1))
    assert sorted(out) == sorted([*_SENT, *_FIXERS])
    assert {n: out[n] for n in _FIXERS} == _FIXERS
    for n, (test, round_number) in _SENT.items():
        session = out[n]
        assert session.agent == UI_TESTER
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


# --- the findings' commits ------------------------------------------------------------------------


def test_a_finding_over_two_layers_is_one_commit_and_one_closed_without_a_fix_says_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    slow = UiFinding("It is slow")
    failed = fake_interactive_tests.tester_answers(
        1, findings=[UiFinding("The list is empty", layers=("app", "general")), slow]
    )
    listed, refused = f"{_folder(1)}/finding_t1_1.md", f"{_folder(1)}/finding_t1_2.md"
    record = f"{failed.writes[refused]}\n## Disposition\n\n**Cause:** the write is refused\n"
    implementers = [
        implements({_PAGE: "app\n"}),
        implements({"list.txt": "general\n"}),
        implements({refused: record}, outcome="prohibited", cause="the write is refused"),
    ]
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It lists"]):
        answers = answers_in_a_terminal(
            {IMPLEMENTER: implementers},
            tests=[failed, fake_interactive_tests.tester_answers(1, round_number=2)],
        )
        action = drive_session(run, "task", answers)

    assert (action.kind, action.next_entry) == ("done", None), action
    assert [each for each in run.started if each.agent == IMPLEMENTER] == [
        _fix(1, "The list is empty", listed),
        _fix(1, "The list is empty", listed, "general"),
        _fix(2, "It is slow", refused),
    ]
    assert _commits(run) == [
        _found(1, "finding_t1_1.md", "finding_t1_2.md", "qa_review_0_t1.md"),
        ("fix: QA finding 1 — The list is empty", (_PAGE, "list.txt", _merged(1))),
        ("fix: QA finding 2 — It is slow", (refused, _merged(1))),
        _passed(1, 2),
        _flip("E"),
        _flip("G"),
    ]
    outcome = outcome_of(run)
    assert [each.body for each in outcome.commits if each.subject.startswith("fix: ")] == [
        "",
        "record disposition of Finding 2 — the write is refused",
    ]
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
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path, monkeypatch)
    at_the_question: list[_Commit] = []
    with run.with_ui_tests(["It opens"]) as servers:
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal({}, tests=tests),
            replies=["Once more.\n"],
            before_reply={1: lambda: at_the_question.extend(_commits(run))},
            # The sixth agent out is the one that screens the answer.
            while_out={n: partial(_has_no_server, run, servers) for n in (2, 4, 7)},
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


def test_files_uncommitted_before_a_commit_stay_out_of_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cut = fake_interactive_tests.tester_answers(1, findings=[_BLANK, UiFinding("It is slow")])
    again = fake_interactive_tests.tester_answers(1, findings=[_BLANK])
    passes = fake_interactive_tests.tester_answers(1, round_number=2)
    # Outside the round's folder, so the run cannot tell it from a file of the user's.
    left = replace(cut, writes={**cut.writes, "app/trace.txt": "the tester's\n"})
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens"]):
        run.write("app/mine.txt", "mine\n")
        answers = answers_in_a_terminal({}, tests=[left, again, passes])
        drive_session(run, "task", answers, cut=SessionCut(1, wrote=True))
        action = drive_session(run, "task", answers, fixes=[{_PAGE: "fix\n"}])

    assert (action.kind, action.next_entry) == ("done", None), action
    assert _commits(run) == [
        _found(1, "finding_t1_1.md", "qa_review_0_t1.md"),
        _fixed(1, "The page is blank", 1),
        _passed(1, 2),
        _flip("E"),
        _flip("G"),
    ]
    assert set_aside_copies(run) == dict(cut.writes)
    assert f"{_folder(1)}/finding_t1_2.md" in cut.writes
    assert outcome_of(run).uncommitted == ("?? app/mine.txt", "?? app/trace.txt")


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


def test_a_held_push_of_a_fix_is_asked_about_before_the_next_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK, UiFinding("It is slow")]),
        fake_interactive_tests.tester_answers(1, round_number=2),
    ]
    found = _found(1, "finding_t1_1.md", "finding_t1_2.md", "qa_review_0_t1.md")
    first, second = _fixed(1, "The page is blank", 1), _fixed(2, "It is slow", 1)
    run = _planted(tmp_path, monkeypatch)
    landed: list[_Commit] = []

    def released() -> None:
        landed.extend(_commits(run))
        run.hold_pushes(False)

    with run.with_ui_tests(["It opens"]):
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal({}, tests=tests),
            replies=["Pushed.\n"],
            before_reply={1: released},
            while_out={2: run.hold_pushes},
            fixes=[{_PAGE: f"fix {n}\n"} for n in (1, 2)],
        )

    assert (action.kind, action.next_entry) == ("done", None), action
    assert landed == [found, first]
    # The answer is screened before it is used, which adds a line to the ledger.
    assert _commits(run) == [
        *(found, first, _flip("P0"), second),
        *(_passed(1, 2), _flip("E"), _flip("G")),
    ]
    clarifications = outcome_of(run).clarifications
    assert set(clarifications) == {"question_1.md", "answer_1.md"}
    assert "\nRaised by: task_interactive_test_fixes push " in clarifications["question_1.md"]


def test_a_finding_with_no_work_goes_out_once_more_before_the_run_asks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK]),
        fake_interactive_tests.tester_answers(1, round_number=2),
    ]
    found = _found(1, "finding_t1_1.md", "qa_review_0_t1.md")
    run = _planted(tmp_path, monkeypatch)
    at_the_question: list[list[Session]] = []

    def asked() -> None:
        at_the_question.append(run.started[1:])
        assert _commits(run) == [found]

    with run.with_ui_tests(["It opens"]):
        action = drive_session(
            run,
            "task",
            answers_in_a_terminal(
                {IMPLEMENTER: [implements(), implements(), implements({_PAGE: "fix\n"})]},
                tests=tests,
            ),
            replies=["Change the page.\n"],
            before_reply={1: asked},
        )

    assert (action.kind, action.next_entry) == ("done", None), action
    assert at_the_question == [
        [_fix(1, "The page is blank", f"{_folder(1)}/finding_t1_1.md")] * 2,
    ]
    question = outcome_of(run).clarifications["question_1.md"]
    assert "\nRaised by: task_interactive_test_fixes commit " in question
    # The answer is screened before it is used, which adds a line to the ledger.
    assert _commits(run) == [
        *(found, _flip("P0"), _fixed(1, "The page is blank", 1)),
        *(_passed(1, 2), _flip("E"), _flip("G")),
    ]
