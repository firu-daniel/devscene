"""The rule: `act_on_loop_exit` acts on a unit-loop row's stopped drive as `host/run_exits.py` →
`act_on_exit` acts on the planning row's, returning the stop kind the command turns into its
status:
- `done` and an `End` narrate `LOOP_DONE_LINE` and are `handed_off`; for a row with a `generator`
  whose rendered index lists no readiness entry, open or ticked (`records/readiness.py` →
  `read_readiness`), they narrate `LOOP_PASSED_LINE` instead.
- `kill_switch` narrates `KILL_SWITCH_LINE` and observes `LOOP_KILL_SWITCH_PROBLEM`.
- A STOP (`stop_file` or `Halt("stop")`) narrates `LOOP_STOP_LINE`, observes `LOOP_STOP_PROBLEM`
  and is `stop`.
- `parked` narrates `STILL_PARKED_LINE`, writes no park and is `park`.
- `users_files`, a review a drive in a terminal could not start over the user's changes, parks
  raised by `COMMIT_REVIEW`, titled `LOOP_USERS_FILES_TITLE`, its body
  `loop_templates/users_files_park.md` with the outcome's `refusal`. It observes
  `LOOP_USERS_FILES_PROBLEM` and is `park`. That node is a function node of every graph with a
  generator, so an open question holds the run, and an answered one is used once the review starts
  and is no agent's note. An outcome with no `refusal`, or a row with no `generator`, is a
  `ValueError`.
- `Halt("pause")` with no `time_stop` writes the pause under `LOOP_PAUSE_PHASE` and
  `LOOP_NEXT_STEP`, narrates `PAUSED_LINE`, observes `LOOP_PAUSE_PROBLEM` and is `pause`. With a
  `time_stop` it is the same pause under `LOOP_BUDGET_PHASE`, `LOOP_NEXT_STEP` then `; ` and the
  detail, observed as `LOOP_BUDGET_PROBLEM`, and is `budget`. Either one whose `pending_nodes` is
  `(GENERATE_NODE,)` or `(ANSWER_NODE,)` takes `LOOP_GENERATE_NEXT_STEP` over the row's
  `generator` in place of `LOOP_NEXT_STEP`.
- `Halt("undelivered")` writes the pause under `LOOP_UNDELIVERED_PHASE` with the halt's detail and
  is `undelivered`. A `Halt("cap")` is a `ValueError`: `planning_limits` sets no dispatch cap.
- An `Interrupt` whose binding is `REVIEW_ASK_BINDING` is the review-question park: raised by its
  node, titled the generator's `questions_origin`, its body `REVIEW_PARK_PREFIX` and `{index}`, a
  blank line, then one `QUESTION_HEADING` section per `LoopOutcome.review_questions` item in
  `host/run_exits.py`'s ask-park form. When none was captured, which `host/loop_entry.py` →
  `decide_loop_entry` keeps from happening, it writes no question park and escalates as a `Stop`
  at `GENERATE_NODE`, reason `error`, its summary `LOOP_REVIEW_QUESTIONS_NOT_CAPTURED`. It
  observes `LOOP_REVIEW_QUESTIONS_PROBLEM` and is `park`. On a row whose generator has no
  `questions_origin` it is a `ValueError`.
- Any other `Interrupt` at a `FunctionNode` parks through `host/call_failures.py` →
  `function_failure_park` with the node's `launch_result` and is `park`; any other `Interrupt` is
  a `ValueError`, the loop graph's only other interrupts being function-node parks.
- A `Stop` parks raised by `stop.node`, titled `LOOP_ESCALATION_TITLE`, naming the unit and the
  reason — `generator.label` for a stop at `GENERATE_NODE`, `ANSWER_NODE`, `REVISE_NODE` or
  `META_NODE` on a row with a `generator`, whether or not its rendered index is a file, so
  `UnitAnswers` keeps the answered pair for the reviewer's next dispatch; else
  `entry_loop.open_unit`'s entry by its
  `park_unit` — quoting the stopped node's return-document `blocker` for `blocker`, its `cause`
  for `already_passing` and its launch reason for `error`, and ending on the question,
  `loop_templates/escalation_question.md`; it is `park`. Before the question, a `cap` stop at
  `LIMIT_NODE` or `REVIEW_NODE` on an outcome with a `failed_review` carries
  `loop_templates/review_limit.md`, whose `records/review_limit.py` line the next drive counts
  from, then a row with a `park_note` carries that template's text. For a `blocker` whose quoted
  text opens with `WORKFLOW_PARK_PREFIX`, on an open entry, the question is
  `loop_templates/workflow_change_question.md` instead, showing the section
  `records/workflow_change.py` → `read_workflow_change` finds in the unit's detail file. With no
  such section, or a file that cannot be read, it shows `LOOP_CHANGE_NOT_SHOWN` naming the file,
  and with no file to name the blocker's own text, so the park is always written.
- A `Refused` parks raised by `PICK_NODE`, quoting the reason, observes `SILENT_FAILURE`, and is
  `park`.
- Every park is raised by `<flow> <node>`, the graph's `flow` then a node id of the loop graph, so
  `host/loop_entry.py` → `decide_loop_entry` finds it still standing through
  `host/call_failures.py` → `origin_node`, and a park in another loop graph is never read as
  its. Given a `round_line`, every park's body opens with that line and a blank line, ahead of
  the body written without one; raiser, title, narration and observations are unchanged. `{row}`
  is `LoopRow.row`; `{index}` is the row's rendered index path. A `RecordError` propagates.

Deliberately not covered:
- The partial commit: no loop exit makes one. A PAUSE or a time stop falls at `pick`, after a
  commit; a STOP (asked of every set, `commit` included) or an undelivered halt can fall inside a
  unit, and the next drive's restore (`host/drive_start.py` → `prepare_drive`) removes that
  unit's uncommitted work before the walk starts again at `pick`, so the unit re-runs whole.
- Running the drive: `host/loop_run.py` → `run_entry_loop`.
- The `_ROW_RUNNERS` adapter that calls this function: `host/engine_run.py` → `_run_loop_row`.
"""

