"""The rule this file exists to enforce: a drive of `devscene-run-driver` that reaches the
run-complete row ends the run as the task prompt's *Done when* says:
1. a passing completion check commits the run summary with `D` ticked in one commit, narrates the
   script's section under `[complete-drive] ` and hands off `done`;
2. a failing completion check leaves `D` open, parks and writes no summary;
3. a summary that could not be written, or whose commit was refused, still ticks `D` and is logged;
4. after a refused observations commit, the index holds the committed observations file.

Each case runs the command over the shipped graphs and `plugin/`, read only, in a run
`observed_run.py` plants under `tmp_path`, with every agent, the commit wrapper, `run-summary.sh`,
the push and the restore scripts stubbed. Every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The real `run-summary.sh`: `devscene-run-report`'s suite.
- What the watcher does after `next: done`, where it starts no session: the `cli` suite
  (`cli/test/watcher-planning-driver.test.mjs`).
"""

import json
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.run_control import BACKOFF_ENV
from observed_run import (
    LEDGER,
    OBSERVATIONS,
    OBSERVATIONS_SUBJECT,
    WRITES_STATISTICS,
    Answer,
    ObservedRun,
)
from round_fixtures import git

_SUMMARY: Final = "harness-runs/run_summaries/feat_x.md"
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_D_SUBJECT: Final = "chore: Flow progress D for feat_x"
_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_DOCS_ON_CONFIG: Final = json.dumps(
    {
        "defaultBranch": "main",
        "stateDir": "harness-runs",
        "scriptsDir": "bin",
        "layers": [{"name": "general", "path": ".", "conventions": "c.md"}],
        "phases": {"parity": True, "qa": False, "docs": True},
    }
)


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ObservedRun:
    """Planned, with only the statistics, the observations and run-complete left to drive."""
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"statistics-plan-writer": [WRITES_STATISTICS]},
        planned=True,
        complete_open=True,
    )
    run.land_fixed_reviews()
    return run


def test_a_passing_check_commits_the_summary_with_d_ticked_and_hands_off_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.subjects()[0] == _SUMMARY_SUBJECT
    assert run.files_of("HEAD") == [LEDGER, _SUMMARY]
    assert run.committed_mark("D") == "x"
    assert _D_SUBJECT not in run.subjects()
    assert "[complete-drive] ## Task run\n" in run.log()


def test_a_failing_check_parks_with_d_open_and_no_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A recorded `phases.docs` that differs from the live one fails the check.

    The open-entry half of the clause is not planted here: on every launch the setup graph's
    `mark_screened` ticks `P0`, and the engine hands off any other open entry before `D` that no
    row owns before the run-complete row runs, so a whole drive reaches a failing check only
    through a `phases:` disagreement. That half is held by `tests/test_run_complete_run.py` (the
    `Ds`-open case) and `tests/test_completion_check.py`.
    """
    run = _run(tmp_path, monkeypatch)
    run.land({"devscene.config.json": _DOCS_ON_CONFIG}, "chore: Turn the docs phase on")
    answer = run.drive()
    assert answer.stdout.splitlines()[0] == "stopped: park", run.log()
    assert run.committed_mark("D") == " "
    assert not (run.worktree / _SUMMARY).exists()
    clarifications = run.worktree / "harness-runs" / "clarifications" / "feat_x"
    questions = sorted(clarifications.glob("question_*.md"))
    assert [path.name for path in questions] == ["question_1.md"]
    question = questions[0].read_text(encoding="utf-8")
    assert "phases.docs" in question
    assert "Dd" in question
    assert "Raised by: task_run_complete check (script-driven planning)\n" in question


@pytest.mark.parametrize(
    ("marker", "line"),
    [
        pytest.param(
            "summary-fails",
            "[complete-drive] D: the run summary was not written: "
            "run-summary.sh write exited 2: run-summary: planted failure\n",
            id="write-fails",
        ),
        pytest.param(
            "refuse-run-summary",
            "[complete-drive] D: the run summary was not committed: "
            "commit-on-branch.sh --artifact run-summary exited 1: refused\n",
            id="commit-refused",
        ),
    ],
)
def test_a_summary_not_written_or_not_committed_still_ticks_d_and_is_logged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, marker: str, line: str
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.mark(marker)
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    # The failure is an observation, so the drive's own observations commit lands after the tick.
    assert run.subjects()[:2] == [OBSERVATIONS_SUBJECT, _D_SUBJECT]
    assert run.committed_mark("D") == "x"
    assert line in run.log()


def test_after_a_refused_observations_commit_the_index_holds_the_committed_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.land({OBSERVATIONS: "# Improvement observations — feat_x\n"}, "chore: Plant observations")
    run.mark("lock-observations")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert git(run.worktree, "diff", "--cached", "--name-only") == ""
    assert run.subjects()[0] == _SUMMARY_SUBJECT
    assert OBSERVATIONS not in run.files_of("HEAD")
