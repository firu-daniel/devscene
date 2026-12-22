"""The rule this file exists to enforce: `read_docs_targets` reads the `## Survey — task` section of
the target list `HEAD` holds into written, skipped and open targets or a survey that found nothing;
a list that is absent, uncommitted or without that section is `NoDocsTargetList`, and a malformed
section is a `RecordError` naming the path and the problem. `parse_docs_section` gives the same
section entry by entry, is `None` for no section or nothing to write, and refuses what
`read_docs_targets` refuses. Each reads a user-review round's section instead when `run` names it,
and a malformed one's error always names its heading. `earlier_sections` gives every survey section
before the run's own, or every one when the run has none, and refuses a malformed one among them.
`has_survey_section` is true for a section of any run.
`docs_list_text` is the list on disk with its line endings kept, `None` for a missing file and a
`RecordError` for one that is not UTF-8.

Every list is literal text in the format `plugin/instructions/docs_phase_instructions.md` →
`## The target list` fixes, planted in a repository under `tmp_path` through `round_fixtures`, with
the machine's `git` configuration shut out; every expected value is a literal written from that
format, never taken from the output of the code under test.

Deliberately not covered:
- A `git` failure and a list at `HEAD` that is not UTF-8, which
  `devscene_flow_host.records.git_tracked` raises itself.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.records.docs_targets import (
    DocsSection,
    DocsTarget,
    DocsTargets,
    NoDocsTargetList,
    NothingToDocument,
    SkippedTarget,
    SurveySection,
    docs_list_text,
    earlier_sections,
    has_survey_section,
    parse_docs_section,
    parse_docs_targets,
    read_docs_targets,
    review_round_run,
)
from devscene_flow_host.records.errors import RecordError
from round_fixtures import git

_REL: Final = "state/docs_catalog/feat_x_doc_targets.md"
_TITLE: Final = "# Documentation targets — feat_x\n\n"
_SURVEYED: Final = "- surveyed: 0123456789abcdef0123456789abcdef01234567\n"
_TASK: Final = f"{_TITLE}## Survey — task\n{_SURVEYED}"
_WRITTEN: Final = (
    "- [x] `search-panel` · update · docs/features/search-panel.md\n"
    "  - reason: the panel gained a filter\n"
    "  - hints: src/search/panel.ts\n"
)
_SKIPPED: Final = (
    "- [-] `search-history` · new · docs/features/search-history.md\n"
    "  - reason: a new history list\n"
    "  - hints: src/search/history.ts\n"
    "  - cause: commit refused — error: branch moved\n"
)
_OPEN: Final = (
    "- [ ] `search-index` · new · docs/features/search-index.md\n"
    "  - reason: a new index\n"
    "  - hints:\n"
)
_MISSED: Final = (
    "- [-] `search-filters` · update · none\n"
    "  - reason: reported as missed by the review of search-panel\n"
    "  - hints:\n"
    "  - cause: no single document named search-filters\n"
)
_USER_REVIEW: Final = (
    f"\n## Survey — user_review round 1\n{_SURVEYED}- result: none\n- reason: only tests changed\n"
)
_OTHER_RUN: Final = (
    "## Survey — user_review round 1\n"
    "- surveyed: fedcba9876543210fedcba9876543210fedcba98\n"
    f"- result: targets\n{_OPEN}"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _plant(root: Path, text: str) -> None:
    path = root / _REL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_committed(root: Path, text: str) -> DocsTargets | NothingToDocument | NoDocsTargetList:
    git(root, "init", "-q", "-b", "feat_x")
    _plant(root, text)
    git(root, "add", "--", _REL)
    git(root, "commit", "-q", "-m", "chore: targets")
    return read_docs_targets(root, "state", "feat_x")


def test_targets_are_counted_by_mark_with_each_skips_cause(tmp_path: Path) -> None:
    text = f"{_TASK}- result: targets\n{_WRITTEN}{_SKIPPED}{_OPEN}"
    assert _read_committed(tmp_path, text) == DocsTargets(
        written=1,
        skipped=(SkippedTarget("search-history", "commit refused — error: branch moved"),),
        open=1,
    )


def test_a_survey_that_found_nothing_carries_its_reason(tmp_path: Path) -> None:
    text = f"{_TASK}- result: none\n- reason: no product-code changes\n"
    assert _read_committed(tmp_path, text) == NothingToDocument("no product-code changes")


def test_the_task_section_is_read_and_the_user_review_one_is_not(tmp_path: Path) -> None:
    text = f"{_TASK}- result: targets\n{_WRITTEN}{_USER_REVIEW}{_OPEN}"
    assert _read_committed(tmp_path, text) == DocsTargets(written=1, skipped=(), open=0)


def test_a_list_with_only_a_user_review_section_is_no_list(tmp_path: Path) -> None:
    assert _read_committed(tmp_path, _TITLE + _USER_REVIEW) == NoDocsTargetList()


def test_a_missed_document_with_no_path_is_a_skipped_target(tmp_path: Path) -> None:
    text = f"{_TASK}- result: targets\n{_MISSED}"
    assert _read_committed(tmp_path, text) == DocsTargets(
        written=0,
        skipped=(SkippedTarget("search-filters", "no single document named search-filters"),),
        open=0,
    )


def test_an_uncommitted_list_is_no_list(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "feat_x")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "feat: base")
    _plant(tmp_path, f"{_TASK}- result: targets\n{_WRITTEN}")
    assert read_docs_targets(tmp_path, "state", "feat_x") == NoDocsTargetList()


@pytest.mark.parametrize(
    ("body", "problem"),
    [
        pytest.param(_WRITTEN, "no '- result:' line under '## Survey — task'", id="no-result"),
        pytest.param(
            f"{_WRITTEN}{_USER_REVIEW}",
            "no '- result:' line under '## Survey — task'",
            id="result-in-the-next-section-only",
        ),
        pytest.param(
            "- result: some\n",
            "unknown result 'some' under '## Survey — task'",
            id="unknown-result",
        ),
        pytest.param(
            "- result: targets\n", "no entry under '- result: targets'", id="targets-with-no-entry"
        ),
        pytest.param(
            f"- result: targets\n{_USER_REVIEW}{_OPEN}",
            "no entry under '- result: targets'",
            id="entry-in-the-next-section-only",
        ),
        pytest.param(
            "- result: targets\n- [~] `a` · new · docs/a.md\n",
            "not a valid target entry: '- [~] `a` · new · docs/a.md'",
            id="unknown-mark",
        ),
        pytest.param(
            "- result: targets\n- [x] `a` · new\n",
            "not a valid target entry: '- [x] `a` · new'",
            id="no-path",
        ),
        pytest.param(
            "- result: targets\n- [x] `a` · update · none\n",
            "not a valid target entry: '- [x] `a` · update · none'",
            id="written-with-the-path-none",
        ),
        pytest.param(
            "- result: targets\n- [-] `a` · new · docs/a.md\n  - reason: r\n  - hints:\n"
            + _SKIPPED,
            "the skipped target 'a' has no cause",
            id="skipped-with-no-cause",
        ),
        pytest.param(
            "- result: none\n",
            "'- result: none' has no reason",
            id="none-with-no-reason",
        ),
    ],
)
def test_a_malformed_task_section_is_a_record_error(
    tmp_path: Path, body: str, problem: str
) -> None:
    with pytest.raises(RecordError) as raised:
        _read_committed(tmp_path, _TASK + body)
    assert str(raised.value) == f"{tmp_path / _REL}: {problem}"
    with pytest.raises(RecordError) as raised:
        parse_docs_targets(_TASK + body, Path("list.md"))
    assert str(raised.value) == f"list.md: {problem}"
    with pytest.raises(RecordError) as raised:
        parse_docs_section(_TASK + body, Path("list.md"))
    assert str(raised.value) == f"list.md: {problem}"


def test_each_run_reads_its_own_section(tmp_path: Path) -> None:
    text = (
        f"{_TASK}- result: targets\n{_WRITTEN}\n"
        f"## Survey — user_review round 1\n{_SURVEYED}- result: targets\n{_SKIPPED}\n"
        f"## Survey — user_review round 2\n{_SURVEYED}- result: targets\n{_WRITTEN}{_OPEN}"
    )
    assert _read_committed(tmp_path, text) == DocsTargets(written=1, skipped=(), open=0)
    assert read_docs_targets(tmp_path, "state", "feat_x", run=review_round_run(1)) == DocsTargets(
        written=0,
        skipped=(SkippedTarget("search-history", "commit refused — error: branch moved"),),
        open=0,
    )
    assert read_docs_targets(tmp_path, "state", "feat_x", run=review_round_run(2)) == DocsTargets(
        written=1, skipped=(), open=1
    )
    assert (
        read_docs_targets(tmp_path, "state", "feat_x", run=review_round_run(3))
        == NoDocsTargetList()
    )
    section = parse_docs_section(text, Path("list.md"), run=review_round_run(2))
    assert section is not None
    assert section.follows_another is True
    assert [target.slug for target in section.targets] == ["search-panel", "search-index"]


def test_a_round_is_not_read_from_one_whose_number_it_opens() -> None:
    text = f"{_TITLE}## Survey — user_review round 10\n- result: none\n- reason: only tests\n"
    assert parse_docs_targets(text, Path("list.md"), run=review_round_run(1)) == NoDocsTargetList()


@pytest.mark.parametrize(
    ("body", "problem"),
    [
        pytest.param(
            "", "no '- result:' line under '## Survey — user_review round 2'", id="no-result"
        ),
        pytest.param(
            "- result: some\n",
            "unknown result 'some' under '## Survey — user_review round 2'",
            id="unknown-result",
        ),
        pytest.param(
            "- result: none\n",
            "'- result: none' has no reason, in '## Survey — user_review round 2'",
            id="none-with-no-reason",
        ),
        pytest.param(
            "- result: targets\n",
            "no entry under '- result: targets', in '## Survey — user_review round 2'",
            id="targets-with-no-entry",
        ),
        pytest.param(
            "- result: targets\n- [x] `a` · new\n",
            "not a valid target entry: '- [x] `a` · new', in '## Survey — user_review round 2'",
            id="no-path",
        ),
        pytest.param(
            "- result: targets\n- [-] `a` · new · docs/a.md\n",
            "the skipped target 'a' has no cause, in '## Survey — user_review round 2'",
            id="skipped-with-no-cause",
        ),
    ],
)
def test_a_malformed_round_section_is_a_record_error_naming_its_heading(
    body: str, problem: str
) -> None:
    text = (
        f"{_TASK}- result: targets\n{_WRITTEN}{_USER_REVIEW}\n"
        f"## Survey — user_review round 2\n{_SURVEYED}{body}"
    )
    with pytest.raises(RecordError) as raised:
        parse_docs_targets(text, Path("list.md"), run=review_round_run(2))
    assert str(raised.value) == f"list.md: {problem}"
    with pytest.raises(RecordError) as raised:
        parse_docs_section(text, Path("list.md"), run=review_round_run(2))
    assert str(raised.value) == f"list.md: {problem}"


def test_the_list_on_disk_keeps_its_line_endings(tmp_path: Path) -> None:
    path = tmp_path / "list.md"
    path.write_bytes(b"## Survey \xe2\x80\x94 task\r\n- result: targets\n")
    assert docs_list_text(path) == "## Survey — task\r\n- result: targets\n"


def test_a_list_missing_on_disk_has_no_text(tmp_path: Path) -> None:
    assert docs_list_text(tmp_path / "list.md") is None


def test_a_list_on_disk_that_is_not_utf8_is_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "list.md"
    path.write_bytes(b"\xff")
    with pytest.raises(RecordError) as raised:
        docs_list_text(path)
    assert str(raised.value) == f"{path}: not UTF-8 text"


def test_any_other_error_reading_the_list_on_disk_is_unchanged(tmp_path: Path) -> None:
    with pytest.raises(IsADirectoryError):
        docs_list_text(tmp_path)


def test_a_section_gives_every_field_of_each_entry_in_order() -> None:
    text = f"{_TASK}- result: targets\n{_WRITTEN}{_SKIPPED}{_OPEN}{_MISSED}"
    assert parse_docs_section(text, Path("list.md")) == DocsSection(
        surveyed="0123456789abcdef0123456789abcdef01234567",
        follows_another=False,
        targets=(
            DocsTarget(
                mark="x",
                slug="search-panel",
                action="update",
                path="docs/features/search-panel.md",
                reason="the panel gained a filter",
                hints="src/search/panel.ts",
                cause="",
            ),
            DocsTarget(
                mark="-",
                slug="search-history",
                action="new",
                path="docs/features/search-history.md",
                reason="a new history list",
                hints="src/search/history.ts",
                cause="commit refused — error: branch moved",
            ),
            DocsTarget(
                mark=" ",
                slug="search-index",
                action="new",
                path="docs/features/search-index.md",
                reason="a new index",
                hints="",
                cause="",
            ),
            DocsTarget(
                mark="-",
                slug="search-filters",
                action="update",
                path="none",
                reason="reported as missed by the review of search-panel",
                hints="",
                cause="no single document named search-filters",
            ),
        ),
    )


def test_a_line_the_section_or_an_entry_lacks_is_empty() -> None:
    text = "## Survey — task\n- result: targets\n- [ ] `a` · new · docs/a.md\n"
    assert parse_docs_section(text, Path("list.md")) == DocsSection(
        surveyed="",
        follows_another=False,
        targets=(
            DocsTarget(
                mark=" ", slug="a", action="new", path="docs/a.md", reason="", hints="", cause=""
            ),
        ),
    )


@pytest.mark.parametrize(
    ("before", "after", "follows_another"),
    [
        pytest.param("", _OTHER_RUN, False, id="before-another-runs"),
        pytest.param(_OTHER_RUN, "", True, id="after-another-runs"),
    ],
)
def test_a_section_beside_another_runs_holds_its_own_lines_alone(
    before: str, after: str, follows_another: bool
) -> None:
    text = f"{_TITLE}{before}## Survey — task\n{_SURVEYED}- result: targets\n{_WRITTEN}{after}"
    section = parse_docs_section(text, Path("list.md"))
    assert section is not None
    assert section.surveyed == "0123456789abcdef0123456789abcdef01234567"
    assert section.follows_another is follows_another
    assert [target.slug for target in section.targets] == ["search-panel"]


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(_TITLE + _USER_REVIEW, id="no-task-section"),
        pytest.param(f"{_TASK}- result: none\n- reason: only tests changed\n", id="result-none"),
    ],
)
def test_a_list_with_nothing_to_write_for_the_task_has_no_section(text: str) -> None:
    assert parse_docs_section(text, Path("list.md")) is None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(_TASK, True, id="task-section"),
        pytest.param(_TITLE + _USER_REVIEW, True, id="user-review-section"),
        pytest.param(_TITLE, False, id="title-only"),
        pytest.param("", False, id="empty"),
        pytest.param("- reason: see ## Survey — task\n", False, id="inside-a-line"),
    ],
)
def test_a_survey_section_is_a_line_opening_with_the_prefix(text: str, expected: bool) -> None:
    assert has_survey_section(text) is expected


_INDEX_TARGET: Final = DocsTarget(
    mark=" ",
    slug="search-index",
    action="new",
    path="docs/features/search-index.md",
    reason="a new index",
    hints="",
    cause="",
)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(_TITLE, id="no-section"),
        pytest.param(f"{_TASK}- result: targets\n{_OPEN}", id="only-the-runs-own"),
    ],
)
def test_a_list_with_no_section_before_the_runs_own_gives_none(text: str) -> None:
    assert earlier_sections(text, Path("list.md")) == ()


def test_earlier_sections_are_given_in_order_with_every_field() -> None:
    text = (
        f"## Survey — first\n- surveyed: aaa\n- result: targets\n{_OPEN}"
        "## Survey — second\n- surveyed: bbb\n- result: none\n- reason: only tests\n"
        "## Survey — task\n- surveyed: ccc\n- result: none\n- reason: only tests\n"
    )
    assert earlier_sections(text, Path("list.md")) == (
        SurveySection(run="first", line=0, surveyed="aaa", targets=(_INDEX_TARGET,)),
        SurveySection(run="second", line=6, surveyed="bbb", targets=()),
    )


def test_every_section_is_given_when_the_run_has_none() -> None:
    text = (
        "## Survey — user_review round 1\n- surveyed: aaa\n- result: none\n- reason: r\n"
        f"## Survey — user_review round 2\n- surveyed: bbb\n- result: targets\n{_OPEN}"
    )
    assert earlier_sections(text, Path("list.md")) == (
        SurveySection(run="user_review round 1", line=0, surveyed="aaa", targets=()),
        SurveySection(run="user_review round 2", line=4, surveyed="bbb", targets=(_INDEX_TARGET,)),
    )


@pytest.mark.parametrize(
    "after",
    [
        pytest.param(_OTHER_RUN, id="well-formed"),
        pytest.param("## Survey — user_review round 1\n- result: some\n", id="malformed"),
    ],
)
def test_a_section_after_the_runs_own_is_not_given(after: str) -> None:
    text = f"{_TASK}- result: targets\n{_WRITTEN}{after}"
    assert earlier_sections(text, Path("list.md")) == ()


def test_a_round_is_given_the_tasks_section_and_the_rounds_before_it() -> None:
    text = (
        "## Survey — task\n- surveyed: aaa\n- result: none\n- reason: r\n"
        "## Survey — user_review round 1\n- surveyed: bbb\n- result: none\n- reason: r\n"
        "## Survey — user_review round 2\n- surveyed: ccc\n- result: none\n- reason: r\n"
        "## Survey — user_review round 3\n- surveyed: ddd\n- result: none\n- reason: r\n"
    )
    assert earlier_sections(text, Path("list.md"), run=review_round_run(2)) == (
        SurveySection(run="task", line=0, surveyed="aaa", targets=()),
        SurveySection(run="user_review round 1", line=4, surveyed="bbb", targets=()),
    )


def test_two_sections_under_one_heading_are_both_given_each_with_its_own_lines() -> None:
    text = (
        "## Survey — first\n- surveyed: aaa\n- result: none\n- reason: r\n"
        f"## Survey — first\n- surveyed: bbb\n- result: targets\n{_OPEN}"
    )
    assert earlier_sections(text, Path("list.md")) == (
        SurveySection(run="first", line=0, surveyed="aaa", targets=()),
        SurveySection(run="first", line=4, surveyed="bbb", targets=(_INDEX_TARGET,)),
    )


def test_a_heading_that_is_no_surveys_ends_a_section_and_is_not_given() -> None:
    text = (
        f"## Survey — first\n- surveyed: aaa\n- result: targets\n{_OPEN}"
        f"## Notes\n- result: some\n{_WRITTEN}"
    )
    assert earlier_sections(text, Path("list.md")) == (
        SurveySection(run="first", line=0, surveyed="aaa", targets=(_INDEX_TARGET,)),
    )


@pytest.mark.parametrize(
    ("earlier", "run", "problem"),
    [
        pytest.param(
            "## Survey — task\n- result: targets\n",
            "user_review round 1",
            "no entry under '- result: targets'",
            id="the-tasks",
        ),
        pytest.param(
            "## Survey — first\n- result: targets\n",
            "task",
            "no entry under '- result: targets', in '## Survey — first'",
            id="another-runs",
        ),
    ],
)
def test_a_malformed_earlier_section_is_a_record_error(
    earlier: str, run: str, problem: str
) -> None:
    text = f"{earlier}## Survey — {run}\n- result: none\n- reason: r\n"
    with pytest.raises(RecordError) as raised:
        earlier_sections(text, Path("list.md"), run=run)
    assert str(raised.value) == f"list.md: {problem}"


def test_an_earlier_section_with_no_surveyed_line_gives_an_empty_one() -> None:
    text = "## Survey — first\n- result: none\n- reason: r\n"
    assert earlier_sections(text, Path("list.md")) == (
        SurveySection(run="first", line=0, surveyed="", targets=()),
    )


def test_an_earlier_sections_line_counts_lines_split_at_the_newline_in_a_crlf_text() -> None:
    text = "# T\r\n\r\n## Survey — first\r\n- surveyed: aaa\r\n- result: none\r\n- reason: r\r\n"
    assert text.split("\n")[2] == "## Survey — first\r"
    assert earlier_sections(text, Path("list.md")) == (
        SurveySection(run="first", line=2, surveyed="aaa", targets=()),
    )