import asyncio
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Completed,
    End,
    Failed,
    FlowGraph,
    FunctionNode,
    Halt,
    Interrupt,
    Refused,
    Stop,
)

from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_failure_park
from devscene_flow_host.host.entry_loop import (
    ANSWER_NODE,
    COMMIT_REVIEW,
    GENERATE_NODE,
    GENERATOR_NODES,
    LIMIT_NODE,
    PICK_NODE,
    REVIEW_ASK_BINDING,
    REVIEW_NODE,
    LoopRow,
    ReviewGenerator,
    loop_path,
    open_unit,
    park_unit,
)
from devscene_flow_host.host.loop_prompts import (
    ALREADY_PASSING_OUTCOME,
    CAUSE_FIELD,
    ESCALATION_PARK_TEMPLATE,
    ESCALATION_QUESTION_TEMPLATE,
    REFUSED_PARK_TEMPLATE,
    REVIEW_LIMIT_TEMPLATE,
    USERS_FILES_PARK_TEMPLATE,
    WORKFLOW_CHANGE_QUESTION_TEMPLATE,
    loop_template,
    render_loop_template,
    unit_detail_file,
)
from devscene_flow_host.host.loop_run import LoopOutcome
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import LANDED_WRONG_OUTCOME, PUSH_HELD_OUTCOME
from devscene_flow_host.host.run_control import KILL_SWITCH_FILE, STOP_FILE
from devscene_flow_host.host.run_exits import (
    ASK_EVIDENCE,
    CALL_FAILURE_EVIDENCE,
    CAP_REASON,
    ESCALATE_EVIDENCE,
    FLOW_EFFICIENCY,
    KILL_SWITCH_LINE,
    NO_DISPATCH_COST,
    NO_FURTHER_DISPATCH_COST,
    NOT_CAPTURED,
    PARKED_COST,
    PARKED_LINE,
    PAUSED_COST,
    PAUSED_LINE,
    PRESENT_EVIDENCE,
    QUESTION_BODY,
    QUESTION_HEADING,
    REFUSED_COST,
    SILENT_FAILURE,
    STILL_PARKED_LINE,
    UNDELIVERED_EVIDENCE,
    StopKind,
)
from devscene_flow_host.host.run_records import write_park, write_pause
from devscene_flow_host.records.clarifications import CLARIFICATIONS_DIRECTORY
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import ReadinessEntry, read_readiness
from devscene_flow_host.records.review_limit import review_limit_line
from devscene_flow_host.records.review_park import REVIEW_PARK_PREFIX
from devscene_flow_host.records.workflow_change import (
    WORKFLOW_CHANGE_HEADING,
    read_workflow_change,
)

