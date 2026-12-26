"""Reads a branch's clarification questions, answered and open, each with its origin.

The rule: `read_answered_pairs` reads `<stateDir>/clarifications/<branch>/` as
`hr_top_level_answered_pairs` does (`cli/templates/scripts/lib/harness-run-lib.sh`): a pair is a
top-level `question_<n>.md`, `<n>` all digits, with a sibling `answer_<n>.md` that is a regular
file, in ascending numeric `<n>`; no subdirectory is read. Each question's origin is read as
`pd_raised_by` reads it (`cli/templates/scripts/lib/planning-driver-lib.sh`): the text after
`Raised by: ` on the first such line before the first `## ` line, a trailing CR stripped, else
`None`. `read_answered_pairs` opens no answer file: an origin is told from the question alone.
`read_archived_pairs` reads the `answered/` archive under that directory in the same way.
`read_open_questions` reads the same directory for its complement: every top-level
`question_<n>.md`, `<n>` all digits, with no sibling `answer_<n>.md` regular file, in ascending
numeric `<n>`, each origin read as `read_answered_pairs` reads one; no subdirectory is read.
`read_pair_text` reads one pair file's text as `pd_pairs_text` `cat`s it (the same library), and is
called only for pairs the caller has kept, so a `Phase G` answer is never opened before Phase D.
`max_question_index` reads the directory as `hr_max_question_index` does (the same harness
library): the highest `<n>` of an existing `question_<n>.md`, `<n>` all digits read base-10, at the
top level and under `answered/` together, else `0`. `pairs_naming` reads as the autonomous
user-review fork's `<park_answer_lookup>` row does
(`plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract —
bindings`): every `question_<n>.md` directly under the directory and under its
`answered/` archive whose bytes contain the given text, kept only where `answer_<n>.md` sits in the
same directory, as repo-relative question paths, sorted; a missing directory yields `()`. It opens
no answer file. `read_question_files` reads every question of the branch with its answer, for the
clarification digest: each regular `question_<n>.md`, `<n>` all digits read base-10, at the top
level and under `answered/` together, in ascending numeric `<n>`, its answer the regular
`answer_<n>.md` in the same directory, else `None`; a missing directory yields `()`. It opens answer
files, a `Phase G` one included, so only the Phase D step calls it. It decodes with
`surrogateescape`, so a file that is not UTF-8 is kept byte for byte, where the other readers that
decode raise `RecordError`. The channel never reuses an index; where one sits in both places the
top-level file is taken, so an index never yields two entries. `read_screened_files` reads the files
one screen park names, as `cli/templates/scripts/prompt-injection-screen.sh` → `pis_park_pairs`
takes them: the path of every `Screened file: ` line whose next line is a well-formed `sha256: `
line, in file order; `()` when there is none or the question file is gone. The module reads values
and decides nothing with them.

Deliberately not covered:
- What a question with no answer means in the clarification digest, and how its block is written.
- Which origins reach a writer, and which writer: `host/planning_entry.py`'s.
- What an open question means for a park about to be written: `host/setup_run.py`'s.
- Whether the question `read_screened_files` is given is a screen park, which `pis_park_pairs`
  checks by its `Raised by: ` line: the caller's.
- Rendering the pairs between the untrusted-data markers into a prompt: `host/agent_prompts.py`'s.
"""

import re
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.records.errors import RecordError

CLARIFICATIONS_DIRECTORY: Final = "clarifications"
ANSWERED_DIRECTORY: Final = "answered"
RAISED_BY_PREFIX: Final = "Raised by: "
SCREENED_FILE_PREFIX: Final = "Screened file: `"
_HEADING_PREFIX: Final = "## "
_QUESTION_NAME: Final = re.compile(r"question_([0-9]+)\.md")
_SCREENED_FILE: Final = re.compile(re.escape(SCREENED_FILE_PREFIX) + "(.+)`")
_SCREENED_HASH: Final = re.compile("sha256: `[0-9a-f]{64}`")


@dataclass(frozen=True)
class AnsweredPair:
    """`question` and `answer` are repo-relative paths; `raised_by` is the question's origin."""

    index: int
    question: str
    answer: str
    raised_by: str | None


def read_answered_pairs(repo_root: Path, state_dir: str, branch: str) -> tuple[AnsweredPair, ...]:
    return _pairs_in(repo_root, PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch))


def read_archived_pairs(repo_root: Path, state_dir: str, branch: str) -> tuple[AnsweredPair, ...]:
    return _pairs_in(
        repo_root, PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch, ANSWERED_DIRECTORY)
    )


def _pairs_in(repo_root: Path, rel_dir: PurePosixPath) -> tuple[AnsweredPair, ...]:
    directory = repo_root / rel_dir
    try:
        names = [entry.name for entry in directory.iterdir()]
    except FileNotFoundError:
        return ()

    found: list[tuple[int, str]] = []
    for name in names:
        match = _QUESTION_NAME.fullmatch(name)
        if match and (directory / f"answer_{match.group(1)}.md").is_file():
            found.append((int(match.group(1)), match.group(1)))
    found.sort(key=lambda item: item[0])

    pairs: list[AnsweredPair] = []
    for index, n in found:
        question = directory / f"question_{n}.md"
        if question.is_file():
            try:
                raw = question.read_bytes()
            except FileNotFoundError:
                continue
            raised_by = _raised_by(raw, question)
        elif question.exists():
            raised_by = None
        else:
            continue
        pairs.append(
            AnsweredPair(
                index=index,
                question=(rel_dir / f"question_{n}.md").as_posix(),
                answer=(rel_dir / f"answer_{n}.md").as_posix(),
                raised_by=raised_by,
            )
        )
    return tuple(pairs)


