"""The rule this file exists to enforce: `read_survey_range` reads the branch's changed paths from
the merge base with `origin/<default>`, or with `<default>` when git does not know the first, up to
`HEAD` or the commit `end` names, the branch's own run artifacts left out and no name quoted. A
refused git call, neither base existing and an `end` that names no commit raise `RecordError` with a
one-line message.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test. A commit id is read back from the planted repository.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged.
- Both names of a renamed file: `tests/test_docs_survey.py`, with the survey they call for.
- Whether the commands are the instructions': `tests/test_docs_survey_agreement.py`.
"""

import os
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest

from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.survey_range import SurveyRange, read_survey_range
from round_fixtures import commit, git

_CONFIG: Final = HarnessConfig(
    state_dir="state",
    scripts_dir="scripts",
    default_branch="dev",
    phases=MappingProxyType({}),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # Git's own error line is part of an asserted message.
    monkeypatch.setenv("LC_ALL", "C")


def _repo(root: Path, *, remote: bool = True) -> None:
    """A `dev` commit holding `src/app.py`, and `feat_x` checked out on it."""
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "src/app.py")
    if remote:
        git(root, "update-ref", "refs/remotes/origin/dev", "dev")
    git(root, "checkout", "-q", "-b", "feat_x")


def _commit(root: Path, *names: str) -> None:
    paths = [root / name for name in names]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{path.name}\n", encoding="utf-8")
    commit(root, paths, "x")


def _names(root: Path) -> tuple[str, ...]:
    return read_survey_range(root, _CONFIG, "feat_x").names


def test_the_range_is_read_from_the_remote_base_up_to_head(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "src/first.py")
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "HEAD")
    _commit(tmp_path, "src/second.py")
    head = git(tmp_path, "rev-parse", "HEAD").strip()
    excluded = "':(top,exclude)state/*feat_x*' ':(top,exclude)state/docs_catalog/reviews/*'"
    assert read_survey_range(tmp_path, _CONFIG, "feat_x") == SurveyRange(
        surveyed=head,
        names=("src/second.py",),
        names_command=f"git diff --name-only --no-renames origin/dev...{head} -- {excluded}",
        diff_command=f"git diff origin/dev...{head} -- {excluded}",
    )


def test_an_end_older_than_head_bounds_the_names_and_both_commands(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "src/first.py")
    end = git(tmp_path, "rev-parse", "HEAD").strip()
    _commit(tmp_path, "docs/later.md")
    excluded = "':(top,exclude)state/*feat_x*' ':(top,exclude)state/docs_catalog/reviews/*'"
    assert read_survey_range(tmp_path, _CONFIG, "feat_x", end=end) == SurveyRange(
        surveyed=end,
        names=("src/first.py",),
        names_command=f"git diff --name-only --no-renames origin/dev...{end} -- {excluded}",
        diff_command=f"git diff origin/dev...{end} -- {excluded}",
    )


@pytest.mark.parametrize(
    "end",
    [
        pytest.param("0123456789abcdef0123456789abcdef01234567", id="unknown"),
        pytest.param("", id="empty"),
    ],
)
def test_an_end_that_names_no_commit_is_a_record_error(tmp_path: Path, end: str) -> None:
    _repo(tmp_path)
    with pytest.raises(RecordError) as raised:
        read_survey_range(tmp_path, _CONFIG, "feat_x", end=end)
    assert str(raised.value) == f"git knows no commit '{end}' in {tmp_path}"


def test_a_commit_only_the_default_branch_holds_is_left_out(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "src/mine.py")
    git(tmp_path, "checkout", "-q", "dev")
    _commit(tmp_path, "src/theirs.py")
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "dev")
    git(tmp_path, "checkout", "-q", "feat_x")
    assert _names(tmp_path) == ("src/mine.py",)


def test_without_the_remote_ref_the_local_default_branch_is_the_base(tmp_path: Path) -> None:
    _repo(tmp_path, remote=False)
    _commit(tmp_path, "src/new.py")
    head = git(tmp_path, "rev-parse", "HEAD").strip()
    found = read_survey_range(tmp_path, _CONFIG, "feat_x")
    assert found.names == ("src/new.py",)
    assert found.names_command.startswith(f"git diff --name-only --no-renames dev...{head} -- ")
    assert found.diff_command.startswith(f"git diff dev...{head} -- ")


def test_neither_base_existing_is_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path, remote=False)
    git(tmp_path, "branch", "-q", "-D", "dev")
    with pytest.raises(RecordError) as raised:
        read_survey_range(tmp_path, _CONFIG, "feat_x")
    assert str(raised.value) == (
        f"git rev-parse --verify --quiet 'dev^{{commit}}' in {tmp_path} was refused, as it was for"
        " origin/dev (no message)"
    )


def test_a_refused_call_is_a_record_error_with_gits_first_line(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "checkout", "-q", "--orphan", "feat_y")
    git(tmp_path, "commit", "-q", "-m", "unrelated")
    head = git(tmp_path, "rev-parse", "HEAD").strip()
    with pytest.raises(RecordError) as raised:
        read_survey_range(tmp_path, _CONFIG, "feat_y")
    assert str(raised.value) == (
        f"git diff --name-only --no-renames -z origin/dev...{head} --"
        " ':(top,exclude)state/*feat_y*' ':(top,exclude)state/docs_catalog/reviews/*'"
        f" in {tmp_path} was refused (fatal: origin/dev...{head}: no merge base)"
    )


def test_the_branchs_own_run_artifacts_are_left_out(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "state/docs_catalog/reviews/guide/review_0.md",
        "state/flow_progress/feat_x_progress.md",
        "state/lessons.md",
        "state/task_plans/feat_x/task_1_plan.md",
    )
    assert _names(tmp_path) == ("state/lessons.md",)


def test_a_non_ascii_file_name_is_read_as_it_is(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs/żółw.md")
    assert _names(tmp_path) == ("docs/żółw.md",)
