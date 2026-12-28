"""The rule this file exists to enforce: a `devscene-run-driver --engine user_review` drive that
ends anywhere in a round's docs phase leaves `R5d` open on the branch, and the next launch finishes
the same work without parking.

Every resumed case is held to one end: the list's committed versions are the planted one, one that
adds the round's section and takes the earlier open target over, and one per document that closes
its target. Each document is in one `docs-document` commit, no half-written text is in any commit,
`R5d` is ticked once, no question was asked and the last answer is `next: done`. The survey runs
again only when its answer is neither committed nor on disk.
- STOP, the kill switch, PAUSE and a kill at each point of the phase are resumed in the same run
  copy, after the stall watchdog's reset and in a fresh checkout.
- The answer to the question a docs phase found off asks is consumed only by the launch that acts on
  it. PAUSE or STOP before that leaves it to the next launch, and a kill once the entry is skipped
  is followed by a launch that ends the round. None asks again. These cases hold to an end of their
  own.
- An overload and a session with no result on every attempt stop the drive with no target closed.
- While `R5d` is open, a half-written document, a modified list and a modified register do not park
  the launch, and a modified source file does. Once `R5d` is resolved a modified document parks it.
- A deadline too near for a dispatch stops the drive before the survey or a review, with no session
  started. A fresh checkout with the restored walk goes on from there.
- An `R5d` tick on disk alone is undone before any commit carries the ledger.

Each case runs `review_docs_drive_run.py`'s planted run, with one open target of the task run and a
survey that finds one more. Every expected list, commit and answer is a literal written from
`plugin/instructions/docs_phase_instructions.md` and the task plan's rules, never taken from the
output of the code under test; commit ids alone are read from git.

Deliberately not covered:
- Uninterrupted drives: `tests/test_user_review_docs_drive.py`. Refused commits and failed agents:
  `tests/test_user_review_docs_failures_drive.py`.
- A change of the configuration or of the committed list between two launches:
  `tests/test_user_review_docs_earlier_sections_drive.py`.
- A GitHub job's restore of anything but the walks and the progress record.
"""

import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final, Literal, TypeAlias

import pytest

from devscene_flow_host.host import engine_run
from devscene_flow_host.host.review_docs_run import run_review_docs_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from docs_drive_run import (
    GUIDE,
    GUIDE_TARGET,
    ROUND_2,
    SETUP,
    no_result,
    overloaded,
    section_list,
    survey_section,
    surveys,
    writes,
)
from fix_plan_drive_run import LEDGER, Cut
from review_docs_drive_run import (
    DOCS_REVIEWER,
    DOCS_WRITER,
    LIST,
    REGISTER,
    STOP,
    CommitCall,
    DocsDrive,
    Kill,
    PlantedSection,
    ReviewDocsRun,
    leaving,
    moved,
    review_file,
    reviews,
)
from review_statistics_drive_run import STATISTICS_WRITER
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_TREE_TITLE: Final = "# The working copy has modified files"
_PAUSE: Final = "state/PAUSE"
_DEADLINE: Final = "HARNESS_JOB_DEADLINE_EPOCH"
# Holds a call, which needs 60 seconds, and never a dispatch, which needs 960.
_SECONDS_LEFT: Final = 600

_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")
_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_HALF: Final = "half-written"
_HALF_GUIDE: Final = {"docs/guide.md": f"# Guide\n\n{_HALF}"}
_HALF_SETUP: Final = {"docs/setup.md": f"# Setup\n\n{_HALF}"}
_REGISTER_TEXT: Final = "- `login` on `feat_y` · a review could not be made · cause: none given\n"
_REGISTER_ADDED: Final = f"{_REGISTER_TEXT}- `setup` on `feat_x` · one more entry\n"

_SURVEYS: Final = surveys(GUIDE_TARGET)
_WRITE_GUIDE: Final = writes("docs/guide.md", _GUIDE_TEXT)
_WRITE_SETUP: Final = writes("docs/setup.md", _SETUP_TEXT)
_ONE_DOCUMENT: Final = [DOCS_WRITER, DOCS_REVIEWER]

_SCREENED: Final = "chore: Flow progress R0 for feat_x"
_LISTED: Final = "chore: Record docs targets for feat_x"
_TICKED: Final = "chore: Flow progress R5d for feat_x"
_LIST_COMMIT: Final = (_LISTED, (LIST,))
_GUIDE_COMMIT: Final = ("docs: new Guide", ("docs/guide.md", LIST, review_file("guide")))
_SETUP_COMMIT: Final = ("docs: update Setup", ("docs/setup.md", LIST, review_file("setup")))
_TICK_COMMIT: Final = (_TICKED, (LEDGER,))

