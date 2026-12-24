"""The rule this file exists to enforce: a drive of `devscene-run-driver` commits the run reports
record row by row. A reporting row's record commit is on the branch before the next row starts; a
row that leaves the record unchanged makes no record commit, even when a refused row commit left it
dirty; and a refused row commit does not stop the drive, the drive-end commit still committing what
the record holds.

Each case runs the command over the shipped graphs and `plugin/`, read only, in a run
`observed_run.py` plants under `tmp_path` with `commits_run_reports=True`. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The record's contents, and a single reporting row's commit order:
  `tests/test_run_reports_drive.py`.
- The row bracket's call sites: `tests/test_engine_run.py`.
"""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest

from drive_scripts import CLEAN_REVIEW_INDEX
from observed_run import (
    LEDGER,
    OBSERVATIONS_SUBJECT,
    RUN_REPORTS,
    RUN_REPORTS_SUBJECT,
    Answer,
    ObservedRun,
    writes_plan,
)
from round_fixtures import git

_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_CODE_INDEX: Final = "harness-runs/code_reviews/feat_x_code_review.md"
# The skeptic row's first commit is `task_skeptic_review.graph.json` → `commit_review`, carrying the
# C2g tick through `--unit review_plan_file`, whose subject is `unit-commit-lib.sh` →
# `ucl_review_kind_subject`.
_REVIEW_SUBJECT: Final = "chore: add code review for feat_x"
_NOT_COMMITTED: Final = "[run-drive] run-reports: not committed — "
_STALE_RULE: Final = "stale-rule: .claude/context/cli.md names a retired script"
_STALE_DOCS: Final = "stale-rule: docs/a.md is gone"
_UNDESCRIBED: Final = "undescribed-layer: graphscene/ has no conventions document"
_REVIEWERS_REOPENED: Final = ("Bg", "Bm", "C", "C2g", "C2m", "C2f")
# `task_branch_review.graph.json` meta-reviews the code-review index; a skeptic `PASS` runs none.
_REVIEWER_SESSIONS: Final = ["branch-reviewer", "review-plan-reviewer", "skeptic-reviewer"]

_BRANCH_REVIEW: Final[Mapping[str, object]] = {
    "return": {
        "outcome": "returned",
        "index_path": _CODE_INDEX,
        "findings_dir": "harness-runs/code_reviews/feat_x_code_review/",
        "finding_count": 0,
        "corpus_staleness": [_STALE_RULE],
    },
    "writes": {_CODE_INDEX: CLEAN_REVIEW_INDEX},
}
_SKEPTIC_PASS: Final[Mapping[str, object]] = {
    "return": {"outcome": "PASS", "corpus_staleness": [_UNDESCRIBED]}
}
_SKEPTIC_BLOCKER: Final[Mapping[str, object]] = {
    "return": {"outcome": "blocker", "blocker": "harness-runs/x.md could not be read"}
}

_BRANCH_ONLY: Final = {
    "reports": {"branch-reviewer": {"corpus_staleness": [_STALE_RULE], "returns": 1}}
}
_BOTH_REVIEWERS: Final = {
    "reports": {
        "branch-reviewer": {"corpus_staleness": [_STALE_RULE], "returns": 1},
        "skeptic-reviewer": {"corpus_staleness": [_UNDESCRIBED], "returns": 1},
    }
}


def _record_at(run: ObservedRun, revision: str) -> object:
    return json.loads(git(run.worktree, "show", f"{revision}:{RUN_REPORTS}"))


def _history(run: ObservedRun) -> list[tuple[str, str]]:
    """`(sha, subject)` per commit, newest first."""
    lines = git(run.worktree, "log", "--format=%H %s").splitlines()
    return [(line[:40], line[41:]) for line in lines]


def _record_commits(run: ObservedRun) -> list[str]:
    """The run reports record's commits, newest first."""
    return [sha for sha, subject in _history(run) if subject == RUN_REPORTS_SUBJECT]


