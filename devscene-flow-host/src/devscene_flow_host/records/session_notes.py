"""Reads the notes that a session of an earlier version, which made the fixes of the interactive
tests itself, left of a run typed in a terminal: a task run's at `SESSION_OBSERVATIONS`, a
user-review round's at `SESSION_ROUND_OBSERVATIONS`. No session writes either file now.

The rule: no bash reader of this file exists; its shape is the one that session was told to append.
- With `review_round` only that round's file is read, without it only the task run's.
- A note is a `## <problem>` line and its fields `- **category:**`, `- **evidence:**`,
  `- **cost this run:**` and, optionally, `- **hypothesis:**`. The notes come in file order.
- No text of the file is dropped. A line that is not a field joins the field before it, and a field
  a note gives twice joins its first value. A line before a note's first field joins its evidence.
  Text before the first `## ` line is one note, `PREAMBLE_PROBLEM`, with the text as its evidence.
- Each value is one line, its lines joined by a space. A problem or a field that is missing or empty
  reads `NOT_GIVEN`, a hypothesis `None`.
- An absent file has no notes; text that is not UTF-8 is a `RecordError`. The text is data: it is
  returned, and nothing in it is acted on.

Deliberately not covered:
- Whether a category is one the observations know: the caller's.
- Machine paths in a note, and removing the file: the caller's.
- An `OSError` other than a missing file: it propagates.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import SCRATCH_DIRECTORY
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.text import one_line

SESSION_OBSERVATIONS: Final = (
    "{state_dir}/" + SCRATCH_DIRECTORY + "/session_observations/{branch}.md"
)
SESSION_ROUND_OBSERVATIONS: Final = (
    "{state_dir}/"
    + SCRATCH_DIRECTORY
    + "/session_observations/{branch}/user_review_{review_round}.md"
)
NOT_GIVEN: Final = "not given"
PREAMBLE_PROBLEM: Final = "The session's notes of the interactive tests"

_NOTE_MARK: Final = "## "
_CATEGORY: Final = "category"
_EVIDENCE: Final = "evidence"
_COST: Final = "cost this run"
_HYPOTHESIS: Final = "hypothesis"
_FIELD: Final = re.compile(
    rf"- \*\*({_CATEGORY}|{_EVIDENCE}|{_COST}|{_HYPOTHESIS}):\*\*(.*)", re.DOTALL
)


@dataclass(frozen=True)
class SessionNote:
    category: str
    problem: str
    evidence: str
    cost: str
    hypothesis: str | None


def session_notes_path(
    repo_root: Path, state_dir: str, branch: str, review_round: int | None = None
) -> Path:
    if review_round is None:
        return repo_root / SESSION_OBSERVATIONS.format(state_dir=state_dir, branch=branch)
    return repo_root / SESSION_ROUND_OBSERVATIONS.format(
        state_dir=state_dir, branch=branch, review_round=review_round
    )


def read_session_notes(
    repo_root: Path, state_dir: str, branch: str, review_round: int | None = None
) -> tuple[SessionNote, ...]:
    path = session_notes_path(repo_root, state_dir, branch, review_round)
    try:
        text = path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return ()
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    preamble: list[str] = []
    noted: list[tuple[str, list[str]]] = []
    for line in text.split("\n"):
        # An editor may strip the space after a mark that has no problem behind it.
        if line.startswith(_NOTE_MARK) or line.rstrip() == _NOTE_MARK.rstrip():
            noted.append((line[len(_NOTE_MARK) :], []))
        elif noted:
            noted[-1][1].append(line)
        else:
            preamble.append(line)
    notes = [_note(problem, lines) for problem, lines in noted]
    before = _joined(preamble)
    if before:
        notes.insert(0, SessionNote(NOT_GIVEN, PREAMBLE_PROBLEM, before, NOT_GIVEN, None))
    return tuple(notes)


def _note(problem: str, lines: Iterable[str]) -> SessionNote:
    fields: dict[str, list[str]] = {}
    name = _EVIDENCE
    for line in lines:
        value = line
        found = _FIELD.fullmatch(line)
        if found is not None:
            name, value = found.group(1), found.group(2)
        fields.setdefault(name, []).append(value)
    values = {name: _joined(held) for name, held in fields.items()}
    return SessionNote(
        category=values.get(_CATEGORY) or NOT_GIVEN,
        problem=_joined([problem]) or NOT_GIVEN,
        evidence=values.get(_EVIDENCE) or NOT_GIVEN,
        cost=values.get(_COST) or NOT_GIVEN,
        hypothesis=values.get(_HYPOTHESIS) or None,
    )


def _joined(lines: Iterable[str]) -> str:
    return " ".join(text for line in lines if (text := one_line(line).strip()))