BLOCKER_REASON: Final = "blocker"
BLOCKER_FIELD: Final = "blocker"
# The opening `plugin/agents/layer-implementer.md` gives a workflow park point's blocker.
WORKFLOW_PARK_PREFIX: Final = "workflow park point: "

LOOP_DONE_LINE: Final = "{row}: no open entry left in {index}"
LOOP_PASSED_LINE: Final = "{row}: {label} passed with no findings; nothing to fix"
LOOP_STOP_LINE: Final = (
    "Halted by STOP file at {state_dir}/"
    + STOP_FILE
    + ". Delete the file and resume the run to continue."
)

LOOP_PAUSE_PHASE: Final = "{row} loop"
LOOP_BUDGET_PHASE: Final = "{row} loop (job time limit)"
LOOP_UNDELIVERED_PHASE: Final = "{row} loop (API overload)"
LOOP_NEXT_STEP: Final = "pick the next open entry of {index}"
LOOP_BUDGET_NEXT_STEP: Final = LOOP_NEXT_STEP + "; {detail}"
LOOP_GENERATE_NEXT_STEP: Final = "dispatch {agent} for {label}"
LOOP_GENERATE_BUDGET_NEXT_STEP: Final = LOOP_GENERATE_NEXT_STEP + "; {detail}"
LOOP_UNDELIVERED_NEXT_STEP: Final = (
    LOOP_NEXT_STEP + "; three consecutive dispatches undelivered: {detail}"
)

LOOP_ESCALATION_TITLE: Final = "{row} loop escalated at {node} ({reason})"
LOOP_REFUSED_TITLE: Final = "{row} loop walk refused a step"
LOOP_USERS_FILES_TITLE: Final = "{row} loop could not start {unit}"
LOOP_NO_OPEN_UNIT: Final = "no open entry of `{index}`"
LOOP_SUMMARY: Final = "\nsummary: {summary}\n"
LOOP_QUOTE: Final = "\n`{node}` {what}:\n\n~~~~text\n{text}\n~~~~\n"
LOOP_BLOCKER_QUOTE: Final = "returned `blocker`"
LOOP_CAUSE_QUOTE: Final = "returned `cause`"
LOOP_FAILURE_QUOTE: Final = "failed"
LOOP_CHANGE_NOT_SHOWN: Final = (
    "The change could not be shown here. Read it in `{file}`, under `"
    + WORKFLOW_CHANGE_HEADING
    + "`."
)

