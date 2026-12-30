"""Reads the workflow change a park point's detail file leaves to the user.

The rule: `read_workflow_change` returns the `WORKFLOW_CHANGE_HEADING` section that
`plugin/agents/task-plan-writer.md` has the planner write; no bash reader of it exists. The section
starts at the first line equal to the heading outside a code fence and ends at the next line outside
a fence that opens `# `, `## ` or `### `; it keeps its heading line and drops its trailing blank
lines. A fence opens on a line starting with three or more backticks or tildes, and closes on a line
of only that character, at least as many. A file with no such heading line is `None`. An absent file
and text that is not UTF-8 are each a `RecordError`.

Deliberately not checked:
- What the section holds, and whether its change is on the branch.
- An `OSError` other than a missing file: it propagates.
"""

import re
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

WORKFLOW_CHANGE_HEADING: Final = "### Workflow change (applied by hand)"
_FENCE_OPENING: Final = re.compile(r"`{3,}|~{3,}")
_SECTION_OPENINGS: Final = ("# ", "## ", "### ")


def read_workflow_change(path: Path) -> str | None:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the workflow change file '{path}' does not exist") from None
    try:
        lines = raw.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    section: list[str] = []
    fence = ""
    for line in lines:
        if fence:
            if len(line) >= len(fence) and set(line) == {fence[0]}:
                fence = ""
        elif opening := _FENCE_OPENING.match(line):
            fence = opening[0]
        elif section:
            if line.startswith(_SECTION_OPENINGS):
                break
        elif line == WORKFLOW_CHANGE_HEADING:
            section.append(line)
            continue
        if section:
            section.append(line)
    while section and not section[-1].strip():
        section.pop()
    return "\n".join(section) if section else None
