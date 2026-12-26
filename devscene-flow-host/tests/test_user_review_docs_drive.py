"""The rule this file exists to enforce: one `devscene-run-driver --engine user_review` drive
takes a round with `phases.docs` on from its gates to its end, and answers `next: done`.
- The round is surveyed once and its section lands after the earlier runs' sections. Each document
  is written, reviewed and committed once with its tick, the index last, and `R5d` is ticked in a
  commit of the ledger alone. The statistics, the observations, the digest, the run summary and the
  end-of-run check follow.
- With no earlier section the survey, and every document, gets the whole branch.
- With `phases.docs` off and `R5d` `[-]` the round ends `done` with no docs session and no list.
- With `phases.docs` off and `R5d` open, or a survey agent that reports it off, the round parks with
  one question and runs no check. Its answer takes the next drive to `next: done`, that check
  applied: with the documents when the phase is on, and with `R5d` `[-]` and no docs session when it
  is off.
- A finished round leaves no tracked file modified, so a second launch does nothing and does not
  park.

Each case runs `review_docs_drive_run.py`'s planted run. Every expected list, command, line and
commit is a literal written from `plugin/instructions/docs_phase_instructions.md` and
`host/ledger_templates/user_review.md`, never taken from the output of the code under test; commit
ids alone are read from git.

Deliberately not covered:
- Earlier sections with open targets, and a committed list that cannot be read.
- A docs step that fails, and a drive that is interrupted.
- What the later closing entries write: each row's own drive suite.
"""

from pathlib import Path
from typing import Final

import pytest

from docs_drive_run import (
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    ROUND_2,
    SETUP,
    SETUP_TARGET,
    phase_off_question,
    survey_section,
    surveys,
    writes,
)
from fix_plan_drive_run import LEDGER, Commit
from observed_run import PlantedCheck
from review_complete_drive_run import SUMMARY
from review_digest_drive_run import DIGEST
from review_docs_drive_run import (
    LIST,
    DocsDrive,
    PlantedSection,
    ReviewDocsRun,
    review_file,
    reviews,
    since_commands,
    whole_branch_commands,
)
from review_observations_drive_run import OBSERVATIONS
from review_statistics_drive_run import STATISTICS

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_WRITER: Final = "docs-writer"
_REVIEWER: Final = "docs-reviewer"
_STATISTICS_WRITER: Final = "statistics-plan-writer"

_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_INDEX_TEXT: Final = "# Index\n\n- guide\n- setup\n- usage\n"
_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")
_FAQ: Final = (
    "-",
    "`faq` · update · docs/faq.md\n"
    "  - reason: a question was answered\n"
    "  - hints:\n"
    "  - cause: nothing to correct\n",
)
_TASK_RUN: Final = PlantedSection("task", (_LOGIN, _FAQ))

_SCREENED: Final = "chore: Flow progress R0 for feat_x"
_GATES_TICK: Final = "chore: Flow progress RG for feat_x"
_LISTED: Final = "chore: Record docs targets for feat_x"
_DOCS_TICK: Final = "chore: Flow progress R5d for feat_x"
_CLOSING: Final = [
    ("chore: Update branch statistics for feat_x", (STATISTICS, LEDGER)),
    ("chore: Log improvement observations for feat_x", (LEDGER, OBSERVATIONS)),
    ("chore: Record clarification digest for feat_x", (DIGEST, LEDGER)),
    ("chore: Add run summary for feat_x", (LEDGER, SUMMARY)),
]
_LIST_CALL: Final = "--artifact docs-targets --push"
_TICK_CALL: Final = "--artifact ledger-flip --entry R5d --push"

_PREFIX: Final = "[rounddocs-drive] "
_PASSES: Final = PlantedCheck("words", "exit 0\n", "exit 1\n")
_RAN_CHECK: Final = "[checks-drive] words: running the check bin/words-check.sh"
_FINDS_OFF: Final = {"return": {"outcome": "phase_disabled", "reason": "phases.docs is false"}}


def _document_call(slug: str, path: str) -> str:
    return (
        f"--artifact docs-document --path {path} "
        "--path state/docs_catalog/needs_review.md "
        f"--path state/docs_catalog/reviews/{slug} --push"
    )


def _session_lines(node: str, agent: str, slug: str, path: str) -> list[str]:
    return [
        f"{_PREFIX}[D · docs {node} · iter 0] → {agent}",
        f"{_PREFIX}D: docs target {slug}: {path}",
    ]


def _only(drive: DocsDrive, subject: str) -> Commit:
    (landed,) = [landed for landed in drive.commits if landed.subject == subject]
    return landed


def _git_lines(prompt: str) -> tuple[str, ...]:
    return tuple(line for line in prompt.splitlines() if line.startswith("git "))


