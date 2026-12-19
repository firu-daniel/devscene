"""The edits of the task run's section in a target list's text: `with_written` and `with_skipped`
mark an entry, `with_missed` and `with_index` add entries. `missed_slug` cleans a reported slug, and
`is_index_step` tells the entry `with_index` adds from one the survey listed.

The rule: the format is `plugin/instructions/docs_phase_instructions.md` → `## The target list`,
read as `records/docs_targets.py` reads it, and every byte outside the changed or added entry is
kept.
- An entry is found by its slug and path together, whatever its mark; none is a `ValueError`. Where
  the section holds that pair twice, both are changed, so the second is not written again.
- A new entry is built by `docs_target_list.py` → `target_entry`, with the line ending of the
  section's heading.
- Applying an edit twice gives the text of applying it once: `with_missed` leaves out a slug or a
  path the section holds, and `with_index` adds nothing where an entry has the index's path.
- A slug an agent reported never raises: `with_missed` leaves out one that `missed_slug` refuses.
- A text with no task section of targets is a `ValueError`; a malformed section, one with no entry
  included, is the reader's `RecordError`.

Deliberately not covered:
- Reading and writing the list, and finding the file a missed slug names: the caller's.
- Whether a path is under the docs root.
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
    SECTION_PREFIX,
    SKIPPED_MARK,
    TASK_SURVEY_HEADING,
    WRITTEN_MARK,
    DocsTarget,
    parse_docs_section,
)
from devscene_flow_host.records.text import one_line

INDEX_SLUG: Final = "index"
INDEX_REASON: Final = "documents written in this section"
MISSED_REASON: Final = "reported as missed by the review of {reporter}"
NO_DOCUMENT_CAUSE: Final = "no single document named {slug}"
_UPDATE: Final = "update"
_ENTRY_LINE_INDENT: Final = "  "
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
    """`start` is the entry's first line, `end` the line after its last, `cause` its cause line."""

    target: DocsTarget
    start: int
    end: int
    cause: int | None


@dataclass(frozen=True)
class _Section:
    """`lines` is the whole text split at each newline, `end` the line after the last entry."""

    lines: list[str]
    entries: tuple[_Entry, ...]
    end: int
    carriage_return: str


def with_written(text: str, target: DocsTarget) -> str:
    section = _section(text)
    for entry in _matching(section, target):
        section.lines[entry.start] = marked(section.lines[entry.start], WRITTEN_MARK)
    return "\n".join(section.lines)


def with_skipped(text: str, target: DocsTarget, cause: str) -> str:
    line = cause_line(cause)
    section = _section(text)
    # Last first: an added cause line moves every line after it.
    for entry in reversed(_matching(section, target)):
        section.lines[entry.start] = marked(section.lines[entry.start], SKIPPED_MARK)
        if entry.cause is None:
            _insert(section, entry.end, line)
        else:
            ending = "\r" if section.lines[entry.cause].endswith("\r") else ""
            section.lines[entry.cause] = f"{line}{ending}"
    return "\n".join(section.lines)


def with_missed(text: str, missed: Sequence[MissedDocument], docs_root: str) -> str:
    for document in missed:
        slug = missed_slug(document.slug)
        if slug is not None:
            text = _with_one_missed(text, slug, document, docs_root)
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


def with_index(text: str, docs_root: str) -> str:
    section = _section(text)
    if _index_entry(section, docs_root) is not None:
        return text
    index = SurveyTarget(
        action=_UPDATE,
        slug=INDEX_SLUG,
        output_path=str(_index_path(docs_root)),
        reason=INDEX_REASON,
        hints="",
    )
    _insert(section, section.end, target_entry(index))
    return "\n".join(section.lines)


def is_index_step(target: DocsTarget, docs_root: str) -> bool:
    return _is_index(target, docs_root) and target.reason == INDEX_REASON


def _with_one_missed(text: str, slug: str, document: MissedDocument, docs_root: str) -> str:
    section = _section(text)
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


def _index_path(docs_root: str) -> PurePosixPath:
    return PurePosixPath(docs_root) / INDEX_FILENAME


def _is_index(target: DocsTarget, docs_root: str) -> bool:
    return PurePosixPath(target.path) == _index_path(docs_root)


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


def _section(text: str) -> _Section:
    parsed = parse_docs_section(text, _LIST)
    if parsed is None:
        raise ValueError(f"the target list has no targets under '{TASK_SURVEY_HEADING}'")
    lines = text.split("\n")
    # The reader strips each line's end before it compares, so the same lines are found here.
    stripped = [line.rstrip() for line in lines]
    heading = stripped.index(TASK_SURVEY_HEADING)
    stop = next(
        (at for at in range(heading + 1, len(lines)) if stripped[at].startswith(SECTION_PREFIX)),
        len(lines),
    )
    starts = [at for at in range(heading + 1, stop) if stripped[at].startswith(ENTRY_PREFIX)]
    entries = tuple(
        _entry(stripped, target, start, next_start)
        for target, start, next_start in zip(
            parsed.targets, starts, [*starts[1:], stop], strict=True
        )
    )
    return _Section(
        lines=lines,
        entries=entries,
        end=entries[-1].end,
        carriage_return="\r" if lines[heading].endswith("\r") else "",
    )


def _entry(stripped: list[str], target: DocsTarget, start: int, stop: int) -> _Entry:
    own = [at for at in range(start + 1, stop) if stripped[at].startswith(_ENTRY_LINE_INDENT)]
    return _Entry(
        target=target,
        start=start,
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
