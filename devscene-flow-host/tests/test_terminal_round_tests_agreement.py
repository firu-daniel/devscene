"""The rule this file exists to enforce: for one UI-test plan and the same answers of the testers,
the interactive tests of a user-review round typed in a terminal leave the ticks, review files,
commits and ledger entries that a session leaves which follows the instructions by itself.

- No other route runs these steps in code, so every expected value is a literal written from the
  instructions and the commit-message policy, never taken from the output of the code under test:
  - the round's own rules from `plugin/instructions/user_review_fixes_instructions_core.md` →
    `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`;
  - the loop's from `plugin/instructions/plan_orchestration_instructions_core.md` →
    `## Phase E — QA testing`;
  - what binds a session in both from
    `plugin/instructions/user_review_fixes_instructions_autonomous.md`, as that file's history
    holds it: its `## Override G` from when the session itself ticked `R4`.
- Each case starts at a round whose UI-test plan is updated, with `R4` open but where a case says
  otherwise. No agent session is started in any of them.
- These differences from the session's steps are allowed, and each is asserted:
  - the merged findings have a fixed order, by group and then by test, where a session chooses one:
    `test_three_test_rounds_leave_what_the_sessions_steps_leave`;
  - what a cut tester left stays out of the findings' commit, where a session commits the test
    round's whole folder: `test_what_a_cut_tester_left_stays_out_of_the_findings_commit`;
  - a commit is pushed in a step of its own, where a session's call commits and pushes, and a push
    that is held is asked about, where a session goes on:
    `test_a_held_push_is_asked_about_after_its_commit`;
  - the flow host ticks `R4`, with no session at work between the last test and the gates:
    `test_three_test_rounds_leave_what_the_sessions_steps_leave`;
  - from the round's third failed test round on the user is asked, where a session halts:
    `test_only_the_rounds_own_failed_test_rounds_count_towards_the_question`.

Deliberately not covered:
- The loop itself, which a task run shares: `test_terminal_tests_agreement.py`.
- How the findings are fixed: the session does that, and `terminal_docs_run.py` stands in for it.
- A round interrupted anywhere but at the cut tester above.
- What a call prints: `test_terminal_review_round.py`.
"""

import re
from collections.abc import Iterator, Mapping
from functools import partial
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import git
from round_planning_run import ARCHIVED_ANSWER, RoundPlanningRun, outcome_of
from task_planning_run import (
    LEDGER,
    PROMPT,
    UI_INDEX,
    UI_TESTER,
    answers_in_a_terminal,
    forbid_agent_cli,
    marked,
    set_aside_copies,
)
from terminal_docs_run import Action, SessionCut, drive_session

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

_PAGE: Final = "src/page.txt"
_GATE_ROUND: Final = "review_1_round_1"
_BLANK: Final = UiFinding("The page is blank")
_NO_ACCOUNT: Final = "No second account."
_RESOLVED: Final = ("R0", "R1", "R2", "R3", "RU")


@pytest.fixture(autouse=True)
def _no_agent_session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    called = forbid_agent_cli(tmp_path, monkeypatch)
    yield
    assert not called.exists(), called.read_text(encoding="utf-8")


# --- what a round leaves, as literals -------------------------------------------------------------
# `folder` is the number of a test round's folder, which counts on over the whole branch.


def _name(folder: int) -> str:
    return "feat_x_qa_review" + ("" if folder == 1 else f"_{folder}")


def _merged(folder: int) -> str:
    return f"state/qa_reviews/{_name(folder)}/qa_review_0.md"


def _passed(test: int, folder: int) -> _Commit:
    files = (f"state/qa_reviews/{_name(folder)}/qa_review_0_t{test}.md", UI_INDEX)
    return f"chore: Mark UI test {test} passing for feat_x", files


def _found(folder: int, *names: str) -> _Commit:
    """The commit of a failed test round's merged list and of the files `names` in its folder."""
    files = (f"state/qa_reviews/{_name(folder)}/{name}" for name in names)
    return "chore: add code review for feat_x", tuple(sorted((_merged(folder), *files)))


def _fixed(number: int, title: str, folder: int) -> _Commit:
    review = f"state/qa_review_point_reviews/{_name(folder)}/item_{number}/review_0.md"
    return f"fix: QA finding {number} — {title}", (_PAGE, review, _merged(folder))


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


