"""Where a drive of fix planning enters, decided from the ledger, the parks, the saved walk and the
committed files, and which files an interrupted drive may have left uncommitted.

The rule: `decide_fix_plan_entry` reads a graph bound to the user-review round
(`host/fix_plan_graph.py` → `bind_review_round`). The first match wins:
1. `R1` and `R2` resolved: a saved `Call` continues; an open park of this fix plan raised by a
   function node is `StillParked`; a saved park at a function node resuming at itself, its question
   no longer open, continues; anything else is `PlanningDone`.
2. An open park of this fix plan is `StillParked`, naming the node that raised it.
3. A saved `Call`, or a saved park at a function node resuming at itself, continues and re-runs that
   call alone, whether or not the answer is still on disk. `QUESTION_NODES` are the exception: the
   questions lived only in the drive that asked them, so these read on.
4. `R1` resolved and `R2` open starts at `commit_fix_plan`, with no resume and no pairs: the passing
   round is already committed.
5. The writer's pairs are this fix plan's answered pairs raised by the writer, the round or one of
   its gates whose number the answers record in `HEAD` does not list. With any, the walk starts at
   the writer with them and `round_resume`'s next round, the counter at 0.
6. A saved `Dispatch` or `DispatchSet` continues when its inputs exist: the plan index in `HEAD` for
   a gate or a revision, and on disk every findings file a revision carries. A writer's dispatch
   that is no revision continues only while `HEAD` holds no plan index: over a committed plan it
   was an answered start whose pairs are gone, and it would write the plan again.
7. Otherwise the walk starts through `rebuild_resume`, its limit counted from the answers record in
   `HEAD`: at the round when the plan index is in `HEAD`, else at the writer. A plan on disk that is
   not in `HEAD` is unfinished work, never a plan.
A walk the store cannot read (its `ValueError`) is no walk, and a start then carries the reason as
`lost_walk`. The drive never discards this walk for a restore: a restore touches nothing under
`stateDir`, and no step here reads anything else back. A `RecordError` propagates.

`resumed_fix_plan_entry` is the entry of a call typed in a terminal that brings the returns of the
agents an earlier call handed out: the saved `Dispatch` or `DispatchSet` continued with
`outcome=None`. For the writer it carries the answered pairs whose number is in `appended`, the
numbers its prompt carried, so a question answered since is left for the next writer; for a gate it
carries none. Any other saved step is a `ValueError`, and so is a walk the store cannot read.
`decide_fix_plan_entry` cannot stand in for it: until the draft is committed, rule 5 finds the
writer's pairs unused and starts the writer again.

`interrupted_paths` is the plan's index and folder, the findings folders, `PLAN_REVISIONS_FOLDER`
and `LESSONS_PATH`, repo-relative, a folder ending in `/`. It is `()` for a saved `End`, a saved
`Interrupt` on `<questions_ask>` and a saved `Stop` for `cap` or `branch_gone`: everything was
committed, so a change is a person's, and at the limit a person may edit the plan before answering.
It is every path for any other saved step, for no saved walk and for one the store cannot read. It
goes by the saved step, never by whether the walk is finished: a `Stop` is saved as finished too.

Deliberately not covered:
- Acting on the decision, and the prompt an answered start sends.
- Returning a half-written plan to `HEAD`: `host/fix_plan_run.py`'s, before a start at the round.
- The prompt-injection screen's park: `records/fix_plan_parks.py` never returns it.
- Whether `interrupted_paths` is asked at all: the caller's, only while `R1` or `R2` is open.
"""

from collections.abc import Collection
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    DispatchNode,
    DispatchSet,
    End,
    FlowGraph,
    FunctionNode,
    Interrupt,
    Refused,
    RoundNode,
    Step,
    Stop,
    Walker,
)

from devscene_flow_host.host.call_failures import origin_node
from devscene_flow_host.host.fix_plan_graph import (
    ANSWERS_RECORD_PATH,
    BRANCH_GONE_REASON,
    CAP_REASON,
    FILES_PATH,
    FIX_PLAN_NODE,
    INDEX_PATH,
    PUSH_QUESTION_LESSONS_NODE,
    QUESTION_LESSONS_NODE,
    QUESTIONS_BINDING,
    ROUND_NODE,
    WRITER_NODE,
)
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_entry import (
    NOTHING_TO_RESUME,
    ContinueWalk,
    PlanningDone,
    PlanningEntry,
    StartWalk,
    StillParked,
)
from devscene_flow_host.host.prompt_variants import (
    REVISION_VARIANT,
    declared_variant,
    findings_files,
)
from devscene_flow_host.host.resume import rebuild_resume, round_resume
from devscene_flow_host.records.branch_artifacts import LESSONS_PATH, PLAN_REVISIONS_FOLDER
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.fix_plan_answers import AppliedAnswers, parse_applied_answers
from devscene_flow_host.records.fix_plan_parks import read_fix_plan_pairs, read_open_fix_plan_parks
from devscene_flow_host.records.git_tracked import committed_bytes, committed_text
from devscene_flow_host.records.ledger import (
    FIX_PLANNING_ENTRIES,
    RESOLVED_VALUES,
    read_ledger_entries,
)

QUESTION_NODES: Final = (QUESTION_LESSONS_NODE, PUSH_QUESTION_LESSONS_NODE)
_COMMITTED_STOPS: Final = (CAP_REASON, BRANCH_GONE_REASON)


