"""`run_made_list`: whether the uncommitted target list on disk is the text the docs phase itself
would have made from `HEAD`'s.

The rule: the text is rebuilt from `HEAD`'s with the functions that write the list, and the whole of
it must equal the text on disk, so the format has no second copy here. No docs root, and a text
either side that does not parse, are `False`.
- `HEAD` has no section of `run`: the section on disk is added to `HEAD`'s text and the open targets
  before it are taken over, as `host/docs_survey_step.py` does.
- `HEAD`'s section is an empty survey: the run writes nothing more, so the texts must be equal.
- `HEAD`'s section has targets: what the disk shows is replayed on it, in file order. An added entry
  is the index's step or a document a review reported as missed. An entry is ticked only when the
  progress record describes it at a step of `_TICKED_STEPS`: `save` ticks no document whose record
  is at `open`, and the record is cleared only after the tick is committed or the entry is skipped.
  `next` and `save` write the list before they commit it, so an added entry may have any mark.

Deliberately not covered, since the text and the record cannot tell it from the run's own work:
- An edit of the run's own section before its first commit.
- An entry set to `[-]` by hand with a cause.
- An entry added by hand exactly as the run adds the index or a missed document.
- A tick set by hand on the target whose record is past `open`. The run takes that tick for its own:
  at `written` it commits the document without the review still owed, at `failed` without the
  revision still owed, a revision cut short included, at `passed` it commits the document as it
  would have, and at `refused` it closes the target as skipped as it would have.

Reading the list, `HEAD` and the record is the caller's.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    PASSED_STEP,
    REFUSED_STEP,
    WRITTEN_STEP,
    TargetProgress,
    describes,
)
from devscene_flow_host.host.docs_target_edits import (
    MISSED_REASON,
    MissedDocument,
    is_index_step,
    section_text,
    with_index,
    with_missed,
    with_skipped,
    with_taken_over,
    with_written,
)
from devscene_flow_host.host.docs_target_list import with_section
from devscene_flow_host.records.docs_targets import (
    NO_PATH,
    OPEN_MARK,
    SKIPPED_MARK,
    WRITTEN_MARK,
    DocsSection,
    DocsTarget,
    earlier_sections,
    parse_docs_section,
)
from devscene_flow_host.records.errors import RecordError

_TICKED_STEPS: Final = (WRITTEN_STEP, FAILED_STEP, PASSED_STEP, REFUSED_STEP)
# What a `RecordError` names: the function is given the text, not its file.
_LIST: Final = Path("the target list")


def run_made_list(
    head: str | None,
    disk: str,
    *,
    branch: str,
    docs_root: str | None,
    run: str,
    record: TargetProgress | None,
) -> bool:
    if docs_root is None:
        return False
    try:
        if head is None or section_text(head, run=run) is None:
            rebuilt = _surveyed(head, disk, branch, docs_root, run)
        else:
            rebuilt = _replayed(head, disk, docs_root, run, record)
    except (RecordError, ValueError):
        # The edit functions raise `ValueError` for a value the run could not have written.
        return False
    return rebuilt == disk


def _surveyed(head: str | None, disk: str, branch: str, docs_root: str, run: str) -> str | None:
    own = section_text(disk, run=run)
    if own is None:
        return None
    return with_taken_over(with_section(head, branch, own), docs_root, run=run)


def _replayed(
    head: str, disk: str, docs_root: str, run: str, record: TargetProgress | None
) -> str | None:
    """`head` with the run's edits that `disk` shows, or `None` where one is not the run's."""
    held = parse_docs_section(head, _LIST, run=run)
    if held is None:
        return head
    # Only to refuse a malformed section before the run's own.
    earlier_sections(head, _LIST, run=run)
    shown = parse_docs_section(disk, _LIST, run=run)
    if shown is None:
        return None
    text = head
    for target in shown.targets:
        mark = _mark_in(text, target, run)
        if mark is None:
            added = _with_added(text, target, shown, docs_root, run)
            if added is None:
                return None
            text = added
            mark = _mark_in(text, target, run)
        if mark != OPEN_MARK:
            continue
        if target.mark == SKIPPED_MARK:
            text = with_skipped(text, target, target.cause, run=run)
        elif target.mark == WRITTEN_MARK:
            if not _ticked_by_run(record, held.surveyed, target):
                return None
            text = with_written(text, target, run=run)
    return text


def _mark_in(text: str, target: DocsTarget, run: str) -> str | None:
    section = parse_docs_section(text, _LIST, run=run)
    entries = () if section is None else section.targets
    return next(
        (entry.mark for entry in entries if (entry.slug, entry.path) == (target.slug, target.path)),
        None,
    )


def _with_added(
    text: str, target: DocsTarget, shown: DocsSection, docs_root: str, run: str
) -> str | None:
    if is_index_step(target, docs_root):
        return with_index(text, docs_root, run=run)
    for reporter in shown.targets:
        if target.reason == MISSED_REASON.format(reporter=reporter.slug):
            path = None if target.path == NO_PATH else target.path
            missed = MissedDocument(slug=target.slug, reporter=reporter.slug, path=path)
            return with_missed(text, [missed], docs_root, run=run)
    return None


def _ticked_by_run(record: TargetProgress | None, surveyed: str, target: DocsTarget) -> bool:
    return (
        record is not None
        and record.step in _TICKED_STEPS
        and describes(record, surveyed=surveyed, target=target)
    )
