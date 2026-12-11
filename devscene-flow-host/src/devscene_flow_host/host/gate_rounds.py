"""Derives a Run gates round and its arm from the tree, as a resumed engine session's G.0 does.

The rule: `resolve_gate_round` applies `plugin/instructions/plan_orchestration_instructions_core.md`
→ `### G.0 Resolve the round` and its **Pending an answer.** paragraph to the values the readers
return. An index is complete when it is tracked, its working text has no open entry, and it is not
pending an answer; the round is 1 + the complete count. The index numbered the round, where one
exists, takes the first arm that holds: pending an answer → `answer`; tracked with an open entry →
`fix`; untracked → `run`. No such index → `run`. An index is pending an answer when it is tracked,
it is this key's highest-numbered index, its committed text — the working file when the worktree
reports it unmodified, else `HEAD`'s — has no readiness entry and no `Park answer consumed:` line,
and the clarification lookup yields a pair naming its repo-relative path. So a modified answer-mode
revision carrying `[ ]` entries is `answer`, never `fix`. On the `answer` arm `pairs` holds one
`ReviewParkPair` per question path that lookup yielded, its `answer` the sibling `answer_<n>.md` in
the same directory, ascending by `<n>`; on every other arm it is `()`. `MAX_GATE_ROUNDS` is the
round cap. A `RecordError` from any reader propagates unchanged.

Deliberately not covered:
- Listing and reading an index, and matching its entries: `records/test_fix_plans.py`'s.
- The answer mode's dispatch of `test-fix-plan-writer`, and binding its log.
- The `Park answer:` clause: G.2's.
"""

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final, Literal

from devscene_flow_host.records.clarifications import pairs_naming
from devscene_flow_host.records.git_tracked import committed_text, is_tracked
from devscene_flow_host.records.review_park import ReviewParkPair
from devscene_flow_host.records.test_fix_plans import (
    FixPlanIndex,
    has_any_entry,
    has_open_entry,
    has_park_answer_consumed,
    list_fix_plan_indices,
    read_index_text,
)
from devscene_flow_host.records.worktree_status import modified_tracked_paths

TASK_GATE_KEY: Final = "task"
MAX_GATE_ROUNDS: Final = 5
_QUESTION_NAME: Final = re.compile(r"question_([0-9]+)\.md")


@dataclass(frozen=True)
class GateRound:
    number: int
    arm: Literal["run", "answer", "fix"]
    pairs: tuple[ReviewParkPair, ...] = ()


def _pair(question: str) -> ReviewParkPair:
    path = PurePosixPath(question)
    match = _QUESTION_NAME.fullmatch(path.name)
    if match is None:
        raise ValueError(f"'{question}' is not a question_<n>.md path")
    n = match.group(1)
    return ReviewParkPair(
        index=int(n), question=question, answer=(path.parent / f"answer_{n}.md").as_posix()
    )


def resolve_gate_round(repo_root: Path, state_dir: str, branch: str, gate_key: str) -> GateRound:
    indices = list_fix_plan_indices(repo_root, state_dir, branch, gate_key)
    tracked = {index.rel for index in indices if is_tracked(repo_root, index.rel)}
    highest = indices[-1].number if indices else 0

    def pending(index: FixPlanIndex) -> tuple[str, ...]:
        """The question paths naming the index when it is pending an answer, else `()`."""
        if index.rel not in tracked or index.number != highest:
            return ()
        if modified_tracked_paths(repo_root, [index.rel]):
            # A path staged but absent at `HEAD` has no committed text: both counts print 0.
            committed = committed_text(repo_root, index.rel) or ""
        else:
            committed = read_index_text(repo_root, index.rel)
        if has_any_entry(committed) or has_park_answer_consumed(committed):
            return ()
        return pairs_naming(repo_root, state_dir, branch, index.rel)

    def open_entry(index: FixPlanIndex) -> bool:
        return has_open_entry(read_index_text(repo_root, index.rel))

    complete = sum(
        1
        for index in indices
        if index.rel in tracked and not open_entry(index) and not pending(index)
    )
    number = 1 + complete
    current = next((index for index in indices if index.number == number), None)
    if current is None:
        return GateRound(number, "run")
    questions = pending(current)
    if questions:
        pairs = sorted((_pair(question) for question in questions), key=lambda pair: pair.index)
        return GateRound(number, "answer", tuple(pairs))
    if current.rel in tracked and open_entry(current):
        return GateRound(number, "fix")
    return GateRound(number, "run")
