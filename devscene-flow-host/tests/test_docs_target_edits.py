"""The rule this file exists to enforce: each function of `host/docs_target_edits.py` changes or
adds its entry in the `## Survey — task` section and keeps every other byte of the list, gives the
same text when applied twice, and leaves a list `parse_docs_section` reads.

Every list is literal text in the format `plugin/instructions/docs_phase_instructions.md` →
`## The target list` fixes, and every expected text is a literal written from that format, never
taken from the module's output.

Deliberately not covered:
- Each value `target_entry` refuses in an open entry: `test_docs_target_list.py`'s.
- A malformed section, which is the reader's `RecordError`: `test_docs_targets.py`'s.
"""

from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.docs_target_edits import (
    MissedDocument,
    is_index_step,
    missed_slug,
    with_index,
    with_missed,
    with_skipped,
    with_written,
)
from devscene_flow_host.records.docs_targets import DocsTarget, parse_docs_section

_HEAD: Final = """\
# Documentation targets — feat_x

## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
"""
_GUIDE: Final = """\
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags
"""
_PANEL: Final = """\
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: the writer failed
"""
_INDEX: Final = """\
- [ ] `index` · update · docs/INDEX.md
  - reason: a new area
  - hints:
"""
_INDEX_STEP: Final = """\
- [ ] `index` · update · docs/INDEX.md
  - reason: documents written in this section
  - hints:
"""
_MISSED: Final = """\
- [ ] `search` · update · docs/search.md
  - reason: reported as missed by the review of guide
  - hints:
"""
_MISSED_NO_FILE: Final = """\
- [-] `history` · update · none
  - reason: reported as missed by the review of guide
  - hints:
  - cause: no single document named history
"""
# The same slugs and paths again, in a section no edit may touch.
_ROUND: Final = f"""\

## Survey — user_review round 1
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
{_GUIDE}{_PANEL}"""


def _target(slug: str, path: str, reason: str = "") -> DocsTarget:
    return DocsTarget(
        mark=" ", slug=slug, action="update", path=path, reason=reason, hints="", cause=""
    )


def _marks(text: str) -> list[tuple[str, str, str]]:
    section = parse_docs_section(text, Path("list.md"))
    assert section is not None
    return [(target.mark, target.slug, target.path) for target in section.targets]


_GUIDE_TARGET: Final = _target("guide", "docs/guide.md")
_PANEL_TARGET: Final = _target("panel", "docs/panel.md")
_SEARCH: Final = MissedDocument(slug="search", reporter="guide", path="docs/search.md")
_HISTORY: Final = MissedDocument(slug="history", reporter="guide", path=None)


def test_a_written_entry_is_ticked_and_nothing_else_changes() -> None:
    ticked = _GUIDE.replace("- [ ]", "- [x]")
    expected = f"{_HEAD}{ticked}{_PANEL}{_ROUND}"
    result = with_written(f"{_HEAD}{_GUIDE}{_PANEL}{_ROUND}", _GUIDE_TARGET)
    assert result == expected
    assert with_written(result, _GUIDE_TARGET) == expected
    assert _marks(result) == [("x", "guide", "docs/guide.md"), ("-", "panel", "docs/panel.md")]


def test_a_skipped_entry_becomes_written_and_keeps_its_lines() -> None:
    result = with_written(f"{_HEAD}{_PANEL}", _PANEL_TARGET)
    assert result == f"{_HEAD}{_PANEL.replace('- [-]', '- [x]')}"
    assert _marks(result) == [("x", "panel", "docs/panel.md")]


@pytest.mark.parametrize("mark", [" ", "x"])
def test_a_skipped_entry_gains_its_cause_after_its_other_lines(mark: str) -> None:
    entry = _GUIDE.replace("- [ ]", f"- [{mark}]")
    expected = f"""\
{_HEAD}- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags
  - cause: commit refused  branch moved
{_PANEL}{_ROUND}"""
    cause = " commit refused\r\nbranch moved\n"
    result = with_skipped(f"{_HEAD}{entry}{_PANEL}{_ROUND}", _GUIDE_TARGET, cause)
    assert result == expected
    assert with_skipped(result, _GUIDE_TARGET, cause) == expected
    assert _marks(result) == [("-", "guide", "docs/guide.md"), ("-", "panel", "docs/panel.md")]


def test_a_cause_the_entry_has_is_replaced() -> None:
    expected = f"""\
{_HEAD}{_GUIDE}- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: the review failed
{_ROUND}"""
    text = f"{_HEAD}{_GUIDE}{_PANEL}{_ROUND}"
    result = with_skipped(text, _PANEL_TARGET, "the review failed")
    assert result == expected
    assert _marks(result) == [(" ", "guide", "docs/guide.md"), ("-", "panel", "docs/panel.md")]


