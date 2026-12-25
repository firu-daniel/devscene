"""The rule this file exists to enforce: one `devscene-run-driver --engine user_review` drive
finishes a round's docs phase over the sections earlier runs left in the target list, ticks `R5d` on
a committed list it cannot read, and asks with `phases.docs` off and `R5d` open.
- The survey gets what the branch changed since the last section's `surveyed` commit, or the whole
  branch when that commit is not in the history. With no such change that needs a survey, none
  starts.
- Every target an earlier section left open moves into the round's section, is marked there as moved
  to the round, and is written over the whole branch. Nothing else in an earlier section changes,
  and a skipped target is never tried.
- A round whose own section is committed goes on at its first open target, unsurveyed. With none
  open, `R5d` is ticked with no session.
- A list that cannot be read starts no docs session and stays byte for byte, its cause in the log
  and the observations file, and the round ends `next: done` with its check applied.
- The question about the phase starts no docs session, no later row and no end-of-run check, and
  leaves the list byte for byte. Both hold too when an earlier launch had written a document.

Each case runs `review_docs_drive_run.py`'s planted run. Every expected list, command, line and
commit is a literal written from `plugin/instructions/docs_phase_instructions.md`, never taken from
the output of the code under test; commit ids alone are read from git.

Deliberately not covered:
- What an answered question leads to: `tests/test_user_review_docs_drive.py`.
- A docs step that fails, and a drive that is killed or refused a commit.
- A target two sections name, and a document reported as missed:
  `tests/test_docs_since_survey_drive.py`.
"""

import shlex
from pathlib import Path
from typing import Final

import pytest

from docs_drive_run import (
    GUIDE,
    GUIDE_TARGET,
    ROUND_1,
    ROUND_2,
    SETUP,
    phase_off_question,
    section_list,
    survey_section,
    surveys,
    writes,
)
from fix_plan_drive_run import LEDGER
from observed_run import PlantedCheck
from review_docs_drive_run import (
    LIST,
    STOP,
    CommitCall,
    DocsDrive,
    PlantedSection,
    ReviewDocsRun,
    as_a_terminal_session_writes,
    moved,
    review_file,
    reviews,
    since_commands,
    whole_branch_commands,
)
from review_observations_drive_run import OBSERVATIONS
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_WRITER: Final = "docs-writer"
_REVIEWER: Final = "docs-reviewer"
_STATISTICS_WRITER: Final = "statistics-plan-writer"

_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")
_FAQ: Final = (
    "-",
    "`faq` · update · docs/faq.md\n"
    "  - reason: a question was answered\n"
    "  - hints:\n"
    "  - cause: nothing to correct\n",
)
_API: Final = ("x", "`api` · new · docs/api.md\n  - reason: a new call\n  - hints:\n")
_TERMS: Final = (
    "-",
    "`terms` · update · docs/terms.md\n"
    "  - reason: a term was renamed\n"
    "  - hints:\n"
    "  - cause: the writer gave no answer\n",
)
_USAGE: Final = "`usage` · update · docs/usage.md\n  - reason: a new option\n  - hints: src/b.py\n"

_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_USAGE_TEXT: Final = "# Usage\n\nThe new usage.\n"
_WRITE_GUIDE: Final = writes("docs/guide.md", _GUIDE_TEXT)
_WRITE_SETUP: Final = writes("docs/setup.md", _SETUP_TEXT)
_WRITE_USAGE: Final = writes("docs/usage.md", _USAGE_TEXT)

_SCREENED: Final = "chore: Flow progress R0 for feat_x"
_LISTED: Final = "chore: Record docs targets for feat_x"
_LIST_COMMIT: Final = (_LISTED, (LIST,))
_GUIDE_COMMIT: Final = ("docs: new Guide", ("docs/guide.md", LIST, review_file("guide")))
_SETUP_COMMIT: Final = ("docs: update Setup", ("docs/setup.md", LIST, review_file("setup")))
_USAGE_COMMIT: Final = ("docs: update Usage", ("docs/usage.md", LIST, review_file("usage")))
# What a first launch commits outside the docs phase: the screened review, then the driver's own log
# of that screening session. The observations row's commit would carry the ledger too.
_FIRST_LAUNCH: Final = [
    (_SCREENED, (LEDGER,)),
    ("chore: Log improvement observations for feat_x", (OBSERVATIONS,)),
]
_TICK_COMMIT: Final = ("chore: Flow progress R5d for feat_x", (LEDGER,))