def _ticking(run: ObservedRun, entry: str) -> str:
    """The commit whose ledger first marks `entry` `[x]` after its parent's did not."""
    ticked = f"- [x] {entry}."

    def marks(revision: str) -> bool:
        return any(
            line.startswith(ticked)
            for line in git(run.worktree, "show", f"{revision}:{LEDGER}").splitlines()
        )

    return next(sha for sha, _ in _history(run) if marks(sha) and not marks(f"{sha}~1"))


def _reviewers_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, skeptic: Mapping[str, object]
) -> ObservedRun:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"branch-reviewer": [_BRANCH_REVIEW], "skeptic-reviewer": [skeptic]},
        planned=True,
        closed=True,
        commits_run_reports=True,
    )
    run.land_clean_reviews()
    run.reopen(*_REVIEWERS_REOPENED)
    return run


def test_each_reviewer_rows_record_commit_lands_before_the_next_row_starts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewers_run(tmp_path, monkeypatch, _SKEPTIC_PASS)
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.sessions() == _REVIEWER_SESSIONS
    commits = _record_commits(run)
    assert len(commits) == 2, _history(run)
    newer, older = commits
    assert _record_at(run, older) == _BRANCH_ONLY
    assert _record_at(run, newer) == _BOTH_REVIEWERS
    history = _history(run)
    shas = [sha for sha, _ in history]
    skeptic_first = shas.index(_ticking(run, "C2g"))
    assert history[skeptic_first][1] == _REVIEW_SUBJECT, history
    assert shas.index(older) > skeptic_first, history
    assert run.subjects()[0] == OBSERVATIONS_SUBJECT


def test_a_row_that_leaves_the_record_unchanged_makes_no_record_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewers_run(tmp_path, monkeypatch, _SKEPTIC_BLOCKER)
    assert run.drive() == Answer(3, "stopped: park\n", ""), run.log()
    commits = _record_commits(run)
    assert len(commits) == 1, _history(run)
    assert _record_at(run, commits[0]) == _BRANCH_ONLY


def test_a_refused_row_commit_does_not_stop_the_drive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewers_run(tmp_path, monkeypatch, _SKEPTIC_PASS)
    run.mark("refuse-once-run-reports")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.sessions() == _REVIEWER_SESSIONS
    assert run.log().count(_NOT_COMMITTED) == 1, run.log()
    commits = _record_commits(run)
    assert len(commits) == 1, _history(run)
    assert _record_at(run, commits[0]) == _BOTH_REVIEWERS


def test_a_row_that_leaves_a_refused_record_unchanged_does_not_retry_its_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewers_run(tmp_path, monkeypatch, _SKEPTIC_BLOCKER)
    run.mark("refuse-once-run-reports")
    assert run.drive() == Answer(3, "stopped: park\n", ""), run.log()
    assert run.log().count(_NOT_COMMITTED) == 1, run.log()
    # The skeptic row left the dirty record as it found it, so only the drive end commits it,
    # after the observations.
    assert run.subjects()[:2] == [RUN_REPORTS_SUBJECT, OBSERVATIONS_SUBJECT]
    commits = _record_commits(run)
    assert len(commits) == 1, _history(run)
    assert _record_at(run, commits[0]) == _BRANCH_ONLY


def test_a_refused_row_commit_is_committed_by_the_drive_end_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"task-plan-writer": [writes_plan(stale=[_STALE_RULE, _STALE_DOCS])]},
        closed=True,
        commits_run_reports=True,
    )
    run.land_clean_reviews()
    run.mark("refuse-once-run-reports")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.log().count(_NOT_COMMITTED) == 1, run.log()
    assert run.subjects()[:2] == [RUN_REPORTS_SUBJECT, OBSERVATIONS_SUBJECT]
    assert _record_commits(run) == [git(run.worktree, "rev-parse", "HEAD").strip()]
    assert _record_at(run, "HEAD") == {
        "reports": {
            "task-plan-writer": {"corpus_staleness": [_STALE_RULE, _STALE_DOCS], "returns": 1}
        }
    }
