"""Reads what a person must check after a user-review round: what was assumed, what was closed
without a fix, what the reviewers noted without blocking, what was added to dispatches, and what is
not pushed.

The rule: `read_review_round_review` fills each `ReviewRoundReview` field from its own sources only,
and a field whose source raises a `RecordError` or an `OSError` is `phase_ledger.Unreadable`
carrying that error's text. Each line form read, and its writer:
- an assumption is a line `task_run_review.assumption_lines` reads, which
  `plugin/agents/layer-implementer.md` → **Ask or assume.** writes in a unit's detail file. The
  units are the `finding_<K>.md` files on disk: first the round's fix plan's, `Finding <K>`, then
  those of each of the round's test fix plans, `Gate round <j>, Finding <K>`; each by number, one
  with no assumption left out. A missing folder is a `RecordError`, except the fix plan's when its
  index lists no finding;
- a disposition is a commit `devscene_flow_host.records.unit_commits` → `round_unit_commits` keeps
  whose `disposition` is not an already-passing one, in commit order;
- a reviewer observation is the path of a fix's `item_<K>/review_<i>.md` that a round commit changed
  and whose text at `HEAD` has a line opening with one of `OBSERVATION_HEADINGS`, sorted. The
  per-unit reviewer writes those headings, only over an item, as
  `plugin/instructions/review_files.md` → `## A file with no finding` requires. The folder serves
  every round, so the round's own paths are what leave an earlier round's files out;
- the dispatch additions are the `## ` headings the round added to
  `<state_dir>/dispatch_additions/<branch>.md`, which
  `plugin/instructions/dispatch_discipline_instructions.md` → `## The entry format` gives, with the
  path only when there is one or more;
- the delivery is `task_run_review.read_delivery`'s, over the whole branch.
No bash reader of the assumption, observation or dispatch-additions forms exists. It returns values
and decides no wording.

Deliberately not covered:
- A round's manual setup and conventions-document report: a round has neither.
- The per-unit reviews of test fixes and QA fixes, which are saved in other folders.
- A finding the index lists whose `finding_<K>.md` is missing from a folder that exists.
- An assumption or a heading inside a fenced block, which is read like any other.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import FIX_ITEM_REVIEWS, REVIEW_FIX_PLAN
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.review_rounds import round_suffix
from devscene_flow_host.records.test_fix_plans import (
    list_fix_plan_indices,
    review_gate_key,
    test_fix_findings_dir,
)
from devscene_flow_host.records.unit_commits import round_unit_commits

from devscene_run_report.records.phase_ledger import Unreadable, guarded, read_text
from devscene_run_report.records.review_round_scope import RoundScope, added_headings
from devscene_run_report.records.task_run_review import (
    BLOCK_HEADING,
    DISPATCH_ADDITIONS_DIRECTORY,
    Delivery,
    DispatchAdditions,
    Disposition,
    assumption_lines,
    read_delivery,
)

OBSERVATION_HEADINGS: Final = ("## Should Fix", "## Nice to Have")
_FINDING_FILE: Final = re.compile(r"finding_(?P<k>[0-9]+)\.md")
_ITEM_REVIEW: Final = r"item_[0-9]+/review_[0-9]+\.md"


@dataclass(frozen=True)
class UnitAssumptions:
    unit: str
    lines: tuple[str, ...]


@dataclass(frozen=True)
class ReviewRoundReview:
    assumptions: tuple[UnitAssumptions, ...] | Unreadable
    dispositions: tuple[Disposition, ...] | Unreadable
    reviewer_observations: tuple[str, ...] | Unreadable
    dispatch_additions: DispatchAdditions | Unreadable
    delivery: Delivery | Unreadable


def read_review_round_review(scope: RoundScope, config: HarnessConfig) -> ReviewRoundReview:
    return ReviewRoundReview(
        assumptions=guarded(lambda: _assumptions(scope, config.state_dir)),
        dispositions=guarded(lambda: _dispositions(scope)),
        reviewer_observations=guarded(lambda: _reviewer_observations(scope, config.state_dir)),
        dispatch_additions=guarded(lambda: _dispatch_additions(scope, config.state_dir)),
        delivery=guarded(
            lambda: read_delivery(scope.repo_root, config.default_branch, scope.branch)
        ),
    )


def _assumptions(scope: RoundScope, state_dir: str) -> tuple[UnitAssumptions, ...]:
    root = scope.repo_root
    plan = REVIEW_FIX_PLAN.format(
        state_dir=state_dir, branch=scope.branch, suffix=round_suffix(scope.number)
    )
    found: list[UnitAssumptions] = []
    if (root / plan).exists() or read_readiness(root / f"{plan}.md"):
        found.extend(_folder_assumptions(root / plan, ""))
    key = review_gate_key(scope.number)
    for index in list_fix_plan_indices(root, state_dir, scope.branch, key):
        folder = root / test_fix_findings_dir(state_dir, scope.branch, key, index.number)
        found.extend(_folder_assumptions(folder, f"Gate round {index.number}, "))
    return tuple(found)


def _folder_assumptions(folder: Path, unit_prefix: str) -> list[UnitAssumptions]:
    try:
        entries = list(folder.iterdir())
    except FileNotFoundError:
        raise RecordError(f"{folder}: does not exist") from None
    numbered = sorted(
        (int(match["k"]), entry)
        for entry in entries
        if (match := _FINDING_FILE.fullmatch(entry.name)) is not None
    )
    return [
        UnitAssumptions(unit=f"{unit_prefix}Finding {number}", lines=lines)
        for number, path in numbered
        if (lines := assumption_lines(read_text(path)))
    ]


def _dispositions(scope: RoundScope) -> tuple[Disposition, ...]:
    return tuple(
        Disposition(unit_label=commit.label, cause=commit.disposition)
        for commit in round_unit_commits(scope.commits)
        if commit.disposition is not None and not commit.already_passing
    )


def _reviewer_observations(scope: RoundScope, state_dir: str) -> tuple[str, ...]:
    folder = FIX_ITEM_REVIEWS.format(state_dir=state_dir, branch=scope.branch)
    review = re.compile(re.escape(folder) + _ITEM_REVIEW)
    # A file `HEAD` no longer holds reads as no text, so it has no heading.
    return tuple(
        rel
        for rel in sorted(scope.paths)
        if review.fullmatch(rel) is not None
        and any(line.startswith(OBSERVATION_HEADINGS) for line in scope.text_now(rel).split("\n"))
    )


def _dispatch_additions(scope: RoundScope, state_dir: str) -> DispatchAdditions:
    rel = f"{state_dir}/{DISPATCH_ADDITIONS_DIRECTORY}/{scope.branch}.md"
    count = added_headings(scope, rel, BLOCK_HEADING)
    return DispatchAdditions(count=count, path=rel if count else None)