_Restart: TypeAlias = Literal["same-copy", "reset", "fresh-checkout", "restored-walk"]
_in_every_copy: Final = pytest.mark.parametrize("restart", ["same-copy", "reset", "fresh-checkout"])
_undelivered: Final = pytest.mark.parametrize(
    "undelivered",
    [pytest.param(overloaded, id="overloaded"), pytest.param(no_result, id="no-result")],
)
_Undelivered: TypeAlias = Callable[[Mapping[str, str]], dict[str, object]]


# --- the list -----------------------------------------------------------------------------------


def _with_round(run: ReviewDocsRun, surveyed: str, guide: str, setup: str) -> str:
    """The list once the round's section landed, with the mark of each of its targets."""
    (since,) = run.surveyed
    return section_list(
        survey_section("task", since, _LOGIN, moved(SETUP)),
        survey_section(ROUND_2, surveyed, (guide, GUIDE), (setup, SETUP)),
    )


def _versions(run: ReviewDocsRun) -> list[str]:
    """The list in every commit that changed it, oldest first."""
    ids = git(run.copy, "log", "--reverse", "--format=%H", "--", LIST).split()
    return [run.committed(LIST, each) for each in ids]


def _survey_is_held(run: ReviewDocsRun) -> bool:
    """Whether the survey's answer is committed or on disk."""
    texts = (run.committed(LIST), run.read(LIST))
    return any(
        "- result: targets\n" in text.partition(f"## Survey — {ROUND_2}\n")[2] for text in texts
    )


# --- the run ------------------------------------------------------------------------------------


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, gates_open: bool = False
) -> ReviewDocsRun:
    run = ReviewDocsRun(
        tmp_path,
        monkeypatch,
        gates_open=gates_open,
        earlier=[PlantedSection("task", (_LOGIN, (" ", SETUP)))],
    )
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")
    return run


def _restart(run: ReviewDocsRun, restart: _Restart, *, r5d: str = " ") -> None:
    """`r5d` is the mark the ended drive left at `HEAD`."""
    assert run.marks("HEAD")["R5d"] == r5d
    # A fresh checkout removes the questions too.
    assert run.questions() == []
    if restart == "reset":
        run.reset_copy()
    elif restart != "same-copy":
        run.fresh_checkout(keep_walk=restart == "restored-walk")
        assert run.modified() == []


def _survey_sessions(drive: DocsDrive) -> int:
    return sum(prompt.startswith("mode: survey\n") for prompt in drive.prompts(DOCS_WRITER))


def _commit_of(drive: DocsDrive, subject: str) -> str:
    (sha,) = [landed.sha for landed in drive.commits if landed.subject == subject]
    return sha


def _finish(
    run: ReviewDocsRun,
    *ended: DocsDrive,
    sessions: Sequence[str],
    writer: Sequence[Mapping[str, object]] = (),
    reviewer: Sequence[Mapping[str, object]] = (),
    surveyed: str | None = None,
    guide: tuple[str, tuple[str, ...]] = _GUIDE_COMMIT,
    setup: tuple[str, tuple[str, ...]] = _SETUP_COMMIT,
) -> DocsDrive:
    """Drives to the end that every case shares. `ended` are the drives before this one, `sessions`
    this drive's docs sessions, and `surveyed` the commit of the survey, the one the list landed on
    when not given."""
    held = _survey_is_held(run)

    drive = run.docs_drive(writer=writer, reviewer=reviewer)

    assert drive.answer == _NEXT_DONE, drive.log
    assert drive.agents() == [*sessions, STATISTICS_WRITER]
    assert _survey_sessions(drive) == (0 if held else 1)
    assert run.questions() == []
    assert run.modified() == []
    marks = run.marks("HEAD")
    assert [marks[entry] for entry in ("R5d", "R5s", "R5o", "R5c", "R5")] == ["x"] * 5

    commits = [landed for each in (*ended, drive) for landed in each.commits]
    docs = [
        landed
        for landed in commits
        if landed.subject == _TICKED
        or any(path == LIST or path.startswith("docs/") for path in landed.files)
    ]
    assert [(landed.subject, landed.files) for landed in docs] == [
        _LIST_COMMIT,
        guide,
        setup,
        _TICK_COMMIT,
    ]
    listed, *_, tick = (landed.sha for landed in docs)
    assert (run.marks(f"{tick}~1")["R5d"], run.marks(tick)["R5d"]) == (" ", "x")
    if surveyed is None:
        surveyed = git(run.copy, "rev-parse", f"{listed}~1").strip()
    assert _versions(run) == [
        run.planted_list,
        _with_round(run, surveyed, " ", " "),
        _with_round(run, surveyed, "x", " "),
        _with_round(run, surveyed, "x", "x"),
    ]
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    assert run.committed("docs/setup.md") == _SETUP_TEXT
    assert git(run.copy, "log", "--all", "--format=%s", f"-S{_HALF}") == ""
    return drive


