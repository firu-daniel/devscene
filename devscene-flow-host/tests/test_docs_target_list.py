"""The rule this file exists to enforce: `host/docs_target_list.py` builds a run's section of the
target list in the format `plugin/instructions/docs_phase_instructions.md` →
`## The target list` fixes, adds it to a list without changing a byte already there, refuses with a
one-line `ValueError` every value the reader would refuse or misread, and what it builds reads back
through `records/docs_targets.py`.

Every expected text is a literal written from that format, never taken from the module's output.

Deliberately not covered:
- Writing and committing the list, which the module does not do.
"""

import os
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.docs_target_list import (
    SurveyTarget,
    nothing_section,
    targets_section,
    with_section,
)
from devscene_flow_host.records.docs_targets import (
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    read_docs_targets,
    review_round_run,
)
from round_fixtures import git

_COMMIT: Final = "0123456789abcdef0123456789abcdef01234567"
_GUIDE: Final = SurveyTarget(
    action="new",
    slug="guide",
    output_path="docs/guide.md",
    reason="a new command",
    hints="the command's flags",
)
_INDEX: Final = SurveyTarget(
    action="update",
    slug="index",
    output_path="docs/INDEX.md",
    reason="the index lists every document",
    hints="",
)
_TARGETS_SECTION: Final = """\
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [ ] `index` · update · docs/INDEX.md
  - reason: the index lists every document
  - hints:"""
_NONE_SECTION: Final = """\
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: none
- reason: no product-code changes"""
_TARGETS_LIST: Final = """\
# Documentation targets — feat_docs

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [ ] `index` · update · docs/INDEX.md
  - reason: the index lists every document
  - hints:
"""
_NONE_LIST: Final = """\
# Documentation targets — feat_docs

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: none
- reason: no product-code changes
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _read_committed(root: Path, text: str) -> DocsTargets | NothingToDocument | NoDocsTargetList:
    rel = "state/docs_catalog/feat_docs_doc_targets.md"
    git(root, "init", "-q", "-b", "feat_docs")
    path = root / rel
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    git(root, "add", "--", rel)
    git(root, "commit", "-q", "-m", "chore: targets")
    return read_docs_targets(root, "state", "feat_docs")


def test_a_targets_section_lists_each_target_open() -> None:
    assert targets_section(_COMMIT, [_GUIDE, _INDEX]) == _TARGETS_SECTION


def test_a_nothing_section_carries_its_reason() -> None:
    assert nothing_section(_COMMIT, "no product-code changes") == _NONE_SECTION


def test_a_rounds_targets_section_differs_in_its_heading_alone() -> None:
    assert targets_section(_COMMIT, [_GUIDE], run=review_round_run(2)) == (
        "## Survey — user_review round 2\n"
        "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
        "- result: targets\n"
        "- [ ] `guide` · new · docs/guide.md\n"
        "  - reason: a new command\n"
        "  - hints: the command's flags"
    )


def test_a_rounds_nothing_section_differs_in_its_heading_alone() -> None:
    section = nothing_section(_COMMIT, "no product-code changes", run=review_round_run(2))
    assert section == (
        "## Survey — user_review round 2\n"
        "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
        "- result: none\n"
        "- reason: no product-code changes"
    )


def test_a_new_list_opens_with_its_title() -> None:
    assert with_section(None, "feat_docs", _TARGETS_SECTION) == _TARGETS_LIST
    assert with_section(None, "feat_docs", _NONE_SECTION) == _NONE_LIST
    assert with_section("", "feat_docs", _NONE_SECTION) == _NONE_LIST


@pytest.mark.parametrize(
    ("existing", "expected"),
    [
        pytest.param("# T", "# T\n\n## S\n- a\n", id="no-final-newline"),
        pytest.param("# T\n", "# T\n\n## S\n- a\n", id="one-final-newline"),
        pytest.param("# T\n\n", "# T\n\n## S\n- a\n", id="a-blank-line-already"),
        pytest.param("# T  \r\n- x\n", "# T  \r\n- x\n\n## S\n- a\n", id="odd-bytes-kept"),
    ],
)
def test_a_section_is_appended_after_one_blank_line(existing: str, expected: str) -> None:
    assert with_section(existing, "feat_docs", "## S\n- a") == expected
    assert with_section(existing, "feat_docs", "## S\n- a\n") == expected


def test_a_token_inside_a_value_stays_literal() -> None:
    target = replace(_GUIDE, output_path="docs/<reason>.md", reason="<hints> and <entries>")
    assert targets_section(_COMMIT, [target]) == (
        "## Survey — task\n"
        "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
        "- result: targets\n"
        "- [ ] `guide` · new · docs/<reason>.md\n"
        "  - reason: <hints> and <entries>\n"
        "  - hints: the command's flags"
    )
    assert nothing_section(_COMMIT, "<reason>").endswith("\n- reason: <reason>")


def test_a_value_is_flattened_to_one_line_and_stripped() -> None:
    target = SurveyTarget(
        action=" new\n",
        slug=" guide ",
        output_path="docs/guide.md\n",
        reason="a new\n## Survey — task",
        hints=" \n",
    )
    assert targets_section(f"{_COMMIT}\n", [target]) == (
        "## Survey — task\n"
        "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
        "- result: targets\n"
        "- [ ] `guide` · new · docs/guide.md\n"
        "  - reason: a new ## Survey — task\n"
        "  - hints:"
    )


@pytest.mark.parametrize(
    ("targets", "message"),
    [
        pytest.param([], "a targets section needs at least one target", id="no-targets"),
        pytest.param(
            [replace(_GUIDE, action="delete")],
            "the target 'guide' has the action 'delete', not new or update",
            id="unknown-action",
        ),
        pytest.param([replace(_GUIDE, slug=" \n")], "a target has an empty slug", id="empty-slug"),
        pytest.param(
            [replace(_GUIDE, slug="a`b")], "the slug 'a`b' holds a backtick", id="backtick-slug"
        ),
        pytest.param(
            [replace(_GUIDE, output_path=" ")],
            "the target 'guide' has an empty path",
            id="empty-path",
        ),
        pytest.param(
            [replace(_GUIDE, output_path=" none\n")],
            "the target 'guide' has the path 'none'",
            id="path-none",
        ),
        pytest.param(
            [replace(_GUIDE, reason="\n")],
            "the target 'guide' has an empty reason",
            id="empty-reason",
        ),
        pytest.param(
            [_GUIDE, replace(_INDEX, slug="guide ")],
            "the slug 'guide' is given twice",
            id="slug-twice",
        ),
    ],
)
def test_a_target_the_reader_would_refuse_is_a_value_error(
    targets: list[SurveyTarget], message: str
) -> None:
    with pytest.raises(ValueError) as raised:
        targets_section(_COMMIT, targets)
    assert str(raised.value) == message


def test_nothing_to_document_with_no_reason_is_a_value_error() -> None:
    with pytest.raises(ValueError) as raised:
        nothing_section(_COMMIT, " \n")
    assert str(raised.value) == "a survey with nothing to document needs a reason"


def test_a_built_list_of_targets_reads_back_as_open_targets(tmp_path: Path) -> None:
    text = with_section(None, "feat_docs", targets_section(_COMMIT, [_GUIDE, _INDEX]))
    assert _read_committed(tmp_path, text) == DocsTargets(written=0, skipped=(), open=2)


def test_a_built_list_with_nothing_to_document_reads_back_with_its_reason(tmp_path: Path) -> None:
    text = with_section(None, "feat_docs", nothing_section(_COMMIT, "no product-code changes"))
    assert _read_committed(tmp_path, text) == NothingToDocument("no product-code changes")
