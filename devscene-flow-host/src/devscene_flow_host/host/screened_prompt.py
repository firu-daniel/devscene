"""`require_screened_prompt`: no agent goes out over a task prompt that was not screened.

The rule: the task prompt on disk is screened when its path and the SHA-256 of its bytes are one of
the ledger's `screened:` lines, whichever of them. Anything else, a missing prompt included, is
`PromptEdited`. A `RecordError` of `read_screened_lines` propagates.

Deliberately not covered: screening the prompt again, which the caller `PromptEdited` reaches does.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.records.branch_artifacts import TASK_PROMPT
from devscene_flow_host.records.ledger import SCREENED_LINE, read_screened_lines

PROMPT_EDITED_CAUSE: Final = "the task prompt has changed since it was screened"


class PromptEdited(Exception):
    """The task prompt on disk is not one that was screened; it must be screened again."""


def require_screened_prompt(repo_root: Path, state_dir: str, branch: str) -> None:
    rel = TASK_PROMPT.format(state_dir=state_dir, branch=branch)
    line = SCREENED_LINE.format(path=rel, sha=document_digest(repo_root / rel))
    if line not in read_screened_lines(repo_root, state_dir, branch):
        raise PromptEdited(PROMPT_EDITED_CAUSE)
