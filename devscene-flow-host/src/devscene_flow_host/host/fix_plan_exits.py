"""`act_on_fix_plan_exit`: what the run driver does once a fix-planning drive has stopped — the
hand-off narration, the saves, the pauses and the parks — returning the stop kind.

The rule: the graph is bound to the user-review round (`host/fix_plan_graph.py` →
`bind_review_round`), and narration, observations and question headings are `host/run_exits.py`'s.
- `done` and an `End` are `handed_off`. An `End` narrates the converged plan's index and folder, the
  writer's four counts, `NOT_REPORTED` for one this drive did not see, each gate the `End` reports
  as skipped, and `DISPATCH_ADDITIONS_LINE`; `done` narrates nothing.
- `parked` narrates `STILL_PARKED_LINE` over the nodes of this fix plan's open parks and writes
  nothing.
- Every park's body opens with the line `records/fix_plan_parks.py` tells a fix plan's parks by, and
  is written by `host/row_walk.py` → `park_once`, so a standing one is never asked twice:
  - `<questions_ask>` is raised by the writer, never by the push node it is taken at: an origin that
    names a function node means a failed call, and its answer never reaches the writer;
  - any other `Interrupt` is a failed call, `host/call_failures.py` → `function_failure_park`'s;
  - a `cap` `Stop` first commits its last round, since the limit is taken before that round's commit
    node runs, and names the reviews that failed it and the plan's open rejected findings;
  - a `blocker` or `error` `Stop` first commits the round's review files as a partial round when a
    gate was out, and nothing when the writer was: what it left is unfinished. A `Stop` names no
    round, so the number is the highest review file's, or the next one when that round's revision
    note is on disk. Each held agent gets one part;
  - a `branch_gone` `Stop` is raised by its push node, and a `Refused` by the round.
- The questions park and the `blocker` or `error` park also name the reviews that failed the latest
  round, when every due gate reviewed it and `HEAD` holds no revision note after it: an answered
  writer is sent only the question and the answer. An uncommitted note is what an unfinished writer
  left.
- Before a `stop`, `pause` or `undelivered` halt is recorded, the pending step is saved: a call runs
  with each call its `committed` edges lead to, up to and including the push; a review set gets a
  partial round commit under its own number; a writer gets nothing.
- A refused save, before a halt or a park, is narrated and observed as `silent-failure`, and the
  halt or the park goes on.
- With `users_files`, a round is saved only when it answers `()` for the commit's kind. Any other
  answer narrates `run_exits.NOT_COMMITTED_LINE` in the commit's place, with no observation: the
  files stay on disk for the round's next commit, and the halt or the park goes on. A pending call
  is not asked about here: `functions` answers for it, and its `Failed` is a refused save.
- A STOP is `run_exits.act_on_exit`'s with the user-review engine's command, as `kill_switch` while
  the kill switch is present.
- Every return-document read is listed in `RETURN_FIELD_READS`.

Deliberately not covered:
- Running the drive, filling the outcome, and which answers it used: the caller's.
- A standing park another fix plan of the branch raised at the same node: `park_once` goes by the
  raiser, so no second question is written until that one is answered.
- Which files are the user's: the caller's `users_files`, over `host/fix_plan_files.py` →
  `fix_plan_run_files`, and the `GuardedFixPlanFunctions` it gives as `functions`. What
  `users_files` raises propagates.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, TypeAlias

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchNode,
    DispatchSet,
    End,
    Failed,
    FlowGraph,
    FunctionHost,
    FunctionNode,
    GateRecord,
    Halt,
    Interrupt,
    NodeResult,
    Refused,
    RoundNode,
    RoundPassage,
    RouteEdge,
    RunExit,
    Step,
    Stop,
)

from devscene_flow_host.host.call_failures import function_failure_park, origin_node
from devscene_flow_host.host.commit_points import CommitPointError, landed_wrong_reason
from devscene_flow_host.host.fix_plan_dispatch import fix_plan_template
from devscene_flow_host.host.fix_plan_functions import (
    FIX_PLAN_ROUND_ARTIFACT,
    FIX_PLAN_ROUND_PARTIAL_ARTIFACT,
    commit_review_round,
)
from devscene_flow_host.host.fix_plan_graph import (
    ARCHITECTURE_NODE,
    BLOCKER_REASON,
    BRANCH_GONE_REASON,
    CAP_REASON,
    ERROR_REASON,
    FILES_PATH,
    INDEX_PATH,
    PARITY_NODE,
    QUESTIONS_BINDING,
    REVISION_NOTE_PATH,
    ROUND_NODE,
    WRITER_NODE,
)
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    LANDED_WRONG_OUTCOME,
    PUSH_BRANCH,
    PUSH_HELD_OUTCOME,
    PUSHED_OUTCOME,
)
from devscene_flow_host.host.planning_run import PlanningOutcome
from devscene_flow_host.host.predicates import HarnessPredicateHost
from devscene_flow_host.host.row_walk import NO_NODE, park_once
from devscene_flow_host.host.run_control import kill_switch_present
from devscene_flow_host.host.run_exits import (
    ASK_EVIDENCE,
    ASK_PROBLEM,
    BUDGET_EVIDENCE,
    BUDGET_NEXT_STEP,
    BUDGET_PROBLEM,
    CALL_FAILURE_EVIDENCE,
    CALL_FAILURE_PROBLEM,
    DISPATCH_ADDITIONS_LINE,
    ESCALATE_EVIDENCE,
    ESCALATE_PROBLEM,
    FLOW_EFFICIENCY,
    LANDED_WRONG_PROBLEM,
    NOT_CAPTURED,
    NOT_COMMITTED_LINE,
    NOT_REPORTED,
    PARKED_COST,
    PAUSE_EVIDENCE,
    PAUSE_NEXT_STEP,
    PAUSE_PROBLEM,
    PAUSED_COST,
    PAUSED_LINE,
    PUSH_HELD_PROBLEM,
    QUESTION_BODY,
    QUESTION_HEADING,
    QUESTIONS_FIELD,
    QUESTIONS_NOT_CAPTURED,
    QUESTIONS_TITLE,
    REENTRY_COMMANDS,
    REFUSED_COST,
    REFUSED_PROBLEM,
    SESSION_AGENT,
    SESSION_ATTEMPT_ITEM,
    SESSION_ATTEMPTS,
    SESSION_HEADING,
    SESSION_REASON,
    SILENT_FAILURE,
    SKIP_ITEM,
    SKIPS_LINE,
    STILL_PARKED_LINE,
    UNDELIVERED_EVIDENCE,
    UNDELIVERED_NEXT_STEP,
    UNDELIVERED_PROBLEM,
    StopKind,
    act_on_exit,
)
from devscene_flow_host.host.run_records import write_pause
from devscene_flow_host.records.fix_plan_parks import (
    FIX_PLAN_PARK_PREFIX,
    read_open_fix_plan_parks,
)
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.index_evidence import read_index_evidence
from devscene_flow_host.records.ledger import USER_REVIEW_ENGINE
from devscene_flow_host.records.round_evidence import read_round_evidence
from devscene_flow_host.records.round_files import next_review_index
from devscene_flow_host.records.text import encodable_line, one_line

BLOCKER_FIELD: Final = "blocker"
COUNT_FIELDS: Final = ("valid_must_fix", "valid_should_fix", "valid_nice_to_have", "invalid")
RETURN_FIELD_READS: Final[tuple[tuple[str, str], ...]] = (
    (WRITER_NODE, QUESTIONS_FIELD),
    *((WRITER_NODE, field) for field in COUNT_FIELDS),
    *((node, BLOCKER_FIELD) for node in (WRITER_NODE, PARITY_NODE, ARCHITECTURE_NODE)),
)

QUESTIONS_TEMPLATE: Final = "questions.md"
FAILED_ROUND_TEMPLATE: Final = "failed_round.md"
LIMIT_TEMPLATE: Final = "limit.md"
REJECTED_ENTRIES_TEMPLATE: Final = "rejected_entries.md"
NOT_DONE_TEMPLATE: Final = "not_done.md"
REFUSED_TEMPLATE: Final = "refused.md"

CONVERGED_LINE: Final = "CONVERGED: {branch} — the fix plan converged"
INDEX_LINE: Final = "fix plan index: {path}"
FILES_LINE: Final = "per-finding files: {path}"
COUNT_LINE: Final = "{field}: {count}"
SKIPPED_REPORT: Final = "skipped"

PAUSE_PHASE: Final = "fix planning"
BUDGET_PHASE: Final = "fix planning (job time limit)"
UNDELIVERED_PHASE: Final = "fix planning (API overload)"

STOP_TITLE: Final = "Fix planning stopped at {node} ({reason})"
REFUSED_TITLE: Final = "Fix planning refused a step"
REFUSED_OPENING: Final = "The fix-planning walk refused a step:"
BRANCH_GONE_OPENING: Final = "The push at `{node}` found the branch gone from the remote:"
FAILED_REVIEW: Final = "- `{gate}`: `{file}`\n"
BLOCKER_ITEM: Final = "- blocker: {blocker}\n"

NOT_SAVED_LINE: Final = "{what}: not saved — {cause}"
NOT_SAVED_PROBLEM: Final = "A commit or push was refused while fix planning was stopping"
NOT_SAVED_COST: Final = "the work stays unsaved until the next launch"
ROUND_SAVE: Final = "review round {number}"
UNBOUND_EXIT: Final = "the fix-planning row does not act on {exit}"

FixPlanKind: TypeAlias = Literal["done", "kill_switch", "stop_file", "parked", "run"]


@dataclass(frozen=True)
class FixPlanOutcome:
    """`pending` is the walk's saved step; `writer_counts` is the last `returned` document of the
    drive's writer."""

    kind: FixPlanKind
    exit: RunExit | None = None
    sessions: NodeSessions | None = None
    pending: Step | None = None
    time_stop: str | None = None
    writer_counts: Mapping[str, object] | None = None


