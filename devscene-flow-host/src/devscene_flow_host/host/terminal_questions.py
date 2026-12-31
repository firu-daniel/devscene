"""What a run's questions mean to a terminal session: which are asked, which end the run, and where
one goes once it was used.

The rule:
- `unsafe_parks` is the open questions raised by exactly `screen_calls.SCREEN_ORIGIN`, which only
  the screen script writes, for a file it found unsafe. The same origin followed by
  `run_records.RAISED_BY_SUFFIX` is the driver's own question about a screen that could not be
  completed, and is asked like any other.
- `questions_to_ask` is every other open question, ascending, each with the path its answer goes to:
  `answer_<n>.md` beside `question_<n>.md`.
- `retire_unsafe_parks`, for a run typed again, moves each unsafe park to `answered/` with no answer
  beside it. The screen script reads its recorded hashes there too, so an unchanged file is refused
  again with no agent started, and an edited one is screened.
- `archive_answered` moves the pair of each given index to `answered/`, as `autonomous-watcher.sh` →
  `archive_answered_pair` does for a headless run. A file already gone is no error. The question
  moves first: a call killed between the two never leaves an answered question open again.
- No move overwrites a file: a pair with either name taken in `answered/` stays whole where it is,
  so no answer ends up beside another question.

Deliberately not covered:
- Judging an answer's text: no park of a docs catalog run needs it, since each one runs its step
  again.
- An unsafe park somebody answered: it is not open, so it is neither returned nor retired here. Its
  answer lets nothing through, since the screen refuses the recorded hash again.
- Which indices were used, printing a question, and the lock two calls are kept apart by: the
  caller's.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from devscene_flow_host.host.screen_calls import SCREEN_ORIGIN
from devscene_flow_host.records.clarifications import (
    ANSWERED_DIRECTORY,
    CLARIFICATIONS_DIRECTORY,
    OpenQuestion,
    read_open_questions,
)


@dataclass(frozen=True)
class QuestionToAsk:
    """`question` and `answer` are repo-relative paths; no file is at `answer` yet."""

    index: int
    question: str
    answer: str


def unsafe_parks(repo_root: Path, state_dir: str, branch: str) -> tuple[OpenQuestion, ...]:
    standing = read_open_questions(repo_root, state_dir, branch)
    return tuple(question for question in standing if question.raised_by == SCREEN_ORIGIN)


def questions_to_ask(repo_root: Path, state_dir: str, branch: str) -> tuple[QuestionToAsk, ...]:
    return tuple(
        QuestionToAsk(
            index=question.index,
            question=question.question,
            answer=_answer_path(question.question),
        )
        for question in read_open_questions(repo_root, state_dir, branch)
        if question.raised_by != SCREEN_ORIGIN
    )


def retire_unsafe_parks(repo_root: Path, state_dir: str, branch: str) -> None:
    for park in unsafe_parks(repo_root, state_dir, branch):
        _archive(repo_root, (park.question,))


def archive_answered(repo_root: Path, state_dir: str, branch: str, indices: Iterable[int]) -> None:
    directory = PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch)
    for index in indices:
        question = (directory / f"question_{index}.md").as_posix()
        _archive(repo_root, (question, _answer_path(question)))


def _answer_path(question: str) -> str:
    path = PurePosixPath(question)
    return path.with_name(path.name.replace("question_", "answer_", 1)).as_posix()


def _archive(repo_root: Path, rels: tuple[str, ...]) -> None:
    """Moves the files of `rels` that exist, in order, or none when a name is taken."""
    moves = [
        (source, source.parent / ANSWERED_DIRECTORY / source.name)
        for source in (repo_root / rel for rel in rels)
        if _exists(source)
    ]
    if any(_exists(target) for _, target in moves):
        return
    for source, target in moves:
        target.parent.mkdir(exist_ok=True)
        try:
            source.rename(target)
        except FileNotFoundError:
            continue


def _exists(path: Path) -> bool:
    return path.exists() or path.is_symlink()