# --- a drive ended at each point ----------------------------------------------------------------


@_in_every_copy
@pytest.mark.parametrize(
    ("signal", "stopped"),
    [
        pytest.param("copy/state/STOP", "stop", id="stop"),
        pytest.param("main/state/AUTONOMOUS_STOP", "kill-switch", id="kill-switch"),
    ],
)
def test_a_stop_during_the_survey(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    signal: str,
    stopped: str,
    restart: _Restart,
) -> None:
    run = _run(tmp_path, monkeypatch)
    raised = tmp_path / signal

    ended = run.docs_drive(writer=[leaving(_SURVEYS, {str(raised): ""})])

    assert ended.answer == (3, f"stopped: {stopped}\n", ""), ended.log
    assert ended.agents() == [DOCS_WRITER]
    assert _versions(run) == [run.planted_list]
    surveyed = _commit_of(ended, _SCREENED)
    assert run.read(LIST) == _with_round(run, surveyed, " ", " ")
    raised.unlink()
    _restart(run, restart)

    # The answer is on disk, uncommitted: both a reset and a fresh checkout take it away.
    kept = restart == "same-copy"
    _finish(
        run,
        ended,
        sessions=[*([] if kept else [DOCS_WRITER]), *_ONE_DOCUMENT * 2],
        writer=[*([] if kept else [_SURVEYS]), _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
        surveyed=surveyed if kept else None,
    )


@_in_every_copy
def test_a_kill_right_after_the_lists_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.killed_docs_drive(Kill("docs-targets", landed=True), writer=[_SURVEYS])

    assert ended.agents() == [DOCS_WRITER]
    assert ended.landed()[-1] == _LIST_COMMIT
    _restart(run, restart)

    _finish(
        run,
        ended,
        sessions=_ONE_DOCUMENT * 2,
        writer=[_WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )


@_in_every_copy
def test_a_stop_between_two_documents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.docs_drive(
        writer=[_SURVEYS, _WRITE_GUIDE],
        reviewer=[reviews("guide")],
        stop_after=CommitCall("docs-document"),
    )

    assert ended.answer == (3, "stopped: stop\n", ""), ended.log
    assert ended.agents() == [DOCS_WRITER, *_ONE_DOCUMENT]
    run.remove(STOP)
    _restart(run, restart)

    _finish(
        run,
        ended,
        sessions=_ONE_DOCUMENT,
        writer=[_WRITE_SETUP],
        reviewer=[reviews("setup")],
    )


def _paused_before_a_review(run: ReviewDocsRun) -> DocsDrive:
    """The setup document is on disk, written and not yet reviewed."""
    ended = run.docs_drive(
        writer=[_SURVEYS, _WRITE_GUIDE, leaving(_WRITE_SETUP, {_PAUSE: ""})],
        reviewer=[reviews("guide")],
    )
    assert ended.answer == (3, "stopped: pause\n", ""), ended.log
    assert ended.agents() == [DOCS_WRITER, *_ONE_DOCUMENT, DOCS_WRITER]
    assert run.read("docs/setup.md") == _SETUP_TEXT
    run.remove(_PAUSE)
    return ended


# With the walk restored the progress record still says `written`, over a document that is gone.
@pytest.mark.parametrize("restart", ["same-copy", "reset", "fresh-checkout", "restored-walk"])
def test_a_pause_before_a_review(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)
    ended = _paused_before_a_review(run)
    _restart(run, restart)

    kept = restart == "same-copy"
    _finish(
        run,
        ended,
        sessions=[DOCS_REVIEWER] if kept else _ONE_DOCUMENT,
        writer=[] if kept else [_WRITE_SETUP],
        reviewer=[reviews("setup")],
    )


# The guide is a new document, which a reset leaves on disk; the setup document is an update.
@_in_every_copy
@pytest.mark.parametrize("document", ["new", "update"])
def test_a_kill_while_a_writer_has_a_document_half_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, document: str, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)
    new = document == "new"
    half = _HALF_GUIDE if new else _HALF_SETUP

    ended = run.killed_docs_drive(
        # The first `docs-writer` session is the survey's.
        Cut(DOCS_WRITER, call=2 if new else 3, leaving=half),
        writer=[_SURVEYS, _WRITE_GUIDE],
        reviewer=[reviews("guide")],
    )

    assert ended.agents() == [DOCS_WRITER, *([] if new else _ONE_DOCUMENT)]
    ((path, text),) = half.items()
    assert run.read(path) == text
    _restart(run, restart)

    _finish(
        run,
        ended,
        sessions=_ONE_DOCUMENT * (2 if new else 1),
        writer=[*([_WRITE_GUIDE] if new else []), _WRITE_SETUP],
        reviewer=[*([reviews("guide")] if new else []), reviews("setup")],
    )


@_in_every_copy
def test_a_kill_inside_a_documents_commit_before_it_landed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.killed_docs_drive(
        Kill("docs-document", nth=2),
        writer=[_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )

    assert ended.agents() == [DOCS_WRITER, *_ONE_DOCUMENT * 2]
    assert ended.landed()[-1] == _GUIDE_COMMIT
    assert "- [x] `setup`" in run.read(LIST)
    _restart(run, restart)

    # A reset leaves the first review's untracked file, so the second takes the next index.
    n = 1 if restart == "reset" else 0
    subject, files = _SETUP_COMMIT
    kept = restart == "same-copy"
    _finish(
        run,
        ended,
        sessions=[] if kept else _ONE_DOCUMENT,
        writer=[] if kept else [_WRITE_SETUP],
        reviewer=[] if kept else [reviews("setup", n)],
        setup=(subject, (*files, *([review_file("setup", 1)] if n else []))),
    )


@_in_every_copy
def test_a_kill_inside_a_documents_commit_after_it_landed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.killed_docs_drive(
        Kill("docs-document", landed=True),
        writer=[_SURVEYS, _WRITE_GUIDE],
        reviewer=[reviews("guide")],
    )

    assert ended.agents() == [DOCS_WRITER, *_ONE_DOCUMENT]
    assert ended.landed()[-1] == _GUIDE_COMMIT
    _restart(run, restart)

    _finish(
        run,
        ended,
        sessions=_ONE_DOCUMENT,
        writer=[_WRITE_SETUP],
        reviewer=[reviews("setup")],
    )


@_in_every_copy
@pytest.mark.parametrize("landed", [False, True], ids=["before-it-landed", "after-it-landed"])
def test_a_kill_inside_the_commit_that_ticks_r5d(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool, restart: _Restart
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.killed_docs_drive(
        Kill("ledger-flip R5d", landed=landed),
        writer=[_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )

    assert ended.agents() == [DOCS_WRITER, *_ONE_DOCUMENT * 2]
    assert ended.landed()[-1] == (_TICK_COMMIT if landed else _SETUP_COMMIT)
    assert run.read(LEDGER).count("- [x] R5d.") == 1
    _restart(run, restart, r5d="x" if landed else " ")

    _finish(run, ended, sessions=[])


# --- the answered question about the docs phase --------------------------------------------------


def _answered(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, on: bool) -> ReviewDocsRun:
    """The round parked on its docs phase off, and is answered with the phase as `on` says."""
    run = _run(tmp_path, monkeypatch)
    run.switch_docs(False)
    parked = run.docs_drive()
    assert parked.answer == _PARKED, parked.log
    assert run.questions() == ["question_1.md"]
    if on:
        run.switch_docs(True)
    run.answer(1, "Done.\n")
    return run


def _halted_at_the_docs_row(
    run: ReviewDocsRun, monkeypatch: pytest.MonkeyPatch, signal: str
) -> DocsDrive:
    """`signal` is written once the setup row has passed, so it halts the docs row's first call."""

    async def signalled(
        request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None
    ) -> RowOutcome:
        run.write(signal, "")
        return await run_review_docs_row(
            request, worked_in_this_drive=worked_in_this_drive, round_number=round_number
        )

    with monkeypatch.context() as patched:
        patched.setattr(engine_run, "run_review_docs_row", signalled)
        return run.docs_drive()


def _finish_answered(run: ReviewDocsRun, *, on: bool, consumed: str) -> None:
    drive = run.docs_drive(
        writer=[_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP] if on else [],
        reviewer=[reviews("guide"), reviews("setup")] if on else [],
    )

    assert drive.answer == (0, f"{consumed}\nnext: done\n", ""), drive.log
    documents = [DOCS_WRITER, *_ONE_DOCUMENT * 2] if on else []
    assert drive.agents() == [*documents, STATISTICS_WRITER]
    assert run.questions() == ["question_1.md"]
    assert run.modified() == []
    assert run.marks("HEAD")["R5d"] == ("x" if on else "-")
    assert git(run.copy, "log", "--format=%s").splitlines().count(_TICKED) == 1
    if on:
        assert run.committed("docs/guide.md") == _GUIDE_TEXT
    else:
        assert run.committed(LIST) == run.planted_list


@pytest.mark.parametrize("on", [True, False], ids=["with-documents", "without"])
@pytest.mark.parametrize(("signal", "stopped"), [(_PAUSE, "pause"), (STOP, "stop")])
def test_a_halt_before_the_answer_is_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, signal: str, stopped: str, on: bool
) -> None:
    run = _answered(tmp_path, monkeypatch, on=on)

    halted = _halted_at_the_docs_row(run, monkeypatch, signal)

    # No `consumed:` line: the pair stays for the next launch.
    assert halted.answer == (3, f"stopped: {stopped}\n", ""), halted.log
    assert halted.agents() == []
    assert run.marks("HEAD")["R5d"] == " "
    run.remove(signal)

    # With the phase on, the documents need no answer, so the pair is not consumed.
    _finish_answered(run, on=on, consumed="consumed:" if on else "consumed: 1")


def test_a_kill_right_after_the_commit_that_skips_r5d(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _answered(tmp_path, monkeypatch, on=False)

    ended = run.killed_docs_drive(Kill("ledger-flip R5d", landed=True))

    assert ended.agents() == []
    assert run.marks("HEAD")["R5d"] == "-"

    _finish_answered(run, on=False, consumed="consumed: 1")


# --- an answer that is never delivered ----------------------------------------------------------


@_undelivered
def test_a_survey_undelivered_on_every_attempt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, undelivered: _Undelivered
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.docs_drive(writer=[undelivered({})] * 3)

    assert ended.answer == (3, "stopped: undelivered\n", ""), ended.log
    assert ended.agents() == [DOCS_WRITER] * 3
    assert run.read(LIST) == run.committed(LIST) == run.planted_list
    _restart(run, "same-copy")

    _finish(
        run,
        ended,
        sessions=[DOCS_WRITER, *_ONE_DOCUMENT * 2],
        writer=[_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )


@_undelivered
def test_a_document_undelivered_on_every_attempt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, undelivered: _Undelivered
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = run.docs_drive(writer=[_SURVEYS, *[undelivered({**_HALF_GUIDE, **_HALF_SETUP})] * 3])

    assert ended.answer == (3, "stopped: undelivered\n", ""), ended.log
    assert ended.agents() == [DOCS_WRITER] * 4
    listed = _with_round(run, _commit_of(ended, _SCREENED), " ", " ")
    assert run.read(LIST) == run.committed(LIST) == listed
    _restart(run, "same-copy")

    _finish(
        run,
        ended,
        sessions=_ONE_DOCUMENT * 2,
        writer=[_WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )


# --- what the launch finds modified -------------------------------------------------------------


@pytest.mark.parametrize("modified", ["document", "list", "register"])
def test_a_file_of_the_docs_step_left_modified_does_not_park_while_r5d_is_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, modified: str
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.land({REGISTER: _REGISTER_TEXT}, "plant the register")
    path, text = {
        "document": ("docs/setup.md", _HALF_SETUP["docs/setup.md"]),
        "list": (LIST, f"{run.planted_list}\n## Survey — {ROUND_2}\n- surveyed: {_HALF}\n"),
        "register": (REGISTER, _REGISTER_ADDED),
    }[modified]
    run.write(path, text)
    assert run.modified() == [f" M {path}"]

    # The register's new entry cannot be told from the step's own: the first document's commit
    # carries it.
    subject, files = _GUIDE_COMMIT
    carried = (REGISTER,) if modified == "register" else ()
    _finish(
        run,
        sessions=[DOCS_WRITER, *_ONE_DOCUMENT * 2],
        writer=[_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
        guide=(subject, tuple(sorted((*files, *carried)))),
    )
    assert run.committed(REGISTER) == (_REGISTER_ADDED if carried else _REGISTER_TEXT)


def _assert_parked_on(run: ReviewDocsRun, path: str, text: str) -> list[str]:
    """The lines of the one question, which names `path`."""
    parked = run.docs_drive()
    assert parked.answer == _PARKED, parked.log
    assert parked.agents() == []
    assert run.questions() == ["question_1.md"]
    question = run.question(1).splitlines()
    assert question[0] == _TREE_TITLE
    assert path in question
    assert run.read(path) == text
    assert _versions(run) == [run.planted_list]
    return question


def test_a_modified_document_parks_the_launch_once_r5d_is_resolved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.tick("R5d")
    ((path, text),) = _HALF_SETUP.items()
    run.write(path, text)

    _assert_parked_on(run, path, text)


def test_a_modified_source_file_parks_the_launch_while_r5d_is_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    ((document, half),) = _HALF_SETUP.items()
    run.write(document, half)
    run.write("src/b.py", "b = 2\n")

    question = _assert_parked_on(run, "src/b.py", "b = 2\n")

    assert document not in question
    assert run.marks("HEAD")["R5d"] == " "


# --- a GitHub job's time ------------------------------------------------------------------------


def _drive_short_of_a_dispatch(run: ReviewDocsRun, monkeypatch: pytest.MonkeyPatch) -> DocsDrive:
    monkeypatch.setenv(_DEADLINE, str(int(time.time()) + _SECONDS_LEFT))
    stopped = run.docs_drive()
    monkeypatch.delenv(_DEADLINE)
    assert stopped.answer == (3, "stopped: budget\n", ""), stopped.log
    assert stopped.agents() == []
    return stopped


def test_a_deadline_too_near_for_the_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, gates_open=True)

    stopped = _drive_short_of_a_dispatch(run, monkeypatch)

    assert run.marks("HEAD")["RG"] == "x"
    assert run.read(LIST) == run.committed(LIST) == run.planted_list
    _restart(run, "restored-walk")

    _finish(
        run,
        stopped,
        sessions=[DOCS_WRITER, *_ONE_DOCUMENT * 2],
        writer=[_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )


def test_a_deadline_too_near_for_a_review(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run = _run(tmp_path, monkeypatch)
    paused = _paused_before_a_review(run)

    stopped = _drive_short_of_a_dispatch(run, monkeypatch)

    assert run.read("docs/setup.md") == _SETUP_TEXT
    assert run.read(LIST) == run.committed(LIST)
    _restart(run, "restored-walk")

    # The document was not committed, so the new checkout does not hold it.
    _finish(
        run,
        paused,
        stopped,
        sessions=_ONE_DOCUMENT,
        writer=[_WRITE_SETUP],
        reviewer=[reviews("setup")],
    )


# --- a tick on disk alone -----------------------------------------------------------------------


def _tick_on_disk(run: ReviewDocsRun) -> None:
    ledger = run.read(LEDGER)
    assert ledger.count("- [ ] R5d.") == 1
    run.write(LEDGER, ledger.replace("- [ ] R5d.", "- [x] R5d."))


def test_a_tick_on_disk_beside_an_uncommitted_list_of_targets_is_undone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    surveyed = git(run.copy, "rev-parse", "HEAD").strip()
    run.write(LIST, _with_round(run, surveyed, " ", " "))
    _tick_on_disk(run)

    drive = _finish(
        run,
        sessions=_ONE_DOCUMENT * 2,
        writer=[_WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
        surveyed=surveyed,
    )

    screened = _commit_of(drive, _SCREENED)
    assert drive.landed()[0] == (_SCREENED, (LEDGER,))
    assert run.marks(screened)["R5d"] == " "


def test_a_tick_on_disk_beside_an_uncommitted_empty_survey_lands_with_the_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[PlantedSection("task", (_LOGIN,))])
    surveyed = git(run.copy, "rev-parse", "HEAD").strip()
    listed = (
        f"{run.planted_list}\n## Survey — {ROUND_2}\n- surveyed: {surveyed}\n"
        "- result: none\n- reason: no product-code changes\n"
    )
    run.write(LIST, listed)
    _tick_on_disk(run)

    drive = run.docs_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    assert drive.agents() == [STATISTICS_WRITER]
    assert run.questions() == []
    assert run.modified() == []
    assert drive.landed()[:2] == [(_SCREENED, (LEDGER,)), (_LISTED, (LIST, LEDGER))]
    screened, land = (landed.sha for landed in drive.commits[:2])
    assert (run.marks(screened)["R5d"], run.marks(land)["R5d"]) == (" ", "x")
    assert _versions(run) == [run.planted_list, listed]
