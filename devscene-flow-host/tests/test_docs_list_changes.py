"""The rule this file exists to enforce: `run_made_list` holds for every text the docs phase leaves
uncommitted, whichever step it stopped after, and for no text one edit away from such a one.

Each accepted text is built with the real edit functions, as the phase builds it, because the
question is whether the text is theirs. The expected answers are written from the rule.

Deliberately not covered:
- The format of what the edit functions write: `test_docs_target_edits.py`'s and
  `test_docs_target_list.py`'s.
- The hand edits the module's docstring says cannot be told apart.
"""

from typing import Final

import pytest

from devscene_flow_host.host.docs_list_changes import run_made_list
from devscene_flow_host.host.docs_progress import TargetProgress
from devscene_flow_host.host.docs_target_edits import (
    MissedDocument,
    with_index,
    with_missed,
    with_skipped,
    with_taken_over,
    with_written,
)
from devscene_flow_host.host.docs_target_list import (
    SurveyTarget,
    nothing_section,
    targets_section,
    with_section,
)
from devscene_flow_host.records.docs_targets import DocsTarget, review_round_run

_BRANCH: Final = "feat_x"
_ROUND: Final = review_round_run(1)
_EARLIER_SURVEYED: Final = "89abcdef0123456789abcdef0123456789abcdef"
_SURVEYED: Final = "0123456789abcdef0123456789abcdef01234567"


def _survey_target(slug: str) -> SurveyTarget:
    return SurveyTarget(
        action="new", slug=slug, output_path=f"docs/{slug}.md", reason=f"a new {slug}", hints=""
    )


def _target(slug: str, path: str | None = None) -> DocsTarget:
    return DocsTarget(
        mark=" ",
        slug=slug,
        action="new",
        path=path or f"docs/{slug}.md",
        reason="",
        hints="",
        cause="",
    )


def _record(slug: str, step: str, path: str | None = None) -> TargetProgress:
    return TargetProgress(
        surveyed=_SURVEYED,
        slug=slug,
        path=path or f"docs/{slug}.md",
        step=step,
        fixes=0,
        rewrites=0,
        digest=None,
        review_path=None,
        summary=None,
        cause=None,
        missed=(),
        reports=(),
    )


_GUIDE: Final = _target("guide")
_PANEL: Final = _target("panel")
_FLAGS: Final = _target("flags")
_SEARCH: Final = _target("search")
_INDEX: Final = _target("index", "docs/INDEX.md")
_INDEX_PATH: Final = "docs/INDEX.md"

# The task run's section, with one target left open, is another run's to round 1.
_EARLIER: Final = with_section(
    None, _BRANCH, targets_section(_EARLIER_SURVEYED, [_survey_target("old")])
)
_SECTION: Final = targets_section(
    _SURVEYED, [_survey_target(slug) for slug in ("guide", "panel", "flags")], run=_ROUND
)
_HEAD: Final = with_taken_over(with_section(_EARLIER, _BRANCH, _SECTION), "docs", run=_ROUND)
_GUIDE_DONE: Final = with_written(_HEAD, _GUIDE, run=_ROUND)


def _made(
    head: str | None,
    disk: str,
    record: TargetProgress | None = None,
    *,
    docs_root: str | None = "docs",
) -> bool:
    return run_made_list(head, disk, branch=_BRANCH, docs_root=docs_root, run=_ROUND, record=record)


def _written(text: str, target: DocsTarget) -> str:
    return with_written(text, target, run=_ROUND)


def _skipped(text: str, target: DocsTarget) -> str:
    return with_skipped(text, target, "the writer failed", run=_ROUND)


def _missed(text: str, slug: str, path: str | None, reporter: str = "guide") -> str:
    return with_missed(text, [MissedDocument(slug, reporter, path)], "docs", run=_ROUND)


_WITH_SEARCH: Final = _missed(_GUIDE_DONE, "search", "docs/search.md")
_WITH_INDEX: Final = with_index(_GUIDE_DONE, "docs", run=_ROUND)


@pytest.mark.parametrize(
    ("head", "disk"),
    [
        pytest.param(None, with_section(None, _BRANCH, _SECTION), id="no-list-at-head"),
        pytest.param(_EARLIER, _HEAD, id="after-another-run-with-a-target-taken-over"),
        pytest.param(
            None,
            with_section(None, _BRANCH, nothing_section(_SURVEYED, "no changes", run=_ROUND)),
            id="empty-survey",
        ),
    ],
)
def test_a_survey_not_yet_committed_is_the_runs(head: str | None, disk: str) -> None:
    assert _made(head, disk)


def test_the_survey_after_another_run_took_its_open_target_over() -> None:
    # Without this, the case above could hold with nothing taken over.
    assert "  - cause: moved to user_review round 1\n" in _HEAD
    assert _HEAD.count("`old`") == 2


def test_a_list_as_at_head_is_the_runs() -> None:
    assert _made(_HEAD, _HEAD)
    empty = with_section(None, _BRANCH, nothing_section(_SURVEYED, "no changes", run=_ROUND))
    assert _made(empty, empty)


@pytest.mark.parametrize("step", ["written", "failed", "passed", "refused"])
def test_a_tick_beside_its_record_is_the_runs(step: str) -> None:
    assert _made(_HEAD, _GUIDE_DONE, _record("guide", step))


