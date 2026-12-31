"""The rule this file exists to enforce: a branch needs a docs survey when it changed any path that
is neither under a listed directory nor has a listed file name, and a directory configured as unset,
empty or `.` covers nothing. A file moved into a listed directory needs one, because
`read_survey_range` gives both its names. The two lists are held whole and in order.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- The range's base, commands, exclusions and refusals: `tests/test_survey_range.py`.
"""

import os
from pathlib import Path
from types import MappingProxyType

import pytest

from devscene_flow_host.host.docs_survey import (
    NO_SURVEY_DIRECTORIES,
    NO_SURVEY_FILE_NAMES,
    needs_survey,
)
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.survey_range import read_survey_range
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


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


def _repo(root: Path) -> None:
    """A `dev` commit holding `src/app.py`, and `feat_x` checked out on it."""
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "src/app.py")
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


def test_the_listed_directories_and_file_names_are_these() -> None:
    assert NO_SURVEY_DIRECTORIES == (
        "<state_dir>/",
        "<docs_root>/",
        "<scripts_dir>/",
        ".claude/",
        ".github/workflows/",
    )
    assert NO_SURVEY_FILE_NAMES == (
        "*.test.*",
        "devscene.config.json",
        "package-lock.json",
        "npm-shrinkwrap.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "bun.lock",
        "bun.lockb",
        "uv.lock",
        "poetry.lock",
        "Pipfile.lock",
        "Cargo.lock",
        "Gemfile.lock",
        "composer.lock",
        "go.sum",
    )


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
        ("docs/żółw.md", False),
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
