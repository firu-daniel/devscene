"""What the docs-survey, statistics, observations, clarification-digest and run-complete steps
share: the commit that ticks a ledger entry alone, and the report of a landed commit and of its
push.

The rule:
- `tick_entry` flips `entry` with `flip_ledger_entry` and always makes the pushed `ledger-flip`
  commit, so an entry already `[x]` but uncommitted still lands. Its result is `commit_outcome`'s. A
  `CommitPointError`, a ref lock included, or a `RecordError` propagates: the caller maps it.
- `log_landed` narrates one line from the caller's template over `{entry}`, `{sha}` and
  `{subject}`, the sha `not reported` when the wrapper printed none.
- `report_push` narrates `PUSH_LINE` for a `pushed:` value that is present and not `yes`; `failed`
  adds one `silent-failure` observation, its problem `PUSH_PROBLEMS`' for the entry. It changes no
  outcome.

Deliberately not covered:
- The commit of a step's own file, and which outcome its failure is: each step's module.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Completed

from devscene_flow_host.host.commit_points import (
    CommitResult,
    commit_artifact,
    commit_wrapper_path,
    flip_ledger_entry,
    landed_wrong_reason,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_outcome
from devscene_flow_host.records.ledger import (
    CLARIFICATION_DIGEST_ENTRY,
    DOCS_ENTRY,
    OBSERVATIONS_ENTRY,
    RUN_COMPLETE_ENTRY,
    STATISTICS_ENTRY,
)

NOT_COMMITTED_OUTCOME: Final = "not_committed"
TICKED_LINE: Final = "D: ledger entry {entry} ticked: {sha} {subject}"
PUSH_LINE: Final = "D: the push did not land: {value}"
PUSH_PROBLEMS: Final[Mapping[str, str]] = MappingProxyType(
    {
        DOCS_ENTRY: "A docs-target-list commit could not be pushed",
        STATISTICS_ENTRY: "A branch-statistics commit could not be pushed",
        OBSERVATIONS_ENTRY: "An improvement-observations commit could not be pushed",
        CLARIFICATION_DIGEST_ENTRY: "A clarification-digest commit could not be pushed",
        RUN_COMPLETE_ENTRY: "A run-summary commit could not be pushed",
    }
)
_LEDGER_FLIP_ARTIFACT: Final = "ledger-flip"
_PUSH_LANDED: Final = "yes"
_PUSH_FAILED: Final = "failed"
_NOT_REPORTED: Final = "not reported"


async def tick_entry(
    entry: str,
    *,
    repo_root: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
    observations: Observations,
) -> Completed:
    await asyncio.to_thread(flip_ledger_entry, repo_root, state_dir, branch, entry)
    result = await commit_artifact(
        commit_wrapper_path(main_repo), repo_root, _LEDGER_FLIP_ARTIFACT, entry=entry, push=True
    )
    outcome = commit_outcome(landed_wrong_reason(result, flip=None))
    if outcome.outcome == COMMITTED_OUTCOME:
        log_landed(TICKED_LINE, entry, result, narrate)
    report_push(entry, result, narrate, observations)
    return outcome


def log_landed(
    template: str, entry: str, result: CommitResult, narrate: Callable[[str], None]
) -> None:
    line = template.format(
        entry=entry, sha=result.commit_sha or _NOT_REPORTED, subject=result.subject or ""
    )
    narrate(line.rstrip())


def report_push(
    entry: str,
    result: CommitResult,
    narrate: Callable[[str], None],
    observations: Observations,
) -> None:
    value = result.pushed
    if value is None or value == _PUSH_LANDED:
        return
    narrate(PUSH_LINE.format(value=value))
    if value == _PUSH_FAILED:
        observations.add(
            "silent-failure",
            PUSH_PROBLEMS[entry],
            f"pushed: {value}",
            "the landed commit stays unpushed until the next push",
        )
