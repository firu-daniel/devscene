"""Parses the record of which clarification answers a round's fix plan already carries.

The rule: the record is one title line, a blank line, then one line per applied batch,
`- round <k>: question_<a>.md, question_<b>.md`, `<k>` the review round the answered plan goes into.
`parse_applied_answers` returns the last batch line's round and every question number of every batch
line; no text is round `0` and no numbers. A trailing CR is stripped, a line not opening `- ` is
skipped, and a line opening `- ` of any other shape is a `RecordError` naming `source`. No bash
reader of this record exists. It returns values and decides nothing with them.

Deliberately not covered:
- Reading the record's file, and which version of it is read: the caller's.
- Writing the record.
- Whether a question the record names exists.
"""

import re
from dataclasses import dataclass
from typing import Final

from devscene_flow_host.records.errors import RecordError

_BATCH_OPENER: Final = "- "
_BATCH_LINE: Final = re.compile(
    r"- round ([0-9]+): (question_[0-9]+\.md(?:, question_[0-9]+\.md)*)"
)
_QUESTION_NUMBER: Final = re.compile(r"question_([0-9]+)\.md")


@dataclass(frozen=True)
class AppliedAnswers:
    """`start_round` is `0` when no answer was applied; `indices` are question numbers."""

    start_round: int
    indices: frozenset[int]


def parse_applied_answers(text: str | None, *, source: str) -> AppliedAnswers:
    start_round = 0
    indices: set[int] = set()
    for raw_line in (text or "").split("\n"):
        line = raw_line.removesuffix("\r")
        if not line.startswith(_BATCH_OPENER):
            continue
        match = _BATCH_LINE.fullmatch(line)
        if match is None:
            raise RecordError(
                f"{source}: the line is not '- round <k>: question_<n>.md, …': '{line}'"
            )
        start_round = int(match.group(1))
        indices.update(int(number) for number in _QUESTION_NUMBER.findall(match.group(2)))
    return AppliedAnswers(start_round=start_round, indices=frozenset(indices))