def test_an_empty_cause_is_a_value_error() -> None:
    with pytest.raises(ValueError) as raised:
        with_skipped(f"{_HEAD}{_GUIDE}", _GUIDE_TARGET, " \n")
    assert str(raised.value) == "a skipped target needs a cause"


@pytest.mark.parametrize(
    ("target", "message"),
    [
        pytest.param(
            _target("guide", "docs/other.md"),
            "the target list has no entry 'guide' for 'docs/other.md'",
            id="another-path",
        ),
        pytest.param(
            _target("other", "docs/guide.md"),
            "the target list has no entry 'other' for 'docs/guide.md'",
            id="another-slug",
        ),
        pytest.param(
            _PANEL_TARGET,
            "the target list has no entry 'panel' for 'docs/panel.md'",
            id="only-in-another-section",
        ),
    ],
)
def test_an_entry_the_section_does_not_hold_is_a_value_error(
    target: DocsTarget, message: str
) -> None:
    text = f"{_HEAD}{_GUIDE}{_ROUND}"
    with pytest.raises(ValueError) as raised:
        with_written(text, target)
    assert str(raised.value) == message
    with pytest.raises(ValueError) as raised:
        with_skipped(text, target, "a cause")
    assert str(raised.value) == message


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("", id="empty"),
        pytest.param("# Documentation targets — feat_x\n", id="no-section"),
        pytest.param(
            "## Survey — task\n- surveyed: 01\n- result: none\n- reason: no changes\n",
            id="nothing-to-document",
        ),
    ],
)
def test_a_text_with_no_task_targets_is_a_value_error(text: str) -> None:
    with pytest.raises(ValueError) as raised:
        with_index(text, "docs")
    assert str(raised.value) == "the target list has no targets under '## Survey — task'"


def test_a_slug_given_twice_is_told_apart_by_its_path() -> None:
    other = _GUIDE.replace("docs/guide.md", "docs/cli/guide.md")
    result = with_written(f"{_HEAD}{_GUIDE}{other}", _target("guide", "docs/cli/guide.md"))
    assert result == f"{_HEAD}{_GUIDE}{other.replace('- [ ]', '- [x]')}"
    assert _marks(result) == [(" ", "guide", "docs/guide.md"), ("x", "guide", "docs/cli/guide.md")]


def test_an_entry_listed_twice_is_changed_in_both_places() -> None:
    text = f"{_HEAD}{_GUIDE}{_GUIDE}"
    ticked = _GUIDE.replace("- [ ]", "- [x]")
    skipped = _GUIDE.replace("- [ ]", "- [-]") + "  - cause: refused\n"
    assert with_written(text, _GUIDE_TARGET) == f"{_HEAD}{ticked}{ticked}"
    assert with_skipped(text, _GUIDE_TARGET, "refused") == f"{_HEAD}{skipped}{skipped}"


def test_missed_documents_are_added_after_the_last_entry() -> None:
    expected = f"{_HEAD}{_GUIDE}{_MISSED}{_MISSED_NO_FILE}{_ROUND}"
    result = with_missed(f"{_HEAD}{_GUIDE}{_ROUND}", [_SEARCH, _HISTORY], "docs")
    assert result == expected
    assert with_missed(result, [_SEARCH, _HISTORY], "docs") == expected
    assert _marks(result) == [
        (" ", "guide", "docs/guide.md"),
        (" ", "search", "docs/search.md"),
        ("-", "history", "none"),
    ]


def test_missed_documents_are_added_before_the_index() -> None:
    result = with_missed(f"{_HEAD}{_GUIDE}{_INDEX}{_ROUND}", [_SEARCH, _HISTORY], "docs/")
    assert result == f"{_HEAD}{_GUIDE}{_MISSED}{_MISSED_NO_FILE}{_INDEX}{_ROUND}"
    assert [slug for _, slug, _ in _marks(result)] == ["guide", "search", "history", "index"]


@pytest.mark.parametrize(
    "held",
    [
        pytest.param(MissedDocument("guide", "panel", "docs/cli/guide.md"), id="slug"),
        pytest.param(MissedDocument("`guide`", "panel", None), id="slug-in-backticks"),
        pytest.param(MissedDocument("the-guide", "panel", "docs/guide.md"), id="path"),
    ],
)
def test_a_missed_document_the_section_holds_is_not_added(held: MissedDocument) -> None:
    text = f"{_HEAD}{_GUIDE}{_ROUND}"
    assert with_missed(text, [held], "docs") == text
    result = with_missed(text, [held, _SEARCH], "docs")
    assert result == f"{_HEAD}{_GUIDE}{_MISSED}{_ROUND}"


def test_a_document_missed_twice_is_added_once() -> None:
    again = MissedDocument(slug="search", reporter="panel", path="docs/search.md")
    result = with_missed(f"{_HEAD}{_GUIDE}", [_SEARCH, again], "docs")
    assert result == f"{_HEAD}{_GUIDE}{_MISSED}"