def _prompt(test: int, folder: int, url: str) -> str:
    return (
        "ui_test_index: state/ui_test_plans/feat_x_ui_test_plan.md\n"
        "ui_test_files_dir: state/ui_test_plans/feat_x/\n"
        f"test_ids: {test}\n"
        f"base_url: {url}\n"
        f"findings_folder: state/qa_reviews/{_name(folder)}/\n"
        "iteration: 0"
    )


# --- the planted round ----------------------------------------------------------------------------


def _older_failure(folder: int, mark: str) -> dict[str, str]:
    """The files of an older failed test round, whose list has its one finding at `mark`."""
    older = fake_interactive_tests.tester_answers(1, findings=[_BLANK], round_number=folder)
    merged = (
        "## Context\n\nAn older test round.\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{mark}] **Finding 1** — The page is blank _(layer: app)_\n\n"
        "## Must Fix\n\n### 1. The page is blank\n"
        f"→ [finding_t1_1.md]({_name(folder)}/finding_t1_1.md)\n"
    )
    return {**older.writes, _merged(folder): merged}


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    older: Mapping[str, str] | None = None,
    typed: bool = True,
) -> RoundPlanningRun:
    """`older` is the files of the test rounds of a finished task run, committed before the round
    began. Without `typed` the round is a headless run's, whose `R4` is `[-]`."""
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    if older:
        run.plant_finished_task(typed=True)
        # The planted round's ledger does not have it as screened, so a screen would go out first.
        (run.copy / ARCHIVED_ANSWER).unlink()
        for relative, text in older.items():
            run.write(relative, text)
        run.commit(*older)
    run.plant_fixed(typed=typed, prompt=run.read(PROMPT) if older else None)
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


def _test_marks(run: RoundPlanningRun) -> str:
    index = run.read(UI_INDEX)
    return "".join(re.findall(r"^\d+\. \[(.)\] \*\*Test \d+\*\* — ", index, re.MULTILINE))


def _as_committed_first(run: RoundPlanningRun, path: str) -> str:
    """The text of `path` in the commit that added it, its date replaced."""
    sha = git(run.copy, "log", "--diff-filter=A", "--format=%H", "--", path).strip()
    text = git(run.copy, "show", f"{sha}:{path}")
    return re.sub(r"\*\*Date:\*\* \d{4}-\d{2}-\d{2}\.", "**Date:** <today>.", text)


def _assert_went_on_to_the_gates(run: RoundPlanningRun, action: Action) -> None:
    """`action` is what a drive inside `stops_after("RG")` ended in."""
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    assert run.starts() == [_GATE_ROUND]


# --- a round from its first test round to its gates -----------------------------------------------

# Each tester sent out, as its test and its test round's folder, by its place among all the agents.
_SENT: Final = {
    **{1: (1, 3), 2: (2, 3), 3: (3, 3), 4: (4, 3)},
    **{5: (2, 4), 6: (3, 4), 7: (4, 4)},
    **{8: (3, 5), 9: (4, 5)},
}

_LIST_1: Final = """\
## Context

**Branch:** `feat_x`. **Date:** <today>. Interactive-test round 3: 1 passed, 2 failed, 1 blocked. \
Blocked: Test 4 — No second account.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The page is blank _(layer: app)_
2. [ ] **Finding 2** — The list is empty _(layer: app, server)_
3. [ ] **Finding 3** — The label is grey _(layer: app)_

## Must Fix

### 1. The page is blank
→ [finding_t2_2.md](feat_x_qa_review_3/finding_t2_2.md)

### 2. The list is empty
→ [finding_t3_1.md](feat_x_qa_review_3/finding_t3_1.md)

## Should Fix

### 3. The label is grey
→ [finding_t2_1.md](feat_x_qa_review_3/finding_t2_1.md)
"""
_LIST_2: Final = """\
## Context

**Branch:** `feat_x`. **Date:** <today>. Interactive-test round 4: 1 passed, 1 failed, 1 blocked. \
Blocked: Test 4 — No second account.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The list is short _(layer: app)_

## Must Fix

### 1. The list is short
→ [finding_t3_1.md](feat_x_qa_review_4/finding_t3_1.md)
"""


def _is_alone_and_open(run: RoundPlanningRun, number: int) -> None:
    """While the tester at the place `number` is out."""
    assert len(run.started) == number, "a second agent is out"
    test, _ = _SENT[number]
    assert _test_marks(run)[test - 1] == " ", f"test {test} is ticked"
    assert run.starts() == [], "a gate round was started"