LOOP_KILL_SWITCH_PROBLEM: Final = "The global kill switch ended the {row} loop"
LOOP_STOP_PROBLEM: Final = "A STOP file ended the {row} loop"
LOOP_PAUSE_PROBLEM: Final = "A PAUSE request paused the {row} loop at a unit boundary"
LOOP_BUDGET_PROBLEM: Final = (
    "The job's remaining time stopped the {row} loop before a unit that did not fit"
)
LOOP_UNDELIVERED_PROBLEM: Final = "Sustained undelivered dispatches self-paused the {row} loop"
LOOP_CALL_FAILURE_PROBLEM: Final = "A failed function call parked the {row} loop"
LOOP_PUSH_HELD_PROBLEM: Final = "A held push parked the {row} loop"
LOOP_LANDED_WRONG_PROBLEM: Final = "A commit that landed wrong parked the {row} loop"
LOOP_ESCALATE_PROBLEM: Final = "A walker escalation parked the {row} loop"
LOOP_REFUSED_PROBLEM: Final = "The {row} loop walk refused a step"
LOOP_REVIEW_QUESTIONS_PROBLEM: Final = "A reviewer's questions parked the run driver"
LOOP_USERS_FILES_PROBLEM: Final = "A check for the user's changes parked the {row} loop"
LOOP_REVIEW_PARK_LINE: Final = REVIEW_PARK_PREFIX + "{index}\n\n"
LOOP_REVIEW_QUESTIONS_NOT_CAPTURED: Final = (
    "The reviewer `{agent}` returned questions, but they were not captured in this session.\n"
)
ESCALATE_BINDING: Final = "<escalate>"
REVIEW_LIMIT_NODES: Final = (LIMIT_NODE, REVIEW_NODE)
LOOP_PAUSE_EVIDENCE: Final = "before {nodes}"
LOOP_BUDGET_EVIDENCE: Final = "before {nodes}: {detail}"


async def act_on_loop_exit(
    outcome: LoopOutcome,
    *,
    row: LoopRow,
    graph: FlowGraph,
    repo_root: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    observations: Observations,
    narrate: Callable[[str], None],
    now: datetime,
    round_line: str | None = None,
) -> StopKind:
    actor = _Actor(
        outcome,
        row=row,
        graph=graph,
        repo_root=repo_root,
        main_repo=main_repo,
        state_dir=state_dir,
        branch=branch,
        observations=observations,
        narrate=narrate,
        now=now,
        round_line=round_line,
    )
    return await actor.act()


