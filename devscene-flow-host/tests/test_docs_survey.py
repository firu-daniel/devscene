"""The rule this file exists to enforce: a branch needs a docs survey when it changed any path that
is neither under a listed directory nor has a listed file name, and a directory configured as unset,
empty or `.` covers nothing. `read_survey_range` reads the branch's changed paths from the merge
base with `origin/<default>`, or with `<default>` when git does not know the first, up to `HEAD`,
both names of a renamed file among them and the branch's own run artifacts left out. A refused git
call and neither base existing raise `RecordError` with a one-line message.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test. A commit id is read back from the planted repository.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged.
- Whether the list and the commands are the instructions': `tests/test_docs_survey_agreement.py`.
"""

import os
from pathlib import Path
from types import MappingProxyType

import pytest

from devscene_flow_host.host.docs_survey import SurveyRange, needs_survey, read_survey_range
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # Git's own error line is part of an asserted message.
    monkeypatch.setenv("LC_ALL", "C")


def _config(
    *, state_dir: str = "state", scripts_dir: str = "scripts", docs_root: str | None = "docs"
) -> HarnessConfig:
    return HarnessConfig(
        state_dir=state_dir,
        scripts_dir=scripts_dir,
        default_branch="dev",
        phases=MappingProxyType({}),
        docs_root=docs_root,
    )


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
    return read_survey_range(root, _config(), "feat_x").names


def test_a_branch_of_only_listed_paths_needs_no_survey(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        ".claude/CLAUDE.md",
        ".github/workflows/ci.yml",
        "devscene.config.json",
        "docs/guide.md",
        "scripts/lib/a.sh",
        "src/app.test.ts",
        "state/lessons.md",
    )
    names = _names(tmp_path)
    assert names == (
        ".claude/CLAUDE.md",
        ".github/workflows/ci.yml",
        "devscene.config.json",
        "docs/guide.md",
        "scripts/lib/a.sh",
        "src/app.test.ts",
        "state/lessons.md",
    )
    assert needs_survey(names, _config()) is False


def test_one_unlisted_path_among_listed_ones_needs_a_survey(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "docs/guide.md", "src/new.py", "uv.lock")
    names = _names(tmp_path)
    assert names == ("docs/guide.md", "src/new.py", "uv.lock")
    assert needs_survey(names, _config()) is True


def test_a_branch_with_no_change_needs_no_survey(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert _names(tmp_path) == ()
    assert needs_survey((), _config()) is False


def test_a_product_file_moved_into_a_listed_directory_needs_a_survey(tmp_path: Path) -> None:
    _repo(tmp_path)
    (tmp_path / ".claude").mkdir()
    git(tmp_path, "mv", "src/app.py", ".claude/app.py")
    git(tmp_path, "commit", "-q", "-m", "move")
    names = _names(tmp_path)
    assert names == (".claude/app.py", "src/app.py")
    assert needs_survey(names, _config()) is True


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("packages/api/uv.lock", False),
        ("packages/api/go.sum", False),
        ("uv.lock/notes.md", True),
        ("UV.LOCK", True),
        ("src/latest.py", True),
        ("docs", True),
        ("docsite/a.md", True),
        ("src/docs/a.md", True),
        (".github/CODEOWNERS", True),
    ],
)
def test_a_path_is_placed_by_its_directory_or_its_last_segment(name: str, expected: bool) -> None:
    assert needs_survey((name,), _config()) is expected


@pytest.mark.parametrize("docs_root", [None, "", "."])
def test_a_docs_root_naming_no_directory_covers_nothing(docs_root: str | None) -> None:
    config = _config(docs_root=docs_root)
    assert needs_survey(("docs/guide.md",), config) is True
    assert needs_survey(("src/app.py",), config) is True
    assert needs_survey(("scripts/a.sh",), config) is False


def test_a_state_or_scripts_directory_of_the_root_covers_nothing() -> None:
    assert needs_survey(("src/app.py",), _config(state_dir=".", scripts_dir=".")) is True


def test_the_range_is_read_from_the_remote_base_up_to_head(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "src/first.py")
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "HEAD")
    _commit(tmp_path, "src/second.py")
    head = git(tmp_path, "rev-parse", "HEAD").strip()
    excluded = "':(top,exclude)state/*feat_x*' ':(top,exclude)state/docs_catalog/reviews/*'"
    assert read_survey_range(tmp_path, _config(), "feat_x") == SurveyRange(
        surveyed=head,
        names=("src/second.py",),
        names_command=f"git diff --name-only --no-renames origin/dev...{head} -- {excluded}",
        diff_command=f"git diff origin/dev...{head} -- {excluded}",
    )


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
    found = read_survey_range(tmp_path, _config(), "feat_x")
    assert found.names == ("src/new.py",)
    assert found.names_command.startswith(f"git diff --name-only --no-renames dev...{head} -- ")
    assert found.diff_command.startswith(f"git diff dev...{head} -- ")


def test_neither_base_existing_is_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path, remote=False)
    git(tmp_path, "branch", "-q", "-D", "dev")
    with pytest.raises(RecordError) as raised:
        read_survey_range(tmp_path, _config(), "feat_x")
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
        read_survey_range(tmp_path, _config(), "feat_y")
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
    names = _names(tmp_path)
    assert names == ("docs/żółw.md",)
    assert needs_survey(names, _config()) is False
