"""Where a planning walk enters, decided from the ledger, the answered pairs, the saved walk and
the drafts on disk.

The rule: `decide_planning_entry` reads as `cli/templates/scripts/lib/planning-driver-lib.sh` →
`pd_entry`, with `pd_pairs`, `pd_walk_usable` and `pd_block_usable`, in `pd_entry`'s order:
- `P1`, `P2` and `P3` all resolved (`x` or `-`) is `PlanningDone`, except a saved `Interrupt`
  at a `FunctionNode` resuming at that same node: the `P3` tick rides `commit_task_plan`'s
  commit, so a park taken at or after it is still that node's outstanding effect. It is continued
  with its `resume_outcome` and no pairs only when `answered_function_interrupt` holds, whatever
  `discard_walk` says; unanswered, it is `StillParked` naming the node, and nothing is re-run;
- a saved walk the store cannot read (its `ValueError`: a malformed state, another `version`) is
  no saved walk, and the start carries the error's message as `lost_walk`;
- the writer pairs are the answered pairs minus a `Phase G` origin, a prompt-injection screen
  origin, a `GRAPH_CHANGE_RAISER` origin (`host/graph_change.py`), a `HELD_PUSH_RAISER` origin
  (`host/push_points.py`), a function-node origin (`host/call_failures.py` → `function_origin`)
  and a setup origin (`setup_origin`); a kept pair raised by a UI-test agent makes them UI pairs;
- with `discard_walk` — the drive start's restore changed the run copy — no saved step is
  continued, and the walk starts as below;
- a saved `Call` is continued with `outcome=None` and no pairs, unconditionally: a function checks
  before it acts, so `continue_run` running it again is safe;
- a saved `Interrupt` at a function node is continued with its `resume_outcome` and no pairs when
  its park is answered (`answered_function_interrupt`), which re-runs that call; unanswered, it
  falls through to the start, where the ledger decides;
- a usable saved `Dispatch` or `DispatchSet` is continued with `outcome=None`, carrying the pairs
  only when its first node declares `prompts`; a usable saved `Interrupt` is continued with its
  `resume_outcome` only when there are writer pairs, so a parked writer keeps its saved variant;
  every other saved step, and no saved walk, falls through;
- otherwise the walk starts at the first entry that holds: with writer pairs `ui_writer` for UI
  pairs else `plan_writer`; `P1` `x` with `P2` resolved `commit_task_plan`, whose `--flip P3`
  closes planning; `P1` `x` with the UI-test index on disk `ui_review`; `P1` `x`
  `ui_writer`; the story index on disk `plan_round`; else `plan_writer`. A start with writer
  pairs is an extend and takes `round_resume`'s resume, so its counter begins at 0; a start with
  none is a rebuild and takes its entry and resume from `rebuild_resume`, which carries the loop
  budget over from the round files.
`resumed_entry` is the entry of a call typed in a terminal that brings the returns of the agents an
earlier call handed out: the saved `Dispatch` or `DispatchSet` continued with `outcome=None`, with
the writer pairs when its first node declares `prompts`. It asks neither the ledger nor whether the
step is usable, since those agents have already answered it. Any other saved step is a `ValueError`,
and so is a walk the store cannot read.
`answered_function_park` holds when the saved step is an `Interrupt` at a `FunctionNode` and
`answered_function_interrupt` holds for it — the drive start's `keep_walk`; `answered_park` is
that `Interrupt` when it holds, else `None`, for any graph. `planning_resolved`
holds exactly when `decide_planning_entry` would return `PlanningDone`, and writes, runs and
publishes nothing.
A step is unusable when the ledger contradicts its first node — `P1` `x` inside `P1`'s loop, `P2`
resolved inside `P2`'s loop, `P1` open inside `P2`'s loop with no `MilestonePassage("P1")` in its
`passed` — when a dispatch's required index is absent, or when a findings file a revision carries
exists neither as given nor under the repository root. A ledger entry's loop is derived from the
graph: every node with an outcome `RouteEdge` naming it, plus such a round node's gates and
writer. A `RecordError` propagates.

Deliberately not covered:
- Acting on the decision — `start_run` / `continue_run`, the prompt builder over the pairs: the
  run driver's, `host/planning_run.py`.
- Creating the ledger and its `P0`: the fork's Setup.
- Archiving consumed pairs: the watcher's.
- A flow other than the planning graph.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

from graphscene import (
    Call,
    Dispatch,
    DispatchNode,
    DispatchSet,
    FlowGraph,
    FunctionNode,
    Interrupt,
    MilestonePassage,
    RoundNode,
    RoundResume,
    RouteEdge,
    Walker,
)

from devscene_flow_host.host.call_failures import (
    answered_function_interrupt,
    function_origin,
    setup_origin,
)
from devscene_flow_host.host.graph_change import GRAPH_CHANGE_RAISER
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_functions import UI_TEST_INDEX_PATH
from devscene_flow_host.host.prompt_variants import (
    INITIAL_VARIANT,
    REVISION_VARIANT,
    declared_variant,
    findings_files,
)
from devscene_flow_host.host.push_points import HELD_PUSH_RAISER
from devscene_flow_host.host.re_entry import current_step
from devscene_flow_host.host.resume import rebuild_resume, round_resume
from devscene_flow_host.host.round_gates import HostStep
from devscene_flow_host.host.screen_calls import SCREEN_ORIGIN
from devscene_flow_host.records.clarifications import AnsweredPair, read_answered_pairs
from devscene_flow_host.records.ledger import (
    DONE_VALUE,
    PLANNING_ENTRIES,
    RESOLVED_VALUES,
    PlanningMark,
    PlanningMarks,
    read_planning_marks,
)

PLAN_WRITER_ENTRY: Final = "plan_writer"
PLAN_ROUND_ENTRY: Final = "plan_round"
UI_WRITER_ENTRY: Final = "ui_writer"
UI_REVIEW_ENTRY: Final = "ui_review"
CONVERGENCE_ENTRY: Final = "convergence"
CONVERGENCE_COMMITS_ENTRY: Final = "commit_task_plan"
STORY_INDEX_PATH: Final = "story_index"
PHASE_G_ORIGIN: Final = "Phase G"
UI_WRITER_AGENT: Final = "ui-tests-plan-writer"
UI_REVIEWER_AGENT: Final = "ui-tests-plan-reviewer"

NOTHING_TO_RESUME: Final = "the saved walk of '{flow}' waits for no agent"

_P1: Final = PLANNING_ENTRIES[0]
_P2: Final = PLANNING_ENTRIES[1]


@dataclass(frozen=True)
class PlanningDone:
    pass


@dataclass(frozen=True)
class StillParked:
    """An unanswered park at a function node, saved with `P1`–`P3` resolved: no node is run and
    the open park stands."""

    node: str


@dataclass(frozen=True)
class ContinueWalk:
    """`outcome` is `None` for `continue_run(outcome=None)`, else the interrupt's resume
    outcome."""

    outcome: str | None
    pairs: tuple[AnsweredPair, ...]


@dataclass(frozen=True)
class StartWalk:
    """`lost_walk` is the one-line reason the saved walk could not be read, else `None`."""

    entry: str
    resume: RoundResume | None
    pairs: tuple[AnsweredPair, ...]
    lost_walk: str | None = None


PlanningEntry: TypeAlias = PlanningDone | StillParked | ContinueWalk | StartWalk


def _saved(walker: Walker, repo_root: Path, branch: str) -> tuple[HostStep | None, str | None]:
    """The saved step, or `None` with the store's reason when the saved walk cannot be read."""
    try:
        return current_step(walker, repo_root, branch), None
    except ValueError as error:
        return None, str(error)