_PREFIX: Final = "[rounddocs-drive] "
_NOT_SURVEYED: Final = (
    f"{_PREFIX}docs phase: no product-code changes since the last survey — not surveyed"
)
_SKIPPED: Final = f"{_PREFIX}docs phase: no product-code changes — skipped"
_RECHECKED: Final = (
    f"{_PREFIX}D: the docs phase was stopped before its end; checking its target list again"
)
_PHASE_OFF: Final = [
    f"{_PREFIX}D: no docs survey: phases.docs is off",
    f"{_PREFIX}PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/",
]
_UNREADABLE: Final = f"{_PREFIX}D: the committed docs target list does not parse: "
_TICKED: Final = f"{_PREFIX}D: ledger entry R5d ticked: "
_PASSES: Final = PlantedCheck("words", "exit 0\n", "exit 1\n")
_RAN_CHECK: Final = "[checks-drive] words: running the check bin/words-check.sh"

_TASK: Final = PlantedSection("task", (_LOGIN, _FAQ, (" ", SETUP)))
_NOT_UTF_8: Final = b"# Documentation targets \xff\n"


def _docs_commits(drive: DocsDrive) -> list[tuple[str, tuple[str, ...]]]:
    """The commits of the docs phase alone: the setup row's come before it, the closing entries'
    after it."""
    landed = [each for each in drive.landed() if each[0] != _SCREENED]
    closing = [subject for subject, _ in landed].index("chore: Update branch statistics for feat_x")
    return landed[:closing]


def _commit_of(drive: DocsDrive, subject: str) -> str:
    (sha,) = [landed.sha for landed in drive.commits if landed.subject == subject]
    return sha


def _commands(drive: DocsDrive) -> list[tuple[str, ...]]:
    return [
        tuple(line for line in prompt.splitlines() if line.startswith("git "))
        for prompt in drive.prompts(_WRITER, _REVIEWER)
    ]


def _output(run: ReviewDocsRun, command: str) -> str:
    """What the session that runs `command` in the run copy reads."""
    return git(run.copy, *shlex.split(command)[1:])


def _assert_ended_well(run: ReviewDocsRun, drive: DocsDrive) -> None:
    assert drive.answer == _NEXT_DONE, drive.log
    marks = run.marks("HEAD")
    assert {entry: mark for entry, mark in marks.items() if mark not in ("x", "-")} == {}
    assert "- [ ] " not in run.committed(LIST)
    assert run.modified() == []
    assert run.questions() == []


_CLOSING_ENTRIES: Final = ("R5d", "R5s", "R5o", "R5c", "R5")


def _assert_asked(run: ReviewDocsRun, drive: DocsDrive, held: bytes) -> None:
    """`held` is the list's bytes before the drive. With nothing modified they are `HEAD`'s too."""
    assert drive.answer == _PARKED, drive.log
    assert drive.agents() == []
    assert (run.copy / LIST).read_bytes() == held
    assert run.modified() == []
    marks = run.marks("HEAD")
    assert [marks[entry] for entry in _CLOSING_ENTRIES] == [" "] * 5
    assert drive.lines("[checks-drive] ") == []
    assert run.questions() == ["question_1.md"]
    assert run.question(1) == phase_off_question("user_review_docs_survey", "R5d", live="false")


