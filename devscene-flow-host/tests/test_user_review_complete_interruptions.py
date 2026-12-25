"""The rule this file exists to enforce: however a `devscene-run-driver --engine user_review` drive
is interrupted around a round's completion, `R5` is never ticked without the round's section, no
later drive parks on what was left, and no section is written twice. This holds in the same run copy
and in a job's fresh checkout of the branch.

- STOP or the kill switch raised while `write` runs stops the drive before `commit`; the next drive
  narrates the re-run line and commits the section once with `R5` ticked in that commit.
- A drive killed inside the commit leaves the section and an `R5` tick on disk, staged or not, its
  walk saved or lost: the next drive reopens the tick and commits both in one commit. A section a
  terminal session left uncommitted is committed as it was left.
- A PAUSE raised by the digest commit, a deadline short of a call once it lands, and an undelivered
  statistics writer each stop the drive before the step. The same deadline does not stop the `check`
  of a completion row that is its drive's first; it stops the `write` after it.
- A drive lost right after the summary commit leaves nothing to write and no second commit.
- A completion park whose answered pair the watcher archived unused is checked again: the round
  finishes when its cause is gone, and parks with a new question when it stands.

Each case runs `review_complete_drive_run.py`'s planted run. Every expected answer, log line,
subject and file text is a literal written from the task plan, `host/review_complete_run.py`,
`host/run_complete_step.py` and `host/time_budget.py`, never taken from the output of the code under
test; a short sha is read back from the planted repository.

Deliberately not covered:
- A real job's checkout and its state restore: the fresh checkout is the run copy with the summary
  returned to `HEAD`, or removed where `HEAD` holds none, the saved walk kept.
- The watcher itself: the case moves the answered pair to `answered/` as it does.
- Uninterrupted drives, and failed checks, writes and commits:
  `tests/test_user_review_complete_drive.py`.
"""

import json
import shlex
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Final

import pytest

from devscene_flow_host.commands import run_driver
from devscene_flow_host.host import run_complete_step
from devscene_flow_host.host.summary_script import write_summary
from fix_plan_drive_run import LEDGER, PAIRS, Commit
from review_complete_drive_run import (
    PLANTED_SUMMARY,
    SUMMARY,
    CompleteDrive,
    ReviewCompleteRun,
)
from review_statistics_drive_run import written
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_CONFIG: Final = "devscene.config.json"
_ADDED: Final = "chore: Add run summary for feat_x"
_COMMIT_CALL: Final = "--artifact run-summary --flip R5 --push"
_DIGEST_CALL: Final = "--artifact clarification-digest --flip R5c --push"
_SCRIPT_CALL: Final = "write-round feat_x"
_PREFIX: Final = "[roundcomplete-drive] "
_REWRITE: Final = (
    f"{_PREFIX}D: the drive stopped before the round's section was committed; "
    "running the step again"
)
_RECHECK: Final = f"{_PREFIX}D: the parked question is no longer open; running the step again"
_NOT_COMPLETE: Final = f"{_PREFIX}D: the run is not complete: phases.docs"
_COMMITTED: Final = "D: run summary committed: "
_HEADING: Final = "## User-review round 2"
_SECTION: Final = f"{_HEADING}\n\n**Outcome:** ready for review\n"
_SECTION_LINES: Final = [
    f"{_PREFIX}## User-review round 2",
    _PREFIX,
    f"{_PREFIX}**Outcome:** ready for review",
]
_EXTENDED: Final = f"{PLANTED_SUMMARY}\n{_SECTION}"
_CREATED: Final = f"# Run summary — feat_x\n\n{_SECTION}"
_BY_A_SESSION: Final = f"{PLANTED_SUMMARY}\n{_HEADING}\n\nWritten by a terminal session.\n"
_UPDATED: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_ASKED: Final = {"question_3.md": "Which layer?\n", "answer_3.md": "The app.\n"}
_OVERLOADED: Final[dict[str, object]] = {
    "is_error": True,
    "return": {"outcome": "blocker", "blocker": "API Error: 529"},
}

_CHECKOUT = pytest.mark.parametrize("fresh", [False, True], ids=["same-copy", "fresh-checkout"])


