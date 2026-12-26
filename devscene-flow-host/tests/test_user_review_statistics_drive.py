"""The rule this file exists to enforce: once a user-review round's gates pass, a whole
`devscene-run-driver --engine user_review` drive updates the branch statistics in one pushed commit
holding the file and `R5s` ticked, and, with `R5o`, `R5c` and `R5` planted `[x]`, hands off `done`
whatever the writer does.

- With `R5d` `[-]`, one drive passes the gates, dispatches `statistics-plan-writer` once and
  commits the statistics with `R5s` ticked from a call carrying `--push`. With `R5d` open the docs
  row parks first, because the planted configuration has `phases.docs` off: it logs that cause and
  starts no `docs-writer`, and no statistics writer runs. Once the park is answered, the next drive
  marks `R5d` `[-]`, then writes and commits the statistics.
- A writer that returns `not_written`, fails its schema on every attempt, or leaves the file as
  `HEAD` holds it, and a refused statistics commit, each leave their cause in the log, no commit of
  the statistics, `R5s` ticked in a commit of its own and no question.
- A drive started with `R5s` `[x]` and no saved walk runs no writer and makes no commit but the
  driver's improvement-observations record, which a run's first drive creates.

Each case runs `review_statistics_drive_run.py`'s planted run. The writer's sessions are read from
the fake agent's call log. Every expected line, prompt, subject and file list is a literal written
from the task plan, `host/statistics_step.py`, `host/review_statistics_run.py`, `host/phases.py`,
the `user_review_branch_statistics` graph and `unit-commit-lib.sh` → `ucl_artifact`, never taken
from the output of the code under test.

Deliberately not covered:
- A real launcher round: the launcher is `fake_launcher.py`'s.
- A real model session: what the writer puts in the file is its own contract's.
- The docs park's text and its answer with the phase on: `tests/test_user_review_docs_drive.py`.
- Stops, pauses, kills and resumes: `tests/test_user_review_statistics_interruptions.py`.
"""

from pathlib import Path
from typing import Final

import pytest

from fix_plan_drive_run import LEDGER, Commit
from review_statistics_drive_run import (
    STATISTICS,
    STATISTICS_WRITER,
    TASK_STATISTICS,
    ReviewStatisticsRun,
    StatisticsDrive,
    written,
)
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_CONSUMED_DONE: Final = (0, "consumed: 1\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_UPDATE: Final = "chore: Update branch statistics for feat_x"
_R5S_TICK: Final = "chore: Flow progress R5s for feat_x"
_RG_TICK: Final = "chore: Flow progress RG for feat_x"
_OBSERVATIONS: Final = "chore: Log improvement observations for feat_x"
_UPDATE_CALL: Final = "--artifact statistics-update --flip R5s --push"
_TICK_CALL: Final = "--artifact ledger-flip --entry R5s --push"
_PROMPT: Final = (
    "Update branch statistics. Branch: feat_x. Story index: state/story_plans/"
    "feat_x_story_plan.md. User reviews: all state/user_reviews/feat_x_review*.md. Output: "
    "state/branch_statistics/feat_x/statistics.md."
)
_UPDATED: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_HEARTBEAT: Final = "[roundstats-drive] [D · statistics · iter 0] → statistics-plan-writer"
_DOCS_PREFIX: Final = "[rounddocs-drive] "
_DOCS_PARKED: Final = [
    "[rounddocs-drive] D: no docs survey: phases.docs is off",
    "[rounddocs-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/",
]
_NOT_COMMITTED: Final = "[roundstats-drive] D: the branch statistics were not committed: "
_SCHEMA_LINE: Final = (
    "[roundstats-drive] D: the statistics writer failed: the return fails its schema: (root): "
    "{'outcome': 'written'} is not valid under any of the given schemas"
)


def _only(drive: StatisticsDrive, subject: str) -> Commit:
    (landed,) = [commit for commit in drive.drive.commits if commit.subject == subject]
    return landed


def _statistics_calls(drive: StatisticsDrive) -> list[str]:
    return [call for call in drive.calls if "statistics" in call or "R5s" in call]


def _writer_sessions(drive: StatisticsDrive) -> list[str]:
    return drive.drive.prompts(STATISTICS_WRITER)


def _step_lines(drive: StatisticsDrive) -> list[str]:
    return [line for line in drive.log if line.startswith("[roundstats-drive] ")]


def _assert_no_statistics_commit(drive: StatisticsDrive) -> None:
    assert all(STATISTICS not in commit.files for commit in drive.drive.commits)


# --- The promised drives ------------------------------------------------------------------------


def test_with_r5d_skipped_one_drive_passes_the_gates_and_commits_the_statistics_with_r5s(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)

    drive = run.statistics_drive(writer=[written(_UPDATED)])

    assert drive.drive.answer == _NEXT_DONE
    assert drive.drive.launches == (f"{run.copy} review_1_round_1",)
    assert _writer_sessions(drive) == [_PROMPT]
    update = _only(drive, _UPDATE)
    assert update.files == (STATISTICS, LEDGER)
    assert [commit.subject for commit in drive.drive.commits].count(_UPDATE) == 1
    assert run.marks(f"{update.sha}^")["R5s"] == " "
    assert run.marks(update.sha)["R5s"] == "x"
    assert git(run.copy, "show", f"{update.sha}:{STATISTICS}") == _UPDATED
    assert _statistics_calls(drive) == [_UPDATE_CALL]
    assert _R5S_TICK not in drive.drive.subjects()
    assert _step_lines(drive) == [
        _HEARTBEAT,
        f"[roundstats-drive] D: branch statistics committed: {update.sha} {_UPDATE}",
    ]
    assert (drive.drive.ledger["R5s"], drive.drive.ledger["R5o"]) == ("x", "x")
    assert run.questions() == []


def test_with_r5d_open_the_docs_park_comes_first_and_its_answer_lets_the_statistics_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch, docs_mark=" ")

    first = run.statistics_drive(writer=[written(_UPDATED)])

    assert first.drive.answer == _PARKED
    assert [line for line in first.log if line.startswith(_DOCS_PREFIX)] == _DOCS_PARKED
    assert first.drive.prompts("docs-writer") == []
    assert _writer_sessions(first) == []
    assert _statistics_calls(first) == []
    _assert_no_statistics_commit(first)
    assert _RG_TICK in first.drive.subjects()
    assert _step_lines(first) == []
    assert git(run.copy, "show", f"HEAD:{STATISTICS}") == TASK_STATISTICS
    assert run.questions() == ["question_1.md"]
    assert "Raised by: user_review_docs_survey switched_off " in run.question(1)

    run.answer(1, "Without them.\n")
    second = run.statistics_drive(writer=[written(_UPDATED)])

    assert second.drive.answer == _CONSUMED_DONE
    assert second.drive.prompts("docs-writer") == []
    assert second.drive.launches == ()
    assert _writer_sessions(second) == [_PROMPT]
    update = _only(second, _UPDATE)
    assert update.files == (STATISTICS, LEDGER)
    assert run.marks(update.sha)["R5s"] == "x"
    assert run.marks(f"{update.sha}^")["R5d"] == "-"
    assert _statistics_calls(second) == [_UPDATE_CALL]
    assert git(run.copy, "show", f"HEAD:{STATISTICS}") == _UPDATED
    assert run.questions() == ["question_1.md"]