def _self_park(graph: FlowGraph, saved: HostStep | None) -> Interrupt | None:
    parked = None if saved is None else saved.action
    if (
        isinstance(parked, Interrupt)
        and isinstance(graph.nodes.get(parked.node), FunctionNode)
        and parked.resume == parked.node
    ):
        return parked
    return None


def _all_resolved(marks: PlanningMarks) -> bool:
    return _resolved(marks.p1) and _resolved(marks.p2) and _resolved(marks.p3)


def answered_park(walker: Walker, repo_root: Path, state_dir: str, branch: str) -> Interrupt | None:
    saved, _ = _saved(walker, repo_root, branch)
    action = None if saved is None else saved.action
    if not isinstance(action, Interrupt):
        return None
    answered = read_answered_pairs(repo_root, state_dir, branch)
    return action if answered_function_interrupt(walker.graph, action, answered) else None


def answered_function_park(walker: Walker, repo_root: Path, state_dir: str, branch: str) -> bool:
    return answered_park(walker, repo_root, state_dir, branch) is not None


def planning_resolved(walker: Walker, repo_root: Path, state_dir: str, branch: str) -> bool:
    if not _all_resolved(read_planning_marks(repo_root, state_dir, branch)):
        return False
    saved, _ = _saved(walker, repo_root, branch)
    return _self_park(walker.graph, saved) is None


