"""The rule this file exists to enforce: a drive of `devscene-run-driver` records what the plan
writer, `branch-reviewer` and `skeptic-reviewer` returned as `corpus_staleness` in the run reports
record, and commits the record at the end of each reporting row, before the drive-end
observations commit, so the drive-end record commit finds it equal to `HEAD` and makes none. A
writer's two entries are committed under `task-plan-writer`, a writer that omits the field is
committed with an empty list, and a reviewer's entry is committed under its agent while its row
still routes on the outcome alone: the review entry is ticked and no question is written.

Each case runs the command over the shipped graphs and `plugin/`, read only, in a run
`observed_run.py` plants under `tmp_path`, its wrapper committing the `run-reports` artifact, with
every agent `fake_planning_agent.py` emitting `corpus_staleness` as its return schema allows. Every
expected value is a literal written from the task plan's rules, never taken from the output of the
code under test.

Deliberately not covered:
- Which returns are recorded and how a failure to record is narrated: `tests/test_node_sessions.py`.
- How entries merge and the commit's failures: `tests/test_run_reports.py`.
"""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest

from drive_scripts import CLEAN_REVIEW_INDEX
from observed_run import (
    LEDGER,
    OBSERVATIONS,
    OBSERVATIONS_SUBJECT,
    RUN_REPORTS,
    RUN_REPORTS_SUBJECT,
    Answer,
    ObservedRun,
    writes_plan,
)

_WRITER: Final = "task-plan-writer"
_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_CODE_INDEX: Final = "harness-runs/code_reviews/feat_x_code_review.md"
_STALE_RULE: Final = "stale-rule: .claude/context/cli.md names a retired script"
_UNDESCRIBED: Final = "undescribed-layer: graphscene/ has no conventions document"


def _record(run: ObservedRun) -> object:
    return json.loads(run.committed(RUN_REPORTS))


def _assert_committed_once_before_the_observations(run: ObservedRun) -> None:
    assert run.subjects()[:2] == [OBSERVATIONS_SUBJECT, RUN_REPORTS_SUBJECT]
    assert run.files_of("HEAD") == [OBSERVATIONS]
    assert run.files_of("HEAD~1") == [RUN_REPORTS]
    assert (run.worktree / RUN_REPORTS).read_text(encoding="utf-8") == run.committed(RUN_REPORTS)
    assert run.subjects().count(RUN_REPORTS_SUBJECT) == 1


def test_a_planning_drives_two_entries_are_committed_under_the_plan_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path_entry = f"stale-rule: {tmp_path}/copy/docs/a.md is gone"
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {_WRITER: [writes_plan(stale=[_STALE_RULE, path_entry])]},
        closed=True,
        commits_run_reports=True,
    )
    run.land_clean_reviews()
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert _record(run) == {
        "reports": {
            "task-plan-writer": {
                "corpus_staleness": [_STALE_RULE, "stale-rule: docs/a.md is gone"],
                "returns": 1,
            }
        }
    }
    _assert_committed_once_before_the_observations(run)


def test_a_writer_that_omits_the_field_is_committed_with_an_empty_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path, monkeypatch, {_WRITER: [writes_plan()]}, closed=True, commits_run_reports=True
    )
    run.land_clean_reviews()
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert _record(run) == {"reports": {"task-plan-writer": {"corpus_staleness": [], "returns": 1}}}
    _assert_committed_once_before_the_observations(run)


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


@pytest.mark.parametrize(
    ("agent", "entry", "reopened", "reported"),
    [
        pytest.param(
            "branch-reviewer", _BRANCH_REVIEW, ("Bg", "Bm", "C"), _STALE_RULE, id="branch-review"
        ),
        pytest.param(
            "skeptic-reviewer",
            _SKEPTIC_PASS,
            ("C2g", "C2m", "C2f"),
            _UNDESCRIBED,
            id="skeptic-review",
        ),
    ],
)
def test_a_reviewers_entry_is_committed_and_its_row_routes_on_the_outcome_alone(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    agent: str,
    entry: Mapping[str, object],
    reopened: tuple[str, ...],
    reported: str,
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {agent: [entry]},
        planned=True,
        closed=True,
        commits_run_reports=True,
    )
    run.land_clean_reviews()
    run.reopen(*reopened)
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.sessions()[0] == agent
    assert _record(run) == {"reports": {agent: {"corpus_staleness": [reported], "returns": 1}}}
    for entry_id in reopened:
        assert run.committed_mark(entry_id) == "x", run.committed(LEDGER)
    assert run.questions() == []
    _assert_committed_once_before_the_observations(run)