@dataclass(frozen=True)
class OpenQuestion:
    """`question` is a repo-relative path; `raised_by` is the question's origin."""

    index: int
    question: str
    raised_by: str | None


def read_open_questions(repo_root: Path, state_dir: str, branch: str) -> tuple[OpenQuestion, ...]:
    rel_dir = PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch)
    directory = repo_root / rel_dir
    try:
        names = [entry.name for entry in directory.iterdir()]
    except FileNotFoundError:
        return ()

    found: list[tuple[int, str]] = []
    for name in names:
        match = _QUESTION_NAME.fullmatch(name)
        if match and not (directory / f"answer_{match.group(1)}.md").is_file():
            found.append((int(match.group(1)), match.group(1)))
    found.sort(key=lambda item: item[0])

    questions: list[OpenQuestion] = []
    for index, n in found:
        question = directory / f"question_{n}.md"
        if question.is_file():
            try:
                raw = question.read_bytes()
            except FileNotFoundError:
                continue
            raised_by = _raised_by(raw, question)
        elif question.exists():
            raised_by = None
        else:
            continue
        questions.append(
            OpenQuestion(
                index=index,
                question=(rel_dir / f"question_{n}.md").as_posix(),
                raised_by=raised_by,
            )
        )
    return tuple(questions)


def max_question_index(repo_root: Path, state_dir: str, branch: str) -> int:
    directory = repo_root / PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch)
    highest = 0
    for searched in (directory, directory / ANSWERED_DIRECTORY):
        try:
            entries = list(searched.iterdir())
        except (FileNotFoundError, NotADirectoryError):
            continue
        for entry in entries:
            match = _QUESTION_NAME.fullmatch(entry.name)
            # `[ -e ]`: any entry that resolves, a dangling symlink not.
            if match and entry.exists():
                highest = max(highest, int(match.group(1), 10))
    return highest


def pairs_naming(repo_root: Path, state_dir: str, branch: str, text: str) -> tuple[str, ...]:
    rel_dir = PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch)
    needle = text.encode("utf-8")
    found: list[str] = []
    for rel_searched in (rel_dir, rel_dir / ANSWERED_DIRECTORY):
        searched = repo_root / rel_searched
        try:
            entries = list(searched.iterdir())
        except (FileNotFoundError, NotADirectoryError):
            continue
        for entry in entries:
            match = _QUESTION_NAME.fullmatch(entry.name)
            if not match or not entry.is_file():
                continue
            if not (searched / f"answer_{match.group(1)}.md").is_file():
                continue
            try:
                raw = entry.read_bytes()
            except FileNotFoundError:
                continue
            if needle in raw:
                found.append((rel_searched / entry.name).as_posix())
    return tuple(sorted(found))


@dataclass(frozen=True)
class QuestionFile:
    """`question` and `answer` are repo-relative paths; `raised_by` is the question's origin.

    `text` and `answer_text` encode back to the files' own bytes with `surrogateescape`.
    """

    index: int
    question: str
    answer: str | None
    text: str
    answer_text: str | None
    raised_by: str | None


def read_question_files(repo_root: Path, state_dir: str, branch: str) -> tuple[QuestionFile, ...]:
    rel_dir = PurePosixPath(state_dir, CLARIFICATIONS_DIRECTORY, branch)
    found: dict[int, QuestionFile] = {}
    # Top level first: the first file read for an index is the one kept.
    for rel_searched in (rel_dir, rel_dir / ANSWERED_DIRECTORY):
        searched = repo_root / rel_searched
        try:
            names = sorted(entry.name for entry in searched.iterdir())
        except (FileNotFoundError, NotADirectoryError):
            continue
        for name in names:
            match = _QUESTION_NAME.fullmatch(name)
            if not match:
                continue
            index = int(match.group(1), 10)
            if index in found:
                continue
            text = _regular_file_text(searched / name)
            if text is None:
                continue
            answer_name = f"answer_{match.group(1)}.md"
            answer_text = _regular_file_text(searched / answer_name)
            found[index] = QuestionFile(
                index=index,
                question=(rel_searched / name).as_posix(),
                answer=None if answer_text is None else (rel_searched / answer_name).as_posix(),
                text=text,
                answer_text=answer_text,
                raised_by=_origin(text),
            )
    return tuple(found[index] for index in sorted(found))


def _regular_file_text(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        return path.read_bytes().decode("utf-8", errors="surrogateescape")
    except FileNotFoundError:
        return None


def read_pair_text(repo_root: Path, rel: str) -> str:
    path = repo_root / rel
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the clarification file '{rel}' cannot be read") from None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def read_screened_files(repo_root: Path, question: str) -> tuple[str, ...]:
    """`question` and the paths returned are repo-relative."""
    path = repo_root / question
    try:
        lines = path.read_bytes().decode("utf-8").split("\n")
    except FileNotFoundError:
        return ()
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    return tuple(
        named.group(1)
        for line, after in pairwise(lines)
        if (named := _SCREENED_FILE.fullmatch(line)) and _SCREENED_HASH.fullmatch(after)
    )


def _raised_by(raw: bytes, path: Path) -> str | None:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    return _origin(text)


def _origin(text: str) -> str | None:
    for raw_line in text.split("\n"):
        line = raw_line.removesuffix("\r")
        if line.startswith(_HEADING_PREFIX):
            return None
        if line.startswith(RAISED_BY_PREFIX):
            return line[len(RAISED_BY_PREFIX) :]
    return None
