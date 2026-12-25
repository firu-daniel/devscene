"""The rule this file exists to enforce: the run `task_planning_run.py` plants can review an
implemented branch, headless and typed in a terminal, from the tick of `A` to the tick of `C2f`.

- One case of each kind of answer runs on both routes and leaves the same `Outcome`: every review
  clean, every review with a finding, a reviewer's question, and a review that fails its check.
- A kill at a review's own commit and at a finding's, at each of its three points, leaves the tick
  and the commits that point has.
- The commits of the reviews and of a fix leave out what the user changed, a file in the folder of
  the checks included.

Every expected value is a literal written from the graphs, the ledger's template and the
commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- What a killed run does next, and every other way the two routes could differ.
- The run reports record after a reviewer's question, where the two routes differ: a headless drive
  does not record the return that asked, and a typed run does. That case compares the rest.
"""

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER
from round_fixtures import git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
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
    finding_file,
    forbid_agent_cli,
    implements,
    marked,
    outcome_of,
    review_index,
    reviews,
)
from terminal_docs_run import drive_session, drive_session_until_killed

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
    action = drive_session(terminal, "task", answers_in_a_terminal(script), replies=replies)
    assert (action.kind, action.next_entry) == ("done", "G"), action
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

    action = drive_session(run, "task", answers_in_a_terminal(script))

    assert (action.kind, action.next_entry) == ("done", "G"), action
    assert outcome_of(run).uncommitted == (" M base.txt", f"?? {mine}")
    assert (run.read("base.txt"), run.read(mine)) == ("MINE\n", "MINE\n")
    assert git(run.copy, "show", "HEAD:one.txt") == "one\n"
