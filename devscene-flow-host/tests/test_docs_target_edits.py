"""The rule this file exists to enforce: each function of `host/docs_target_edits.py` changes or
adds its entry in the section of the run it is given and keeps every other byte of the list, gives
the same text when applied twice, and leaves a list `parse_docs_section` reads; `with_taken_over`
moves every target an earlier section left open into the section of the run it is given, losing none
and leaving none open twice; and `taken_over_slugs` names exactly the targets that were moved, or
were missed by the review of one that was.

Every list is literal text in the format `plugin/instructions/docs_phase_instructions.md` →
`## The target list` fixes, and every expected text is a literal written from that format, never
taken from the module's output. The two literals a takeover is told by are compared with that
document, a source guard: no behavioural test starts a session that reads it.

Deliberately not covered:
- Each value `target_entry` refuses in an open entry: `test_docs_target_list.py`'s.
- A malformed section, which is the reader's `RecordError`: `test_docs_targets.py`'s.
"""

from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.docs_target_edits import (
    MISSED_REASON,
    MOVED_CAUSE,
    MissedDocument,
    is_index_step,
    missed_slug,
    section_text,
    taken_over_slugs,
    with_index,
    with_missed,
    with_skipped,
    with_taken_over,
    with_written,
)
from devscene_flow_host.records.docs_targets import (
    TASK_RUN,
    DocsSection,
    DocsTarget,
    SurveySection,
    earlier_sections,
    parse_docs_section,
    review_round_run,
)

_INSTRUCTIONS: Final = (
    Path(__file__).resolve().parents[2] / "plugin/instructions/docs_phase_instructions.md"
)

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


_ROUND_RUN: Final = review_round_run(1)
_TASK_SECTION: Final = f"{_HEAD}{_GUIDE}{_PANEL}"
_ROUND_HEAD: Final = """\

## Survey — user_review round 1
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
"""
_AFTER_ROUND: Final = "\n## Notes\n- [ ] not an entry\n"
_Edit = Callable[[str], str]


def _write_guide(text: str) -> str:
    return with_written(text, _GUIDE_TARGET, run=_ROUND_RUN)


def _skip_guide(text: str) -> str:
    return with_skipped(text, _GUIDE_TARGET, "refused", run=_ROUND_RUN)


def _add_missed(text: str) -> str:
    return with_missed(text, [_SEARCH, _HISTORY], "docs", run=_ROUND_RUN)


def _add_index(text: str) -> str:
    return with_index(text, "docs", run=_ROUND_RUN)


@pytest.mark.parametrize(
    ("edit", "entries"),
    [
        pytest.param(_write_guide, _GUIDE.replace("- [ ]", "- [x]") + _PANEL, id="written"),
        pytest.param(
            _skip_guide,
            _GUIDE.replace("- [ ]", "- [-]") + "  - cause: refused\n" + _PANEL,
            id="skipped",
        ),
        pytest.param(_add_missed, _GUIDE + _PANEL + _MISSED + _MISSED_NO_FILE, id="missed"),
        pytest.param(_add_index, _GUIDE + _PANEL + _INDEX_STEP, id="index"),
    ],
)
def test_a_rounds_edit_changes_its_section_alone(edit: _Edit, entries: str) -> None:
    result = edit(f"{_TASK_SECTION}{_ROUND}{_AFTER_ROUND}")
    expected = f"{_TASK_SECTION}{_ROUND_HEAD}{entries}{_AFTER_ROUND}"
    assert result == expected
    assert edit(result) == expected


def test_what_the_task_section_holds_does_not_keep_an_entry_out_of_the_rounds() -> None:
    task = f"{_HEAD}{_GUIDE}{_MISSED}{_INDEX_STEP}"
    text = f"{task}{_ROUND}"
    assert with_missed(text, [_SEARCH], "docs", run=_ROUND_RUN) == f"{text}{_MISSED}"
    assert with_index(text, "docs", run=_ROUND_RUN) == f"{text}{_INDEX_STEP}"