def test_three_test_rounds_leave_what_the_sessions_steps_leave(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer = fake_interactive_tests.tester_answers
    grey = UiFinding("The label is grey", group="Should Fix")
    empty = UiFinding("The list is empty", layers=("app", "server"))
    tests = [
        answer(1, round_number=3),
        answer(2, findings=[grey, _BLANK], round_number=3),
        answer(3, findings=[empty], round_number=3),
        answer(4, blocked=_NO_ACCOUNT),
        answer(2, round_number=4),
        answer(3, findings=[UiFinding("The list is short")], round_number=4),
        answer(4, blocked=_NO_ACCOUNT),
        answer(3, round_number=5),
        answer(4, blocked=_NO_ACCOUNT),
    ]
    # The second older test round passed, so it has a folder and no list.
    older = {**_older_failure(1, " "), **answer(1, round_number=2).writes}
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path, monkeypatch, older=older)
    with (
        run.with_ui_tests(["It opens", "It is ready", "It lists", "It shares"]) as servers,
        run.stops_after("RG"),
    ):
        before = _head(run)
        action = drive_session(
            run,
            "user_review",
            answers_in_a_terminal({}, tests=tests),
            while_out={n: partial(_is_alone_and_open, run, n) for n in _SENT},
            fixes=[{_PAGE: f"fix {n}\n"} for n in range(1, 5)],
        )
        urls = {f"http://localhost:{start.port}" for start in servers.starts()}
        assert servers.alive() == ()

    _assert_went_on_to_the_gates(run, action)
    assert len(run.started) == len(_SENT)
    for session, (test, folder) in zip(run.started, _SENT.values(), strict=True):
        assert session.agent == UI_TESTER
        [url] = re.findall(r"https?://\S+", session.prompt)
        assert url in urls
        assert session.prompt == _prompt(test, folder, url)

    assert _commits(run, before) == [
        _passed(1, 3),
        _found(
            3,
            "finding_t2_1.md",
            "finding_t2_2.md",
            "finding_t3_1.md",
            "qa_review_0_t2.md",
            "qa_review_0_t3.md",
        ),
        _fixed(1, "The page is blank", 3),
        _fixed(2, "The list is empty", 3),
        _fixed(3, "The label is grey", 3),
        _passed(2, 4),
        _found(4, "finding_t3_1.md", "qa_review_0_t3.md"),
        _fixed(1, "The list is short", 4),
        _passed(3, 5),
        _flip("R4"),
        _flip("RG"),
    ]
    assert _as_committed_first(run, _merged(3)) == _LIST_1
    assert _as_committed_first(run, _merged(4)) == _LIST_2
    assert "[ ]" not in run.read(_merged(3)) + run.read(_merged(4))
    assert not run.exists(_merged(5))
    assert _test_marks(run) == "xxx "

    outcome = outcome_of(run)
    assert marked(outcome.ledger, "x") == (*_RESOLVED, "R4", "RG")
    assert marked(outcome.ledger, "-") == ("R5d",)
    assert outcome.clarifications == {}
    assert outcome.uncommitted == ()
    # The older failed round's finding is still open in its list.
    assert {path: run.read(path) for path in older} == older


# --- the third failed test round ------------------------------------------------------------------


def test_only_the_rounds_own_failed_test_rounds_count_towards_the_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    older = {path: text for n in (1, 2, 3) for path, text in _older_failure(n, "x").items()}
    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK], round_number=n)
        for n in (4, 5, 6, 7)
    ]
    run = _planted(tmp_path, monkeypatch, older=older)
    at_the_question: list[_Commit] = []
    with run.with_ui_tests(["It opens"]):
        before = _head(run)
        action = drive_session(
            run,
            "user_review",
            answers_in_a_terminal({}, tests=tests),
            replies=["Once more.\n"],
            before_reply={1: lambda: at_the_question.extend(_commits(run, before))},
            fixes=[{_PAGE: f"fix {n}\n"} for n in range(1, 4)],
        )

    three_rounds = [
        _found(4, "finding_t1_1.md", "qa_review_0_t1.md"),
        _fixed(1, "The page is blank", 4),
        _found(5, "finding_t1_1.md", "qa_review_0_t1.md"),
        _fixed(1, "The page is blank", 5),
        _found(6, "finding_t1_1.md", "qa_review_0_t1.md"),
    ]
    assert at_the_question == three_rounds
    assert _commits(run, before) == [
        *three_rounds,
        # The answer is screened before it is used, which adds a line to the ledger.
        _flip("R0"),
        _fixed(1, "The page is blank", 6),
        _found(7, "finding_t1_1.md", "qa_review_0_t1.md"),
    ]
    assert action.kind == "ask", action
    [(second, _)] = action.questions
    first = outcome_of(run).clarifications["question_1.md"]
    for question, failed in ((first, 3), (second.read_text(encoding="utf-8"), 4)):
        title = f"{failed} rounds of the interactive tests failed"
        assert question.startswith(f"# Interactive tests of user-review round 1: {title}\n")
        assert "\nRaised by: user_review_interactive_tests resolve " in question
        # The fourth folder is the round's first.
        assert f"\nTest round: {_merged(failed + 3)}\n" in question
    assert marked(run.read(LEDGER), " ")[0] == "R4"
    assert run.starts() == []
    assert {path: run.read(path) for path in older} == older


