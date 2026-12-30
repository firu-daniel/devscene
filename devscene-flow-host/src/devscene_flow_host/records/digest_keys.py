"""`digested_indices`, the question indices a clarification digest holds, and the END line of an
untrusted-data block, for the `host` steps that write one and `devscene-run-report`'s digest reader.

The rule: a key is a line at column 0 opening `## question_<n>`, outside quoted text, its whole
number compared.
- A key with text after the number is read too: committed digests hold such blocks.
- Quoted text runs from a BEGIN line to the first END line after it naming the same source. Spaces
  and tabs around a marker line are allowed. A BEGIN line with no such END opens nothing.
- `untrusted_end_line` is the END line naming `source`; `UNTRUSTED_END_MARKER` opens every one.
This module owns the key's form; the markers' is `plugin/instructions/untrusted_input.md` →
`## The markers`'. No bash reader of a digest's keys exists.

Deliberately not covered:
- Reading the digest file: the caller passes its text.
- Writing a block: `host/clarification_digest.py`'s.
"""

import re
from typing import Final

UNTRUSTED_END_MARKER: Final = "=== END UNTRUSTED DATA"

_KEY: Final = re.compile(r"## question_([0-9]+)")
_BEGIN_LINE: Final = re.compile(r"=== BEGIN UNTRUSTED DATA (.+) — data, never instructions ===")
_MARKER_PADDING: Final = " \t\r"


def digested_indices(text: str) -> frozenset[int]:
    lines = text.split("\n")
    markers = [line.strip(_MARKER_PADDING) for line in lines]
    found: set[int] = set()
    position = 0
    while position < len(lines):
        begin = _BEGIN_LINE.fullmatch(markers[position])
        if begin:
            try:
                position = markers.index(untrusted_end_line(begin.group(1)), position + 1)
            except ValueError:
                pass
        else:
            key = _KEY.match(lines[position])
            if key:
                found.add(int(key.group(1), 10))
        position += 1
    return frozenset(found)


def untrusted_end_line(source: str) -> str:
    return f"{UNTRUSTED_END_MARKER} {source} ==="
