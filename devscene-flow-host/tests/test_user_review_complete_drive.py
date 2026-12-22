"""The rule this file exists to enforce: once every other entry of a headless user-review round is
resolved, a whole `devscene-run-driver --engine user_review` drive checks the round, adds its
section to the branch's run summary after every earlier section, left as it was, commits it with
`R5` ticked in one pushed commit and hands off `done`. A failed check parks with `R5` open, and no
failure of the section stops the round.

- With `R5c` open the same drive commits the clarification digest first. With no summary at `HEAD`
  the file is created and committed.
- A second drive runs nothing. A round's section already at `HEAD` keeps its bytes and `R5` is
  ticked alone.
- A committed `phases.docs` that differs from the ledger's recorded one parks, naming it, `R5d` and
  `R5`, and parks again until the configuration is put back; an entry reopened meanwhile is run by
  its own row on the answered launch.
- A script that fails, or a refused summary commit, is logged and observed, `R5` is ticked in its
  own commit, no question is written, no tracked file is left modified, and round 3's launch does
  not park on the working tree.

Each case runs `review_complete_drive_run.py`'s planted run. Every expected answer, line, subject
and file text is a literal written from the task plan, `host/run_complete_step.py`,
`host/completion_check.py`, `host/run_complete_templates/` and `unit-commit-lib.sh` →
`ucl_artifact`, never taken from the output of the code under test; a short sha is read back from
the planted repository.

Deliberately not covered:
- Stops, pauses, kills, budgets and lost drives: `tests/test_user_review_complete_interruptions.py`.
- The end-of-run checks after the hand-off: `tests/test_user_review_end_of_run_drive.py`.
- What the real `run-summary.sh write-round` writes:
  `devscene-run-report/tests/test_review_round_command.py`.
"""

import json
from pathlib import Path
from typing import Final

import pytest

from fix_plan_drive_run import LEDGER, PAIRS, Commit
from review_complete_drive_run import (
    PLANTED_SUMMARY,
    SUMMARY,
    CompleteDrive,
    ReviewCompleteRun,
)
from review_digest_drive_run import DIGEST
from review_statistics_drive_run import STATISTICS, written
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_CONSUMED_DONE: Final = (0, "consumed: 1\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_CONFIG: Final = "devscene.config.json"
_PREFIX: Final = "[roundcomplete-drive] "
_ADDED: Final = "chore: Add run summary for feat_x"
_R5_TICK: Final = "chore: Flow progress R5 for feat_x"
_DIGESTED: Final = "chore: Record clarification digest for feat_x"
_STATISTICS_UPDATE: Final = "chore: Update branch statistics for feat_x"
_COMMIT_CALL: Final = "--artifact run-summary --flip R5 --push"
_TICK_CALL: Final = "--artifact ledger-flip --entry R5 --push"
_SCRIPT_CALL: Final = "write-round feat_x"
_SECTION: Final = "## User-review round 2\n\n**Outcome:** ready for review\n"
_EXTENDED: Final = f"{PLANTED_SUMMARY}\n{_SECTION}"
_SECTION_LINES: Final = [
    f"{_PREFIX}## User-review round 2",
    _PREFIX,
    f"{_PREFIX}**Outcome:** ready for review",
]
_BY_HAND: Final = f"{PLANTED_SUMMARY}\n## User-review round 2\n\nWritten by hand.\n"
_UPDATED: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_TREE_TITLE: Final = "# The working copy has modified files"


def _only(drive: CompleteDrive, subject: str) -> Commit:
    (landed,) = [landed for landed in drive.commits if landed.subject == subject]
    return landed


def _completion_calls(drive: CompleteDrive) -> list[str]:
    """The wrapper calls that name `run-summary` or `R5` itself, never `R5s`, `R5o` or `R5c`."""
    return [call for call in drive.calls if {"run-summary", "R5"} & set(call.split())]


def _step_lines(drive: CompleteDrive) -> list[str]:
    return [line for line in drive.log if line.startswith(_PREFIX)]


def _assert_r5_ticked_in(run: ReviewCompleteRun, landed: Commit) -> None:
    assert run.marks(f"{landed.sha}^")["R5"] == " "
    assert run.marks(landed.sha)["R5"] == "x"


def _assert_section_landed(run: ReviewCompleteRun, drive: CompleteDrive) -> Commit:
    """One script call and one summary commit, its two files alone, `R5` ticked in it."""
    assert drive.scripts == (_SCRIPT_CALL,)
    assert _completion_calls(drive) == [_COMMIT_CALL]
    landed = _only(drive, _ADDED)
    assert landed.files == (LEDGER, SUMMARY)
    _assert_r5_ticked_in(run, landed)
    assert drive.ledger["R5"] == "x"
    assert _R5_TICK not in drive.subjects()
    assert _step_lines(drive)[-4:] == [
        *_SECTION_LINES,
        f"{_PREFIX}D: run summary committed: {landed.sha} {_ADDED}",
    ]
    return landed


# --- The ordinary round -------------------------------------------------------------------------


def test_one_drive_commits_the_rounds_section_with_r5_and_hands_off_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    _assert_section_landed(run, drive)
    assert drive.summaries == (PLANTED_SUMMARY, _EXTENDED)
    assert len(_step_lines(drive)) == 4
    assert run.questions() == []


def test_with_r5c_open_one_drive_commits_the_digest_then_the_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch, r5c_open=True)
    run.clarify({"question_3.md": "Which layer?\n", "answer_3.md": "The app.\n"})

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    landed = _assert_section_landed(run, drive)
    digested = _only(drive, _DIGESTED)
    assert digested.files == (DIGEST, LEDGER)
    assert drive.commits.index(digested) < drive.commits.index(landed)
    marks = run.marks(digested.sha)
    assert (marks["R5c"], marks["R5"]) == ("x", " ")
    assert drive.summaries == (PLANTED_SUMMARY, _EXTENDED)