def test_a_missed_slug_is_added_without_its_backticks_and_white_space() -> None:
    missed = MissedDocument(slug=" ` search`\n", reporter="guide", path="docs/search.md")
    result = with_missed(f"{_HEAD}{_GUIDE}", [missed], "docs")
    assert result == f"{_HEAD}{_GUIDE}{_MISSED}"
    assert _marks(result)[-1] == (" ", "search", "docs/search.md")


@pytest.mark.parametrize(
    "slug",
    [
        pytest.param("", id="empty"),
        pytest.param(" \n", id="white-space"),
        pytest.param("```", id="backticks"),
        pytest.param("a`b", id="backtick-inside"),
        pytest.param("a\ud800b", id="not-encodable"),
    ],
)
def test_a_slug_the_list_cannot_hold_is_left_out_alone(slug: str) -> None:
    assert missed_slug(slug) is None
    refused = MissedDocument(slug=slug, reporter="guide", path=None)
    result = with_missed(f"{_HEAD}{_GUIDE}", [_SEARCH, refused, _HISTORY], "docs")
    assert result == f"{_HEAD}{_GUIDE}{_MISSED}{_MISSED_NO_FILE}"


def test_a_missed_slug_is_flattened_and_stripped() -> None:
    assert missed_slug("search") == "search"
    assert missed_slug("\t` `search\npanel` ` ") == "search panel"


def test_the_index_is_added_last() -> None:
    expected = f"{_HEAD}{_GUIDE}{_PANEL}{_INDEX_STEP}{_ROUND}"
    result = with_index(f"{_HEAD}{_GUIDE}{_PANEL}{_ROUND}", "docs")
    assert result == expected
    assert with_index(result, "docs") == expected
    assert _marks(result)[-1] == (" ", "index", "docs/INDEX.md")


def test_an_index_the_survey_listed_is_not_added_again() -> None:
    text = f"{_HEAD}{_GUIDE}{_INDEX}"
    assert with_index(text, "docs") == text


def test_the_index_step_is_the_index_path_with_its_reason() -> None:
    reason = "documents written in this section"
    assert is_index_step(_target("index", "docs/INDEX.md", reason), "docs")
    assert is_index_step(_target("index", "docs/INDEX.md", reason), "docs/")
    assert not is_index_step(_target("index", "docs/INDEX.md", "a new area"), "docs")
    assert not is_index_step(_target("index", "docs/cli/INDEX.md", reason), "docs")


def test_carriage_returns_and_bytes_outside_the_entry_are_kept() -> None:
    before = "odd  \r\n\udcff\tbytes\n\n"
    after = "\r\n  \r\nprose\r\n## Notes\n- [ ] not an entry"
    head = _HEAD.replace("\n", "\r\n")
    guide, panel = _GUIDE.replace("\n", "\r\n"), _PANEL.replace("\n", "\r\n")
    text = f"{before}{head}{guide}{panel}{after}"

    written = with_written(text, _GUIDE_TARGET)
    assert written == f"{before}{head}{guide.replace('- [ ]', '- [x]')}{panel}{after}"
    assert _marks(written) == [("x", "guide", "docs/guide.md"), ("-", "panel", "docs/panel.md")]

    skipped = with_skipped(text, _GUIDE_TARGET, "refused")
    guide_skipped = guide.replace("- [ ]", "- [-]") + "  - cause: refused\r\n"
    assert skipped == f"{before}{head}{guide_skipped}{panel}{after}"
    assert _marks(skipped) == [("-", "guide", "docs/guide.md"), ("-", "panel", "docs/panel.md")]

    replaced = with_skipped(text, _PANEL_TARGET, "refused")
    panel_replaced = panel.replace("the writer failed", "refused")
    assert replaced == f"{before}{head}{guide}{panel_replaced}{after}"

    missed = with_missed(text, [_SEARCH], "docs")
    missed_entry = _MISSED.replace("\n", "\r\n")
    assert missed == f"{before}{head}{guide}{panel}{missed_entry}{after}"
    assert _marks(missed)[-1] == (" ", "search", "docs/search.md")

    indexed = with_index(text, "docs")
    index_entry = _INDEX_STEP.replace("\n", "\r\n")
    assert indexed == f"{before}{head}{guide}{panel}{index_entry}{after}"
    assert _marks(indexed)[-1] == (" ", "index", "docs/INDEX.md")


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_a_text_with_no_final_line_break_gains_none(newline: str) -> None:
    text = f"{_HEAD}{_GUIDE}".replace("\n", newline).removesuffix(newline)
    skipped = _GUIDE.replace("- [ ]", "- [-]") + "  - cause: refused"
    expected = f"{_HEAD}{skipped}".replace("\n", newline)
    assert with_skipped(text, _GUIDE_TARGET, "refused") == expected
    indexed = f"{_HEAD}{_GUIDE}{_INDEX_STEP}".replace("\n", newline).removesuffix(newline)
    assert with_index(text, "docs") == indexed