def test_skipped_targets_are_the_runs_without_a_record() -> None:
    one = _skipped(_HEAD, _GUIDE)
    assert _made(_HEAD, one)
    two_and_a_tick = _written(_skipped(one, _PANEL), _FLAGS)
    assert _made(_HEAD, two_and_a_tick, _record("flags", "passed"))


@pytest.mark.parametrize(
    ("disk", "record"),
    [
        pytest.param(_WITH_SEARCH, None, id="missed-open"),
        pytest.param(_skipped(_WITH_SEARCH, _SEARCH), None, id="missed-skipped"),
        pytest.param(
            _written(_WITH_SEARCH, _SEARCH), _record("search", "written"), id="missed-ticked"
        ),
        pytest.param(_missed(_GUIDE_DONE, "history", None), None, id="missed-with-no-path"),
        pytest.param(_WITH_INDEX, None, id="index-open"),
        pytest.param(_skipped(_WITH_INDEX, _INDEX), None, id="index-skipped"),
        pytest.param(
            _written(_WITH_INDEX, _INDEX),
            _record("index", "passed", _INDEX_PATH),
            id="index-ticked",
        ),
        pytest.param(
            _written(_WITH_INDEX, _INDEX),
            _record("index", "refused", _INDEX_PATH),
            id="index-ticked-and-refused",
        ),
        pytest.param(
            _missed(_written(_WITH_INDEX, _INDEX), "search", "docs/search.md", "index"),
            _record("index", "passed", _INDEX_PATH),
            id="missed-by-the-review-of-the-added-index",
        ),
    ],
)
def test_an_added_entry_is_the_runs(disk: str, record: TargetProgress | None) -> None:
    assert _made(_GUIDE_DONE, disk, record)


def test_a_list_with_carriage_returns_is_the_runs() -> None:
    head = _HEAD.replace("\n", "\r\n")
    disk = _missed(_written(_skipped(head, _PANEL), _GUIDE), "search", "docs/search.md")
    assert "\r\n" in disk and "\n" not in disk.replace("\r\n", "")
    assert _made(head, disk, _record("guide", "passed"))
    earlier = _EARLIER.replace("\n", "\r\n")
    surveyed = with_taken_over(with_section(earlier, _BRANCH, _SECTION), "docs", run=_ROUND)
    assert _made(earlier, surveyed)


_BY_HAND: Final = "- [ ] `mine` · new · docs/mine.md\n  - reason: I want it\n  - hints:\n"
_PANEL_ENTRY: Final = "- [ ] `panel` · new · docs/panel.md\n  - reason: a new panel\n  - hints:\n"


@pytest.mark.parametrize(
    ("head", "disk", "record"),
    [
        pytest.param(
            _HEAD, _HEAD.replace("a new panel", "a better panel"), None, id="a-word-in-a-reason"
        ),
        pytest.param(
            _HEAD, _HEAD.replace("a new old", "a new one", 1), None, id="another-runs-section"
        ),
        pytest.param(
            _EARLIER,
            _HEAD.replace("a new old", "a new one", 1),
            None,
            id="another-runs-section-beside-a-survey",
        ),
        pytest.param(_HEAD, _GUIDE_DONE, None, id="a-tick-with-no-record"),
        pytest.param(
            _HEAD, _GUIDE_DONE, _record("guide", "open"), id="a-tick-with-its-record-at-open"
        ),
        pytest.param(
            _HEAD,
            _GUIDE_DONE,
            _record("panel", "passed"),
            id="a-tick-whose-record-names-another-target",
        ),
        pytest.param(
            _GUIDE_DONE, _written(_WITH_INDEX, _INDEX), None, id="the-index-ticked-with-no-record"
        ),
        pytest.param(
            _GUIDE_DONE,
            _written(_WITH_INDEX, _INDEX),
            _record("index", "open", _INDEX_PATH),
            id="the-index-ticked-with-its-record-at-open",
        ),
        pytest.param(_HEAD, f"{_HEAD}{_BY_HAND}", None, id="an-entry-added-by-hand"),
        pytest.param(_HEAD, _HEAD.replace(_PANEL_ENTRY, ""), None, id="an-entry-removed"),
        pytest.param(_GUIDE_DONE, _HEAD, None, id="a-tick-taken-back"),
        pytest.param(_HEAD, "not a list\n", None, id="no-list-on-disk"),
        pytest.param(None, "not a list\n", None, id="no-list-on-disk-or-at-head"),
        pytest.param("not a list\n", "not a list either\n", None, id="no-list-on-either-side"),
    ],
)
def test_one_edit_of_the_users_is_not_the_runs(
    head: str | None, disk: str, record: TargetProgress | None
) -> None:
    # A replacement that found nothing would test the unedited text.
    assert disk != head
    assert not _made(head, disk, record)


def test_a_section_that_does_not_parse_is_not_the_runs() -> None:
    malformed = _HEAD.replace("- [ ] `panel`", "- [?] `panel`")
    assert malformed != _HEAD
    assert not _made(_HEAD, malformed)
    assert not _made(malformed, malformed)
    earlier = _HEAD.replace("- [-] `old`", "- [?] `old`")
    assert earlier != _HEAD
    assert not _made(earlier, earlier)


def test_without_a_docs_root_no_list_is_the_runs() -> None:
    assert not _made(_HEAD, _HEAD, docs_root=None)
    assert not _made(None, with_section(None, _BRANCH, _SECTION), docs_root=None)
