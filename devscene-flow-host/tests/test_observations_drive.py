"""The rule this file exists to enforce: however a drive of `devscene-run-driver` ends, what it
observed is in a commit of the branch's observations file, and no failure of the file keeps the run
from its hand-off. A park, a PAUSE, a time stop and a fault each commit the recorded entry. After
the statistics the closing step writes the counted conditions, commits them with `Do` ticked and
hands off `done`, the planted `Dc` and `D` being `[x]`; a drive killed between the write and the
commit adds no duplicate when resumed.
A refused observations commit, or a directory that cannot be written, is logged and `Do` is still
ticked. Every drive also asserts that no committed version of the file holds a machine path
(`observed_run.py` → `assert_no_machine_path`).

Each case runs the command over the shipped graphs and `plugin/`, read only, in a run
`observed_run.py` plants under `tmp_path`, with every agent, the commit wrapper, the push and the
restore scripts stubbed. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- The file while a drive still runs, and a kill while an agent runs:
  `tests/test_observations_kill.py`.
- What each counted condition counts: `tests/test_closing_observations.py`.
"""

import os
import signal
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest

from drive_scripts import set_restore_stdout
from observed_run import (
    CLOSING_HEADINGS,
    DEADLINE_SECONDS,
    DO_SUBJECT,
    LEDGER,
    OBSERVATIONS,
    OBSERVATIONS_SUBJECT,
    SESSIONS_HEADING,
    STATISTICS,
    STATISTICS_SUBJECT,
    WRITES_STATISTICS,
    Answer,
    ObservedRun,
    headings,
    refused_block,
    writes_plan,
)

_WRITER: Final = "task-plan-writer"
_STATISTICS_WRITER: Final = "statistics-plan-writer"
_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_HANDS_OFF_E: Final = Answer(0, "consumed:\nnext: E\n", "")
_WRITER_REFUSED: Final = refused_block("task-plan-writer: 2 call(s) in 1 session(s)", 2)
_REFUSED_HEADING: Final = "## Agent sessions had refused tool calls"
_STALE_HEADING: Final = "## The plan writer reported stale or missing conventions documents"
_REDONE_HEADING: Final = "## Work was redone after a resume"
_PUSH_HEADING: Final = "## An improvement-observations commit could not be pushed"
_ASKS: Final[Mapping[str, object]] = {
    "return": {"outcome": "questions", "questions": ["Which key?"]},
    "denials": 2,
}
_PAUSES: Final = {"harness-runs/PAUSE": ""}


# --- how a drive ends ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("entry", "deadline", "refused", "answer"),
    [
        pytest.param(_ASKS, None, None, Answer(3, "stopped: park\n", ""), id="park"),
        pytest.param(
            writes_plan(denials=2, writes=_PAUSES),
            None,
            None,
            Answer(3, "stopped: pause\n", ""),
            id="pause",
        ),
        # A deadline long past: the first set always goes out and the second never fits.
        pytest.param(
            writes_plan(denials=2), "1", None, Answer(3, "stopped: budget\n", ""), id="time-stop"
        ),
        pytest.param(
            writes_plan(denials=2, writes=_PAUSES),
            None,
            "plan-round-partial",
            Answer(
                2,
                "",
                "run-driver: commit-on-branch.sh --artifact plan-round-partial exited 1: refused\n",
            ),
            id="fault",
        ),
    ],
)
def test_however_a_drive_ends_the_recorded_entry_is_in_a_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    entry: Mapping[str, object],
    deadline: str | None,
    refused: str | None,
    answer: Answer,
) -> None:
    run = ObservedRun(tmp_path, monkeypatch, {_WRITER: [entry]})
    if deadline is not None:
        monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", deadline)
    if refused is not None:
        run.mark(f"refuse-{refused}")
    assert run.drive() == answer, run.log()
    assert run.sessions() == [_WRITER]
    assert run.subjects()[0] == OBSERVATIONS_SUBJECT
    assert run.files_of("HEAD") == [OBSERVATIONS]
    assert run.committed().count(_WRITER_REFUSED) == 1
    assert run.on_disk() == run.committed()


def test_the_refused_calls_of_one_rounds_reviewers_are_one_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {
            _WRITER: [writes_plan()],
            "business-parity-reviewer": [{"denials": 2}],
            "architecture-reviewer": [{"denials": 1}],
            "task-plan-reviewer": [{"denials": 3}],
        },
        qa_open=True,
    )
    run.land_clean_reviews()
    assert run.drive() == _HANDS_OFF_E, run.log()
    text = run.committed()
    assert headings(text).count(_REFUSED_HEADING) == 1
    assert (
        refused_block(
            "architecture-reviewer: 1 call(s) in 1 session(s); "
            "business-parity-reviewer: 2 call(s) in 1 session(s); "
            "task-plan-reviewer: 3 call(s) in 1 session(s)",
            6,
        )
        in text
    )


# --- the closing step ---------------------------------------------------------------------------


def _closing_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ObservedRun:
    """Planned, with every closing condition on the branch and the statistics still to write."""
    run = ObservedRun(
        tmp_path, monkeypatch, {_STATISTICS_WRITER: [WRITES_STATISTICS]}, planned=True
    )
    run.land_counted_conditions()
    return run