def _assert_ended_unread(run: ReviewDocsRun, drive: DocsDrive, held: bytes) -> None:
    """`held` is as in `_assert_asked`."""
    assert drive.answer == _NEXT_DONE, drive.log
    assert drive.agents() == [_STATISTICS_WRITER]
    assert (run.copy / LIST).read_bytes() == held
    assert run.modified() == []
    marks = run.marks("HEAD")
    assert [marks[entry] for entry in _CLOSING_ENTRIES] == ["x"] * 5
    assert _docs_commits(drive)[-1] == _TICK_COMMIT
    assert LIST not in [path for _, files in drive.landed() for path in files]
    unreadable, ticked = drive.lines(_PREFIX)[-2:]
    assert unreadable.startswith(_UNREADABLE)
    assert ticked.startswith(_TICKED)
    assert "## The committed docs target list cannot be read\n" in run.committed(OBSERVATIONS)
    assert drive.lines("[checks-drive] ") == [_RAN_CHECK]
    assert run.questions() == []


# --- earlier sections ---------------------------------------------------------------------------


def test_the_open_targets_of_a_task_run_and_of_round_1_are_taken_over_and_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    round_1 = PlantedSection(ROUND_1, (_API, (" ", _USAGE), _TERMS), by_terminal_session=True)
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[_TASK, round_1])
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")

    drive = run.docs_drive(
        writer=[surveys(GUIDE_TARGET), _WRITE_GUIDE, _WRITE_SETUP, _WRITE_USAGE],
        reviewer=[reviews("guide"), reviews("setup"), reviews("usage")],
    )

    _assert_ended_well(run, drive)
    assert drive.agents() == [_WRITER, *[_WRITER, _REVIEWER] * 3, _STATISTICS_WRITER]
    assert _docs_commits(drive) == [
        _LIST_COMMIT,
        _GUIDE_COMMIT,
        _SETUP_COMMIT,
        _USAGE_COMMIT,
        _TICK_COMMIT,
    ]
    first, last = run.surveyed
    surveyed = _commit_of(drive, _SCREENED)
    earlier = (
        survey_section("task", first, _LOGIN, _FAQ, moved(SETUP)),
        as_a_terminal_session_writes(survey_section(ROUND_1, last, _API, moved(_USAGE), _TERMS)),
    )
    assert run.committed(LIST, _commit_of(drive, _LISTED)) == section_list(
        *earlier, survey_section(ROUND_2, surveyed, (" ", GUIDE), (" ", SETUP), (" ", _USAGE))
    )
    assert run.committed(LIST) == section_list(
        *earlier, survey_section(ROUND_2, surveyed, ("x", GUIDE), ("x", SETUP), ("x", _USAGE))
    )
    names, diff = since_commands(last, surveyed)
    assert drive.prompts(_WRITER)[0].startswith("mode: survey\n")
    assert _commands(drive) == [
        *[(names, diff)] * 3,  # the survey, then guide: written, reviewed
        *[whole_branch_commands(surveyed)] * 4,  # setup and usage, both taken over
    ]
    assert _output(run, names).split() == ["src/b.py"]
    content = _output(run, diff)
    assert "src/b.py" in content
    assert "src/survey_" not in content


def test_a_last_surveyed_commit_that_is_not_in_the_history_gives_the_whole_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch)
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py")
    since = git(run.copy, "rev-parse", "HEAD").strip()
    git(run.copy, "commit", "-q", "--amend", "-m", "change src/b.py again")
    run.land({LIST: section_list(survey_section("task", since, _LOGIN))}, "plant the list")

    drive = run.docs_drive(
        writer=[surveys(GUIDE_TARGET), _WRITE_GUIDE], reviewer=[reviews("guide")]
    )

    _assert_ended_well(run, drive)
    surveyed = _commit_of(drive, _SCREENED)
    assert _commands(drive) == [whole_branch_commands(surveyed)] * 3
    assert run.committed(LIST) == section_list(
        survey_section("task", since, _LOGIN), survey_section(ROUND_2, surveyed, ("x", GUIDE))
    )


# --- nothing that needs a survey changed --------------------------------------------------------


