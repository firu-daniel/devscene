"""What went wrong in the interactive tests, as entries of the run's observations: a blocked test, a
dev server that could not be checked, and three or more failed rounds.

The rule: each entry is made through `Observations.add_once` under a heading fixed per test or per
condition, so it is there once however many calls and sessions take part.
- `note_blocked` and `note_unchecked_server` add nothing when a note in the session's notes of the
  task run, or with `review_round` of that user-review round alone, already reports the same, since
  such a note has a heading of the session's own, which `add_once` cannot match. Notes that cannot
  be read, a `RecordError` or an `OSError`, count as none.
- With `review_round` the heading of both ends in `IN_REVIEW_ROUND`: `add_once` compares headings
  over the whole branch file, so an entry of the task run or of another round would otherwise keep
  this round's out.
- A note reports test `N` as blocked when the word `blocked`, in any case, stands in its problem or
  its evidence and it names test `N`. It names the tests whose numbers follow `test` or `tests`, in
  any case: one number, or several joined by commas, `and` or `&`, each with nothing, a space, `_`,
  `-` or `#` before it. Numbers are compared whole. When the problem names a test, only the tests it
  names count, otherwise those the evidence names.
- A note reports an unverified server when its problem and evidence together, in any case, hold both
  a name of the server, one of `_SERVER_NAMES`, and a statement that something was not verified:
  one of `_UNVERIFIED`, or `not`, `never`, `cannot` or a word ending in `n't`, followed in the same
  sentence, with at most three words between, by one of `_VERIFY`.
- `note_rounds` adds nothing below `ROUNDS_THRESHOLD` failed rounds. Its heading is the one a
  session of an earlier version used in its notes.

Deliberately not covered:
- A note that names test `N` and calls something else blocked: it counts as a report.
- A note that names the server and calls something else unverified: it counts as a report.
- A note that says the server was not verified in other words: it does not count, so the entry is
  added beside it.
- When each function is called, and that the number of failed rounds is final: the caller's.
"""

import re
from pathlib import Path
from typing import Final

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.session_notes import SessionNote, read_session_notes

BLOCKED_PROBLEM: Final = "UI test {test} was blocked"
BLOCKED_COST: Final = "one test without a verdict"
UNCHECKED_SERVER_PROBLEM: Final = "The dev server of the interactive tests could not be checked"
UNCHECKED_SERVER_EVIDENCE: Final = "the process table could not be read"
UNCHECKED_SERVER_COST: Final = "the tests ran against a server not known to be the run's own"
IN_REVIEW_ROUND: Final = " in user-review round {round}"
ROUNDS_PROBLEM: Final = "The interactive tests needed three or more QA rounds"
ROUNDS_EVIDENCE: Final = "{failed} failed rounds"
ROUNDS_COST: Final = "{failed} rounds of fixes and repeated tests"
ROUNDS_THRESHOLD: Final = 3

_NUMBER: Final = r"[ _-]?#?([0-9]+)"
# `[^\W_]` is a letter or a digit: `_` may stand beside a word, as in `ui_test_3_blocked`.
_TESTS: Final = re.compile(
    rf"(?<![^\W_])tests?({_NUMBER}(?:\s*(?:,\s*(?:and\b|&)?|and\b|&)\s*{_NUMBER})*)",
    re.IGNORECASE,
)
_BLOCKED: Final = re.compile(r"(?<![^\W_])blocked(?![^\W_])", re.IGNORECASE)
_SERVER_NAMES: Final = ("dev server", "dev-server", "liveness")
_UNVERIFIED: Final = frozenset({"unverified", "unchecked"})
_NEGATIONS: Final = frozenset({"not", "never", "cannot"})
_VERIFY: Final = frozenset({"verify", "verified", "check", "checked", "confirm", "confirmed"})
_WORDS_BETWEEN: Final = 3
_SENTENCE_END: Final = re.compile(r"[.!?][^\w\s]*\s+")
_WORD: Final = re.compile(r"\w+(?:'\w+)*")


def note_blocked(
    observations: Observations,
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    test: int,
    cause: str,
    review_round: int | None = None,
) -> None:
    notes = _session_notes(repo_root, state_dir, branch, review_round)
    if not any(_reports_blocked(note, test) for note in notes):
        problem = _of_round(BLOCKED_PROBLEM.format(test=test), review_round)
        observations.add_once("tooling-gap", problem, cause, BLOCKED_COST)


def note_unchecked_server(
    observations: Observations,
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    review_round: int | None = None,
) -> None:
    notes = _session_notes(repo_root, state_dir, branch, review_round)
    if not any(_reports_unverified_server(note) for note in notes):
        observations.add_once(
            "tooling-gap",
            _of_round(UNCHECKED_SERVER_PROBLEM, review_round),
            UNCHECKED_SERVER_EVIDENCE,
            UNCHECKED_SERVER_COST,
        )


def note_rounds(observations: Observations, failed: int) -> None:
    if failed >= ROUNDS_THRESHOLD:
        observations.add_once(
            "optimization",
            ROUNDS_PROBLEM,
            ROUNDS_EVIDENCE.format(failed=failed),
            ROUNDS_COST.format(failed=failed),
        )


def _of_round(problem: str, review_round: int | None) -> str:
    return problem if review_round is None else problem + IN_REVIEW_ROUND.format(round=review_round)


def _session_notes(
    repo_root: Path, state_dir: str, branch: str, review_round: int | None
) -> tuple[SessionNote, ...]:
    try:
        return read_session_notes(repo_root, state_dir, branch, review_round)
    except (RecordError, OSError):
        return ()


def _reports_blocked(note: SessionNote, test: int) -> bool:
    if not any(_BLOCKED.search(text) for text in (note.problem, note.evidence)):
        return False
    return test in (_named_tests(note.problem) or _named_tests(note.evidence))


def _named_tests(text: str) -> frozenset[int]:
    return frozenset(
        int(number)
        for named in _TESTS.finditer(text)
        for number in re.findall(r"[0-9]+", named.group(1))
    )


def _reports_unverified_server(note: SessionNote) -> bool:
    texts = [text.lower().replace("’", "'") for text in (note.problem, note.evidence)]
    if not any(name in text for text in texts for name in _SERVER_NAMES):
        return False
    return any(
        _says_unverified(_WORD.findall(sentence))
        for text in texts
        for sentence in _SENTENCE_END.split(text)
    )


def _says_unverified(words: list[str]) -> bool:
    if not _UNVERIFIED.isdisjoint(words):
        return True
    return any(
        (word in _NEGATIONS or word.endswith("n't"))
        and not _VERIFY.isdisjoint(words[index + 1 : index + _WORDS_BETWEEN + 2])
        for index, word in enumerate(words)
    )
