"""No agent goes out over an input file that was not screened: `require_screened_prompt` on the task
engine, `require_screened_round` on the user-review engine while a round is planned, and
`require_screened_fixes` there once the round's fixes have begun.

The rule: a file on disk is screened when its path and the SHA-256 of its bytes are one of the
ledger's `screened:` lines, whichever of them.
- `require_screened_prompt` raises `PromptEdited` for a task prompt that is not screened, a missing
  one included.
- `require_screened_round` raises `PromptEdited`, its message naming the file repo-relative, in this
  order:
  - the ledger is not the active round's (`host/ledger_creation.py` → `holds_active_round`), because
    a newer review file came or the round's own was removed;
  - a review file of the branch, of whichever round, is not screened (`records/review_rounds.py` →
    `review_files`);
  - the task prompt exists and is not screened. A branch with no task prompt passes without one.
- `require_screened_fixes` raises it with the same messages, in this order:
  - round `number`'s own review file is missing;
  - a review file of round `number` or an earlier one is not screened;
  - the task prompt, as above.
  A review file of a later round changes nothing, screened or not: its round starts once this one is
  finished.
- A `RecordError` of `read_screened_lines` propagates.

Deliberately not covered:
- Screening again, which the caller `PromptEdited` reaches does.
- The clarification answers: the next `run` screens them before anything reads them.
- Whether the ledger is round `number`'s, in `require_screened_fixes`: the caller takes the number
  from the ledger.
"""

import os
from pathlib import Path
from typing import Final

from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.ledger_creation import holds_active_round
from devscene_flow_host.records.branch_artifacts import TASK_PROMPT
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    SCREENED_LINE,
    read_ledger_header,
    read_screened_lines,
)
from devscene_flow_host.records.review_rounds import (
    active_review_round,
    has_review_round,
    review_files,
    round_review_path,
)

PROMPT_EDITED_CAUSE: Final = "the task prompt has changed since it was screened"
REVIEW_MISSING_CAUSE: Final = "the review file {path} is missing"
OTHER_ROUND_CAUSE: Final = "the review file {path} is of a round the ledger was not written for"
REVIEW_NOT_SCREENED_CAUSE: Final = "the review file {path} was not screened as it is now"
ROUND_PROMPT_NOT_SCREENED_CAUSE: Final = "the task prompt {path} was not screened as it is now"


class PromptEdited(Exception):
    """An input file on disk is not one that was screened, or the round is no longer the newest; the
    input must be screened again."""


def require_screened_prompt(repo_root: Path, state_dir: str, branch: str) -> None:
    rel = TASK_PROMPT.format(state_dir=state_dir, branch=branch)
    if not _is_screened(repo_root, rel, read_screened_lines(repo_root, state_dir, branch)):
        raise PromptEdited(PROMPT_EDITED_CAUSE)


def require_screened_round(repo_root: Path, state_dir: str, branch: str) -> None:
    if not holds_active_round(repo_root, state_dir, branch):
        raise PromptEdited(_other_round_cause(repo_root, state_dir, branch))
    _require_screened(repo_root, state_dir, branch, review_files(repo_root, state_dir, branch))


def require_screened_fixes(repo_root: Path, state_dir: str, branch: str, number: int) -> None:
    if not has_review_round(repo_root, state_dir, branch, number):
        missing = round_review_path(state_dir, branch, number)
        raise PromptEdited(REVIEW_MISSING_CAUSE.format(path=missing))
    reviews = review_files(repo_root, state_dir, branch, through=number)
    _require_screened(repo_root, state_dir, branch, reviews)


def _require_screened(
    repo_root: Path, state_dir: str, branch: str, reviews: tuple[str, ...]
) -> None:
    screened = read_screened_lines(repo_root, state_dir, branch)
    for rel in reviews:
        if not _is_screened(repo_root, rel, screened):
            raise PromptEdited(REVIEW_NOT_SCREENED_CAUSE.format(path=rel))
    prompt = TASK_PROMPT.format(state_dir=state_dir, branch=branch)
    # As the screen script lists it: a dangling link counts as present.
    if os.path.lexists(repo_root / prompt) and not _is_screened(repo_root, prompt, screened):
        raise PromptEdited(ROUND_PROMPT_NOT_SCREENED_CAUSE.format(path=prompt))


def _is_screened(repo_root: Path, rel: str, screened: tuple[str, ...]) -> bool:
    return SCREENED_LINE.format(path=rel, sha=document_digest(repo_root / rel)) in screened


def _other_round_cause(repo_root: Path, state_dir: str, branch: str) -> str:
    active = active_review_round(repo_root, state_dir, branch)
    try:
        header = read_ledger_header(repo_root, state_dir, branch)
    except RecordError:
        header = None
    recorded = None if header is None else header.round_number
    if active is None or (recorded is not None and recorded > active):
        missing = round_review_path(state_dir, branch, recorded or 1)
        return REVIEW_MISSING_CAUSE.format(path=missing)
    newest = review_files(repo_root, state_dir, branch)[-1]
    return OTHER_ROUND_CAUSE.format(path=newest)
