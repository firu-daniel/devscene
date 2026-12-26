"""The edits of a run's section in a target list's text, `run` naming the run. `with_written` and
`with_skipped` mark an entry, `with_missed` and `with_index` add entries, and `with_taken_over`
moves in every target an earlier section left open. `missed_slug` cleans a reported slug,
`is_index_step` tells the entry `with_index` adds from one the survey listed, `index_path` gives the
index's repo-relative path, `section_text` gives a run's section as it stands, and
`taken_over_slugs` tells which of its targets were taken over.

The rule: the format is `plugin/instructions/docs_phase_instructions.md` → `## The target list`,
read as `records/docs_targets.py` reads it, and every byte outside the changed or added entry is
kept.
- `with_written`, `with_skipped`, `with_missed` and `with_index` read and change the section of
  `run` alone, also where another section holds the same slug and path.
- An entry is found by its slug and path together, whatever its mark; none is a `ValueError`. Where
  the section holds that pair twice, both are changed, so the second is not written again.
- A new entry is built by `docs_target_list.py` → `target_entry`, with the line ending of the
  section's heading.
- Applying an edit twice gives the text of applying it once: `with_missed` leaves out a slug or a
  path the section holds, `with_index` adds nothing where an entry has the index's path, and
  `with_taken_over` leaves no earlier entry open.
- A slug an agent reported never raises: `with_missed` leaves out one that `missed_slug` refuses.
- A text with no section of targets for `run` is a `ValueError`; a malformed section, one with no
  entry included, is the reader's `RecordError`.

The rule of a takeover, that document's **Carry open entries over.** and its two conditions of a
carried target, holds for any `run`:
- Every open entry of a section before the run's own is marked skipped there with `MOVED_CAUSE`. Its
  own lines, less a cause, are copied into the run's section unless that holds the slug, whatever
  the mark and path. An entry for the index stays last.
- A `result: none` section that receives an entry becomes `result: targets`, with no reason.
- A text without the run's section is a `ValueError`.
- An entry was taken over when an earlier section says it moved to this very run, or when the review
  of a target taken over reported it as missed, through any number of steps.

Deliberately not covered:
- Reading and writing the list, and finding the file a missed slug names: the caller's.
- Whether a path is under the docs root.
- An entry under `result: none`, which the reader ignores: it is neither moved nor compared.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.docs_target_list import (
    INDEX_FILENAME,
    SurveyTarget,
    cause_line,
    marked,
    target_entry,
)
from devscene_flow_host.records.docs_targets import (
    CAUSE_PREFIX,
    ENTRY_PREFIX,
    NO_PATH,
    OPEN_MARK,
    REASON_PREFIX,
    RESULT_PREFIX,
    RESULT_TARGETS,
    SECTION_PREFIX,
    SKIPPED_MARK,
    SURVEY_HEADING_PREFIX,
    SURVEYED_PREFIX,
    TASK_RUN,
    WRITTEN_MARK,
    DocsSection,
    DocsTarget,
    SurveySection,
    earlier_sections,
    parse_docs_section,
)
from devscene_flow_host.records.text import one_line

INDEX_SLUG: Final = "index"
INDEX_REASON: Final = "documents written in this section"
MISSED_REASON: Final = "reported as missed by the review of {reporter}"
MOVED_CAUSE: Final = "moved to {run}"
NO_DOCUMENT_CAUSE: Final = "no single document named {slug}"
_UPDATE: Final = "update"
_ENTRY_LINE_INDENT: Final = "  "
_FIELD_PREFIXES: Final = (SURVEYED_PREFIX, RESULT_PREFIX, REASON_PREFIX)
# What a `RecordError` names: these functions are given the text, not its file.
_LIST: Final = Path("the target list")
_AROUND_SLUG: Final = re.compile(r"\A[\s`]+|[\s`]+\Z")


@dataclass(frozen=True)
class MissedDocument:
    """`path` is `None` when no single file bears the name."""

    slug: str
    reporter: str
    path: str | None


@dataclass(frozen=True)
class _Entry:
    """`start` is the entry's first line, `own` the indented lines under it, `end` the line after
    its last, `cause` its cause line."""

    target: DocsTarget
    start: int
    own: tuple[int, ...]
    end: int
    cause: int | None


@dataclass(frozen=True)
class _Section:
    """`lines` is the whole text split at each newline, `heading` the section's first line, `end`
    the line after the last entry, or after the last field where the section has no entry."""

    lines: list[str]
    heading: int
    entries: tuple[_Entry, ...]
    end: int
    carriage_return: str


def with_written(text: str, target: DocsTarget, *, run: str = TASK_RUN) -> str:
    section = _section(text, run)
    for entry in _matching(section, target):
        section.lines[entry.start] = marked(section.lines[entry.start], WRITTEN_MARK)
    return "\n".join(section.lines)


def with_skipped(text: str, target: DocsTarget, cause: str, *, run: str = TASK_RUN) -> str:
    line = cause_line(cause)
    section = _section(text, run)
    _skip(section, _matching(section, target), line)
    return "\n".join(section.lines)


def with_missed(
    text: str, missed: Sequence[MissedDocument], docs_root: str, *, run: str = TASK_RUN
) -> str:
    for document in missed:
        slug = missed_slug(document.slug)
        if slug is not None:
            text = _with_one_missed(text, slug, document, docs_root, run)
    return text


def missed_slug(value: str) -> str | None:
    slug = _AROUND_SLUG.sub("", one_line(value))
    if not slug or "`" in slug:
        return None
    try:
        slug.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return slug


def with_index(text: str, docs_root: str, *, run: str = TASK_RUN) -> str:
    section = _section(text, run)
    if _index_entry(section, docs_root) is not None:
        return text
    index = SurveyTarget(
        action=_UPDATE,
        slug=INDEX_SLUG,
        output_path=str(index_path(docs_root)),
        reason=INDEX_REASON,
        hints="",
    )
    _insert(section, section.end, target_entry(index))
    return "\n".join(section.lines)


def is_index_step(target: DocsTarget, docs_root: str) -> bool:
    return _is_index(target, docs_root) and target.reason == INDEX_REASON


def with_taken_over(text: str, docs_root: str, *, run: str = TASK_RUN) -> str:
    lines = text.split("\n")
    heading = _heading_line(lines, run)
    if heading is None:
        raise ValueError(f"the target list has no section '{SURVEY_HEADING_PREFIX}{run}'")
    parsed = parse_docs_section(text, _LIST, run=run)
    own = _section_at(lines, heading, () if parsed is None else parsed.targets)
    earlier = [
        _section_at(lines, section.line, section.targets)
        for section in earlier_sections(text, _LIST, run=run)
    ]
    held = {entry.target.slug for entry in own.entries}
    documents: list[str] = []
    indexes: list[str] = []
    for section in earlier:
        for entry in _open_entries(section):
            if entry.target.slug not in held:
                held.add(entry.target.slug)
                added = indexes if _is_index(entry.target, docs_root) else documents
                added.append(_copied(section, entry))
    # The run's section first, then the earlier ones from the last: an added line moves every line
    # after it.
    if documents or indexes:
        _receive(own, documents, indexes, docs_root)
    cause = cause_line(MOVED_CAUSE.format(run=run))
    for section in reversed(earlier):
        _skip(section, _open_entries(section), cause)
    return "\n".join(lines)


def section_text(text: str, *, run: str = TASK_RUN) -> str | None:
    lines = text.split("\n")
    heading = _heading_line(lines, run)
    if heading is None:
        return None
    return "\n".join(lines[heading : _section_stop(lines, heading)]).rstrip("\r\n")


def taken_over_slugs(
    earlier: Sequence[SurveySection], section: DocsSection, *, run: str = TASK_RUN
) -> frozenset[str]:
    cause = MOVED_CAUSE.format(run=run)
    moved = {
        target.slug
        for survey in earlier
        for target in survey.targets
        if target.mark == SKIPPED_MARK and target.cause == cause
    }
    taken: set[str] = set()
    found = {target.slug for target in section.targets if target.slug in moved}
    while found:
        taken |= found
        reasons = {MISSED_REASON.format(reporter=slug) for slug in found}
        found = {target.slug for target in section.targets if target.reason in reasons} - taken
    return frozenset(taken)


def _open_entries(section: _Section) -> list[_Entry]:
    return [entry for entry in section.entries if entry.target.mark == OPEN_MARK]


def _copied(section: _Section, entry: _Entry) -> str:
    own = [section.lines[at] for at in (entry.start, *entry.own)]
    return "\n".join(line.removesuffix("\r") for line in own if not line.startswith(CAUSE_PREFIX))


def _receive(
    section: _Section, documents: Sequence[str], indexes: Sequence[str], docs_root: str
) -> None:
    index = _index_entry(section, docs_root)
    if index is None:
        _insert(section, section.end, "\n".join([*documents, *indexes]))
    else:
        if indexes:
            _insert(section, section.end, "\n".join(indexes))
        if documents:
            _insert(section, index.start, "\n".join(documents))
    if not section.entries:
        _turn_into_targets(section)


def _turn_into_targets(section: _Section) -> None:
    lines = section.lines
    fields = range(section.heading + 1, section.end)
    result = next(at for at in fields if lines[at].startswith(RESULT_PREFIX))
    ending = "\r" if lines[result].endswith("\r") else ""
    lines[result] = f"{RESULT_PREFIX} {RESULT_TARGETS}{ending}"
    for at in reversed(fields):
        if lines[at].startswith(REASON_PREFIX):
            del lines[at]


def _skip(section: _Section, entries: Sequence[_Entry], line: str) -> None:
    # Last first: an added cause line moves every line after it.
    for entry in reversed(entries):
        section.lines[entry.start] = marked(section.lines[entry.start], SKIPPED_MARK)
        if entry.cause is None:
            _insert(section, entry.end, line)
        else:
            ending = "\r" if section.lines[entry.cause].endswith("\r") else ""
            section.lines[entry.cause] = f"{line}{ending}"


def _with_one_missed(
    text: str, slug: str, document: MissedDocument, docs_root: str, run: str
) -> str:
    section = _section(text, run)
    for entry in section.entries:
        if entry.target.slug == slug or _same_path(entry.target.path, document.path):
            return text
    new = SurveyTarget(
        action=_UPDATE,
        slug=slug,
        output_path=NO_PATH if document.path is None else document.path,
        reason=MISSED_REASON.format(reporter=document.reporter),
        hints="",
    )
    cause = NO_DOCUMENT_CAUSE.format(slug=slug) if document.path is None else None
    index = _index_entry(section, docs_root)
    _insert(section, section.end if index is None else index.start, target_entry(new, cause))
    return "\n".join(section.lines)


def _same_path(held: str, path: str | None) -> bool:
    return path is not None and PurePosixPath(held) == PurePosixPath(path)


def index_path(docs_root: str) -> PurePosixPath:
    return PurePosixPath(docs_root) / INDEX_FILENAME


def _is_index(target: DocsTarget, docs_root: str) -> bool:
    return PurePosixPath(target.path) == index_path(docs_root)


def _index_entry(section: _Section, docs_root: str) -> _Entry | None:
    return next((entry for entry in section.entries if _is_index(entry.target, docs_root)), None)


def _matching(section: _Section, target: DocsTarget) -> list[_Entry]:
    found = [
        entry
        for entry in section.entries
        if (entry.target.slug, entry.target.path) == (target.slug, target.path)
    ]
    if not found:
        raise ValueError(f"the target list has no entry '{target.slug}' for '{target.path}'")
    return found


def _section(text: str, run: str) -> _Section:
    parsed = parse_docs_section(text, _LIST, run=run)
    lines = text.split("\n")
    heading = _heading_line(lines, run)
    if parsed is None or heading is None:
        raise ValueError(f"the target list has no targets under '{SURVEY_HEADING_PREFIX}{run}'")
    return _section_at(lines, heading, parsed.targets)


def _heading_line(lines: Sequence[str], run: str) -> int | None:
    heading = f"{SURVEY_HEADING_PREFIX}{run}"
    # The reader strips each line's end before it compares, so the same line is found here.
    return next((at for at, line in enumerate(lines) if line.rstrip() == heading), None)


def _section_stop(lines: Sequence[str], heading: int) -> int:
    after = range(heading + 1, len(lines))
    return next((at for at in after if lines[at].rstrip().startswith(SECTION_PREFIX)), len(lines))


def _section_at(lines: list[str], heading: int, targets: Sequence[DocsTarget]) -> _Section:
    """`targets` is what the reader gave for this section, `()` for `result: none`."""
    stop = _section_stop(lines, heading)
    stripped = [line.rstrip() for line in lines[:stop]]
    inside = range(heading + 1, stop)
    starts = [at for at in inside if stripped[at].startswith(ENTRY_PREFIX)] if targets else []
    entries = tuple(
        _entry(stripped, target, start, next_start)
        for target, start, next_start in zip(targets, starts, [*starts, stop][1:], strict=True)
    )
    if entries:
        end = entries[-1].end
    else:
        end = 1 + max(at for at in inside if stripped[at].startswith(_FIELD_PREFIXES))
    return _Section(
        lines=lines,
        heading=heading,
        entries=entries,
        end=end,
        carriage_return="\r" if lines[heading].endswith("\r") else "",
    )


def _entry(stripped: list[str], target: DocsTarget, start: int, stop: int) -> _Entry:
    own = tuple(at for at in range(start + 1, stop) if stripped[at].startswith(_ENTRY_LINE_INDENT))
    return _Entry(
        target=target,
        start=start,
        own=own,
        end=own[-1] + 1 if own else start + 1,
        cause=next((at for at in own if stripped[at].startswith(CAUSE_PREFIX)), None),
    )


def _insert(section: _Section, at: int, block: str) -> None:
    lines, ending = section.lines, section.carriage_return
    new = [f"{line}{ending}" for line in block.split("\n")]
    if at == len(lines):
        # The text has no final line break: its last line gains one, and the new last line has none.
        lines[-1] = f"{lines[-1].removesuffix(ending)}{ending}"
        new[-1] = new[-1].removesuffix(ending)
    lines[at:at] = new
