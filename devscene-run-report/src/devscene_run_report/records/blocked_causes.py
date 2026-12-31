"""Reads the recorded cause of each blocked interactive test.

The rule: `read_blocked_tests` reads only what `HEAD` holds, and the first place that has a cause
wins:
1. the merged indices of `own_indices`, in the order given, newest first;
2. the observations' last entry headed `blocked_problem(test, review_round)`;
3. the merged indices of `other_indices`, in the order given, newest first;
4. with a `review_round`, the observations' last entry headed `blocked_problem(test, <j>)` for each
   earlier round `<j>`, newest first, then the one headed `blocked_problem(test, None)`, the task
   run's.
A blank cause counts as none. A file that cannot be read is passed over when another place has the
cause; when none has, the cause is the first such file's `Unreadable`, never `None`.

Each line form read, and its writer; no bash reader of either exists:
- the list closing a merged index's `## Context` line, by `devscene-flow-host`'s
  `host/test_findings.py`; `devscene_flow_host.records.blocked_tests` → `listed_causes` reads it;
- an observation's `## ` heading and `- **evidence:** ` line, by `devscene-flow-host`'s
  `host/test_observations.py` through its `host/observations.py`.

It returns values and decides no wording.

Deliberately not covered:
- Which merged indices are the run's own, and their order: the caller's.
- A cause a session noted under a heading of its own: that test's cause is `None`.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from devscene_flow_host.records.blocked_tests import blocked_problem, listed_causes
from devscene_flow_host.records.branch_artifacts import OBSERVATIONS_DIRECTORY

from devscene_run_report.records.commit_texts import HEAD, CommitTexts
from devscene_run_report.records.phase_ledger import (
    ENTRY_HEADING,
    EVIDENCE_PREFIX,
    Unreadable,
    guarded,
)


@dataclass(frozen=True)
class BlockedTest:
    """`cause` is `None` when no committed file records one."""

    test: int
    cause: str | Unreadable | None


def read_blocked_tests(
    repo_root: Path,
    state_dir: str,
    branch: str,
    tests: Sequence[int],
    *,
    own_indices: Sequence[str],
    other_indices: Sequence[str] = (),
    review_round: int | None = None,
) -> tuple[BlockedTest, ...]:
    """In the order of `tests`; the index paths are repo-relative."""
    texts = CommitTexts(repo_root)
    observations = f"{state_dir}/{OBSERVATIONS_DIRECTORY}/{branch}.md"

    def cause_of(test: int) -> str | Unreadable | None:
        listed = partial(_listed_cause, test)
        places: list[tuple[str, Callable[[str], str | None]]] = [
            *((rel, listed) for rel in own_indices),
            (observations, partial(_observed_cause, blocked_problem(test, review_round))),
            *((rel, listed) for rel in other_indices),
        ]
        if review_round is not None:
            earlier: list[int | None] = [*range(review_round - 1, 0, -1), None]
            places.extend(
                (observations, partial(_observed_cause, blocked_problem(test, number)))
                for number in earlier
            )
        unreadable: Unreadable | None = None
        for rel, find in places:
            text = guarded(partial(texts.at, HEAD, rel))
            if isinstance(text, Unreadable):
                unreadable = unreadable or text
                continue
            cause = find(text)
            if cause is not None and cause.strip():
                return cause
        return unreadable

    return tuple(BlockedTest(test, cause_of(test)) for test in tests)


def _listed_cause(test: int, text: str) -> str | None:
    return listed_causes(text).get(test)


def _observed_cause(problem: str, text: str) -> str | None:
    """The evidence of the last entry headed `problem`."""
    lines = [line.removesuffix("\r") for line in text.split("\n")]
    starts = [at for at, line in enumerate(lines) if line == ENTRY_HEADING + problem]
    if not starts:
        return None
    for line in lines[starts[-1] + 1 :]:
        if line.startswith(ENTRY_HEADING):
            break
        if line.startswith(EVIDENCE_PREFIX):
            return line.removeprefix(EVIDENCE_PREFIX)
    return None