@pytest.mark.parametrize(
    "edit",
    [
        pytest.param(_write_guide, id="written"),
        pytest.param(_skip_guide, id="skipped"),
        pytest.param(_add_missed, id="missed"),
        pytest.param(_add_index, id="index"),
    ],
)
def test_an_edit_of_a_run_with_no_section_is_a_value_error(edit: _Edit) -> None:
    with pytest.raises(ValueError) as raised:
        edit(_TASK_SECTION)
    assert str(raised.value) == (
        "the target list has no targets under '## Survey — user_review round 1'"
    )


def _taken_over(text: str, run: str = TASK_RUN) -> str:
    """`with_taken_over`'s result, once what every result must hold is checked."""
    path = Path("list.md")
    was_open = {
        target.slug
        for section in earlier_sections(text, path, run=run)
        for target in section.targets
        if target.mark == " "
    }
    result = with_taken_over(text, "docs", run=run)
    assert with_taken_over(result, "docs", run=run) == result
    for section in earlier_sections(result, path, run=run):
        assert all(target.mark != " " for target in section.targets)
    own = parse_docs_section(result, path, run=run)
    held = [] if own is None else [target.slug for target in own.targets]
    assert was_open <= set(held)
    assert len(held) == len(set(held))
    return result


def test_the_open_entries_of_two_earlier_sections_move_and_the_others_stay() -> None:
    text = """\
# Documentation targets — feat_x

## Survey — user_review round 1
- surveyed: 01
- result: targets
- [x] `done` · new · docs/done.md
  - reason: a done page
  - hints:
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: the writer failed

## Survey — user_review round 2
- surveyed: 02
- result: targets
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints:
- [ ] `export` · new · docs/export.md
  - reason: a new format
  - hints: the csv

## Survey — task
- surveyed: 03
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:

## Notes
- [ ] not an entry
"""
    expected = """\
# Documentation targets — feat_x

## Survey — user_review round 1
- surveyed: 01
- result: targets
- [x] `done` · new · docs/done.md
  - reason: a done page
  - hints:
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags
  - cause: moved to task
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: the writer failed

## Survey — user_review round 2
- surveyed: 02
- result: targets
- [-] `search` · update · docs/search.md
  - reason: a new query
  - hints:
  - cause: moved to task
- [-] `export` · new · docs/export.md
  - reason: a new format
  - hints: the csv
  - cause: moved to task

## Survey — task
- surveyed: 03
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints:
- [ ] `export` · new · docs/export.md
  - reason: a new format
  - hints: the csv

## Notes
- [ ] not an entry
"""
    assert _taken_over(text) == expected


@pytest.mark.parametrize("mark", [" ", "x", "-"])
def test_a_slug_both_sections_name_keeps_the_new_entry_alone(mark: str) -> None:
    cause = "  - cause: refused\n" if mark == "-" else ""
    own = f"""\
## Survey — task
- surveyed: 02
- result: targets
- [{mark}] `guide` · update · docs/cli/guide.md
  - reason: a renamed flag
  - hints:
{cause}"""
    text = f"""\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags

{own}"""
    expected = f"""\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the flags
  - cause: moved to task

{own}"""
    assert _taken_over(text) == expected


def test_a_slug_open_in_two_earlier_sections_is_added_once_as_the_first_has_it() -> None:
    text = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: the first
  - hints:

## Survey — user_review round 2
- surveyed: 02
- result: targets
- [ ] `guide` · update · docs/guide.md
  - reason: the second
  - hints:

## Survey — task
- surveyed: 03
- result: none
- reason: no product-code changes
"""
    expected = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [-] `guide` · new · docs/guide.md
  - reason: the first
  - hints:
  - cause: moved to task

## Survey — user_review round 2
- surveyed: 02
- result: targets
- [-] `guide` · update · docs/guide.md
  - reason: the second
  - hints:
  - cause: moved to task

## Survey — task
- surveyed: 03
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: the first
  - hints:
"""
    assert _taken_over(text) == expected


def test_an_entry_goes_before_the_index_the_section_holds() -> None:
    text = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:

## Survey — task
- surveyed: 02
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [ ] `index` · update · docs/INDEX.md
  - reason: a new area
  - hints:
"""
    expected = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
  - cause: moved to task

## Survey — task
- surveyed: 02
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
- [ ] `index` · update · docs/INDEX.md
  - reason: a new area
  - hints:
"""
    assert _taken_over(text) == expected