def _check_out_afresh(run: ReviewCompleteRun) -> None:
    """The summary as a new checkout of the branch holds it."""
    (run.copy / SUMMARY).unlink(missing_ok=True)
    if git(run.copy, "ls-tree", "--name-only", "HEAD", "--", SUMMARY):
        git(run.copy, "checkout", "HEAD", "--", SUMMARY)
    assert git(run.copy, "status", "--porcelain", "--", SUMMARY) == ""


def _step_lines(drive: CompleteDrive) -> list[str]:
    return [line for line in drive.log if line.startswith(_PREFIX)]


def _completion_calls(drive: CompleteDrive) -> list[str]:
    """The wrapper calls that name `run-summary` or `R5` itself, never `R5s`, `R5o` or `R5c`."""
    return [call for call in drive.calls if {"run-summary", "R5"} & set(call.split())]


def _assert_nothing_committed(
    run: ReviewCompleteRun, drive: CompleteDrive, planted: str | None = PLANTED_SUMMARY
) -> None:
    assert _completion_calls(drive) == []
    assert drive.summaries == (() if planted is None else (planted,))
    assert run.marks("HEAD")["R5"] == " "


def _assert_stopped_before_the_section(
    run: ReviewCompleteRun, drive: CompleteDrive, word: str
) -> None:
    assert drive.answer == (3, f"stopped: {word}\n", ""), drive.log
    assert drive.scripts == ()
    _assert_nothing_committed(run, drive)
    assert run.read(SUMMARY) == PLANTED_SUMMARY


def _resume(
    run: ReviewCompleteRun,
    *,
    planted: str | None = PLANTED_SUMMARY,
    writer: Sequence[Mapping[str, object]] = (),
) -> CompleteDrive:
    """The drive after an interruption. Every committed version of the summary opens with the
    planted text and holds the round's section at most once."""
    drive = run.complete_drive(writer=writer)
    for version in drive.summaries:
        assert version.startswith(planted or ""), version
        assert version.splitlines().count(_HEADING) <= 1, version
    return drive


def _assert_landed(
    run: ReviewCompleteRun,
    drive: CompleteDrive,
    text: str = _EXTENDED,
    *,
    narrated: str | None,
    planted: str | None = PLANTED_SUMMARY,
    questions: Sequence[str] = (),
) -> None:
    """No park, and one summary commit bringing the summary to `text` with `R5` ticked in it, open
    before it, then `done`. `narrated` is the line of a walk started again."""
    assert drive.answer == _NEXT_DONE, drive.log
    assert run.questions() == list(questions)
    assert drive.scripts == (_SCRIPT_CALL,)
    assert _completion_calls(drive) == [_COMMIT_CALL]
    # Every commit of the drive that touches the summary: none before the one that ticks `R5`.
    landed: Commit
    (landed,) = [each for each in drive.commits if SUMMARY in each.files]
    assert (landed.subject, landed.files) == (_ADDED, (LEDGER, SUMMARY))
    assert run.marks(f"{landed.sha}^")["R5"] == " "
    assert run.marks(landed.sha)["R5"] == "x"
    assert drive.summaries == (*(() if planted is None else (planted,)), text)
    assert _step_lines(drive) == [
        *([] if narrated is None else [narrated]),
        *_SECTION_LINES,
        f"{_PREFIX}{_COMMITTED}{landed.sha} {_ADDED}",
    ]


# --- A stop between `write` and `commit` ---------------------------------------------------------


# `commit` is atomic with `write` against PAUSE and the budget only, so STOP and the kill switch
# halt before it.
@_CHECKOUT
@pytest.mark.parametrize(
    ("planted", "text"),
    [(PLANTED_SUMMARY, _EXTENDED), (None, _CREATED)],
    ids=["summary", "no-summary"],
)
@pytest.mark.parametrize(
    ("signal", "stopped"),
    [("copy/state/STOP", "stop"), ("main/state/AUTONOMOUS_STOP", "kill-switch")],
    ids=["stop", "kill-switch"],
)
def test_a_stop_while_writing_runs_the_step_again_and_commits_the_section_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    signal: str,
    stopped: str,
    planted: str | None,
    text: str,
    fresh: bool,
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch, summary=planted)
    raised = tmp_path / signal

    async def signalling(*args: Any, **kwargs: Any) -> Any:
        raised.parent.mkdir(parents=True, exist_ok=True)
        raised.write_text("", encoding="utf-8")
        return await write_summary(*args, **kwargs)

    monkeypatch.setattr(run_complete_step, "write_summary", signalling)

    halted = run.complete_drive()

    assert halted.answer == (3, f"stopped: {stopped}\n", ""), halted.log
    assert halted.scripts == (_SCRIPT_CALL,)
    _assert_nothing_committed(run, halted, planted)
    assert run.read(SUMMARY) == text
    monkeypatch.setattr(run_complete_step, "write_summary", write_summary)
    raised.unlink()
    if fresh:
        _check_out_afresh(run)

    resumed = _resume(run, planted=planted)

    _assert_landed(run, resumed, text, narrated=_REWRITE, planted=planted)


