"""Reads the clarification questions, answered and open, that one user-review round's UI-test plan
update raised.

The rule: a question belongs to the update of round `number` run by `flow` when its `Raised by: `
text opens with `<flow> ` and its file has a line, a trailing CR stripped, equal to
`UI_TEST_PLAN_PARK_LINE` for `number`. `read_update_pairs` keeps those of
`records/clarifications.py` → `read_answered_pairs` and `read_archived_pairs` together, in ascending
index; where an index sits in both places the top-level pair alone is considered.
`read_open_update_parks` keeps those of `read_open_questions`, in that reader's order. Only question
files are opened, never an answer file. No bash reader of this line exists. The module returns
values and decides nothing with them.

Deliberately not covered:
- A park an engine session raised while it updated the plan itself: its origin names no flow, so it
  is never returned.
- Which answers the writer gets.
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

UI_TEST_PLAN_PARK_LINE: Final = "UI-test plan update: user-review round {number}"


def read_update_pairs(
    repo_root: Path, state_dir: str, branch: str, flow: str, number: int
) -> tuple[AnsweredPair, ...]:
    pairs = {pair.index: pair for pair in read_archived_pairs(repo_root, state_dir, branch)}
    pairs.update((pair.index, pair) for pair in read_answered_pairs(repo_root, state_dir, branch))
    return tuple(
        pairs[index]
        for index in sorted(pairs)
        if _is_updates(repo_root, pairs[index], flow, number)
    )


def read_open_update_parks(
    repo_root: Path, state_dir: str, branch: str, flow: str, number: int
) -> tuple[OpenQuestion, ...]:
    return tuple(
        question
        for question in read_open_questions(repo_root, state_dir, branch)
        if _is_updates(repo_root, question, flow, number)
    )


def _is_updates(
    repo_root: Path, question: AnsweredPair | OpenQuestion, flow: str, number: int
) -> bool:
    if question.raised_by is None or not question.raised_by.startswith(f"{flow} "):
        return False
    wanted = UI_TEST_PLAN_PARK_LINE.format(number=number)
    text = read_pair_text(repo_root, question.question)
    return any(line.removesuffix("\r") == wanted for line in text.split("\n"))