def decide_planning_entry(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, *, discard_walk: bool = False
) -> PlanningEntry:
    graph = walker.graph
    marks = read_planning_marks(repo_root, state_dir, branch)
    saved, lost_walk = _saved(walker, repo_root, branch)
    if _all_resolved(marks):
        parked = _self_park(graph, saved)
        if parked is not None:
            if answered_function_interrupt(
                graph, parked, read_answered_pairs(repo_root, state_dir, branch)
            ):
                return ContinueWalk(parked.resume_outcome, ())
            return StillParked(parked.node)
        return PlanningDone()
    answered = read_answered_pairs(repo_root, state_dir, branch)
    pairs, ui_pairs = _writer_pairs(graph, answered)

    action = None if discard_walk or saved is None else saved.action
    if isinstance(action, Call):
        return ContinueWalk(None, ())
    if isinstance(action, Interrupt) and isinstance(graph.nodes.get(action.node), FunctionNode):
        if answered_function_interrupt(graph, action, answered):
            return ContinueWalk(action.resume_outcome, ())
    elif (
        saved is not None
        and isinstance(action, (Dispatch, DispatchSet, Interrupt))
        and _usable(graph, repo_root, state_dir, branch, marks, action, saved.revision_findings)
    ):
        if isinstance(action, Interrupt):
            if pairs:
                return ContinueWalk(action.resume_outcome, pairs)
        else:
            return _continued(graph, action, pairs)

    entry = _start_entry(repo_root, state_dir, branch, graph, marks, pairs, ui_pairs)
    if pairs:
        resume = round_resume(graph, walker.host, repo_root, state_dir, branch, entry)
    else:
        entry, resume = rebuild_resume(graph, walker.host, repo_root, state_dir, branch, entry)
    return StartWalk(entry, resume, pairs, lost_walk)


def resumed_entry(walker: Walker, repo_root: Path, state_dir: str, branch: str) -> ContinueWalk:
    action = current_step(walker, repo_root, branch).action
    if not isinstance(action, (Dispatch, DispatchSet)):
        raise ValueError(NOTHING_TO_RESUME.format(flow=walker.graph.flow))
    pairs, _ = _writer_pairs(walker.graph, read_answered_pairs(repo_root, state_dir, branch))
    return _continued(walker.graph, action, pairs)


def _continued(
    graph: FlowGraph, action: Dispatch | DispatchSet, pairs: tuple[AnsweredPair, ...]
) -> ContinueWalk:
    first = _first_node(action)
    node = None if first is None else graph.nodes.get(first)
    writer = isinstance(node, DispatchNode) and node.prompts is not None
    return ContinueWalk(None, pairs if writer else ())


def _resolved(mark: PlanningMark) -> bool:
    return mark in RESOLVED_VALUES


def _writer_pairs(
    graph: FlowGraph, answered: tuple[AnsweredPair, ...]
) -> tuple[tuple[AnsweredPair, ...], bool]:
    kept: list[AnsweredPair] = []
    ui = False
    for pair in answered:
        origin = pair.raised_by or ""
        if origin.startswith(PHASE_G_ORIGIN) or origin.startswith(SCREEN_ORIGIN):
            continue
        if origin.split(" ", 1)[0] in (GRAPH_CHANGE_RAISER, HELD_PUSH_RAISER):
            continue
        if setup_origin(pair) is not None:
            continue
        if function_origin(graph, pair) is not None:
            continue
        if UI_WRITER_AGENT in origin or UI_REVIEWER_AGENT in origin:
            ui = True
        kept.append(pair)
    return tuple(kept), ui