def test_with_nothing_to_survey_an_open_earlier_target_is_written_with_no_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[_TASK])

    drive = run.docs_drive(writer=[_WRITE_SETUP], reviewer=[reviews("setup")])

    _assert_ended_well(run, drive)
    assert drive.agents() == [_WRITER, _REVIEWER, _STATISTICS_WRITER]
    assert drive.prompts(_WRITER)[0].startswith(
        "mode: update\nTarget: action: update, doc_slug: setup, output_path: docs/setup.md\n"
    )
    assert _docs_commits(drive) == [_LIST_COMMIT, _SETUP_COMMIT, _TICK_COMMIT]
    (since,) = run.surveyed
    surveyed = _commit_of(drive, _SCREENED)
    earlier = survey_section("task", since, _LOGIN, _FAQ, moved(SETUP))
    assert run.committed(LIST, _commit_of(drive, _LISTED)) == section_list(
        earlier, survey_section(ROUND_2, surveyed, (" ", SETUP))
    )
    assert run.committed(LIST) == section_list(
        earlier, survey_section(ROUND_2, surveyed, ("x", SETUP))
    )
    assert _commands(drive) == [whole_branch_commands(surveyed)] * 2
    assert drive.lines(_PREFIX)[:2] == [
        _NOT_SURVEYED,
        f"{_PREFIX}D: docs targets taken over from an earlier survey: setup",
    ]


def test_with_nothing_to_survey_and_no_open_target_the_lists_commit_carries_the_tick(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[PlantedSection("task", (_LOGIN, _FAQ))])

    drive = run.docs_drive()

    _assert_ended_well(run, drive)
    assert drive.agents() == [_STATISTICS_WRITER]
    assert _docs_commits(drive) == [(_LISTED, (LIST, LEDGER))]
    assert [call for call in drive.calls if "docs-" in call or "R5d" in call] == [
        "--artifact docs-targets --flip R5d --push"
    ]
    listed = _commit_of(drive, _LISTED)
    assert (run.marks(f"{listed}~1")["R5d"], run.marks(listed)["R5d"]) == (" ", "x")
    (since,) = run.surveyed
    assert run.committed(LIST) == section_list(
        survey_section("task", since, _LOGIN, _FAQ),
        f"## Survey — user_review round 2\n- surveyed: {_commit_of(drive, _SCREENED)}\n"
        "- result: none\n- reason: no product-code changes\n",
    )
    assert _SKIPPED in drive.lines(_PREFIX)


# --- the round's own section already committed --------------------------------------------------


@pytest.mark.parametrize("by_terminal_session", [False, True], ids=["driver", "terminal-session"])
def test_a_committed_section_of_the_round_is_continued_at_its_first_open_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, by_terminal_session: bool
) -> None:
    run = ReviewDocsRun(
        tmp_path,
        monkeypatch,
        earlier=[PlantedSection("task", (_LOGIN, _FAQ, moved(SETUP)))],
        own=PlantedSection(
            ROUND_2, (("x", GUIDE), (" ", _USAGE), (" ", SETUP)), by_terminal_session
        ),
    )
    # The second is a change after the section's own survey, which no document of it is given.
    run.land({"docs/guide.md": _GUIDE_TEXT}, "write the guide")
    run.land({"src/c.py": "c = 1\n"}, "change src/c.py by hand")

    drive = run.docs_drive(
        writer=[_WRITE_USAGE, _WRITE_SETUP], reviewer=[reviews("usage"), reviews("setup")]
    )

    _assert_ended_well(run, drive)
    assert drive.agents() == [_WRITER, _REVIEWER, _WRITER, _REVIEWER, _STATISTICS_WRITER]
    assert drive.prompts(_WRITER)[0].startswith(
        "mode: update\nTarget: action: update, doc_slug: usage, output_path: docs/usage.md\n"
    )
    since, surveyed = run.surveyed
    assert _commands(drive) == [
        *[since_commands(since, surveyed)] * 2,
        *[whole_branch_commands(surveyed)] * 2,
    ]
    assert _docs_commits(drive) == [_USAGE_COMMIT, _SETUP_COMMIT, _TICK_COMMIT]
    own = survey_section(ROUND_2, surveyed, ("x", GUIDE), ("x", _USAGE), ("x", SETUP))
    assert run.committed(LIST) == section_list(
        survey_section("task", since, _LOGIN, _FAQ, moved(SETUP)),
        as_a_terminal_session_writes(own) if by_terminal_session else own,
    )
    assert run.committed("docs/guide.md") == _GUIDE_TEXT