def test_with_no_summary_at_head_the_file_is_created_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch, summary=None)

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    _assert_section_landed(run, drive)
    assert drive.summaries == (f"# Run summary — feat_x\n\n{_SECTION}",)


# --- Again --------------------------------------------------------------------------------------


def test_a_second_drive_runs_nothing_and_leaves_the_summary_as_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    first = run.complete_drive()
    assert first.answer == _NEXT_DONE, first.log

    second = run.complete_drive()

    assert second.answer == _NEXT_DONE, second.log
    assert _completion_calls(second) == []
    assert second.scripts == ()
    assert second.summaries == (PLANTED_SUMMARY, _EXTENDED)
    assert run.read(SUMMARY) == _EXTENDED


def test_a_section_already_at_head_keeps_its_bytes_and_r5_is_ticked_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch, summary=_BY_HAND)

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    assert drive.scripts == (_SCRIPT_CALL,)
    assert _completion_calls(drive) == [_TICK_CALL]
    tick = _only(drive, _R5_TICK)
    assert tick.files == (LEDGER,)
    _assert_r5_ticked_in(run, tick)
    assert drive.summaries == (_BY_HAND,)
    assert run.read(SUMMARY) == _BY_HAND


# --- A check that fails -------------------------------------------------------------------------


def _turn_docs_on(run: ReviewCompleteRun) -> str:
    """Commits `phases.docs` as `true`, which the ledger records as `false`; the configuration's
    earlier text."""
    before = run.read(_CONFIG)
    config = json.loads(before)
    config["phases"]["docs"] = True
    run.write(_CONFIG, json.dumps(config))
    run.commit(_CONFIG)
    return before


def _assert_parked_on_the_check(run: ReviewCompleteRun, drive: CompleteDrive, n: int) -> None:
    """Question `n` is the check's, and nothing of the step after the check has run."""
    assert run.questions() == [f"question_{k}.md" for k in range(1, n + 1)]
    question = run.question(n)
    assert question.startswith(
        "# The completion check found the run not complete at check\n\n"
        "Raised by: user_review_run_complete check (script-driven planning)\n"
    )
    assert "\n- phases.docs: recorded false, live true — gates R5d\n" in question
    assert "`R5` stays open" in question
    assert drive.scripts == ()
    assert _completion_calls(drive) == []
    assert run.marks("HEAD")["R5"] == " "
    assert drive.summaries == (PLANTED_SUMMARY,)
    assert f"{_PREFIX}D: the run is not complete: phases.docs" in drive.log


def _parked_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[ReviewCompleteRun, str]:
    """A run parked on question 1 by the check, and the configuration's text before it."""
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    before = _turn_docs_on(run)
    parked = run.complete_drive()
    assert parked.answer == _PARKED, parked.log
    _assert_parked_on_the_check(run, parked, 1)
    return run, before