def _assert_ended_well(run: ReviewDocsRun, drive: DocsDrive) -> None:
    assert drive.answer == _NEXT_DONE, drive.log
    marks = run.marks("HEAD")
    assert {entry: mark for entry, mark in marks.items() if mark not in ("x", "-")} == {}
    assert run.modified() == []


def _finished_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[ReviewDocsRun, DocsDrive]:
    """A round after a task run's survey, driven once from its gates to its end."""
    run = ReviewDocsRun(
        tmp_path, monkeypatch, gates_open=True, index=True, earlier=[_TASK_RUN], checks=[_PASSES]
    )
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")
    run.clarify({"question_3.md": "Which layer?\n", "answer_3.md": "The app.\n"})
    drive = run.docs_drive(
        writer=[
            surveys(GUIDE_TARGET, SETUP_TARGET),
            writes("docs/guide.md", _GUIDE_TEXT),
            writes("docs/setup.md", _SETUP_TEXT),
            writes("docs/INDEX.md", _INDEX_TEXT),
        ],
        reviewer=[reviews("guide"), reviews("setup")],
    )
    return run, drive


def test_one_drive_takes_a_round_from_its_gates_to_done_with_every_document_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, drive = _finished_round(tmp_path, monkeypatch)

    _assert_ended_well(run, drive)
    # The planted pair alone, which was answered before the drive.
    assert run.questions() == ["question_3.md"]
    assert drive.agents() == [
        _WRITER,
        _WRITER,
        _REVIEWER,
        _WRITER,
        _REVIEWER,
        _WRITER,
        _STATISTICS_WRITER,
    ]
    assert drive.landed() == [
        # One commit per file the setup row screens: round 1's review, then the planted answer.
        (_SCREENED, (LEDGER,)),
        (_SCREENED, (LEDGER,)),
        (_GATES_TICK, (LEDGER,)),
        (_LISTED, (LIST,)),
        ("docs: new Guide", ("docs/guide.md", LIST, review_file("guide"))),
        ("docs: update Setup", ("docs/setup.md", LIST, review_file("setup"))),
        ("docs: update Index", ("docs/INDEX.md", LIST)),
        (_DOCS_TICK, (LEDGER,)),
        *_CLOSING,
    ]
    guide_call = _document_call("guide", "docs/guide.md")
    setup_call = _document_call("setup", "docs/setup.md")
    index_call = _document_call("index", "docs/INDEX.md")
    assert [call for call in drive.calls if "docs-" in call or "R5d" in call] == [
        _LIST_CALL,
        guide_call,
        setup_call,
        index_call,
        _TICK_CALL,
    ]

    surveyed = _only(drive, _GATES_TICK).sha
    listed = _only(drive, _LISTED).sha
    guide = _only(drive, "docs: new Guide").sha
    setup = _only(drive, "docs: update Setup").sha
    index = _only(drive, "docs: update Index").sha
    tick = _only(drive, _DOCS_TICK).sha

    def with_round(*entries: tuple[str, str]) -> str:
        return f"{run.planted_list}\n{survey_section(ROUND_2, surveyed, *entries)}"

    assert run.committed(LIST, listed) == with_round((" ", GUIDE), (" ", SETUP))
    assert run.committed(LIST, guide) == with_round(("x", GUIDE), (" ", SETUP))
    assert run.committed(LIST, setup) == with_round(("x", GUIDE), ("x", SETUP))
    assert run.committed(LIST) == with_round(("x", GUIDE), ("x", SETUP), ("x", INDEX))
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    assert run.committed("docs/setup.md") == _SETUP_TEXT
    assert run.committed("docs/INDEX.md") == _INDEX_TEXT
    assert (run.marks(index)["R5d"], run.marks(tick)["R5d"]) == (" ", "x")
    assert run.marks(tick)["R5s"] == " "

    prompts = drive.prompts(_WRITER, _REVIEWER)
    (since,) = run.surveyed
    assert prompts[0].startswith("mode: survey\n")
    assert [_git_lines(prompt) for prompt in prompts] == [since_commands(since, surveyed)] * 6
    assert drive.lines(_PREFIX) == [
        f"{_PREFIX}[D · docs survey · iter 0] → docs-writer",
        f"{_PREFIX}D: docs target list committed: {listed} {_LISTED}",
        *_session_lines("write", _WRITER, "guide", "docs/guide.md"),
        *_session_lines("review", _REVIEWER, "guide", "docs/guide.md"),
        f"{_PREFIX}D: docs target guide committed: {guide} docs: new Guide",
        *_session_lines("write", _WRITER, "setup", "docs/setup.md"),
        *_session_lines("review", _REVIEWER, "setup", "docs/setup.md"),
        f"{_PREFIX}D: docs target setup committed: {setup} docs: update Setup",
        *_session_lines("index", _WRITER, "index", "docs/INDEX.md"),
        f"{_PREFIX}D: docs target index committed: {index} docs: update Index",
        f"{_PREFIX}D: docs phase: 3 written, 0 skipped, 0 open",
        f"{_PREFIX}D: ledger entry R5d ticked: {tick} {_DOCS_TICK}",
    ]
    assert drive.lines("[checks-drive] ") == [_RAN_CHECK]


