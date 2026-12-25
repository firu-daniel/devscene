"""Reads the question and answer files under `<state_dir>/clarifications/<branch>/` and its
`answered/` archive, and the committed review index, for the answered review-question pairs still
pending for that index.

The rule: a pair is a `question_<n>.md` with its `answer_<n>.md` regular file in the same
directory, at the top level or under `answered/`. It is a review park pair of an index when its
question file has a line, a trailing CR stripped, equal to `Review park: <index path>`. It is
pending when, in addition, its `answer_<n>.md` name ends no comma-separated path on a
`Park answer consumed: ` line of the index's committed version; a missing committed index names no
answer file. The file name is matched, never the path, since the watcher's archive moves pairs and
`<n>` is never reused. Pairs are ascending by `<n>`. This reads as the autonomous fork's lookup
(`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `<park_answer_lookup>`) and
its pending test (`plugin/instructions/plan_orchestration_instructions_core.md` →
`## Review questions — every one parks` → **A resumed session.**). A question file that is not
UTF-8 is `records/clarifications.py` → `read_pair_text`'s `RecordError`. `pairs_naming_index`
reads as the autonomous fork's `<park_answer_lookup>` row does
(`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract`), through
`records/clarifications.py` → `pairs_naming` with the index path as its text: one pair per
question path that lookup yields, its `answer` the sibling `answer_<n>.md` in the same directory,
ascending by `<n>`; a question path not named `question_<n>.md` is a `RecordError` naming it. It
returns the pairs and decides nothing with them.

Deliberately not covered:
- Deciding the drive's entry from the pairs: `host/loop_entry.py`'s.
- Delivering the pairs in the reviewer's prompt, and consuming them: `host/loop_prompts.py`'s
  and `host/loop_answers.py`'s.
- Archiving the pairs, which is the watcher's job.
"""

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.records.clarifications import (
    ANSWERED_DIRECTORY,
    CLARIFICATIONS_DIRECTORY,
    pairs_naming,
    read_pair_text,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text

REVIEW_PARK_PREFIX: Final = "Review park: "
PARK_ANSWER_CONSUMED_PREFIX: Final = "Park answer consumed: "
_QUESTION_NAME: Final = re.compile(r"question_([0-9]+)\.md")


@dataclass(frozen=True)
class ReviewParkPair:
    """`question` and `answer` are repo-relative paths."""

    index: int
    question: str
    answer: str


def review_park_pairs(
    repo_root: Path, state_dir: str, branch: str, index_path: str
) -> tuple[ReviewParkPair, ...]:
    top = PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch)
    wanted = REVIEW_PARK_PREFIX + index_path
    pairs: list[ReviewParkPair] = []
    for rel_dir in (top, top / ANSWERED_DIRECTORY):
        directory = repo_root / rel_dir
        try:
            names = [entry.name for entry in directory.iterdir()]
        except (FileNotFoundError, NotADirectoryError):
            continue
        for name in names:
            match = _QUESTION_NAME.fullmatch(name)
            if not match:
                continue
            n = match.group(1)
            if not (directory / name).is_file() or not (directory / f"answer_{n}.md").is_file():
                continue
            question = (rel_dir / name).as_posix()
            text = read_pair_text(repo_root, question)
            if any(line.removesuffix("\r") == wanted for line in text.split("\n")):
                pairs.append(
                    ReviewParkPair(
                        index=int(n),
                        question=question,
                        answer=(rel_dir / f"answer_{n}.md").as_posix(),
                    )
                )
    pairs.sort(key=lambda pair: pair.index)
    return tuple(pairs)


def pairs_naming_index(
    repo_root: Path, state_dir: str, branch: str, index_rel: str
) -> tuple[ReviewParkPair, ...]:
    pairs: list[ReviewParkPair] = []
    for question in pairs_naming(repo_root, state_dir, branch, index_rel):
        path = PurePosixPath(question)
        match = _QUESTION_NAME.fullmatch(path.name)
        if match is None:
            raise RecordError(f"{question}: not a question_<n>.md path")
        n = match.group(1)
        pairs.append(
            ReviewParkPair(
                index=int(n), question=question, answer=(path.parent / f"answer_{n}.md").as_posix()
            )
        )
    pairs.sort(key=lambda pair: pair.index)
    return tuple(pairs)


def consumed_answer_names(text: str | None) -> frozenset[str]:
    if text is None:
        return frozenset()
    names: set[str] = set()
    for line in text.split("\n"):
        if not line.startswith(PARK_ANSWER_CONSUMED_PREFIX):
            continue
        for item in line[len(PARK_ANSWER_CONSUMED_PREFIX) :].split(","):
            name = PurePosixPath(item.strip()).name
            if name:
                names.add(name)
    return frozenset(names)


def pending_review_answers(
    repo_root: Path, state_dir: str, branch: str, index_path: str
) -> tuple[ReviewParkPair, ...]:
    consumed = consumed_answer_names(committed_text(repo_root, index_path))
    return tuple(
        pair
        for pair in review_park_pairs(repo_root, state_dir, branch, index_path)
        if PurePosixPath(pair.answer).name not in consumed
    )