async def act_on_fix_plan_exit(
    outcome: FixPlanOutcome,
    *,
    graph: FlowGraph,
    functions: FunctionHost,
    repo_root: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    review_round: int,
    wrapper: Path,
    observations: Observations,
    narrate: Callable[[str], None],
    now: datetime,
    users_files: Callable[[str], tuple[str, ...]] | None = None,
) -> StopKind:
    actor = _Actor(
        outcome,
        graph=graph,
        functions=functions,
        repo_root=repo_root,
        main_repo=main_repo,
        state_dir=state_dir,
        branch=branch,
        review_round=review_round,
        wrapper=wrapper,
        observations=observations,
        narrate=narrate,
        now=now,
        users_files=users_files,
    )
    return await actor.act()


class _Actor:
    def __init__(
        self,
        outcome: FixPlanOutcome,
        *,
        graph: FlowGraph,
        functions: FunctionHost,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        wrapper: Path,
        observations: Observations,
        narrate: Callable[[str], None],
        now: datetime,
        users_files: Callable[[str], tuple[str, ...]] | None,
    ) -> None:
        self._outcome = outcome
        self._graph = graph
        self._functions = functions
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._wrapper = wrapper
        self._observations = observations
        self._narrate = narrate
        self._now = now
        self._users_files = users_files
        self._index = self._path(INDEX_PATH)

    async def act(self) -> StopKind:
        outcome = self._outcome
        if outcome.kind == "done":
            return "handed_off"
        if outcome.kind in ("kill_switch", "stop_file"):
            return await self._stop(killed=outcome.kind == "kill_switch")
        if outcome.kind == "parked":
            return await self._still_parked()
        exit_ = outcome.exit
        if isinstance(exit_, End):
            self._hand_off(exit_)
            return "handed_off"
        if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
            return await self._halt(exit_)
        if isinstance(exit_, Interrupt):
            if exit_.binding == QUESTIONS_BINDING:
                return await self._questions()
            node = self._graph.nodes.get(exit_.node)
            if isinstance(node, FunctionNode):
                return await self._failed_call(node)
        if isinstance(exit_, Stop):
            if exit_.reason == CAP_REASON:
                return await self._limit(exit_)
            if exit_.reason in (BLOCKER_REASON, ERROR_REASON):
                return await self._not_done(exit_)
            if exit_.reason == BRANCH_GONE_REASON:
                return await self._branch_gone(exit_)
        if isinstance(exit_, Refused):
            return await self._refused(exit_)
        raise ValueError(UNBOUND_EXIT.format(exit=exit_))

    # --- The hand-off --------------------------------------------------------------------------

    def _hand_off(self, end: End) -> None:
        counts = self._outcome.writer_counts or {}
        lines = [
            CONVERGED_LINE.format(branch=self._branch),
            INDEX_LINE.format(path=self._index),
            FILES_LINE.format(path=self._path(FILES_PATH)),
            *(
                COUNT_LINE.format(field=field, count=counts.get(field, NOT_REPORTED))
                for field in COUNT_FIELDS
            ),
        ]
        skips = [
            SKIP_ITEM.format(node=gate, status=status)
            for gate, status in end.reports
            if status == SKIPPED_REPORT
        ]
        if skips:
            lines.append(SKIPS_LINE.format(skips=" ".join(skips)))
        lines.append(DISPATCH_ADDITIONS_LINE)
        for line in lines:
            self._narrate(line)

    # --- The halts -----------------------------------------------------------------------------

    async def _stop(self, *, killed: bool) -> StopKind:
        return await act_on_exit(
            PlanningOutcome("kill_switch" if killed else "stop_file"),
            graph=self._graph,
            repo_root=self._repo_root,
            main_repo=self._main_repo,
            state_dir=self._state_dir,
            branch=self._branch,
            wrapper=self._wrapper,
            observations=self._observations,
            narrate=self._narrate,
            now=self._now,
            reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        )

    async def _halt(self, halt: Halt) -> StopKind:
        pending = self._outcome.pending
        if isinstance(pending, Call):
            await self._run_calls(pending)
        elif isinstance(pending, DispatchSet):
            await self._save_round(pending.number, partial=True)
        if halt.reason == "stop":
            return await self._stop(killed=kill_switch_present(self._main_repo))
        nodes = " ".join(_nodes(pending)) or NO_NODE
        time_stop = self._outcome.time_stop
        if halt.reason == "undelivered":
            await self._pause(
                UNDELIVERED_PHASE, UNDELIVERED_NEXT_STEP.format(nodes=nodes, detail=halt.detail)
            )
            evidence = UNDELIVERED_EVIDENCE.format(nodes=nodes)
            self._observe(FLOW_EFFICIENCY, UNDELIVERED_PROBLEM, evidence, PAUSED_COST)
            return "undelivered"
        if time_stop is not None:
            await self._pause(BUDGET_PHASE, BUDGET_NEXT_STEP.format(nodes=nodes, detail=time_stop))
            evidence = BUDGET_EVIDENCE.format(nodes=nodes, detail=time_stop)
            self._observe(FLOW_EFFICIENCY, BUDGET_PROBLEM, evidence, PAUSED_COST)
            return "budget"
        await self._pause(PAUSE_PHASE, PAUSE_NEXT_STEP.format(nodes=nodes))
        evidence = PAUSE_EVIDENCE.format(nodes=nodes)
        self._observe(FLOW_EFFICIENCY, PAUSE_PROBLEM, evidence, PAUSED_COST)
        return "pause"

    async def _pause(self, phase: str, next_step: str) -> None:
        await asyncio.to_thread(
            write_pause,
            self._repo_root,
            self._state_dir,
            self._branch,
            phase=phase,
            next_step=next_step,
            now=self._now,
        )
        self._narrate(PAUSED_LINE.format(branch=self._branch, phase=phase))

    # --- The saves -----------------------------------------------------------------------------

    async def _run_calls(self, pending: Call) -> None:
        call = pending
        while True:
            try:
                result = await self._functions.run(call)
            except CommitPointError as error:
                self._not_saved(call.node, str(error))
            else:
                if not isinstance(result, Completed):
                    self._not_saved(call.node, result.reason)
                elif result.outcome not in (COMMITTED_OUTCOME, PUSHED_OUTCOME):
                    self._not_saved(call.node, result.detail or result.outcome)
            if call.function == PUSH_BRANCH:
                return
            node = self._graph.nodes[call.node]
            assert isinstance(node, FunctionNode)
            edge = node.outcomes[COMMITTED_OUTCOME]
            assert isinstance(edge, RouteEdge)
            following = self._graph.nodes[edge.to]
            assert isinstance(following, FunctionNode)
            call = replace(
                call,
                node=following.id,
                function=following.function,
                args=MappingProxyType(dict(following.args or {})),
            )

    async def _save_round(self, number: int, *, partial: bool) -> None:
        if self._users_files is not None:
            kind = FIX_PLAN_ROUND_PARTIAL_ARTIFACT if partial else FIX_PLAN_ROUND_ARTIFACT
            paths = await asyncio.to_thread(self._users_files, kind)
            if paths:
                listed = ", ".join(encodable_line(rel) for rel in paths)
                self._narrate(NOT_COMMITTED_LINE.format(paths=listed))
                return
        what = ROUND_SAVE.format(number=number)
        try:
            result = await commit_review_round(
                self._wrapper,
                self._repo_root,
                self._review_round,
                number,
                partial=partial,
                push=True,
            )
        except CommitPointError as error:
            self._not_saved(what, str(error))
            return
        wrong = landed_wrong_reason(result, flip=None)
        if wrong is not None:
            self._not_saved(what, wrong)

    def _not_saved(self, what: str, cause: str) -> None:
        line = NOT_SAVED_LINE.format(what=what, cause=one_line(cause))
        self._narrate(line)
        self._observe(SILENT_FAILURE, NOT_SAVED_PROBLEM, line, NOT_SAVED_COST)

    # --- The parks -----------------------------------------------------------------------------

    async def _still_parked(self) -> StopKind:
        parks = await asyncio.to_thread(
            read_open_fix_plan_parks, self._repo_root, self._state_dir, self._branch, self._index
        )
        nodes = dict.fromkeys(origin_node(self._graph, park.raised_by) for park in parks)
        self._narrate(STILL_PARKED_LINE.format(branch=self._branch, nodes=", ".join(nodes)))
        return "park"

    async def _questions(self) -> StopKind:
        agent = self._dispatch_node(WRITER_NODE).agent
        document = self._document(WRITER_NODE)
        questions = None if document is None else document.get(QUESTIONS_FIELD)
        title = QUESTIONS_TITLE.format(agent=agent)
        sections = ""
        if isinstance(questions, list):
            sections = "".join(_section(k, str(item)) for k, item in enumerate(questions, start=1))
        if not sections:
            sections = QUESTION_HEADING.format(k=1, first=title)
            sections += QUESTIONS_NOT_CAPTURED.format(agent=agent)
        reviews = await asyncio.to_thread(self._failed_round)
        values = {"agent": agent, "reviews": reviews, "questions": sections.rstrip("\n")}
        await self._park(WRITER_NODE, title, _rendered(QUESTIONS_TEMPLATE, values))
        evidence = ASK_EVIDENCE.format(agent=agent, node=WRITER_NODE)
        self._observe(FLOW_EFFICIENCY, ASK_PROBLEM, evidence, PARKED_COST)
        return "park"

    async def _failed_call(self, node: FunctionNode) -> StopKind:
        result = self._result(node.id)
        park = function_failure_park(node, result)
        await self._park(node.id, park.title, park.body)
        problem = CALL_FAILURE_PROBLEM
        if isinstance(result, Completed) and result.outcome == PUSH_HELD_OUTCOME:
            problem = PUSH_HELD_PROBLEM
        elif isinstance(result, Completed) and result.outcome == LANDED_WRONG_OUTCOME:
            problem = LANDED_WRONG_PROBLEM
        evidence = CALL_FAILURE_EVIDENCE.format(node=node.id, function=node.function)
        self._observe(FLOW_EFFICIENCY, problem, evidence, PARKED_COST)
        return "park"

    async def _limit(self, stop: Stop) -> StopKind:
        rounds = [passage for passage in stop.passed if isinstance(passage, RoundPassage)]
        number = rounds[-1].number
        await self._save_round(number, partial=False)
        evidence = await asyncio.to_thread(read_index_evidence, self._repo_root / self._index)
        rejected = () if evidence is None else evidence.open_rejections
        round_node = self._graph.nodes[ROUND_NODE]
        assert isinstance(round_node, RoundNode) and round_node.counter is not None
        entries = {"entries": "\n".join(rejected)}
        values = {
            "cap": str(self._graph.counters[round_node.counter].cap),
            "index": self._index,
            "number": str(number),
            "failed": self._failed(stop.closed_round),
            "rejected": _rendered(REJECTED_ENTRIES_TEMPLATE, entries) if rejected else "",
        }
        return await self._stopped(stop, _rendered(LIMIT_TEMPLATE, values))

    async def _not_done(self, stop: Stop) -> StopKind:
        if stop.held:
            await self._save_round(await asyncio.to_thread(self._round_out), partial=True)
        held = [(gate.gate, gate.outcome) for gate in stop.held] or [(stop.node, stop.reason)]
        parts = "".join(self._part(node, outcome) for node, outcome in held)
        reviews = await asyncio.to_thread(self._failed_round)
        values = {"parts": parts, "reviews": reviews}
        return await self._stopped(stop, _rendered(NOT_DONE_TEMPLATE, values))

    async def _branch_gone(self, stop: Stop) -> StopKind:
        values = {
            "opening": BRANCH_GONE_OPENING.format(node=stop.node),
            "reason": _reason(self._result(stop.node)),
        }
        return await self._stopped(stop, _rendered(REFUSED_TEMPLATE, values))

    async def _stopped(self, stop: Stop, body: str) -> StopKind:
        title = STOP_TITLE.format(node=stop.node, reason=stop.reason)
        await self._park(stop.node, title, body)
        evidence = ESCALATE_EVIDENCE.format(node=stop.node, reason=stop.reason)
        self._observe(FLOW_EFFICIENCY, ESCALATE_PROBLEM, evidence, PARKED_COST)
        return "park"

    async def _refused(self, refused: Refused) -> StopKind:
        values = {"opening": REFUSED_OPENING, "reason": refused.reason}
        await self._park(ROUND_NODE, REFUSED_TITLE, _rendered(REFUSED_TEMPLATE, values))
        self._observe(SILENT_FAILURE, REFUSED_PROBLEM, refused.reason, REFUSED_COST)
        return "park"

    async def _park(self, node: str, title: str, body: str) -> None:
        await park_once(
            graph=self._graph,
            node=node,
            title=title,
            body=f"{FIX_PLAN_PARK_PREFIX}{self._index}\n\n{body}",
            repo_root=self._repo_root,
            state_dir=self._state_dir,
            branch=self._branch,
            narrate=self._narrate,
            already_parked=STILL_PARKED_LINE.format(branch=self._branch, nodes=node),
        )

    # --- What a park says ----------------------------------------------------------------------

    def _part(self, node: str, outcome: str) -> str:
        text = SESSION_HEADING.format(node=node, outcome=outcome)
        text += SESSION_AGENT.format(agent=self._dispatch_node(node).agent)
        if outcome == BLOCKER_REASON:
            document = self._document(node)
            blocker = None if document is None else document.get(BLOCKER_FIELD)
            return text + BLOCKER_ITEM.format(blocker=blocker or NOT_CAPTURED)
        text += SESSION_REASON.format(reason=_reason(self._result(node)))
        sessions = self._outcome.sessions
        exhausted = None if sessions is None else sessions.exhausted_attempts(node)
        if exhausted is not None:
            maximum, lines = exhausted
            text += SESSION_ATTEMPTS.format(max=maximum)
            text += "".join(SESSION_ATTEMPT_ITEM.format(line=line) for line in lines)
        return text

    def _failed_round(self) -> str:
        """The reviews that failed the latest round, while the plan they reviewed still stands."""
        host = HarnessPredicateHost(self._repo_root, self._branch)
        due = [
            (gate, folder)
            for gate, folder in self._gate_folders()
            if not any(
                host.answer(skip.when, gate) for skip in self._dispatch_node(gate).skip or ()
            )
        ]
        evidence = read_round_evidence(self._repo_root, None, (), due)
        if evidence.round is None:
            return ""
        records = tuple(
            GateRecord(gate.gate, gate.status, str(gate.file))
            for gate in evidence.gates
            if gate.status in ("PASS", "FAIL")
        )
        failed = self._failed(records)
        if not failed or len(records) < len(due):
            return ""
        if committed_bytes(self._repo_root, self._note(evidence.round + 1)) is not None:
            return ""
        values = {"number": str(evidence.round), "failed": failed}
        return _rendered(FAILED_ROUND_TEMPLATE, values)

    def _failed(self, records: Sequence[GateRecord]) -> str:
        outcomes = self._graph.vocabulary.outcomes
        return "".join(
            FAILED_REVIEW.format(gate=record.gate, file=self._relative(record.detail))
            for record in records
            if outcomes[record.outcome].verdict == "fail"
        )

    def _relative(self, file: str | None) -> str:
        if file is None:
            return NOT_CAPTURED
        # The executor records the path as absolute; a question names no location on this machine.
        path = Path(file)
        if path.is_relative_to(self._repo_root):
            return path.relative_to(self._repo_root).as_posix()
        return file

    def _round_out(self) -> int:
        """The number of the round whose gates were out when one of them was held."""
        following = max(next_review_index(folder) for _, folder in self._gate_folders())
        if following == 0 or (self._repo_root / self._note(following)).is_file():
            return following
        return following - 1

    def _gate_folders(self) -> list[tuple[str, Path]]:
        folders: list[tuple[str, Path]] = []
        for gate in (PARITY_NODE, ARCHITECTURE_NODE):
            folder = self._dispatch_node(gate).findings_folder
            assert folder is not None
            rendered = render_path(folder, self._state_dir, self._branch)
            folders.append((gate, self._repo_root / rendered))
        return folders

    def _note(self, number: int) -> str:
        template = self._graph.paths[REVISION_NOTE_PATH]
        return render_path(template, self._state_dir, self._branch, number)

    def _path(self, key: str) -> str:
        return render_path(self._graph.paths[key], self._state_dir, self._branch)

    def _dispatch_node(self, name: str) -> DispatchNode:
        node = self._graph.nodes[name]
        assert isinstance(node, DispatchNode)
        return node

    def _document(self, node: str) -> Mapping[str, object] | None:
        sessions = self._outcome.sessions
        return None if sessions is None else sessions.return_document(node)

    def _result(self, node: str) -> NodeResult | None:
        sessions = self._outcome.sessions
        return None if sessions is None else sessions.launch_result(node)

    def _observe(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self._observations.add(category, problem, evidence, cost)


def _rendered(template: str, values: Mapping[str, str]) -> str:
    return render_loop_template(fix_plan_template(template), values) + "\n"


def _section(k: int, item: str) -> str:
    first, _, rest = item.partition("\n")
    detail = rest.strip("\n")
    heading = QUESTION_HEADING.format(k=k, first=first)
    return heading + (QUESTION_BODY.format(rest=detail) if detail else "")


def _reason(result: NodeResult | None) -> str:
    if isinstance(result, Failed):
        return result.reason or NOT_CAPTURED
    if isinstance(result, Completed):
        return result.detail or NOT_CAPTURED
    return NOT_CAPTURED


def _nodes(pending: Step | None) -> tuple[str, ...]:
    if isinstance(pending, (Call, Dispatch)):
        return (pending.node,)
    if isinstance(pending, DispatchSet):
        return tuple(dispatch.node for dispatch in pending.dispatches)
    return ()
