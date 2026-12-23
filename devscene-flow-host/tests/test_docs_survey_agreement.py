"""The rule this file exists to enforce: `host/docs_survey.py` (1) and `records/survey_range.py` (2)
stay equal to `plugin/instructions/docs_phase_instructions.md` → `## What to survey`:
1. The bullets of `### Paths that need no survey` under *"Every path under:"* are
   `NO_SURVEY_DIRECTORIES`, and those under *"Every file, in any directory, named:"* are
   `NO_SURVEY_FILE_NAMES`, each in order.
2. The two commands of **The whole-branch pair**, and those of **The since-last-survey pair**, their
   placeholders filled, are `names_command` and `diff_command` for the same values.

The checks are a source guard, the last resort `.claude/context/conventions.md` → `## The testing
bar` permits: no behavioural test starts a session that reads the instructions. Each check takes the
path of the document it reads; its planted cases copy that document under `tmp_path` with one
literal changed, so no check can pass vacuously. A mismatch is fixed in the copy that drifted, never
here.

Deliberately not covered:
- What the list does: `tests/test_docs_survey.py`.
- What the commands do, and which pair a `since` gives: `tests/test_survey_range.py`.
"""

import os
import re
from pathlib import Path
from types import MappingProxyType

import pytest

from devscene_flow_host.host.docs_survey import NO_SURVEY_DIRECTORIES, NO_SURVEY_FILE_NAMES
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.survey_range import SurveyRange, read_survey_range
from round_fixtures import commit, git

_DOCUMENT = Path(__file__).resolve().parents[2] / "plugin/instructions/docs_phase_instructions.md"
_LIST_HEADING = "### Paths that need no survey"
_DIRECTORIES_LEAD = "Every path under:"
_FILE_NAMES_LEAD = "Every file, in any directory, named:"
_PAIR_LEAD = "- **The whole-branch pair**"
_SINCE_PAIR_LEAD = "- **The since-last-survey pair**"
_BULLET = re.compile(r"- `([^`]+)`")


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _bullets(document: Path, lead: str) -> tuple[str, ...]:
    """The bullets under `lead` in the list's section; one not wholly in backticks is kept as its
    whole line, so it can equal no entry."""
    found: list[str] = []
    in_section = under_lead = False
    for line in document.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            in_section, under_lead = line == _LIST_HEADING, False
        elif in_section and line.startswith("- "):
            if under_lead:
                match = _BULLET.fullmatch(line)
                found.append(line if match is None else match[1])
        elif line:
            under_lead = line == lead
    return tuple(found)


def _list_mismatches(document: Path) -> list[str]:
    mismatches: list[str] = []
    for lead, held in (
        (_DIRECTORIES_LEAD, NO_SURVEY_DIRECTORIES),
        (_FILE_NAMES_LEAD, NO_SURVEY_FILE_NAMES),
    ):
        stated = _bullets(document, lead)
        if not stated:
            mismatches.append(f"'{lead}' lists nothing")
        elif stated != held:
            changed = sorted(set(stated) ^ set(held))
            mismatches.append(f"'{lead}' differs from the host's tuple in {changed}")
    return mismatches


def _stated_pair(document: Path, lead: str) -> list[str]:
    """The `git` lines of the first fenced block after `lead`."""
    commands: list[str] = []
    after_lead = in_fence = False
    for line in document.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not after_lead:
            after_lead = line.startswith(lead)
        elif text.startswith("```"):
            if in_fence:
                break
            in_fence = True
        elif in_fence:
            commands.append(text)
        elif line.startswith(("- ", "#")):
            break
    return commands


def _pair_mismatch(document: Path, built: SurveyRange, since: str | None = None) -> str | None:
    """`since` is the commit `built` was read since; without one the whole-branch pair is held."""
    values = {
        "<state_dir>": "harness-runs",
        "<branch>": "feat_x",
        "<default_branch>": "dev",
        "<end>": built.surveyed,
    }
    lead, pair = _PAIR_LEAD, "whole-branch"
    if since is not None:
        lead, pair = _SINCE_PAIR_LEAD, "since-last-survey"
        values["<base>"] = since
    stated = _stated_pair(document, lead)
    if not stated:
        return f"the {pair} pair states no command"
    for token, value in values.items():
        stated = [command.replace(token, value) for command in stated]
    held = [built.names_command, built.diff_command]
    if stated == held:
        return None
    return f"the {pair} pair states {stated}; the host builds {held}"


def _built(root: Path, *, since: str | None = None) -> SurveyRange:
    """The range of a planted repository whose `origin/dev` is its one commit."""
    root.mkdir()
    git(root, "init", "-q", "-b", "dev")
    (root / "a.md").write_text("a\n", encoding="utf-8")
    commit(root, [root / "a.md"], "a")
    git(root, "update-ref", "refs/remotes/origin/dev", "dev")
    config = HarnessConfig(
        state_dir="harness-runs",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({}),
    )
    return read_survey_range(root, config, "feat_x", since=since)