def test_a_committed_section_with_every_target_closed_ticks_r5d_with_no_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(
        tmp_path,
        monkeypatch,
        earlier=[PlantedSection("task", (_LOGIN,))],
        own=PlantedSection(ROUND_2, (("x", GUIDE), _FAQ)),
    )
    run.land({"docs/guide.md": _GUIDE_TEXT}, "write the guide")

    drive = run.docs_drive()

    _assert_ended_well(run, drive)
    assert drive.agents() == [_STATISTICS_WRITER]
    assert _docs_commits(drive) == [_TICK_COMMIT]
    assert run.committed(LIST) == run.planted_list


# --- a list that cannot be read, and the docs phase off -----------------------------------------


def _broken(text: str, how: str) -> bytes:
    """`text` as no UTF-8 text, or with one section's `result` a value the format does not have."""
    if how == "not-utf-8":
        return _NOT_UTF_8
    run = {"task-section": "task", "own-section": ROUND_2}[how]
    before, heading, section = text.partition(f"## Survey — {run}\n")
    broken = section.replace("- result: targets\n", "- result: later\n", 1)
    assert broken != section
    return f"{before}{heading}{broken}".encode()


@pytest.mark.parametrize("broken", ["not-utf-8", "task-section", "own-section"])
def test_a_committed_list_that_cannot_be_read_ticks_r5d_and_the_round_ends_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, broken: str
) -> None:
    own = PlantedSection(ROUND_2, (("x", GUIDE), (" ", _USAGE)))
    run = ReviewDocsRun(
        tmp_path,
        monkeypatch,
        earlier=[_TASK],
        own=own if broken == "own-section" else None,
        checks=[_PASSES],
    )
    held = _broken(run.planted_list, broken)
    run.land({LIST: held, "src/b.py": "b = 1\n"}, "break the list")

    drive = run.docs_drive()

    _assert_ended_unread(run, drive, held)
    assert len(drive.lines(_PREFIX)) == 2


def test_the_docs_phase_off_with_r5d_open_asks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[_TASK], checks=[_PASSES])
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")
    run.switch_docs(False)

    drive = run.docs_drive()

    _assert_asked(run, drive, run.planted_list.encode())
    assert drive.landed() == _FIRST_LAUNCH
    assert drive.lines(_PREFIX) == _PHASE_OFF


@pytest.mark.parametrize("change", ["phase-off", "not-utf-8", "task-section", "own-section"])
def test_a_change_between_two_launches_closes_no_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[_TASK], checks=[_PASSES])
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")

    stopped = run.docs_drive(
        writer=[surveys(GUIDE_TARGET), _WRITE_GUIDE],
        reviewer=[reviews("guide")],
        stop_after=CommitCall("docs-document"),
    )

    assert stopped.answer == (3, "stopped: stop\n", ""), stopped.log
    assert stopped.agents() == [_WRITER, _WRITER, _REVIEWER]
    (since,) = run.surveyed
    listed = section_list(
        survey_section("task", since, _LOGIN, _FAQ, moved(SETUP)),
        survey_section(ROUND_2, _commit_of(stopped, _SCREENED), ("x", GUIDE), (" ", SETUP)),
    )
    assert run.committed(LIST) == listed
    (run.copy / STOP).unlink()

    held = listed.encode()
    if change == "phase-off":
        run.switch_docs(False)
    else:
        held = _broken(listed, change)
        run.land({LIST: held}, "break the list")

    drive = run.docs_drive()

    assert drive.lines(_PREFIX)[0] == _RECHECKED
    if change == "phase-off":
        _assert_asked(run, drive, held)
        assert drive.landed() == []
        assert drive.lines(_PREFIX)[1:] == _PHASE_OFF
    else:
        _assert_ended_unread(run, drive, held)