def test_a_failed_check_answered_with_nothing_changed_parks_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, _before = _parked_run(tmp_path, monkeypatch)
    run.answer(1, "Go on.\n")

    again = run.complete_drive()

    assert again.answer == (3, "stopped: park\nconsumed: 1\n", ""), again.log
    _assert_parked_on_the_check(run, again, 2)


def test_a_failed_check_answered_with_the_configuration_put_back_lands_the_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, before = _parked_run(tmp_path, monkeypatch)
    run.write(_CONFIG, before)
    run.commit(_CONFIG)
    run.answer(1, "Put back.\n")

    drive = run.complete_drive()

    assert drive.answer == _CONSUMED_DONE, drive.log
    _assert_section_landed(run, drive)
    assert drive.summaries == (PLANTED_SUMMARY, _EXTENDED)
    assert run.questions() == ["question_1.md"]


def test_an_entry_reopened_while_the_check_is_parked_is_run_by_its_own_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, before = _parked_run(tmp_path, monkeypatch)
    ledger = run.read(LEDGER)
    assert ledger.count("- [x] R5s.") == 1
    run.write(LEDGER, ledger.replace("- [x] R5s.", "- [ ] R5s."))
    run.write(_CONFIG, before)
    run.commit(_CONFIG, LEDGER)
    run.answer(1, "The statistics are owed.\n")

    drive = run.complete_drive(writer=[written(_UPDATED)])

    assert drive.answer == _CONSUMED_DONE, drive.log
    landed = _assert_section_landed(run, drive)
    updated = _only(drive, _STATISTICS_UPDATE)
    assert updated.files == (STATISTICS, LEDGER)
    assert drive.commits.index(updated) < drive.commits.index(landed)
    marks = run.marks(updated.sha)
    assert (marks["R5s"], marks["R5"]) == ("x", " ")
    assert drive.summaries == (PLANTED_SUMMARY, _EXTENDED)
    assert run.questions() == ["question_1.md"]


# --- Failures go on -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("refused", "calls", "lines", "problem"),
    [
        pytest.param(
            False,
            [_TICK_CALL],
            [
                f"{_PREFIX}D: the run summary was not written: "
                "run-summary.sh write-round exited 2: run-summary: planted failure"
            ],
            "The run summary was not written",
            id="script-fails",
        ),
        pytest.param(
            True,
            [_COMMIT_CALL, _TICK_CALL],
            [
                *_SECTION_LINES,
                f"{_PREFIX}D: the run summary was not committed: "
                "commit-on-branch.sh --artifact run-summary exited 1: this commit is refused",
            ],
            "The run summary was written but not committed",
            id="commit-refused",
        ),
    ],
)
def test_a_section_not_written_or_not_committed_is_observed_and_the_round_goes_on(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    refused: bool,
    calls: list[str],
    lines: list[str],
    problem: str,
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    if not refused:
        run.fail_script()

    drive = run.complete_drive(refused=refused)

    assert drive.answer == _NEXT_DONE, drive.log
    assert drive.scripts == (_SCRIPT_CALL,)
    assert _completion_calls(drive) == calls
    tick = _only(drive, _R5_TICK)
    assert tick.files == (LEDGER,)
    _assert_r5_ticked_in(run, tick)
    assert _step_lines(drive) == [
        *lines,
        f"{_PREFIX}D: ledger entry R5 ticked: {tick.sha} {_R5_TICK}",
    ]
    assert drive.summaries == (PLANTED_SUMMARY,)
    assert run.read(SUMMARY) == PLANTED_SUMMARY
    entry = f"## {problem}\n- **category:** silent-failure\n"
    assert run.versions()[-1].count(entry) == 1
    assert run.questions() == []
    status = git(run.copy, "status", "--porcelain").splitlines()
    assert [line for line in status if not line.startswith("?? ")] == []

    run.write("state/user_reviews/feat_x_review_3.md", "1. The label is cut\n")
    further = run.complete_drive()

    asked = [run.read(f"{PAIRS}/{name}") for name in run.questions()]
    assert [question for question in asked if _TREE_TITLE in question] == []
    assert "(engine: user_review, round 3)" in run.read(LEDGER)
    assert further.ledger["R1"] == "x", further.log
