"""Reads the clarification questions, answered and open, that belong to one fix plan.

The rule: a question belongs to the fix plan at `index`, a repo-relative path, when its file has a
line, a trailing CR stripped, equal to `Fix plan: <index>`. `read_fix_plan_pairs` keeps those of
`records/clarifications.py` → `read_answered_pairs`, and `read_open_fix_plan_parks` those of
`read_open_questions`, each in that reader's order. Only question files are opened, never an answer
file. No bash reader of this line exists. The module returns values and decides nothing with them.

Deliberately not covered:
- A park an engine session raised while it planned the fixes itself: it carries no such line, so it
  is never returned.
- A pair under `answered/`, which neither reader reads.
- Whether a pair's answer is already applied: `records/fix_plan_answers.py` parses that record.
- Writing a park.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    OpenQuestion,
    read_answered_pairs,
    read_open_questions,
    read_pair_text,
)

FIX_PLAN_PARK_PREFIX: Final = "Fix plan: "


def read_fix_plan_pairs(
    repo_root: Path, state_dir: str, branch: str, index: str
) -> tuple[AnsweredPair, ...]:
    return tuple(
        pair
        for pair in read_answered_pairs(repo_root, state_dir, branch)
        if _names_plan(repo_root, pair.question, index)
    )


def read_open_fix_plan_parks(
    repo_root: Path, state_dir: str, branch: str, index: str
) -> tuple[OpenQuestion, ...]:
    return tuple(
        question
        for question in read_open_questions(repo_root, state_dir, branch)
        if _names_plan(repo_root, question.question, index)
    )


def _names_plan(repo_root: Path, question: str, index: str) -> bool:
    wanted = FIX_PLAN_PARK_PREFIX + index
    text = read_pair_text(repo_root, question)
    return any(line.removesuffix("\r") == wanted for line in text.split("\n"))
