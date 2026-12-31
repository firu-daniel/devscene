"""Reads the clarification questions, answered and open, that one step of one user-review round
raised.

The rule: a question belongs to the step `flow` ran in a round when its `Raised by: ` text opens
with `<flow> ` and its file has a line, a trailing CR stripped, equal to `line`, the step's round
line with the round's number filled in. `read_round_pairs` keeps those of
`records/clarifications.py` → `read_answered_pairs` and `read_archived_pairs` together, in ascending
index; where an index sits in both places the top-level pair alone is considered.
`read_open_round_parks` keeps those of `read_open_questions`, in that reader's order. Only question
files are opened, never an answer file. No bash reader of a round line exists. The module returns
values and decides nothing with them.

Deliberately not covered:
- The prompt-injection screen's park: its origin names no flow, so it is never returned.
- Which answers a step uses.
- Writing a park.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    OpenQuestion,
    read_answered_pairs,
    read_archived_pairs,
    read_open_questions,
    read_pair_text,
)

RUN_GATES_PARK_LINE: Final = "Run gates: user-review round {number}"
INTERACTIVE_TESTS_PARK_LINE: Final = "Interactive tests: user-review round {number}"


def read_round_pairs(
    repo_root: Path, state_dir: str, branch: str, flow: str, line: str
) -> tuple[AnsweredPair, ...]:
    pairs = {pair.index: pair for pair in read_archived_pairs(repo_root, state_dir, branch)}
    pairs.update((pair.index, pair) for pair in read_answered_pairs(repo_root, state_dir, branch))
    return tuple(
        pairs[index] for index in sorted(pairs) if _is_rounds(repo_root, pairs[index], flow, line)
    )


def read_open_round_parks(
    repo_root: Path, state_dir: str, branch: str, flow: str, line: str
) -> tuple[OpenQuestion, ...]:
    return tuple(
        question
        for question in read_open_questions(repo_root, state_dir, branch)
        if _is_rounds(repo_root, question, flow, line)
    )


def _is_rounds(
    repo_root: Path, question: AnsweredPair | OpenQuestion, flow: str, line: str
) -> bool:
    if question.raised_by is None or not question.raised_by.startswith(f"{flow} "):
        return False
    text = read_pair_text(repo_root, question.question)
    return any(found.removesuffix("\r") == line for found in text.split("\n"))
