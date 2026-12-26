"""The rule this file exists to enforce: the run reports record,
`<state_dir>/run_summaries/<branch>_reports.json`, reads back in the three plan-writer states and
the reviewers' entries; every unreadable shape is a `RecordError` with its exact message; a write
adds one return with its entries flattened, stripped of machine paths and merged in first-seen
order without a repeat inside one agent; and `commit_run_reports` commits it through the real
`cli/templates/scripts/commit-on-branch.sh`, copied with its `lib/` and `push-branch.sh` into a
fixture repository under `tmp_path`, or puts back the bytes at `HEAD` when the wrapper refuses;
`held_run_reports` is the record's bytes, or `None` when there is no file or a directory stands at
its path; `holds_section` is true only for a text with a line equal to the heading; and
`commit_row_reports` makes no wrapper call when the record equals the snapshot it is
given, absent or dirty against `HEAD` alike, and commits it when it differs.

Deliberately not covered:
- A ref lock (the wrapper's exit 4): the real wrapper cannot be made to hold one from here; the
  restaging call after it is `commit_points.py`'s `commit_artifact`, tested in
  `test_commit_points.py`.
- The push: the fixture has no remote, and the wrapper's push failures are non-fatal.
"""

import asyncio
import json
import os
import shutil
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.run_reports import (
    commit_row_reports,
    commit_run_reports,
    held_run_reports,
    record_report,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.machine_paths import machine_needles
from devscene_flow_host.records.run_reports import (
    DOCS_CATALOG_HEADING,
    TASK_RUN_HEADING,
    NoneReported,
    NotReported,
    Reported,
    holds_section,
    read_run_reports,
    run_reports_path,
    run_summary_path,
)
from round_fixtures import git

STATE: Final = "harness-runs"
BRANCH: Final = "feat_x"
PROTECTED: Final = "trunk"
REL: Final = "harness-runs/run_summaries/feat_x_reports.json"
SUBJECT: Final = "chore: Record run reports for feat_x"
_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"


def _plant(tmp_path: Path, text: str) -> Path:
    path = tmp_path / REL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _plant_repo(tmp_path: Path, branch: str) -> tuple[Path, Path]:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", branch)
    git(repo, "config", "user.name", "r")
    git(repo, "config", "user.email", "r@r")
    git(repo, "config", "commit.gpgsign", "false")
    config = {
        "version": 1,
        "defaultBranch": PROTECTED,
        "protectedBranches": [PROTECTED],
        "stateDir": STATE,
        "layers": [],
        "commands": {},
    }
    (repo / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
    scripts = repo / "scripts"
    scripts.mkdir()
    shutil.copy2(_SCRIPTS / "commit-on-branch.sh", scripts / "commit-on-branch.sh")
    shutil.copy2(_SCRIPTS / "push-branch.sh", scripts / "push-branch.sh")
    shutil.copytree(_SCRIPTS / "lib", scripts / "lib")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "seed")
    return repo, scripts / "commit-on-branch.sh"


def test_the_paths_sit_under_run_summaries(tmp_path: Path) -> None:
    assert run_reports_path(tmp_path, STATE, BRANCH) == tmp_path / REL
    assert run_summary_path(tmp_path, STATE, BRANCH) == (
        tmp_path / "harness-runs" / "run_summaries" / "feat_x.md"
    )


def test_each_heading_is_its_literal() -> None:
    assert DOCS_CATALOG_HEADING == "## Docs catalog run"
    assert TASK_RUN_HEADING == "## Task run"


@pytest.mark.parametrize(
    ("text", "held"),
    (
        ("# Run summary\n\n## Docs catalog run\n\nbody\n", True),
        ("# Run summary\n\n## Docs catalog run", True),
        ("# Run summary\n\n## Docs catalog run 2\n\nbody\n", False),
        ("", False),
    ),
)
def test_a_section_is_held_only_by_a_line_equal_to_its_heading(text: str, held: bool) -> None:
    assert holds_section(text, "## Docs catalog run") is held


def test_no_file_is_not_reported(tmp_path: Path) -> None:
    reports = read_run_reports(tmp_path, STATE, BRANCH)
    assert reports.plan_writer == NotReported()
    assert dict(reports.reviewers) == {"branch-reviewer": (), "skeptic-reviewer": ()}


def test_a_file_without_the_plan_writer_is_not_reported(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        '{"reports": {"branch-reviewer": {"returns": 1, "corpus_staleness": ["a stale"]}}}',
    )
    reports = read_run_reports(tmp_path, STATE, BRANCH)
    assert reports.plan_writer == NotReported()
    assert dict(reports.reviewers) == {"branch-reviewer": ("a stale",), "skeptic-reviewer": ()}


def test_an_empty_list_is_none_reported(tmp_path: Path) -> None:
    _plant(tmp_path, '{"reports": {"task-plan-writer": {"returns": 2, "corpus_staleness": []}}}')
    assert read_run_reports(tmp_path, STATE, BRANCH).plan_writer == NoneReported()


def test_entries_are_reported(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        '{"reports": {"task-plan-writer": {"returns": 1, "corpus_staleness": ["x", "y"]},'
        ' "skeptic-reviewer": {"returns": 1, "corpus_staleness": ["z"]}}}',
    )
    reports = read_run_reports(tmp_path, STATE, BRANCH)
    assert reports.plan_writer == Reported(("x", "y"))
    assert dict(reports.reviewers) == {"branch-reviewer": (), "skeptic-reviewer": ("z",)}


def test_the_reviewers_mapping_is_read_only(tmp_path: Path) -> None:
    reviewers = read_run_reports(tmp_path, STATE, BRANCH).reviewers
    with pytest.raises(TypeError):
        reviewers["branch-reviewer"] = ("x",)  # type: ignore[index]


_UNREADABLE: Final = (
    ("{not json", "not valid JSON"),
    ("[]", "not a JSON object"),
    ('{"other": {}}', "reports is not an object"),
    (
        '{"reports": {"layer-reviewer": {"returns": 1, "corpus_staleness": []}}}',
        "unknown agent 'layer-reviewer'",
    ),
    ('{"reports": {"branch-reviewer": []}}', "branch-reviewer is not an object"),
    (
        '{"reports": {"branch-reviewer": {"returns": "1", "corpus_staleness": []}}}',
        "branch-reviewer returns is not an integer of at least 1",
    ),
    (
        '{"reports": {"branch-reviewer": {"returns": 0, "corpus_staleness": []}}}',
        "branch-reviewer returns is not an integer of at least 1",
    ),
    (
        '{"reports": {"branch-reviewer": {"returns": true, "corpus_staleness": []}}}',
        "branch-reviewer returns is not an integer of at least 1",
    ),
    (
        '{"reports": {"branch-reviewer": {"returns": 1, "corpus_staleness": "x"}}}',
        "branch-reviewer corpus_staleness is not an array",
    ),
    (
        '{"reports": {"branch-reviewer": {"returns": 1, "corpus_staleness": ["x", 2]}}}',
        "branch-reviewer corpus_staleness holds a non-string entry",
    ),
)


@pytest.mark.parametrize(("text", "cause"), _UNREADABLE)
def test_an_unreadable_shape_is_a_record_error(tmp_path: Path, text: str, cause: str) -> None:
    path = _plant(tmp_path, text)
    with pytest.raises(RecordError) as caught:
        read_run_reports(tmp_path, STATE, BRANCH)
    assert str(caught.value) == f"{path}: {cause}"


def test_bytes_that_are_not_utf8_are_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / REL
    path.parent.mkdir(parents=True)
    path.write_bytes(b'{"reports": "\xff"}')
    with pytest.raises(RecordError) as caught:
        read_run_reports(tmp_path, STATE, BRANCH)
    assert str(caught.value) == f"{path}: not valid JSON"


def test_an_unknown_agent_is_refused_before_any_write(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as caught:
        record_report(tmp_path, STATE, BRANCH, "layer-reviewer", ["x"], ())
    assert str(caught.value) == (
        "record_report takes task-plan-writer, branch-reviewer, skeptic-reviewer,"
        " not 'layer-reviewer'"
    )
    assert not (tmp_path / "harness-runs").exists()


def test_an_unreadable_record_propagates_and_is_left_alone(tmp_path: Path) -> None:
    path = _plant(tmp_path, "[]")
    with pytest.raises(RecordError):
        record_report(tmp_path, STATE, BRANCH, "branch-reviewer", ["x"], ())
    assert path.read_text(encoding="utf-8") == "[]"


def test_a_return_with_no_entries_is_none_reported(tmp_path: Path) -> None:
    assert record_report(tmp_path, STATE, BRANCH, "task-plan-writer", [], ()) is True
    assert (tmp_path / REL).read_text(encoding="utf-8") == (
        '{\n  "reports": {\n    "task-plan-writer": {\n      "corpus_staleness": [],\n'
        '      "returns": 1\n    }\n  }\n}\n'
    )
    assert read_run_reports(tmp_path, STATE, BRANCH).plan_writer == NoneReported()


def test_two_returns_are_unioned_in_first_seen_order(tmp_path: Path) -> None:
    record_report(tmp_path, STATE, BRANCH, "task-plan-writer", ["b", "a", "b"], ())
    record_report(tmp_path, STATE, BRANCH, "task-plan-writer", ["c", "a", "two\nlines"], ())
    assert (tmp_path / REL).read_text(encoding="utf-8") == (
        '{\n  "reports": {\n    "task-plan-writer": {\n      "corpus_staleness": [\n'
        '        "b",\n        "a",\n        "c",\n        "two lines"\n      ],\n'
        '      "returns": 2\n    }\n  }\n}\n'
    )


def test_an_entry_repeated_across_agents_stays_in_both(tmp_path: Path) -> None:
    record_report(tmp_path, STATE, BRANCH, "task-plan-writer", ["shared"], ())
    record_report(tmp_path, STATE, BRANCH, "branch-reviewer", ["shared"], ())
    record_report(tmp_path, STATE, BRANCH, "skeptic-reviewer", ["shared"], ())
    reports = read_run_reports(tmp_path, STATE, BRANCH)
    assert reports.plan_writer == Reported(("shared",))
    assert dict(reports.reviewers) == {
        "branch-reviewer": ("shared",),
        "skeptic-reviewer": ("shared",),
    }


def test_machine_paths_are_taken_out_of_every_entry(tmp_path: Path) -> None:
    worktree = tmp_path / "repo"
    home = tmp_path / "home"
    needles = machine_needles(
        worktree=str(worktree), main_repo=str(worktree), home=str(home), log=lambda _line: None
    )
    record_report(
        worktree,
        STATE,
        BRANCH,
        "branch-reviewer",
        [
            f"{worktree}/docs/a.md is stale",
            f"{home}/notes/x.md is missing",
            "/opt/tools/bin/cli is gone",
        ],
        needles,
    )
    text = (worktree / REL).read_text(encoding="utf-8")
    assert str(worktree) not in text
    assert str(home) not in text
    assert str(tmp_path.resolve()) not in text
    assert read_run_reports(worktree, STATE, BRANCH).reviewers["branch-reviewer"] == (
        "docs/a.md is stale",
        "~/notes/x.md is missing",
        "cli (machine path) is gone",
    )


def test_a_changed_record_is_committed_and_an_unchanged_one_is_not(tmp_path: Path) -> None:
    repo, wrapper = _plant_repo(tmp_path, BRANCH)
    record_report(repo, STATE, BRANCH, "task-plan-writer", ["x"], ())
    assert asyncio.run(commit_run_reports(wrapper, repo, STATE, BRANCH)) is None
    assert git(repo, "log", "-1", "--pretty=%s").strip() == SUBJECT
    assert git(repo, "show", "--name-only", "--pretty=", "HEAD").strip() == REL
    assert git(repo, "show", f"HEAD:{REL}") == (repo / REL).read_text(encoding="utf-8")
    head = git(repo, "rev-parse", "HEAD")
    assert asyncio.run(commit_run_reports(wrapper, repo, STATE, BRANCH)) is None
    assert git(repo, "rev-parse", "HEAD") == head


def test_a_refused_commit_puts_back_the_bytes_at_head(tmp_path: Path) -> None:
    repo, wrapper = _plant_repo(tmp_path, PROTECTED)
    record_report(repo, STATE, PROTECTED, "task-plan-writer", ["x"], ())
    rel = "harness-runs/run_summaries/trunk_reports.json"
    git(repo, "add", rel)
    git(repo, "commit", "-q", "-m", "plant")
    committed = (repo / rel).read_bytes()
    head = git(repo, "rev-parse", "HEAD")
    record_report(repo, STATE, PROTECTED, "task-plan-writer", ["y"], ())
    line = asyncio.run(commit_run_reports(wrapper, repo, STATE, PROTECTED))
    assert line is not None
    assert line.startswith(
        "run-reports: not committed — commit-on-branch.sh --artifact run-reports exited 2: "
    )
    assert "\n" not in line
    assert (repo / rel).read_bytes() == committed
    assert git(repo, "rev-parse", "HEAD") == head
    assert git(repo, "status", "--porcelain") == ""


def test_a_refused_untracked_record_stays(tmp_path: Path) -> None:
    repo, wrapper = _plant_repo(tmp_path, PROTECTED)
    record_report(repo, STATE, PROTECTED, "task-plan-writer", ["x"], ())
    rel = "harness-runs/run_summaries/trunk_reports.json"
    held = (repo / rel).read_bytes()
    line = asyncio.run(commit_run_reports(wrapper, repo, STATE, PROTECTED))
    assert line is not None
    assert line.startswith(
        "run-reports: not committed — commit-on-branch.sh --artifact run-reports exited 2: "
    )
    assert (repo / rel).read_bytes() == held


def test_a_missing_wrapper_is_a_line_not_an_exception(tmp_path: Path) -> None:
    repo, _ = _plant_repo(tmp_path, BRANCH)
    record_report(repo, STATE, BRANCH, "task-plan-writer", ["x"], ())
    line = asyncio.run(
        commit_run_reports(tmp_path / "absent" / "commit-on-branch.sh", repo, STATE, BRANCH)
    )
    assert line is not None
    assert line.startswith(
        "run-reports: not committed — commit-on-branch.sh --artifact run-reports"
    )
    assert os.path.exists(repo / REL)


def test_held_run_reports_is_none_without_a_readable_file(tmp_path: Path) -> None:
    assert held_run_reports(tmp_path, STATE, BRANCH) is None
    (tmp_path / REL).mkdir(parents=True)
    assert held_run_reports(tmp_path, STATE, BRANCH) is None


def test_held_run_reports_is_the_planted_bytes(tmp_path: Path) -> None:
    _plant(tmp_path, '{"reports": {}}\n')
    assert held_run_reports(tmp_path, STATE, BRANCH) == b'{"reports": {}}\n'


def test_an_unchanged_dirty_record_makes_no_wrapper_call(tmp_path: Path) -> None:
    repo, _ = _plant_repo(tmp_path, BRANCH)
    _plant(repo, '{"reports": {}}\n')
    head = git(repo, "rev-parse", "HEAD")
    line = asyncio.run(
        commit_row_reports(
            tmp_path / "absent" / "commit-on-branch.sh",
            repo,
            STATE,
            BRANCH,
            b'{"reports": {}}\n',
        )
    )
    assert line is None
    assert git(repo, "rev-parse", "HEAD") == head
    assert (repo / REL).read_bytes() == b'{"reports": {}}\n'


def test_no_record_and_no_snapshot_is_none(tmp_path: Path) -> None:
    repo, _ = _plant_repo(tmp_path, BRANCH)
    head = git(repo, "rev-parse", "HEAD")
    line = asyncio.run(
        commit_row_reports(tmp_path / "absent" / "commit-on-branch.sh", repo, STATE, BRANCH, None)
    )
    assert line is None
    assert git(repo, "rev-parse", "HEAD") == head


def test_a_record_that_differs_from_the_snapshot_is_committed(tmp_path: Path) -> None:
    repo, wrapper = _plant_repo(tmp_path, BRANCH)
    record_report(repo, STATE, BRANCH, "task-plan-writer", ["x"], ())
    line = asyncio.run(commit_row_reports(wrapper, repo, STATE, BRANCH, None))
    assert line is None
    assert git(repo, "log", "-1", "--pretty=%s").strip() == SUBJECT
    assert git(repo, "show", f"HEAD:{REL}") == (
        '{\n  "reports": {\n    "task-plan-writer": {\n      "corpus_staleness": [\n'
        '        "x"\n      ],\n      "returns": 1\n    }\n  }\n}\n'
    )
