"""`act_on_ui_test_plan_exit`: what the run driver does once a walk of `user_review_ui_test_plan`
has stopped — the parks, the pauses and the stops — returning the stop kind.

The rule: narration, observations and question headings are `host/run_exits.py`'s.
- An `End` is `handed_off` and narrates nothing: the functions narrated what they committed.
- `<writer_ask>` at the questions' commit is the questions park, one `## Q<k>` section per question;
  at the writer it is the not-done park, quoting the `blocker` field, or for a failed writer the
  last reason and the attempts. Both are raised by the writer, never by the commit node, because
  only a writer's answer goes to the writer.
- `<ask>` at a function node is the failed-call park, `host/call_failures.py` →
  `function_failure_park`'s title and text, raised by that node.
- A `Stop` with `PLAN_CHANGED_REASON` is the plan-changed park, raised by the node it stopped at. It
  quotes the `Stop`'s `summary` and the node's last `detail`.
- Every park is raised as `<flow> <node>`, and its body opens with `UI_TEST_PLAN_PARK_LINE` of the
  round: `records/ui_test_plan_parks.py` finds a park by both.
- Parks are written by `write_park`, never `park_once`, which goes by the raiser alone: an earlier
  round's unanswered question would swallow this round's.
- A park's body passes `machine_path_cleaner`, since it quotes agents and scripts.
- A `stop`, `pause` or `undelivered` halt is `host/row_walk.py` → `act_on_halt`'s, with the
  user-review engine's command.
- Any other exit is a `ValueError`.
- Every return-document read is listed in `RETURN_FIELD_READS`.

Deliberately not covered:
- A park of this round that is still open: the caller looks for one before it walks.
- Running the walk, and which answers it used: the caller's.
"""

import asyncio
from collections.abc import Callable, Mapping
from importlib.resources import files
from pathlib import Path
from typing import Final

from graphscene import (
    Completed,
    DispatchNode,
    End,
    Failed,
    FlowGraph,
    FunctionNode,
    Halt,
    Interrupt,
    NodeResult,
    RunExit,
    Stop,
    Walker,
)

from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_failure_park
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_functions import LANDED_WRONG_OUTCOME
from devscene_flow_host.host.row_walk import (
    ASK_BINDING,
    NO_NODE,
    UNBOUND_EXIT,
    act_on_halt,
)
from devscene_flow_host.host.run_control import KillSwitchSignals
from devscene_flow_host.host.run_exits import (
    ASK_EVIDENCE,
    ASK_PROBLEM,
    CALL_FAILURE_EVIDENCE,
    CALL_FAILURE_PROBLEM,
    ESCALATE_EVIDENCE,
    ESCALATE_PROBLEM,
    FLOW_EFFICIENCY,
    LANDED_WRONG_PROBLEM,
    NONE_TEXT,
    NOT_CAPTURED,
    PARKED_COST,
    PARKED_LINE,
    QUESTION_BODY,
    QUESTION_HEADING,
    QUESTIONS_FIELD,
    QUESTIONS_NOT_CAPTURED,
    QUESTIONS_TITLE,
    REENTRY_COMMANDS,
    SESSION_AGENT,
    SESSION_ATTEMPT_ITEM,
    SESSION_ATTEMPTS,
    SESSION_HEADING,
    SESSION_REASON,
    StopKind,
)
from devscene_flow_host.host.run_records import write_park
from devscene_flow_host.host.ui_test_plan_dispatch import (
    BLOCKER_OUTCOME,
    UI_TEST_FILES_PATH,
    UI_TEST_INDEX_PATH,
    UI_TESTS_WRITER_NODE,
    WRITER_ASK_BINDING,
)
from devscene_flow_host.records.clarifications import CLARIFICATIONS_DIRECTORY
from devscene_flow_host.records.ledger import USER_REVIEW_ENGINE
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.ui_test_plan_parks import UI_TEST_PLAN_PARK_LINE

COMMIT_QUESTIONS_NODE: Final = "commit_questions"
PLAN_CHANGED_REASON: Final = "plan_changed"