class _Actor:
    def __init__(
        self,
        outcome: LoopOutcome,
        *,
        row: LoopRow,
        graph: FlowGraph,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        observations: Observations,
        narrate: Callable[[str], None],
        now: datetime,
        round_line: str | None,
    ) -> None:
        self._outcome = outcome
        self._row = row
        self._graph = graph
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._observations = observations
        self._narrate = narrate
        self._now = now
        self._round_line = round_line
        self._index = loop_path(row.index, state_dir=state_dir, branch=branch)

    async def act(self) -> StopKind:
        outcome = self._outcome
        if outcome.kind == "done":
            return self._done()
        if outcome.kind == "kill_switch":
            return self._kill_switch()
        if outcome.kind == "stop_file":
            return self._stop()
        if outcome.kind == "parked":
            nodes = ", ".join(outcome.pending_nodes)
            self._narrate(STILL_PARKED_LINE.format(branch=self._branch, nodes=nodes))
            return "park"
        if outcome.kind == "users_files":
            return await self._users_files()
        exit_ = outcome.exit
        if isinstance(exit_, End):
            return self._done()
        if isinstance(exit_, Halt):
            return await self._halt(exit_)
        if isinstance(exit_, Interrupt):
            return await self._interrupt(exit_)
        if isinstance(exit_, Stop):
            return await self._escalate(exit_)
        if isinstance(exit_, Refused):
            return await self._refused(exit_)
        raise ValueError(f"a '{outcome.kind}' loop outcome carries no run exit")

    # --- The end and the halts -----------------------------------------------------------------

    def _done(self) -> StopKind:
        generator = self._row.generator
        if generator is not None and not read_readiness(self._repo_root / self._index):
            self._narrate(LOOP_PASSED_LINE.format(row=self._row.row, label=generator.label))
        else:
            self._narrate(LOOP_DONE_LINE.format(row=self._row.row, index=self._index))
        return "handed_off"

    def _generating(self) -> ReviewGenerator | None:
        if self._outcome.pending_nodes not in ((GENERATE_NODE,), (ANSWER_NODE,)):
            return None
        return self._row.generator

    def _kill_switch(self) -> StopKind:
        path = self._main_repo / read_config(self._main_repo).state_dir / KILL_SWITCH_FILE
        self._narrate(KILL_SWITCH_LINE.format(path=path))
        self._observe(
            FLOW_EFFICIENCY,
            LOOP_KILL_SWITCH_PROBLEM,
            PRESENT_EVIDENCE.format(path=path),
            NO_DISPATCH_COST,
        )
        return "kill_switch"

    def _stop(self) -> StopKind:
        self._narrate(LOOP_STOP_LINE.format(state_dir=self._state_dir))
        self._observe(
            FLOW_EFFICIENCY,
            LOOP_STOP_PROBLEM,
            PRESENT_EVIDENCE.format(path=f"{self._state_dir}/{STOP_FILE}"),
            NO_FURTHER_DISPATCH_COST,
        )
        return "stop"

    async def _halt(self, halt: Halt) -> StopKind:
        if halt.reason == "stop":
            return self._stop()
        nodes = " ".join(self._outcome.pending_nodes)
        row = self._row.row
        time_stop = self._outcome.time_stop
        generating = self._generating()
        if halt.reason == "pause" and time_stop is not None:
            next_step = (
                LOOP_BUDGET_NEXT_STEP.format(index=self._index, detail=time_stop)
                if generating is None
                else LOOP_GENERATE_BUDGET_NEXT_STEP.format(
                    agent=generating.agent, label=generating.label, detail=time_stop
                )
            )
            await self._pause(LOOP_BUDGET_PHASE.format(row=row), next_step)
            self._observe(
                FLOW_EFFICIENCY,
                LOOP_BUDGET_PROBLEM,
                LOOP_BUDGET_EVIDENCE.format(nodes=nodes, detail=time_stop),
                PAUSED_COST,
            )
            return "budget"
        if halt.reason == "pause":
            next_step = (
                LOOP_NEXT_STEP.format(index=self._index)
                if generating is None
                else LOOP_GENERATE_NEXT_STEP.format(agent=generating.agent, label=generating.label)
            )
            await self._pause(LOOP_PAUSE_PHASE.format(row=row), next_step)
            self._observe(
                FLOW_EFFICIENCY,
                LOOP_PAUSE_PROBLEM,
                LOOP_PAUSE_EVIDENCE.format(nodes=nodes),
                PAUSED_COST,
            )
            return "pause"
        if halt.reason == "undelivered":
            await self._pause(
                LOOP_UNDELIVERED_PHASE.format(row=row),
                LOOP_UNDELIVERED_NEXT_STEP.format(index=self._index, detail=halt.detail),
            )
            self._observe(
                FLOW_EFFICIENCY,
                LOOP_UNDELIVERED_PROBLEM,
                UNDELIVERED_EVIDENCE.format(nodes=nodes),
                PAUSED_COST,
            )
            return "undelivered"
        raise ValueError(f"a loop drive sets no dispatch cap, yet halted with '{halt.reason}'")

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

    # --- The parks -----------------------------------------------------------------------------

    async def _interrupt(self, interrupt: Interrupt) -> StopKind:
        if interrupt.binding == REVIEW_ASK_BINDING:
            return await self._review_ask(interrupt)
        function = self._graph.nodes.get(interrupt.node)
        if not isinstance(function, FunctionNode):
            raise ValueError(
                f"the loop graph interrupts only at a function node, not at '{interrupt.node}'"
            )
        sessions = self._outcome.sessions
        result = None if sessions is None else sessions.launch_result(function.id)
        park = function_failure_park(function, result)
        await self._park(self._raised_by(park.raised_by), park.title, park.body)
        problem = LOOP_CALL_FAILURE_PROBLEM
        if isinstance(result, Completed) and result.outcome == PUSH_HELD_OUTCOME:
            problem = LOOP_PUSH_HELD_PROBLEM
        elif isinstance(result, Completed) and result.outcome == LANDED_WRONG_OUTCOME:
            problem = LOOP_LANDED_WRONG_PROBLEM
        self._observe(
            FLOW_EFFICIENCY,
            problem,
            CALL_FAILURE_EVIDENCE.format(node=function.id, function=function.function),
            PARKED_COST,
        )
        return "park"

    async def _review_ask(self, interrupt: Interrupt) -> StopKind:
        generator = self._row.generator
        if generator is None or generator.questions_origin is None:
            raise ValueError(
                f"row {self._row.row} has no review question park, yet interrupted at "
                f"'{interrupt.node}' with {REVIEW_ASK_BINDING}"
            )
        sections = ""
        for k, item in enumerate(self._outcome.review_questions, start=1):
            first, _, rest = item.partition("\n")
            lines = rest.split("\n")
            while lines and not lines[0].strip():
                lines.pop(0)
            detail = "\n".join(lines).rstrip("\n")
            sections += QUESTION_HEADING.format(k=k, first=first)
            if detail:
                sections += QUESTION_BODY.format(rest=detail)
        if not sections:
            summary = LOOP_REVIEW_QUESTIONS_NOT_CAPTURED.format(agent=generator.agent).rstrip("\n")
            return await self._escalate(
                Stop(
                    ESCALATE_BINDING,
                    GENERATE_NODE,
                    generator.agent,
                    FAILURE_OUTCOME,
                    summary,
                    None,
                    (),
                    (),
                    (),
                    (),
                )
            )
        body = LOOP_REVIEW_PARK_LINE.format(index=self._index) + sections
        await self._park(self._raised_by(interrupt.node), generator.questions_origin, body)
        self._observe(
            FLOW_EFFICIENCY,
            LOOP_REVIEW_QUESTIONS_PROBLEM,
            ASK_EVIDENCE.format(agent=generator.agent, node=interrupt.node),
            PARKED_COST,
        )
        return "park"

    async def _escalate(self, stop: Stop) -> StopKind:
        row = self._row.row
        generator = self._row.generator if stop.node in GENERATOR_NODES else None
        entry: ReadinessEntry | None = None
        if generator is not None:
            unit = generator.label
        else:
            entry = open_unit(
                self._row,
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
            )
            unit = (
                LOOP_NO_OPEN_UNIT.format(index=self._index)
                if entry is None
                else park_unit(self._row, entry)
            )
        quoted = self._quote(stop)
        quote = ""
        text: str | None = None
        if quoted is not None:
            what, text = quoted
            quote = LOOP_QUOTE.format(node=stop.node, what=what, text=text or NOT_CAPTURED)
        summary = "" if stop.summary is None else LOOP_SUMMARY.format(summary=stop.summary)
        body = (
            render_loop_template(
                loop_template(ESCALATION_PARK_TEMPLATE),
                {
                    "row": row,
                    "node": stop.node,
                    "reason": stop.reason,
                    "unit": unit,
                    "summary": summary,
                    "quote": quote,
                    "limit": self._limit_text(stop),
                    "note": self._note_text(),
                    "question": self._question_text(stop, entry, text),
                },
            )
            + "\n"
        )
        await self._park(
            self._raised_by(stop.node),
            LOOP_ESCALATION_TITLE.format(row=row, node=stop.node, reason=stop.reason),
            body,
        )
        self._observe(
            FLOW_EFFICIENCY,
            LOOP_ESCALATE_PROBLEM,
            ESCALATE_EVIDENCE.format(node=stop.node, reason=stop.reason),
            PARKED_COST,
        )
        return "park"

    def _limit_text(self, stop: Stop) -> str:
        failed = self._outcome.failed_review
        if failed is None or stop.reason != CAP_REASON or stop.node not in REVIEW_LIMIT_NODES:
            return ""
        text = render_loop_template(
            loop_template(REVIEW_LIMIT_TEMPLATE),
            {"limit_line": review_limit_line(failed.layer, failed.file), "layer": failed.layer},
        )
        return f"\n{text}\n"

    def _note_text(self) -> str:
        if not self._row.park_note:
            return ""
        return f"\n{loop_template(self._row.park_note)}\n"

    def _question_text(self, stop: Stop, entry: ReadinessEntry | None, text: str | None) -> str:
        if (
            stop.reason == BLOCKER_REASON
            and entry is not None
            and text is not None
            and text.startswith(WORKFLOW_PARK_PREFIX)
        ):
            return render_loop_template(
                loop_template(WORKFLOW_CHANGE_QUESTION_TEMPLATE),
                {"change": self._workflow_change(entry, text), "branch": self._branch},
            )
        return render_loop_template(
            loop_template(ESCALATION_QUESTION_TEMPLATE), {"row": self._row.row}
        )

    def _workflow_change(self, entry: ReadinessEntry, blocker: str) -> str:
        try:
            file = unit_detail_file(
                self._row,
                entry,
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
            )
        except (RecordError, OSError):
            return blocker
        try:
            change = read_workflow_change(self._repo_root / file)
        except (RecordError, OSError):
            change = None
        return LOOP_CHANGE_NOT_SHOWN.format(file=file) if change is None else change

    def _quote(self, stop: Stop) -> tuple[str, str | None] | None:
        sessions = self._outcome.sessions
        if stop.reason in (BLOCKER_REASON, ALREADY_PASSING_OUTCOME):
            field, what = (
                (BLOCKER_FIELD, LOOP_BLOCKER_QUOTE)
                if stop.reason == BLOCKER_REASON
                else (CAUSE_FIELD, LOOP_CAUSE_QUOTE)
            )
            document = None if sessions is None else sessions.return_document(stop.node)
            value = None if document is None else document.get(field)
            return what, value if isinstance(value, str) and value.strip() else None
        if stop.reason == FAILURE_OUTCOME:
            result = None if sessions is None else sessions.launch_result(stop.node)
            reason: str | None = None
            if isinstance(result, Failed):
                reason = result.reason or None
            elif isinstance(result, Completed):
                reason = result.detail or None
            return LOOP_FAILURE_QUOTE, reason
        return None

    async def _users_files(self) -> StopKind:
        row, generator, refusal = self._row.row, self._row.generator, self._outcome.refusal
        if generator is None or refusal is None:
            raise ValueError(f"row {row} has no refused review, yet its outcome is 'users_files'")
        unit = generator.label
        body = (
            render_loop_template(
                loop_template(USERS_FILES_PARK_TEMPLATE),
                {"row": row, "unit": unit, "refusal": refusal},
            )
            + "\n"
        )
        await self._park(
            self._raised_by(COMMIT_REVIEW), LOOP_USERS_FILES_TITLE.format(row=row, unit=unit), body
        )
        self._observe(FLOW_EFFICIENCY, LOOP_USERS_FILES_PROBLEM, refusal, PARKED_COST)
        return "park"

    async def _refused(self, refused: Refused) -> StopKind:
        row = self._row.row
        body = (
            render_loop_template(
                loop_template(REFUSED_PARK_TEMPLATE), {"row": row, "reason": refused.reason}
            )
            + "\n"
        )
        await self._park(self._raised_by(PICK_NODE), LOOP_REFUSED_TITLE.format(row=row), body)
        self._observe(SILENT_FAILURE, LOOP_REFUSED_PROBLEM, refused.reason, REFUSED_COST)
        return "park"

    def _raised_by(self, node: str) -> str:
        return f"{self._graph.flow} {node}"

    async def _park(self, raised_by: str, title: str, body: str) -> None:
        if self._round_line is not None:
            body = f"{self._round_line}\n\n{body}"
        await asyncio.to_thread(
            write_park,
            self._repo_root,
            self._state_dir,
            self._branch,
            raised_by=raised_by,
            title=title,
            body=body,
        )
        directory = f"{self._state_dir}/{CLARIFICATIONS_DIRECTORY}/{self._branch}"
        self._narrate(PARKED_LINE.format(branch=self._branch, directory=directory))

    def _observe(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self._observations.add(category, problem.format(row=self._row.row), evidence, cost)