# --- a round with nothing to test -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("left", "commits"),
    [
        ("no-plan", [_flip("R4"), _flip("RG")]),
        ("every-test-ticked", [_flip("R4"), _flip("RG")]),
        ("tests-skipped", [_flip("RG")]),
    ],
)
def test_with_nothing_to_test_the_round_goes_on_with_no_server_and_no_tester(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, left: str, commits: list[_Commit]
) -> None:
    run = _planted(tmp_path, monkeypatch, typed=left != "tests-skipped")
    with run.with_ui_tests(["It opens", "It shares"]) as servers:
        if left == "no-plan":
            git(run.copy, "rm", "-q", "-r", "state/ui_test_plans")
            git(run.copy, "commit", "-q", "-m", left)
        elif left == "every-test-ticked":
            run.write(UI_INDEX, run.read(UI_INDEX).replace(". [ ] **Test", ". [x] **Test"))
            run.commit(UI_INDEX)
        before = _head(run)
        with run.stops_after("RG"):
            action = drive_session(run, "user_review", {})
        assert servers.starts() == ()

    _assert_went_on_to_the_gates(run, action)
    assert run.started == []
    assert _commits(run, before) == commits
    skipped = ("R4", "R5d") if left == "tests-skipped" else ("R5d",)
    assert marked(run.read(LEDGER), "-") == skipped
    assert not run.exists("state/qa_reviews")


# --- the other differences ------------------------------------------------------------------------


def test_what_a_cut_tester_left_stays_out_of_the_findings_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cut = fake_interactive_tests.tester_answers(1, findings=[_BLANK, UiFinding("It is slow")])
    again = fake_interactive_tests.tester_answers(1, findings=[_BLANK])
    run = _planted(tmp_path, monkeypatch)
    with run.with_ui_tests(["It opens"]):
        before = _head(run)
        answers = answers_in_a_terminal({}, tests=[cut, again])
        drive_session(run, "user_review", answers, cut=SessionCut(1, wrote=True))
        action = drive_session(run, "user_review", answers)

    assert (action.kind, action.next_entry) == ("done", "R4"), action
    assert action.findings == run.copy / _merged(1)
    assert _commits(run, before) == [_found(1, "finding_t1_1.md", "qa_review_0_t1.md")]
    assert "state/qa_reviews/feat_x_qa_review/finding_t1_2.md" in cut.writes
    assert set_aside_copies(run) == dict(cut.writes)
    assert outcome_of(run).uncommitted == ()


def test_a_held_push_is_asked_about_after_its_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1),
        fake_interactive_tests.tester_answers(2, blocked=_NO_ACCOUNT),
    ]
    run = _planted(tmp_path, monkeypatch)
    landed: list[list[_Commit]] = []
    with run.with_ui_tests(["It opens", "It shares"]), run.stops_after("RG"):
        before = _head(run)

        def released() -> None:
            landed.append(_commits(run, before))
            run.take_pushes()

        action = drive_session(
            run,
            "user_review",
            answers_in_a_terminal({}, tests=tests),
            replies=["Pushed.\n"] * 2,
            before_reply={1: released, 2: released},
            # The second agent out is the one that screens the first answer.
            while_out={1: run.hold_pushes, 3: run.hold_pushes},
        )

    _assert_went_on_to_the_gates(run, action)
    questions = outcome_of(run).clarifications
    for n, node in ((1, "pass_push"), (2, "tick_push")):
        assert (
            f"\nRaised by: user_review_interactive_tests {node} " in questions[f"question_{n}.md"]
        )
    # The first answer is screened before it is used, which adds a line to the ledger.
    assert landed == [[_passed(1, 1)], [_passed(1, 1), _flip("R0"), _flip("R4")]]