BLOCKER_FIELD: Final = "blocker"
RETURN_FIELD_READS: Final[tuple[tuple[str, str], ...]] = (
    (UI_TESTS_WRITER_NODE, QUESTIONS_FIELD),
    (UI_TESTS_WRITER_NODE, BLOCKER_FIELD),
)

UI_TEST_PLAN_TEMPLATE_DIRECTORY: Final = "ui_test_plan_templates"
QUESTIONS_TEMPLATE: Final = "questions.md"
NOT_DONE_TEMPLATE: Final = "not_done.md"
PLAN_CHANGED_TEMPLATE: Final = "plan_changed.md"

PAUSE_PHASE: Final = "QA (UI-test plan)"
STOP_TITLE: Final = "The UI-test plan update stopped at {node} ({reason})"
BLOCKER_ITEM: Final = "- blocker: {blocker}\n"


async def act_on_ui_test_plan_exit(
    exit_: RunExit,
    *,
    graph: FlowGraph,
    walker: Walker,
    signals: KillSwitchSignals,
    sessions: NodeSessions,
    repo_root: Path,
    main_repo: Path,
    home: str | None,
    state_dir: str,
    branch: str,
    review_round: int,
    observations: Observations,
    narrate: Callable[[str], None],
) -> StopKind:
    if isinstance(exit_, End):
        return "handed_off"
    if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
        return await act_on_halt(
            exit_,
            graph=graph,
            walker=walker,
            signals=signals,
            phase=PAUSE_PHASE,
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            observations=observations,
            narrate=narrate,
            reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
        )
    parks = _Parks(
        graph=graph,
        sessions=sessions,
        repo_root=repo_root,
        main_repo=main_repo,
        home=home,
        state_dir=state_dir,
        branch=branch,
        review_round=review_round,
        observations=observations,
        narrate=narrate,
    )
    if isinstance(exit_, Interrupt):
        if exit_.binding == WRITER_ASK_BINDING and exit_.node == COMMIT_QUESTIONS_NODE:
            return await parks.questions()
        if exit_.binding == WRITER_ASK_BINDING and exit_.node == UI_TESTS_WRITER_NODE:
            return await parks.not_done()
        node = graph.nodes.get(exit_.node)
        if exit_.binding == ASK_BINDING and isinstance(node, FunctionNode):
            return await parks.failed_call(node)
    if isinstance(exit_, Stop) and exit_.reason == PLAN_CHANGED_REASON:
        return await parks.plan_changed(exit_)
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )


class _Parks:
    def __init__(
        self,
        *,
        graph: FlowGraph,
        sessions: NodeSessions,
        repo_root: Path,
        main_repo: Path,
        home: str | None,
        state_dir: str,
        branch: str,
        review_round: int,
        observations: Observations,
        narrate: Callable[[str], None],
    ) -> None:
        self._graph = graph
        self._sessions = sessions
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._home = home
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._observations = observations
        self._narrate = narrate
        writer = graph.nodes[UI_TESTS_WRITER_NODE]
        assert isinstance(writer, DispatchNode)
        self._agent = writer.agent

    async def questions(self) -> StopKind:
        title = QUESTIONS_TITLE.format(agent=self._agent)
        returned = self._writer_field(QUESTIONS_FIELD)
        sections = ""
        if isinstance(returned, list):
            sections = "".join(_section(k, str(item)) for k, item in enumerate(returned, start=1))
        if not sections:
            sections = QUESTION_HEADING.format(k=1, first=title)
            sections += QUESTIONS_NOT_CAPTURED.format(agent=self._agent)
        values = {"agent": self._agent, "questions": sections.rstrip("\n")}
        await self._park(UI_TESTS_WRITER_NODE, title, ui_test_plan_text(QUESTIONS_TEMPLATE, values))
        return self._parked(ASK_PROBLEM, self._writer_evidence())

    async def not_done(self) -> StopKind:
        result = self._sessions.launch_result(UI_TESTS_WRITER_NODE)
        # By the result, never the document: a failed run can leave an earlier return behind.
        blocked = isinstance(result, Completed) and result.outcome == BLOCKER_OUTCOME
        outcome = BLOCKER_OUTCOME if blocked else FAILURE_OUTCOME
        part = SESSION_HEADING.format(node=UI_TESTS_WRITER_NODE, outcome=outcome)
        part += SESSION_AGENT.format(agent=self._agent)
        if blocked:
            blocker = self._writer_field(BLOCKER_FIELD)
            part += BLOCKER_ITEM.format(blocker=blocker or NOT_CAPTURED)
        else:
            part += SESSION_REASON.format(reason=_reason(result))
            exhausted = self._sessions.exhausted_attempts(UI_TESTS_WRITER_NODE)
            if exhausted is not None:
                maximum, lines = exhausted
                part += SESSION_ATTEMPTS.format(max=maximum)
                part += "".join(SESSION_ATTEMPT_ITEM.format(line=line) for line in lines)
        title = STOP_TITLE.format(node=UI_TESTS_WRITER_NODE, reason=outcome)
        body = ui_test_plan_text(NOT_DONE_TEMPLATE, {"agent": self._agent, "part": part})
        await self._park(UI_TESTS_WRITER_NODE, title, body)
        return self._parked(ESCALATE_PROBLEM, self._writer_evidence())

    async def failed_call(self, node: FunctionNode) -> StopKind:
        result = self._sessions.launch_result(node.id)
        park = function_failure_park(node, result)
        await self._park(node.id, park.title, park.body)
        wrong = isinstance(result, Completed) and result.outcome == LANDED_WRONG_OUTCOME
        return self._parked(
            LANDED_WRONG_PROBLEM if wrong else CALL_FAILURE_PROBLEM,
            CALL_FAILURE_EVIDENCE.format(node=node.id, function=node.function),
        )

    async def plan_changed(self, stop: Stop) -> StopKind:
        values = {
            "summary": stop.summary or NONE_TEXT,
            "cause": _reason(self._sessions.launch_result(stop.node)),
            "index": self._path(UI_TEST_INDEX_PATH),
            "files": self._path(UI_TEST_FILES_PATH),
        }
        title = STOP_TITLE.format(node=stop.node, reason=stop.reason)
        await self._park(stop.node, title, ui_test_plan_text(PLAN_CHANGED_TEMPLATE, values))
        return self._parked(
            ESCALATE_PROBLEM, ESCALATE_EVIDENCE.format(node=stop.node, reason=stop.reason)
        )

    async def _park(self, node: str, title: str, body: str) -> None:
        clean = machine_path_cleaner(
            worktree=str(self._repo_root), main_repo=str(self._main_repo), home=self._home
        )
        line = UI_TEST_PLAN_PARK_LINE.format(number=self._review_round)
        await asyncio.to_thread(
            write_park,
            self._repo_root,
            self._state_dir,
            self._branch,
            raised_by=f"{self._graph.flow} {node}",
            title=title,
            body=f"{line}\n\n{clean(body)}",
        )
        directory = f"{self._state_dir}/{CLARIFICATIONS_DIRECTORY}/{self._branch}"
        self._narrate(PARKED_LINE.format(branch=self._branch, directory=directory))

    def _parked(self, problem: str, evidence: str) -> StopKind:
        self._observations.add(FLOW_EFFICIENCY, problem, evidence, PARKED_COST)
        return "park"

    def _writer_evidence(self) -> str:
        return ASK_EVIDENCE.format(agent=self._agent, node=UI_TESTS_WRITER_NODE)

    def _writer_field(self, field: str) -> object:
        document = self._sessions.return_document(UI_TESTS_WRITER_NODE)
        return None if document is None else document.get(field)

    def _path(self, key: str) -> str:
        return render_path(self._graph.paths[key], self._state_dir, self._branch)


def ui_test_plan_text(name: str, values: Mapping[str, str]) -> str:
    resource = files("devscene_flow_host.host") / UI_TEST_PLAN_TEMPLATE_DIRECTORY / name
    template = resource.read_bytes().decode("utf-8").removesuffix("\n")
    return render_loop_template(template, values) + "\n"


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