def test_with_no_earlier_section_the_whole_branch_is_surveyed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch)
    assert run.planted_list == ""

    drive = run.docs_drive(
        writer=[surveys(GUIDE_TARGET), writes("docs/guide.md", _GUIDE_TEXT)],
        reviewer=[reviews("guide")],
    )

    _assert_ended_well(run, drive)
    assert run.questions() == []
    assert drive.agents() == [_WRITER, _WRITER, _REVIEWER, _STATISTICS_WRITER]
    surveyed = _only(drive, _SCREENED).sha
    prompts = drive.prompts(_WRITER, _REVIEWER)
    assert [_git_lines(prompt) for prompt in prompts] == [whole_branch_commands(surveyed)] * 3
    assert run.committed(LIST) == (
        "# Documentation targets — feat_x\n\n"
        "## Survey — user_review round 2\n"
        f"- surveyed: {surveyed}\n"
        "- result: targets\n"
        "- [x] `guide` · new · docs/guide.md\n"
        "  - reason: a new command\n"
        "  - hints: src/a.py\n"
    )


def test_with_the_docs_phase_off_the_round_ends_done_with_no_docs_session_and_no_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, docs=False)

    drive = run.docs_drive()

    _assert_ended_well(run, drive)
    assert run.questions() == []
    assert run.marks("HEAD")["R5d"] == "-"
    assert drive.agents() == [_STATISTICS_WRITER]
    assert [call for call in drive.calls if "docs-" in call or "R5d" in call] == []
    assert drive.lines(_PREFIX) == []
    assert not (run.copy / LIST).exists()


@pytest.mark.parametrize("on", [True, False], ids=["with-documents", "without"])
@pytest.mark.parametrize("by_agent", [False, True], ids=["found-by-the-check", "by-the-agent"])
def test_a_phase_found_off_asks_and_its_answer_takes_the_round_to_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, by_agent: bool, on: bool
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, checks=[_PASSES])
    if not by_agent:
        run.switch_docs(False)

    parked = run.docs_drive(writer=[_FINDS_OFF] if by_agent else [])

    assert parked.answer == (3, "stopped: park\n", ""), parked.log
    assert parked.agents() == ([_WRITER] if by_agent else [])
    assert run.questions() == ["question_1.md"]
    question = run.question(1)
    live = "true" if by_agent else "false"
    assert question == phase_off_question("user_review_docs_survey", "R5d", live=live)
    assert str(tmp_path) not in question
    assert run.marks("HEAD")["R5d"] == " "
    assert parked.lines("[checks-drive] ") == []

    if on != by_agent:
        run.switch_docs(on)
    run.answer(1, "Done.\n")
    drive = run.docs_drive(
        writer=[surveys(GUIDE_TARGET), writes("docs/guide.md", _GUIDE_TEXT)] if on else [],
        reviewer=[reviews("guide")] if on else [],
    )

    assert drive.answer == (0, "consumed: 1\nnext: done\n", ""), drive.log
    marks = run.marks("HEAD")
    assert {entry: mark for entry, mark in marks.items() if mark not in ("x", "-")} == {}
    assert run.modified() == []
    assert run.questions() == ["question_1.md"]
    assert marks["R5d"] == ("x" if on else "-")
    documents = [_WRITER, _WRITER, _REVIEWER] if on else []
    assert drive.agents() == [*documents, _STATISTICS_WRITER]
    assert drive.lines("[checks-drive] ") == [_RAN_CHECK]
    if on:
        assert run.committed("docs/guide.md") == _GUIDE_TEXT
        return
    tick = _only(drive, _DOCS_TICK)
    assert tick.files == (LEDGER,)
    assert drive.lines(_PREFIX) == [
        f"{_PREFIX}D: ledger entry R5d skipped: {tick.sha} {_DOCS_TICK}"
    ]
    assert not (run.copy / LIST).exists()


def test_a_second_launch_after_the_finished_round_runs_no_session_and_does_not_park(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, first = _finished_round(tmp_path, monkeypatch)
    _assert_ended_well(run, first)
    finished = run.committed(LIST)

    second = run.docs_drive()

    _assert_ended_well(run, second)
    assert second.agents() == []
    assert [call for call in second.calls if "docs-" in call or "R5d" in call] == []
    assert run.committed(LIST) == finished
    assert run.questions() == ["question_3.md"]