# --- A kill inside the commit --------------------------------------------------------------------


# The fake wrapper is killed before it ticks or stages anything, so the rest of what the shipped
# wrapper had done by then is planted after the kill.
@pytest.mark.parametrize("lost", [False, True], ids=["walk-kept", "walk-lost"])
@pytest.mark.parametrize("staged", [False, True], ids=["unstaged", "staged"])
def test_a_kill_inside_the_commit_leaves_a_tick_the_next_drive_commits_with_the_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, staged: bool, lost: bool
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    run.killed_drive("run-summary")
    assert run.read(SUMMARY) == _EXTENDED
    ledger = run.read(LEDGER)
    assert ledger.count("- [ ] R5.") == 1
    run.write(LEDGER, ledger.replace("- [ ] R5.", "- [x] R5."))
    if staged:
        git(run.copy, "add", "--", SUMMARY, LEDGER)
    assert run.marks("HEAD")["R5"] == " "
    if lost:
        run.lose_walk()

    resumed = _resume(run)

    _assert_landed(run, resumed, narrated=None if lost else _REWRITE)


def test_a_section_a_terminal_session_left_uncommitted_is_committed_as_it_was_left(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    run.write(SUMMARY, _BY_A_SESSION)

    resumed = _resume(run)

    _assert_landed(run, resumed, _BY_A_SESSION, narrated=None)


# --- Stops before the step -----------------------------------------------------------------------


def _digest_owed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ReviewCompleteRun:
    """A round with `R5c` open and a question whose block the digest commit adds."""
    run = ReviewCompleteRun(tmp_path, monkeypatch, r5c_open=True)
    run.clarify(_ASKED)
    return run


def _pause_on_the_digest_commit(tmp_path: Path) -> None:
    """The commit wrapper's digest call creates the copy's PAUSE."""
    wrapper = tmp_path / "main" / "bin" / "commit-on-branch.sh"
    pause = tmp_path / "copy" / "state" / "PAUSE"
    shebang, _, body = wrapper.read_text(encoding="utf-8").partition("\n")
    wrapper.write_text(
        f"{shebang}\n"
        f'if [ "${{*:3}}" = {shlex.quote(_DIGEST_CALL)} ]; then'
        f" : >{shlex.quote(str(pause))}; fi\n{body}",
        encoding="utf-8",
    )


def test_a_pause_raised_by_the_digest_commit_stops_before_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _digest_owed(tmp_path, monkeypatch)
    _pause_on_the_digest_commit(tmp_path)

    paused = run.complete_drive()

    _assert_stopped_before_the_section(run, paused, "pause")
    assert run.marks("HEAD")["R5c"] == "x"
    run.remove("state/PAUSE")

    _assert_landed(run, _resume(run), narrated=None, questions=["question_3.md"])


# A drive's first call goes out whatever the time left; every later set of one call needs
# `CALL_SECONDS`, 60.
def _leave_half_a_call(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", str(int(time.time()) + 30))


def test_a_deadline_short_of_a_call_after_the_digest_commit_stops_before_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _digest_owed(tmp_path, monkeypatch)
    _leave_half_a_call(monkeypatch)

    stopped = run.complete_drive()

    _assert_stopped_before_the_section(run, stopped, "budget")
    assert run.marks("HEAD")["R5c"] == "x"
    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")

    _assert_landed(run, _resume(run), narrated=None, questions=["question_3.md"])


def test_the_same_deadline_does_not_stop_the_check_of_a_row_that_is_its_drives_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    _leave_half_a_call(monkeypatch)

    stopped = run.complete_drive()

    _assert_stopped_before_the_section(run, stopped, "budget")
    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")

    # The re-run line is narrated only over a walk saved past `check`, so `check` ran.
    _assert_landed(run, _resume(run), narrated=_REWRITE)


def test_an_undelivered_statistics_writer_stops_before_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch, r5s_open=True)

    overloaded = run.complete_drive(writer=[_OVERLOADED] * 3)

    _assert_stopped_before_the_section(run, overloaded, "undelivered")
    marks = run.marks("HEAD")
    assert (marks["R5s"], marks["R5o"], marks["R5c"]) == (" ", " ", " ")

    _assert_landed(run, _resume(run, writer=[written(_UPDATED)]), narrated=None)


# --- A lost drive after the commit ---------------------------------------------------------------


def _dying_narrator(
    real: Callable[[Path], Callable[[str], Callable[[str], None]]],
) -> Callable[[Path], Callable[[str], Callable[[str], None]]]:
    """`real`, but raising once it has logged the summary commit."""

    def narrator(log: Path) -> Callable[[str], Callable[[str], None]]:
        prefixed = real(log)

        def for_prefix(prefix: str) -> Callable[[str], None]:
            narrate = prefixed(prefix)

            def dying(line: str) -> None:
                narrate(line)
                if line.startswith(_COMMITTED):
                    raise RuntimeError("the drive died")

            return dying

        return for_prefix

    return narrator


@_CHECKOUT
def test_a_drive_lost_after_the_commit_writes_nothing_and_commits_no_second_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh: bool
) -> None:
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    real = run_driver._narrator
    monkeypatch.setattr(run_driver, "_narrator", _dying_narrator(real))

    lost = run.complete_drive()

    assert lost.answer == (2, "", "run-driver: internal error: RuntimeError: the drive died\n")
    assert run.marks("HEAD")["R5"] == "x"
    assert lost.summaries == (PLANTED_SUMMARY, _EXTENDED)
    monkeypatch.setattr(run_driver, "_narrator", real)
    if fresh:
        _check_out_afresh(run)

    resumed = _resume(run)

    assert resumed.answer == _NEXT_DONE, resumed.log
    assert resumed.scripts == ()
    assert _REWRITE not in resumed.log
    assert _ADDED not in resumed.subjects()
    assert resumed.summaries == (PLANTED_SUMMARY, _EXTENDED)
    assert run.questions() == []


