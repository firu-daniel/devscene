"""Reads a loop unit's heading line out of its detail file or its readiness index.

The rule: the heading is the first line opening the caller's `prefix` — `HEADING_PREFIX` for a
detail file, `### <id>. ` for an index carrying the unit's heading — with its leading
`HEADING_PREFIX` removed, as `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 1
derives the unit's heading from the row's `Heading source`; no bash reader of it exists. An absent
file, text that is not UTF-8 and a file with no line opening `prefix` are each a `RecordError`. It
returns the heading and decides nothing with it.

Deliberately not checked:
- Which file and which `prefix` the row's `Heading source` names: that is `host/loop_prompts.py`
  → `loop_unit`.
- A `prefix` line inside a fenced block, which is read as a heading.
- An `OSError` other than a missing file: it propagates.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

HEADING_PREFIX: Final = "### "


def read_unit_heading(path: Path, prefix: str) -> str:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the unit heading file '{path}' does not exist") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    for line in text.split("\n"):
        if line.startswith(prefix):
            return line.removeprefix(HEADING_PREFIX)
    raise RecordError(f"{path}: no line opening '{prefix}'")