def decide_fix_plan_entry(
    walker: Walker, repo_root: Path, state_dir: str, branch: str
) -> PlanningEntry:
    graph = walker.graph
    index = render_path(graph.paths[INDEX_PATH], state_dir, branch)
    marks = {entry.id: entry.mark for entry in read_ledger_entries(repo_root, state_dir, branch)}
    converged, committed = (marks.get(entry) in RESOLVED_VALUES for entry in FIX_PLANNING_ENTRIES)
    saved, lost_walk = _saved(walker)
    parked = [
        origin_node(graph, park.raised_by)
        for park in read_open_fix_plan_parks(repo_root, state_dir, branch, index)
    ]

    if converged and committed:
        if isinstance(saved, Call):
            return ContinueWalk(None, ())
        for node in parked:
            if isinstance(graph.nodes.get(node), FunctionNode):
                return StillParked(node)
        return _continued_call(graph, saved) or PlanningDone()
    if parked:
        return StillParked(parked[0])
    continued = _continued_call(graph, saved)
    if continued is not None and not _at_question_node(saved):
        return continued
    if converged:
        return StartWalk(FIX_PLAN_NODE, None, (), lost_walk)

    applied = applied_answers(graph, repo_root, state_dir, branch)
    pairs = tuple(
        pair
        for pair in read_fix_plan_pairs(repo_root, state_dir, branch, index)
        if _for_writer(graph, pair) and pair.index not in applied.indices
    )
    if pairs:
        resume = round_resume(graph, walker.host, repo_root, state_dir, branch, WRITER_NODE)
        return StartWalk(WRITER_NODE, resume, pairs, lost_walk)

    plan_committed = committed_bytes(repo_root, index) is not None
    if isinstance(saved, (Dispatch, DispatchSet)) and _inputs_exist(
        graph, repo_root, saved, plan_committed
    ):
        return ContinueWalk(None, ())
    entry, resume = rebuild_resume(
        graph,
        walker.host,
        repo_root,
        state_dir,
        branch,
        ROUND_NODE if plan_committed else WRITER_NODE,
        budget_start=applied.start_round,
    )
    return StartWalk(entry, resume, (), lost_walk)


def resumed_fix_plan_entry(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, *, appended: Collection[int]
) -> ContinueWalk:
    graph = walker.graph
    saved = walker.current()
    if not isinstance(saved, (Dispatch, DispatchSet)):
        raise ValueError(NOTHING_TO_RESUME.format(flow=graph.flow))
    if isinstance(saved, DispatchSet) or saved.node != WRITER_NODE:
        return ContinueWalk(None, ())
    index = render_path(graph.paths[INDEX_PATH], state_dir, branch)
    answered = read_fix_plan_pairs(repo_root, state_dir, branch, index)
    return ContinueWalk(None, tuple(pair for pair in answered if pair.index in appended))


def interrupted_paths(walker: Walker, state_dir: str, branch: str) -> tuple[str, ...]:
    saved, _ = _saved(walker)
    if (
        isinstance(saved, End)
        or (isinstance(saved, Interrupt) and saved.binding == QUESTIONS_BINDING)
        or (isinstance(saved, Stop) and saved.reason in _COMMITTED_STOPS)
    ):
        return ()
    graph = walker.graph
    templates = [
        graph.paths[INDEX_PATH],
        graph.paths[FILES_PATH],
        *(
            node.findings_folder
            for node in graph.nodes.values()
            if isinstance(node, DispatchNode) and node.findings_folder is not None
        ),
        PLAN_REVISIONS_FOLDER,
        LESSONS_PATH,
    ]
    return tuple(render_path(template, state_dir, branch) for template in templates)


def _saved(walker: Walker) -> tuple[Step | None, str | None]:
    """The saved step, or `None` with the store's reason when the saved walk cannot be read."""
    try:
        step = walker.current()
    except ValueError as error:
        return None, str(error)
    return (None if isinstance(step, Refused) else step), None


def _continued_call(graph: FlowGraph, saved: Step | None) -> ContinueWalk | None:
    if isinstance(saved, Call):
        return ContinueWalk(None, ())
    if (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        return ContinueWalk(saved.resume_outcome, ())
    return None


def _at_question_node(saved: Step | None) -> bool:
    return isinstance(saved, (Call, Interrupt)) and saved.node in QUESTION_NODES


def applied_answers(
    graph: FlowGraph, repo_root: Path, state_dir: str, branch: str
) -> AppliedAnswers:
    """The answers record in `HEAD`, never the one on disk, which an unfinished writer may leave."""
    record = render_path(graph.paths[ANSWERS_RECORD_PATH], state_dir, branch)
    return parse_applied_answers(committed_text(repo_root, record), source=record)


def _for_writer(graph: FlowGraph, pair: AnsweredPair) -> bool:
    node = graph.nodes.get(origin_node(graph, pair.raised_by))
    return isinstance(node, (DispatchNode, RoundNode))


def _inputs_exist(
    graph: FlowGraph, repo_root: Path, saved: Dispatch | DispatchSet, plan_committed: bool
) -> bool:
    for dispatch in saved.dispatches if isinstance(saved, DispatchSet) else (saved,):
        node = graph.nodes.get(dispatch.node)
        if not isinstance(node, DispatchNode):
            return False
        revision = declared_variant(node, dispatch) == REVISION_VARIANT
        first_write = node.id == WRITER_NODE and not revision
        # A first write needs no plan in `HEAD`; a gate or a revision needs one.
        if plan_committed == first_write:
            return False
        # No session walks this graph, so a revision's files are its closed round's alone.
        if revision and not all(
            (repo_root / file).exists() for file in findings_files((), dispatch.closed_round)
        ):
            return False
    return True