# --- An answer archived unused -------------------------------------------------------------------


def _archived_unused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[ReviewCompleteRun, str]:
    """A run whose completion park was answered, the pair archived after a launch STOP ended before
    any row; and the configuration's text before the change the check parked on."""
    run = ReviewCompleteRun(tmp_path, monkeypatch)
    before = run.read(_CONFIG)
    config = json.loads(before)
    config["phases"]["docs"] = True
    run.write(_CONFIG, json.dumps(config))
    run.commit(_CONFIG)
    parked = run.complete_drive()
    assert parked.answer == _PARKED, parked.log
    assert run.questions() == ["question_1.md"]
    run.answer(1, "Go on.\n")
    run.write("state/STOP", "")

    halted = run.complete_drive()

    _assert_stopped_before_the_section(run, halted, "stop")
    assert _step_lines(halted) == []
    run.remove("state/STOP")
    for name in ("question_1.md", "answer_1.md"):
        run.write(f"{PAIRS}/answered/{name}", run.read(f"{PAIRS}/{name}"))
        run.remove(f"{PAIRS}/{name}")
    return run, before


def test_an_answer_archived_unused_finishes_the_round_once_its_cause_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, before = _archived_unused(tmp_path, monkeypatch)
    run.write(_CONFIG, before)
    run.commit(_CONFIG)

    _assert_landed(run, _resume(run), narrated=_RECHECK)


def test_an_answer_archived_unused_parks_with_a_new_question_while_its_cause_stands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, _before = _archived_unused(tmp_path, monkeypatch)

    again = _resume(run)

    assert again.answer == _PARKED, again.log
    assert run.questions() == ["question_2.md"]
    assert run.question(2).startswith(
        "# The completion check found the run not complete at check\n"
    )
    assert _step_lines(again)[:2] == [_RECHECK, _NOT_COMPLETE]
    assert again.scripts == ()
    _assert_nothing_committed(run, again)
