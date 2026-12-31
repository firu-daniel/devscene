"""The two committed forms that hold a blocked interactive test's cause: the heading of its entry in
the run's observations, and the list closing the `## Context` line of a failed round's merged index.

The rule: both forms are written through this module, `blocked_problem` by
`host/test_observations.py` and `blocked_list` by `host/test_findings.py`, and `listed_causes`
reads the second back. No bash reader of either exists: `listed_causes` follows the line of
`host/test_round_templates/merged_index.md`.
- `listed_causes` reads only the lines of the `## Context` section, which ends at the next line
  opening with `## `, and of a line only what follows its first ` blocked. Blocked: `.
- A new test starts only where `; Test <digits> — ` stands, so a cause may hold `; ` or ` — `.
- A test with an empty cause is left out.

Deliberately not covered:
- A cause that itself holds `; Test <digits> — `: it reads as two.
- Cleaning a cause and making it one encodable line, which is the writer's.
- Reading a file, and which of the two records wins: the caller's.
"""

import re
from collections.abc import Mapping, Sequence
from types import MappingProxyType
from typing import Final

BLOCKED_PROBLEM: Final = "UI test {test} was blocked"
IN_REVIEW_ROUND: Final = " in user-review round {round}"

_CONTEXT_HEADING: Final = "## Context"
_SECTION_PREFIX: Final = "## "
_LIST_OPENING: Final = " Blocked: "
# The end of the template's count of blocked tests, then the list.
_LIST_MARK: Final = " blocked." + _LIST_OPENING
_SEPARATOR: Final = "; "
_NEXT_TEST: Final = re.compile(rf"{_SEPARATOR}(?=Test [0-9]+ — )")
_LISTED_TEST: Final = re.compile(r"Test (?P<test>[0-9]+) — (?P<cause>.*)", re.DOTALL)


def blocked_problem(test: int, review_round: int | None) -> str:
    """The observation's heading text, without its `## `."""
    problem = BLOCKED_PROBLEM.format(test=test)
    return problem if review_round is None else problem + IN_REVIEW_ROUND.format(round=review_round)


def blocked_list(causes: Sequence[tuple[int, str]]) -> str:
    """The end of the merged index's `## Context` line, its leading space included; empty when no
    test was blocked."""
    if not causes:
        return ""
    return _LIST_OPENING + _SEPARATOR.join(f"Test {test} — {cause}" for test, cause in causes)


def listed_causes(text: str) -> Mapping[int, str]:
    """The causes the merged index `text` lists, by test number."""
    causes: dict[int, str] = {}
    for line in _context_lines(text):
        _, _, listed = line.partition(_LIST_MARK)
        for part in _NEXT_TEST.split(listed):
            match = _LISTED_TEST.fullmatch(part)
            if match is not None and match["cause"].strip():
                causes[int(match["test"])] = match["cause"]
    return MappingProxyType(causes)


def _context_lines(text: str) -> list[str]:
    lines = text.split("\n")
    if _CONTEXT_HEADING not in lines:
        return []
    section = lines[lines.index(_CONTEXT_HEADING) + 1 :]
    end = next(
        (index for index, line in enumerate(section) if line.startswith(_SECTION_PREFIX)),
        len(section),
    )
    return section[:end]