def test_an_index_taken_over_goes_last() -> None:
    text = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `index` · update · docs/INDEX.md
  - reason: a new area
  - hints:

## Survey — user_review round 2
- surveyed: 02
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:

## Survey — task
- surveyed: 03
- result: targets
- [ ] `login` · update · docs/login.md
  - reason: a new field
  - hints:
"""
    expected = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [-] `index` · update · docs/INDEX.md
  - reason: a new area
  - hints:
  - cause: moved to task

## Survey — user_review round 2
- surveyed: 02
- result: targets
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
  - cause: moved to task

## Survey — task
- surveyed: 03
- result: targets
- [ ] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
- [ ] `index` · update · docs/INDEX.md
  - reason: a new area
  - hints:
"""
    assert _taken_over(text) == expected


def test_an_index_under_another_slug_goes_after_the_one_the_section_holds() -> None:
    earlier = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `contents` · update · docs/INDEX.md
  - reason: a new area
  - hints:
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:

"""
    result = _taken_over(f"{earlier}{_HEAD}{_INDEX}")
    assert _marks(result) == [
        (" ", "guide", "docs/guide.md"),
        (" ", "index", "docs/INDEX.md"),
        (" ", "contents", "docs/INDEX.md"),
    ]


@pytest.mark.parametrize(
    "own",
    [
        pytest.param("- result: none\n- reason: no product-code changes\n", id="nothing"),
        pytest.param("- result: targets\n- [x] `login` · new · docs/login.md\n", id="targets"),
    ],
)
def test_with_nothing_open_before_it_the_text_is_unchanged(own: str) -> None:
    text = f"""\
## Survey — user_review round 1
- surveyed: 01
- result: none
- reason: only tests

## Survey — task
- surveyed: 02
{own}
## Survey — user_review round 2
- surveyed: 03
- result: targets
- [ ] `guide` · new · docs/guide.md
"""
    assert _taken_over(text) == text


def test_an_entry_with_no_reason_is_moved_and_a_cause_it_has_is_not_copied() -> None:
    text = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `guide` · new · docs/guide.md
- [ ] `panel` · update · docs/panel.md
  - cause: left over
  - hints: the filter

## Survey — task
- surveyed: 02
- result: none
- reason: no product-code changes
"""
    expected = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [-] `guide` · new · docs/guide.md
  - cause: moved to task
- [-] `panel` · update · docs/panel.md
  - cause: moved to task
  - hints: the filter

## Survey — task
- surveyed: 02
- result: targets
- [ ] `guide` · new · docs/guide.md
- [ ] `panel` · update · docs/panel.md
  - hints: the filter
"""
    assert _taken_over(text) == expected


_BEFORE: Final = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:

"""
_BEFORE_MOVED: Final = """\
## Survey — user_review round 1
- surveyed: 01
- result: targets
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
  - cause: moved to task

"""
_OWN_NONE: Final = """\
## Survey — task
- surveyed: 02
- result: none
- reason: no product-code changes
"""
_OWN_RECEIVED: Final = """\
## Survey — task
- surveyed: 02
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
"""


@pytest.mark.parametrize("before", ["\n", "\r\n"])
@pytest.mark.parametrize("own", ["\n", "\r\n"])
@pytest.mark.parametrize("final_break", [True, False])
def test_an_added_line_ends_as_its_sections_heading_does(
    before: str, own: str, final_break: bool
) -> None:
    text = _BEFORE.replace("\n", before) + _OWN_NONE.replace("\n", own)
    expected = _BEFORE_MOVED.replace("\n", before) + _OWN_RECEIVED.replace("\n", own)
    if not final_break:
        text, expected = text.removesuffix(own), expected.removesuffix(own)
    assert _taken_over(text) == expected


def test_a_round_takes_over_from_the_task_section_and_an_earlier_round() -> None:
    text = """\
## Survey — task
- surveyed: 01
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:

## Survey — user_review round 1
- surveyed: 02
- result: targets
- [ ] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:

## Survey — user_review round 2
- surveyed: 03
- result: none
- reason: no product-code changes
"""
    expected = """\
## Survey — task
- surveyed: 01
- result: targets
- [-] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
  - cause: moved to user_review round 2

## Survey — user_review round 1
- surveyed: 02
- result: targets
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: moved to user_review round 2

## Survey — user_review round 2
- surveyed: 03
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints:
- [ ] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
"""
    assert _taken_over(text, review_round_run(2)) == expected


