"""Reads a readiness index's `## Phase 2 Readiness — Ordered Fix List` into `ReadinessEntry` values.

The rule: the section runs from the line equal to `READINESS_HEADING` to the next line opening
`## `; an entry is a line of digits, then `. [ ] **<word> <id>** — ` or `. [x] **<word> <id>** — `,
`<word>` one of `ENTRY_WORDS` and `<id>` matching `[A-Za-z0-9.]+`, and every other line is skipped.
It reads as `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_entry_find` and
`ucl_open_besides` read the section, and takes each title as `ucl_short_title` does: the text after
the first `** — `, every `_(layer: …)_` and `_(points: …)_` tag replaced by a space as
`ucl_strip_tag` replaces it, then spaces trimmed from both ends as `ucl_trim` trims them. `points`
is the first `_(points: N)_` tag's value when it is all digits once trimmed, else `None`. An absent
file, text that is not UTF-8 and a file with no readiness heading are each a `RecordError`.
`read_committed_readiness` reads the repo-relative index as `HEAD` holds it, whatever is on disk,
with the same entries and errors, except that an index `HEAD` does not hold is `()`. Each returns
the entries and decides nothing with them.

Deliberately not checked:
- Which entry is the loop's unit: no entry is chosen here; that is `host/entry_loop.py` →
  `first_open_unit`.
- `ucl_normalise`'s character drops and space collapsing, which are not applied to `title`.
- Whether an id repeats, or whether the entries' leading numbers run in order.
- An `OSError` other than a missing file: it propagates.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text

# The same literal as `unit-commit-lib.sh` → `UCL_READINESS_HEADING`.
READINESS_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
ENTRY_WORDS: Final = ("Task", "Finding", "Test")
LAYER_TAG: Final = "_(layer:"
POINTS_TAG: Final = "_(points:"

_HEADING_PREFIX: Final = "## "
_TAG_CLOSE: Final = ")_"
_ENTRY: Final = re.compile(
    r"[0-9]+\. \[(?P<mark>[ x])\] \*\*(?P<word>"
    + "|".join(ENTRY_WORDS)
    + r") (?P<id>[A-Za-z0-9.]+)\*\* — (?P<rest>.*)",
    re.DOTALL,
)


@dataclass(frozen=True)
class ReadinessEntry:
    """`open` is `True` for `[ ]`; `layers` is `()` when the entry carries no layer tag;
    `position` is the entry's 1-based place among the section's entries; `points` is `None` when
    the entry carries no numeric points tag."""

    word: str
    id: str
    open: bool
    title: str
    layers: tuple[str, ...]
    position: int
    points: int | None = None


def read_readiness(path: Path) -> tuple[ReadinessEntry, ...]:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the readiness index '{path}' does not exist") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    return _entries(text, path)


def read_committed_readiness(repo_root: Path, index: str) -> tuple[ReadinessEntry, ...]:
    text = committed_text(repo_root, index)
    return () if text is None else _entries(text, repo_root / index)


def _entries(text: str, path: Path) -> tuple[ReadinessEntry, ...]:
    lines = text.split("\n")
    try:
        start = lines.index(READINESS_HEADING)
    except ValueError:
        raise RecordError(f"{path}: no '{READINESS_HEADING}' section") from None
    entries: list[ReadinessEntry] = []
    for line in lines[start + 1 :]:
        if line.startswith(_HEADING_PREFIX):
            break
        match = _ENTRY.fullmatch(line)
        if match is None:
            continue
        rest = match["rest"]
        entries.append(
            ReadinessEntry(
                word=match["word"],
                id=match["id"],
                open=match["mark"] == " ",
                title=_strip_tag(_strip_tag(rest, LAYER_TAG), POINTS_TAG).strip(" "),
                layers=_layers(rest),
                position=len(entries) + 1,
                points=_points(rest),
            )
        )
    return tuple(entries)


def _strip_tag(text: str, opener: str) -> str:
    while opener in text:
        before, _, after = text.partition(opener)
        _, closed, tail = after.partition(_TAG_CLOSE)
        text = f"{before} {tail if closed else ''}"
    return text


def _layers(text: str) -> tuple[str, ...]:
    _, found, after = text.partition(LAYER_TAG)
    if not found:
        return ()
    value = after.partition(_TAG_CLOSE)[0]
    return tuple(part.strip() for part in value.split(","))


def _points(text: str) -> int | None:
    _, found, after = text.partition(POINTS_TAG)
    value = after.partition(_TAG_CLOSE)[0].strip()
    return int(value) if found and value.isascii() and value.isdigit() else None