def test_a_run_with_every_condition_has_each_heading_once_and_commits_do_with_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {
            _WRITER: [writes_plan(denials=2, stale=["stale-rule: the runner is named wrong"])],
            _STATISTICS_WRITER: [WRITES_STATISTICS],
        },
    )
    run.land_counted_conditions()
    set_restore_stdout(run.record_dir, "restored: 1 tracked, 0 untracked\n")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert sorted(headings(run.committed())) == sorted(
        [_REDONE_HEADING, SESSIONS_HEADING, _REFUSED_HEADING, _STALE_HEADING, *CLOSING_HEADINGS]
    )
    assert run.subjects()[:2] == [OBSERVATIONS_SUBJECT, STATISTICS_SUBJECT]
    assert run.files_of("HEAD") == [LEDGER, OBSERVATIONS]
    assert run.committed_mark("Do") == "x"
    assert run.on_disk() == run.committed()
    assert run.log("[obs-drive] ").startswith("[obs-drive] D: improvement observations committed: ")


def test_a_clean_run_has_no_counted_heading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path, monkeypatch, {_STATISTICS_WRITER: [WRITES_STATISTICS]}, planned=True
    )
    run.land_fixed_reviews()
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    # The session table is no condition: it lists the statistics writer's own session.
    assert headings(run.committed()) == [SESSIONS_HEADING]
    assert run.subjects()[:2] == [OBSERVATIONS_SUBJECT, STATISTICS_SUBJECT]
    assert run.committed_mark("Do") == "x"


def test_a_drive_killed_between_the_write_and_the_commit_resumes_with_no_duplicate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _closing_run(tmp_path, monkeypatch)
    run.mark("kill-driver")
    with run.child() as process:
        process.communicate(timeout=DEADLINE_SECONDS)
        assert process.returncode == -signal.SIGKILL, run.log()
    expected = [SESSIONS_HEADING, *CLOSING_HEADINGS]
    assert headings(run.on_disk()) == expected
    assert run.subjects()[0] == STATISTICS_SUBJECT
    assert run.committed_mark("Do") == " "

    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert headings(run.committed()) == expected
    assert run.subjects()[:2] == [OBSERVATIONS_SUBJECT, STATISTICS_SUBJECT]
    assert run.committed_mark("Do") == "x"
    assert run.sessions() == [_STATISTICS_WRITER]


def test_a_planning_drives_staleness_is_in_the_file_after_a_later_closing_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = (
        f"stale-rule: {tmp_path}/copy/docs/a.md, {tmp_path}/main/tools/b.sh, "
        f"{tmp_path}/home/c.md and {tmp_path}/other/d.md"
    )
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {_WRITER: [writes_plan(stale=[item])], _STATISTICS_WRITER: [WRITES_STATISTICS]},
        qa_open=True,
    )
    run.land_counted_conditions()
    assert run.drive() == _HANDS_OFF_E, run.log()
    ledger = run.committed(LEDGER)
    run.land({LEDGER: ledger.replace("- [ ] E.", "- [x] E.")}, "chore: Flow progress E for feat_x")

    assert run.drive() == _HANDS_OFF_DONE, run.log()
    text = run.committed()
    assert headings(text).count(_STALE_HEADING) == 1
    assert (
        "- **evidence:** stale-rule: docs/a.md, tools/b.sh (main checkout), ~/c.md and "
        "d.md (machine path)\n"
    ) in text
    assert [line for line in headings(text) if line in CLOSING_HEADINGS] == list(CLOSING_HEADINGS)


# --- failure ------------------------------------------------------------------------------------


def test_a_refused_observations_commit_is_logged_and_do_is_ticked_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _closing_run(tmp_path, monkeypatch)
    run.mark("refuse-observations")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    refusal, ticked = run.log("[obs-drive] ").splitlines()
    assert refusal == (
        "[obs-drive] D: the improvement observations were not committed: "
        "commit-on-branch.sh --artifact observations exited 1: refused"
    )
    assert ticked.startswith("[obs-drive] D: ledger entry Do ticked: ")
    assert run.subjects()[:2] == [DO_SUBJECT, STATISTICS_SUBJECT]
    assert run.files_of("HEAD") == [LEDGER]
    assert run.committed_mark("Do") == "x"
    assert run.questions() == []


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes to a read-only directory")
def test_a_directory_that_cannot_be_written_is_logged_and_do_is_ticked_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _closing_run(tmp_path, monkeypatch)
    directory = (run.worktree / OBSERVATIONS).parent
    directory.mkdir()
    directory.chmod(0o555)
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert f"[run-drive] observations: cannot write '{OBSERVATIONS}': " in run.log()
    # The wrapper skips the missing file, so the tick is all its commit holds.
    assert run.files_of("HEAD") == [LEDGER]
    assert run.files_of("HEAD~1") == [STATISTICS, LEDGER]
    assert run.committed_mark("Do") == "x"
    assert run.questions() == []


def test_a_failed_push_of_the_closing_commit_reaches_the_file_after_the_tick(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _closing_run(tmp_path, monkeypatch)
    run.mark("push-fails")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert "[obs-drive] D: the push did not land: failed\n" in run.log()
    assert run.subjects()[:3] == [OBSERVATIONS_SUBJECT, OBSERVATIONS_SUBJECT, STATISTICS_SUBJECT]
    assert run.files_of("HEAD~1") == [LEDGER, OBSERVATIONS]
    assert run.files_of("HEAD") == [OBSERVATIONS]
    assert headings(run.committed()) == [SESSIONS_HEADING, *CLOSING_HEADINGS, _PUSH_HEADING]
    assert run.questions() == []