def test_a_takeover_with_no_section_of_the_run_is_a_value_error() -> None:
    with pytest.raises(ValueError) as raised:
        with_taken_over(_BEFORE, "docs")
    assert str(raised.value) == "the target list has no section '## Survey — task'"


def test_the_text_of_a_section_ends_before_the_next_heading_with_no_line_break() -> None:
    text = f"{_BEFORE}{_OWN_NONE}\n\n## Notes\n"
    own = "## Survey — task\n- surveyed: 02\n- result: none\n- reason: no product-code changes"
    assert section_text(text) == own
    assert section_text(f"{_BEFORE}{_OWN_NONE}") == own
    assert section_text(text.replace("\n", "\r\n")) == own.replace("\n", "\r\n")
    assert section_text(text, run=review_round_run(1)) == _BEFORE.removesuffix("\n\n")
    assert section_text(text, run=review_round_run(2)) is None


def _moved(slug: str, cause: str, mark: str = "-") -> SurveySection:
    target = DocsTarget(
        mark=mark, slug=slug, action="new", path="docs/a.md", reason="", hints="", cause=cause
    )
    return SurveySection(run="user_review round 1", line=0, surveyed="01", targets=(target,))


def _own(**reasons: str) -> DocsSection:
    targets = tuple(_target(slug, f"docs/{slug}.md", reason) for slug, reason in reasons.items())
    return DocsSection(surveyed="02", targets=targets)


_BY: Final = "reported as missed by the review of "


@pytest.mark.parametrize(
    ("section", "expected"),
    [
        pytest.param(_own(guide="a new command", login="a field"), {"guide"}, id="moved"),
        pytest.param(_own(guide="", search=f"{_BY}guide"), {"guide", "search"}, id="missed"),
        pytest.param(
            _own(export=f"{_BY}search", search=f"{_BY}guide", guide=""),
            {"guide", "search", "export"},
            id="chain-of-two",
        ),
        pytest.param(_own(a=f"{_BY}b", b=f"{_BY}a"), set(), id="name-each-other"),
        pytest.param(
            _own(guide=f"{_BY}search", search=f"{_BY}guide"),
            {"guide", "search"},
            id="name-each-other-one-moved",
        ),
        pytest.param(_own(login="", search=f"{_BY}login"), set(), id="missed-by-another"),
        pytest.param(_own(guide="", search=f"{_BY}guide too"), {"guide"}, id="reason-not-exact"),
        pytest.param(_own(search=f"{_BY}guide"), set(), id="reporter-not-in-the-section"),
    ],
)
def test_a_target_taken_over_is_moved_or_missed_by_one_that_was(
    section: DocsSection, expected: set[str]
) -> None:
    earlier = [_moved("other", "refused"), _moved("guide", "moved to task")]
    assert taken_over_slugs(earlier, section) == expected


@pytest.mark.parametrize(
    "earlier",
    [
        pytest.param(_moved("guide", "moved to user_review round 1"), id="another-run"),
        pytest.param(_moved("guide", "moved to task again"), id="cause-not-exact"),
        pytest.param(_moved("guide", "moved to task", mark=" "), id="not-skipped"),
    ],
)
def test_a_cause_that_does_not_name_the_run_takes_nothing_over(earlier: SurveySection) -> None:
    assert taken_over_slugs([earlier], _own(guide="")) == set()


def test_a_round_is_told_by_its_own_cause() -> None:
    earlier = [_moved("guide", "moved to user_review round 2"), _moved("login", "moved to task")]
    section = _own(guide="", login="")
    assert taken_over_slugs(earlier, section, run=review_round_run(2)) == {"guide"}


def test_the_literals_are_those_of_the_instructions() -> None:
    document = _INSTRUCTIONS.read_text(encoding="utf-8")
    assert f"`{MOVED_CAUSE.format(run='<run>')}`" in document
    assert f"`{MISSED_REASON.format(reporter='<slug>')}`" in document
