"""The rule this file exists to enforce: the observations file is on disk, with what has happened so
far, while a drive of `devscene-run-driver` still runs, and a drive killed with `SIGKILL` loses none
of it. The next drive keeps the killed drive's entry once, records the session that was cut off as
redone work and commits both, also when the tracked file was put back to its committed text between
the two drives, as the stall watchdog's reset does.

The command runs as a process of its own over a run `observed_run.py` plants under `tmp_path`. One
reviewer is held open by `fake_planning_agent.py` → `wait_for`, and each wait, the agent's and the
test's, has a deadline that fails the case. Every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The watchdog itself, and the restore script's own reset: the `cli` suite's.
- A kill between the closing step's write and its commit: `tests/test_observations_drive.py`.
"""

import signal
from pathlib import Path
from typing import Final

import pytest

from observed_run import (
    DEADLINE_SECONDS,
    OBSERVATIONS,
    OBSERVATIONS_SUBJECT,
    Answer,
    ObservedRun,
    refused_block,
    writes_plan,
)
from round_fixtures import git

_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_WRITER_REFUSED: Final = refused_block("task-plan-writer: 2 call(s) in 1 session(s)", 2)
_REDONE: Final = (
    "## Work was redone after a resume\n"
    "- **category:** flow-efficiency\n"
    "- **evidence:** still running when the last drive was killed: "
    "plan_review (task-plan-reviewer)\n"
    "- **cost this run:** the uncommitted work is done again\n"
)
_EARLIER: Final = "# An earlier section\n\n## An earlier entry\n- **category:** convention\n\n"


def _held_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ObservedRun:
    """The plan writer has two refused calls; `task-plan-reviewer`'s first session is held until
    `release` exists."""
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {
            "task-plan-writer": [
                writes_plan(denials=2, captures={OBSERVATIONS: str(tmp_path / "first-seen.md")})
            ],
            "task-plan-reviewer": [{"wait_for": str(tmp_path / "release")}],
        },
        closed=True,
    )
    run.land_clean_reviews()
    return run


def _only_the_held_reviewer_runs(text: str) -> bool:
    return (
        _WRITER_REFUSED in text
        and " plan_review task-plan-reviewer running" in text
        and " business_parity_review business-parity-reviewer 1/3 PASS " in text
        and " architecture_review architecture-reviewer 1/3 PASS " in text
    )


def test_the_file_is_there_for_the_first_agent_and_names_each_event_while_the_drive_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _held_run(tmp_path, monkeypatch)
    with run.child() as process:
        run.wait_for_file(process, _only_the_held_reviewer_runs)
        assert OBSERVATIONS_SUBJECT not in run.subjects()
        seen = (tmp_path / "first-seen.md").read_text(encoding="utf-8")
        assert seen.startswith("# Run driver — ")
        assert seen.endswith("\n# Task run (Phase D)\n")
        (tmp_path / "release").write_text("", encoding="utf-8")
        stdout, stderr = process.communicate(timeout=DEADLINE_SECONDS)
        assert Answer(process.returncode, stdout, stderr) == _HANDS_OFF_DONE, run.log()
    assert run.committed().count(_WRITER_REFUSED) == 1
    assert " running" not in run.committed()
    run.assert_no_machine_path()


@pytest.mark.parametrize("reset", [False, True], ids=["file-kept", "file-reset"])
def test_a_killed_drives_entry_is_kept_once_and_its_cut_off_session_is_redone_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reset: bool
) -> None:
    run = _held_run(tmp_path, monkeypatch)
    if reset:
        run.land({OBSERVATIONS: _EARLIER}, OBSERVATIONS_SUBJECT)
    with run.child() as process:
        run.wait_for_file(process, _only_the_held_reviewer_runs)
        process.kill()
        process.communicate(timeout=DEADLINE_SECONDS)
        assert process.returncode == -signal.SIGKILL
    if reset:
        git(run.worktree, "checkout", "HEAD", "--", OBSERVATIONS)
        assert run.on_disk() == _EARLIER

    assert run.drive() == _HANDS_OFF_DONE, run.log()
    text = run.committed()
    assert text.count(_WRITER_REFUSED) == 1
    assert text.count("## Agent sessions had refused tool calls") == 1
    assert text.count(_REDONE) == 1
    assert text.count("## An earlier entry") == (1 if reset else 0)
    assert run.files_of("HEAD") == [OBSERVATIONS]
    assert run.on_disk() == text