def _planted(root: Path, old: str, new: str) -> Path:
    text = _DOCUMENT.read_text(encoding="utf-8")
    assert text.count(old) == 1, (
        f"{_DOCUMENT.name} carries {old!r} {text.count(old)} time(s), not once; this case needs a"
        " new change"
    )
    planted = root / _DOCUMENT.name
    planted.write_text(text.replace(old, new), encoding="utf-8")
    return planted


def test_the_list_is_the_instructions() -> None:
    assert _list_mismatches(_DOCUMENT) == []


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        (
            "- `.github/workflows/`\n",
            "- `.github/`\n",
            "'Every path under:' differs from the host's tuple in"
            " ['.github/', '.github/workflows/']",
        ),
        (
            "- `uv.lock`\n",
            "- `uv.toml`\n",
            "'Every file, in any directory, named:' differs from the host's tuple in"
            " ['uv.lock', 'uv.toml']",
        ),
        (
            "- `bun.lock`\n- `bun.lockb`\n",
            "- `bun.lockb`\n- `bun.lock`\n",
            "'Every file, in any directory, named:' differs from the host's tuple in []",
        ),
        (
            "- `go.sum`\n",
            "- `go.sum`\n- any lock file\n",
            "'Every file, in any directory, named:' differs from the host's tuple in"
            " ['- any lock file']",
        ),
    ],
)
def test_a_changed_list_entry_is_reported(
    tmp_path: Path, old: str, new: str, expected: str
) -> None:
    assert _list_mismatches(_planted(tmp_path, old, new)) == [expected]


def test_a_section_with_no_bullet_is_reported(tmp_path: Path) -> None:
    planted = _planted(tmp_path, f"{_LIST_HEADING}\n", "### Paths\n")

    assert _list_mismatches(planted) == [
        "'Every path under:' lists nothing",
        "'Every file, in any directory, named:' lists nothing",
    ]


def test_the_commands_are_the_instructions_whole_branch_pair(tmp_path: Path) -> None:
    mismatch = _pair_mismatch(_DOCUMENT, _built(tmp_path / "repo"))
    assert mismatch is None, mismatch


@pytest.mark.parametrize(
    ("old", "new", "stated_names", "stated_diff"),
    [
        (
            "git diff --name-only --no-renames origin/",
            "git diff --name-only origin/",
            "git diff --name-only origin/dev...{end} -- {excluded}",
            "git diff origin/dev...{end} -- {excluded}",
        ),
        (
            "git diff origin/<default_branch>...<end>",
            "git diff origin/<default_branch>..<end>",
            "git diff --name-only --no-renames origin/dev...{end} -- {excluded}",
            "git diff origin/dev..{end} -- {excluded}",
        ),
    ],
)
def test_a_changed_command_is_reported(
    tmp_path: Path, old: str, new: str, stated_names: str, stated_diff: str
) -> None:
    built = _built(tmp_path / "repo")
    excluded = (
        "':(top,exclude)harness-runs/*feat_x*' ':(top,exclude)harness-runs/docs_catalog/reviews/*'"
    )
    stated = [
        command.format(end=built.surveyed, excluded=excluded)
        for command in (stated_names, stated_diff)
    ]
    held = [
        f"git diff --name-only --no-renames origin/dev...{built.surveyed} -- {excluded}",
        f"git diff origin/dev...{built.surveyed} -- {excluded}",
    ]

    assert _pair_mismatch(_planted(tmp_path, old, new), built) == (
        f"the whole-branch pair states {stated}; the host builds {held}"
    )


def test_a_pair_with_no_command_is_reported(tmp_path: Path) -> None:
    planted = _planted(tmp_path, _PAIR_LEAD, "- **The pair**")

    assert _pair_mismatch(planted, _built(tmp_path / "repo")) == (
        "the whole-branch pair states no command"
    )


def test_the_commands_are_the_instructions_since_last_survey_pair(tmp_path: Path) -> None:
    built = _built(tmp_path / "repo", since="HEAD")
    mismatch = _pair_mismatch(_DOCUMENT, built, since=built.surveyed)
    assert mismatch is None, mismatch


def test_a_changed_since_last_survey_command_is_reported(tmp_path: Path) -> None:
    built = _built(tmp_path / "repo", since="HEAD")
    planted = _planted(tmp_path, "git log -c -p --format=%h ", "git log -p --format=%h ")
    end = built.surveyed
    excluded = (
        "':(top,exclude)harness-runs/*feat_x*' ':(top,exclude)harness-runs/docs_catalog/reviews/*'"
    )
    names = (
        f"git log -c --name-only --no-renames --format= {end}..{end} --not origin/dev -- {excluded}"
    )
    stated = [names, f"git log -p --format=%h {end}..{end} --not origin/dev -- {excluded}"]
    held = [names, f"git log -c -p --format=%h {end}..{end} --not origin/dev -- {excluded}"]

    assert _pair_mismatch(planted, built, since=end) == (
        f"the since-last-survey pair states {stated}; the host builds {held}"
    )


def test_a_since_last_survey_pair_with_no_command_is_reported(tmp_path: Path) -> None:
    built = _built(tmp_path / "repo", since="HEAD")
    planted = _planted(tmp_path, _SINCE_PAIR_LEAD, "- **The pair**")

    assert _pair_mismatch(planted, built, since=built.surveyed) == (
        "the since-last-survey pair states no command"
    )