# --- The failing writer -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("writer", "refused", "sessions", "lines", "calls"),
    [
        pytest.param(
            [{"return": {"outcome": "not_written", "cause": "no story index"}}],
            False,
            1,
            [_HEARTBEAT, "[roundstats-drive] D: no branch statistics: no story index"],
            [_TICK_CALL],
            id="not-written",
        ),
        # The file is written, so only the failed return keeps it out of a commit.
        pytest.param(
            [{"return": {"outcome": "written"}, "writes": {STATISTICS: _UPDATED}}] * 3,
            False,
            3,
            [_HEARTBEAT, _SCHEMA_LINE] * 3,
            [_TICK_CALL],
            id="schema-failure",
        ),
        pytest.param(
            [written(None)],
            False,
            1,
            [
                _HEARTBEAT,
                f"{_NOT_COMMITTED}the writer returned written and left "
                "state/branch_statistics/feat_x/statistics.md as HEAD holds it",
            ],
            [_TICK_CALL],
            id="unchanged",
        ),
        pytest.param(
            [written(_UPDATED)],
            True,
            1,
            [
                _HEARTBEAT,
                f"{_NOT_COMMITTED}commit-on-branch.sh --artifact statistics-update exited 1: "
                "this commit is refused",
            ],
            [_UPDATE_CALL, _TICK_CALL],
            id="commit-refused",
        ),
    ],
)
def test_a_failure_is_logged_and_r5s_is_ticked_in_its_own_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    writer: list[dict[str, object]],
    refused: bool,
    sessions: int,
    lines: list[str],
    calls: list[str],
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)

    drive = run.statistics_drive(writer=writer, refused=refused)

    assert drive.drive.answer == _NEXT_DONE
    assert _writer_sessions(drive) == [_PROMPT] * sessions
    tick = _only(drive, _R5S_TICK)
    assert _step_lines(drive) == [
        *lines,
        f"[roundstats-drive] D: ledger entry R5s ticked: {tick.sha} {_R5S_TICK}",
    ]
    assert tick.files == (LEDGER,)
    assert run.marks(f"{tick.sha}^")["R5s"] == " "
    assert run.marks(tick.sha)["R5s"] == "x"
    assert _UPDATE not in drive.drive.subjects()
    _assert_no_statistics_commit(drive)
    assert git(run.copy, "show", f"HEAD:{STATISTICS}") == TASK_STATISTICS
    assert _statistics_calls(drive) == calls
    assert drive.drive.pairs == {}
    assert run.questions() == []


# --- After the commit ---------------------------------------------------------------------------


def test_r5s_ticked_with_no_saved_walk_runs_no_writer_and_hands_off_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    run.tick("RG", "R5s")

    drive = run.statistics_drive(writer=[written(_UPDATED)])

    assert drive.drive.answer == _NEXT_DONE
    assert drive.drive.agents() == []
    assert drive.drive.launches == ()
    # The driver's own record: `host/observations.py` writes a drive's section when the drive
    # created the file, and this is the run's first drive.
    assert [(commit.subject, commit.files) for commit in drive.drive.commits] == [
        (_OBSERVATIONS, ("state/improvement_observations/feat_x.md",))
    ]
    assert _statistics_calls(drive) == []
    assert _step_lines(drive) == []
    assert git(run.copy, "show", f"HEAD:{STATISTICS}") == TASK_STATISTICS
