"""Reads a docs catalog run's checklist, `records/branch_artifacts.py` → `DOCS_CHECKLIST`, into its
entries and what each one tells the writer.

The rule: `checklist_entries` finds an entry exactly where
`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_ledger_state` counts one: a line whose
first non-blank characters are `- [ ] ` or `- [x] `. Its block runs to the next such line or the end
of the text, line endings kept. It refuses no entry, so a malformed one hides no other.
`checklist_text` is the text of the checklist on disk with its line endings kept, `None` when the
file is missing and a `RecordError` when it is not UTF-8.

The entry's fields have no bash reader; their shape is
`plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Checklist entry format
(parse contract)`. `catalog_entry` reads them: the box line is `` `<slug>` · <type> · <path> `` with
a type of `DOC_TYPES`, `title:` opens a line before the `entry:` line, and the entry is everything
after `entry:`. Anything else is a `RecordError`. `existing_documents` reads the entry's `existing:`
token, whose paths are relative to `docs.root`, as repo-relative paths. The token ends at a `;` with
a blank or the end after it, or at a line break with no `+` beside it, and a `(…)` note after a path
is dropped. Any other text on a path's own line is read as part of that path.

It returns values and decides nothing about which entry comes next.

Deliberately not covered:
- Whether an entry's path is under `docs.root`: the caller's.
- Whether an existing document exists: the writer's, which returns a `blocker` for a file it cannot
  read.
- A heading or prose between two entries, which belongs to the block before it.
- The final entry being the `INDEX`: the caller's.
"""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.text import one_line

DOC_TYPES: Final = ("feature", "concept")
TITLE_PREFIX: Final = "title:"
ENTRY_PREFIX: Final = "entry:"

# The blanks are bash's `[[:space:]]`, less the newline that ends the line.
_BOX: Final = re.compile(r"[ \t\v\f\r]*- \[(?P<mark>[ x])\] (?P<content>.*)")
_HEAD: Final = re.compile(r"`(?P<slug>[^`]+)` · (?P<type>.*?) · (?P<path>\S.*)")
# A `;` ends the token when a blank or the end follows it, unless it is inside a `(…)` note.
_EXISTING: Final = re.compile(
    r"(?<!\S)existing:(?P<value>(?:\([^()]*\)|[^;(]|\((?![^()]*\))|;(?=\S))*)"
)
_NOTE: Final = re.compile(r"\s\([^()]*\)(?=\s|$)")
# A blank may be a line break, so a merge list may wrap at its `+`.
_JOIN: Final = re.compile(r"\s\+\s")


@dataclass(frozen=True)
class ChecklistEntry:
    """`line` is the index of the box line among the text's lines split at `"\\n"`. `digest` is
    the SHA-256 of `text` with its box read as open. `key` is `(slug, path)`, or the box line
    without its box when that line is malformed."""

    line: int
    ticked: bool
    text: str
    digest: str
    key: tuple[str, ...]


@dataclass(frozen=True)
class CatalogEntry:
    slug: str
    doc_type: str
    output_path: str
    title: str
    entry: str


def checklist_text(path: Path) -> str | None:
    try:
        # Bytes, because a text read would lose a `\r\n` and so change every digest.
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return None
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def checklist_entries(text: str) -> tuple[ChecklistEntry, ...]:
    lines = text.split("\n")
    boxes = [
        (index, match)
        for index, line in enumerate(lines)
        if (match := _BOX.match(line)) is not None
    ]
    bounds = [*(index for index, _ in boxes), len(lines)]
    return tuple(
        _checklist_entry(lines, start, end, box)
        for (start, box), end in zip(boxes, bounds[1:], strict=True)
    )


def catalog_entry(entry: ChecklistEntry, path: Path) -> CatalogEntry:
    """`path` is the checklist's, for the refusal."""
    box_line, *lines = entry.text.split("\n")
    box = _BOX.match(box_line)
    content = box_line.strip() if box is None else box["content"].strip()
    head = _HEAD.fullmatch(content)
    if head is None:
        raise RecordError(f"{path}: not a valid checklist entry: '{one_line(content)}'")
    slug = head["slug"]
    if head["type"] not in DOC_TYPES:
        raise RecordError(
            f"{path}: the entry '{one_line(slug)}' has the unknown type '{one_line(head['type'])}'"
        )
    blob_at = next(
        (index for index, line in enumerate(lines) if line.lstrip().startswith(ENTRY_PREFIX)),
        len(lines),
    )
    title = next(
        (
            line.strip().removeprefix(TITLE_PREFIX).strip()
            for line in lines[:blob_at]
            if line.lstrip().startswith(TITLE_PREFIX)
        ),
        "",
    )
    if not title:
        raise RecordError(f"{path}: the entry '{one_line(slug)}' has no title")
    blob = "\n".join(lines[blob_at:]).lstrip().removeprefix(ENTRY_PREFIX).strip()
    if not blob:
        raise RecordError(f"{path}: the entry '{one_line(slug)}' has no entry text")
    return CatalogEntry(
        slug=slug, doc_type=head["type"], output_path=head["path"], title=title, entry=blob
    )


def existing_documents(entry: CatalogEntry, docs_root: str) -> tuple[str, ...]:
    token = _EXISTING.search(entry.entry)
    if token is None:
        return ()
    names: list[str] = []
    for part in _JOIN.split(_NOTE.sub("", token["value"])):
        lines = part.strip().splitlines()
        names.extend(line.strip() for line in lines[:1])
        # A line break with no `+` beside it ends the list: what follows is no path.
        if len(lines) > 1:
            break
    documents: list[PurePosixPath] = []
    for name in filter(None, names):
        relative = PurePosixPath(name)
        if relative.is_absolute():
            raise RecordError(_refused_document(entry, name, "is an absolute path"))
        if ".." in relative.parts:
            raise RecordError(_refused_document(entry, name, "has a '..' segment"))
        bare = "/" not in name
        folder = documents[-1].parent if bare and documents else PurePosixPath(docs_root)
        documents.append(folder / relative)
    return tuple(str(document) for document in documents)


def _checklist_entry(lines: list[str], start: int, end: int, box: re.Match[str]) -> ChecklistEntry:
    # The newline before the next box line is this block's, so an entry added after the last one
    # changes no digest.
    text = "\n".join(lines[start:end]) + ("\n" if end < len(lines) else "")
    as_open = f"{text[: box.start('mark')]} {text[box.end('mark') :]}"
    content = box["content"].strip()
    head = _HEAD.fullmatch(content)
    return ChecklistEntry(
        line=start,
        ticked=box["mark"] == "x",
        text=text,
        digest=hashlib.sha256(as_open.encode("utf-8")).hexdigest(),
        key=(content,) if head is None else (head["slug"], head["path"]),
    )


def _refused_document(entry: CatalogEntry, name: str, cause: str) -> str:
    return f"the entry '{one_line(entry.slug)}': the existing document '{one_line(name)}' {cause}"