def _start_entry(
    repo_root: Path,
    state_dir: str,
    branch: str,
    graph: FlowGraph,
    marks: PlanningMarks,
    pairs: tuple[AnsweredPair, ...],
    ui_pairs: bool,
) -> str:
    if pairs:
        return UI_WRITER_ENTRY if ui_pairs else PLAN_WRITER_ENTRY
    if marks.p1 == DONE_VALUE:
        if _resolved(marks.p2):
            return CONVERGENCE_COMMITS_ENTRY
        if _index(graph, repo_root, state_dir, branch, UI_TEST_INDEX_PATH).exists():
            return UI_REVIEW_ENTRY
        return UI_WRITER_ENTRY
    if _index(graph, repo_root, state_dir, branch, STORY_INDEX_PATH).exists():
        return PLAN_ROUND_ENTRY
    return PLAN_WRITER_ENTRY


def _index(graph: FlowGraph, repo_root: Path, state_dir: str, branch: str, key: str) -> Path:
    return repo_root / render_path(graph.paths[key], state_dir, branch)


def _ledger_loop(graph: FlowGraph, entry: str) -> frozenset[str]:
    loop: set[str] = set()
    for node in graph.nodes.values():
        if not isinstance(node, (DispatchNode, RoundNode)):
            continue
        if not any(
            isinstance(edge, RouteEdge) and edge.milestone == entry
            for edge in node.outcomes.values()
        ):
            continue
        loop.add(node.id)
        if isinstance(node, RoundNode):
            loop.update(node.gates)
            if node.writer is not None:
                loop.add(node.writer)
    return frozenset(loop)


def _first_node(action: Dispatch | DispatchSet | Interrupt) -> str | None:
    if isinstance(action, DispatchSet):
        return action.dispatches[0].node if action.dispatches else None
    return action.node


def _usable(
    graph: FlowGraph,
    repo_root: Path,
    state_dir: str,
    branch: str,
    marks: PlanningMarks,
    action: Dispatch | DispatchSet | Interrupt,
    revision_findings: tuple[str, ...],
) -> bool:
    dispatches: tuple[Dispatch, ...] = (
        (action,)
        if isinstance(action, Dispatch)
        else action.dispatches
        if isinstance(action, DispatchSet)
        else ()
    )
    for dispatch in dispatches:
        if not _dispatch_usable(graph, repo_root, state_dir, branch, dispatch, revision_findings):
            return False
    first = _first_node(action)
    if first is None:
        return True
    if marks.p1 == DONE_VALUE and first in _ledger_loop(graph, _P1):
        return False
    if first in _ledger_loop(graph, _P2):
        if _resolved(marks.p2):
            return False
        if marks.p1 != DONE_VALUE and MilestonePassage(_P1) not in action.passed:
            return False
    return True


def _dispatch_usable(
    graph: FlowGraph,
    repo_root: Path,
    state_dir: str,
    branch: str,
    dispatch: Dispatch,
    revision_findings: tuple[str, ...],
) -> bool:
    node = graph.nodes.get(dispatch.node)
    variant = declared_variant(node, dispatch) if isinstance(node, DispatchNode) else None
    required = _required_index(graph, dispatch.node, variant)
    if required is not None and not _index(graph, repo_root, state_dir, branch, required).exists():
        return False
    if variant == REVISION_VARIANT:
        files = findings_files(revision_findings, dispatch.closed_round)
        for file in files:
            if not Path(file).exists() and not (repo_root / file).exists():
                return False
    return True


def _required_index(graph: FlowGraph, node: str, variant: str | None) -> str | None:
    p1_gates = {
        gate
        for member in _ledger_loop(graph, _P1)
        if isinstance(round_node := graph.nodes[member], RoundNode)
        for gate in round_node.gates
    }
    if (
        node in p1_gates
        or (node == PLAN_WRITER_ENTRY and variant == REVISION_VARIANT)
        or (node == UI_WRITER_ENTRY and variant == INITIAL_VARIANT)
    ):
        return STORY_INDEX_PATH
    if node == UI_REVIEW_ENTRY or (node == UI_WRITER_ENTRY and variant == REVISION_VARIANT):
        return UI_TEST_INDEX_PATH
    return None
