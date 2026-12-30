"""`TerminalDrive`, which makes a GraphScene run stop when it needs an agent and go on in a later
process with that agent's return; with `TerminalExecutor`, `TerminalSessions`, `AgentsNeeded` and
`WaitNeeded`, which ends a call at a step that waits for a process and needs no agent.

GraphScene keeps a node's attempts and the overload count for one `start_run` / `continue_run` call.
A step's earlier results are therefore given back in order at the next call, and GraphScene counts
them again itself.

The rule:
- A step is one set of agents, from its first hand-out until GraphScene has settled every node
  handed out: a `Completed`, an `agent` failure, or an `infra` failure on the last attempt, read
  from the `Launch` rows. `resumes` is false from then on, and the next set GraphScene clears
  starts a new step with nothing stored. `signals` notices that set by its STOP check, so a node
  that waited for a slot in the old set still joins its siblings' step.
- One drive serves one call and reads the branch's record once, when it is built. A row passes each
  of its parts through the drive:
  - `wrap` goes outside the row's whole executor. It returns the node's stored results in order,
    then runs the inner executor and stores its result before returning it. A fresh `undelivered`
    result first waits `run_control.backoff_seconds()`, except the one that reaches
    `UNDELIVERED_LIMIT`.
  - `limits` takes the backoff out, so a replayed failure never waits.
  - `signals` answers no STOP and no PAUSE, without asking, while a stored result or a return is
    still to be taken, so an agent's answer is kept before a STOP is honoured.
  - `counter` does not count again a dispatch counted when it was handed out; it gives that one the
    number it had.
- `TerminalExecutor` takes a return file only for a node whose return the record says is owed, and
  removes the file once the usage sink has the return. Otherwise it registers the node's agent,
  lets the members started with it register too, and raises `AgentsNeeded`. A dispatch with no
  contract is a `LookupError` and a blank prompt a `ValueError`, as in `ClaudeExecutor`.
- `hold` is called by the row `AgentsNeeded` passes. It removes any file at the return path of a
  node it hands out, then writes the record. `users_paths` is what is uncommitted at that moment.
- `hold_wait` is called by a row whose step waits for a process that outlives the call; the row then
  raises `WaitNeeded`. It forgets the finished step as `abandon` does, because results restored from
  the record would count as answers still to take, then writes a record with no hand-out.
- A drive built over a record with no hand-out owes a wait until the row calls `wait_taken`, once
  the waiting step runs again. Until then `signals` answers no STOP and no PAUSE, without asking: a
  halt comes before a step runs, so it would leave the process running with nothing to end it.
  `wait_taken` ends that step, and does nothing when no wait is owed. A wait is no dispatch and is
  not counted.
- `narrate` drops a line said inside a node's executor while that node's return is owed and not yet
  taken: the call that handed the agent out has said it.
- `note_consumed` keeps the clarification pairs a call has used for `consumed()`, first-seen order,
  each once. They live for one call, are not in the record, and outlast an `abandon`.
- `abandon` forgets the step: its members and their results, the pending agents, the flow and the
  counted dispatches. The next set GraphScene clears starts a new step with nothing stored. It
  touches no file.
- `TerminalSessions` keeps `NodeSessions`' three answers. It starts no formatter, writes no file but
  the run reports record, and narrates only a fresh failure that will be tried again and a report
  that could not be recorded. Its attempt lines carry `Launch.seq`, the number the agent was handed
  out under.
- `note_started` gives each pending agent its `running` row in the observations' session table. A
  fresh `Launch` ends the row its node has running, or one numbered at that moment when none is, as
  `<number> <node> <agent> <attempt>/<max_attempts> <outcome, else the result kind> - -`, and then
  adds what `NodeSessions` adds for the same launch, under the same number. The number is
  `Observations.hand_out`'s, never `Launch.seq`, which starts again between rows. A replayed launch
  adds nothing. A typed run cannot know a session's duration, its cost and its refused calls: the
  row shows `-` for the first two, and no entry counts the third.
- `returns` is what earlier calls took: `return_document` answers from it until this call takes the
  node's return again, and `return_documents` gives both together.
- With a `RunReportsTarget`, a fresh `Completed` `Launch` goes to `NodeSessions`' report rule with
  the return document this call took for it, never one from `returns`. A replayed launch records
  nothing, so one return is one report.

Deliberately not covered:
- A record whose hand-out is no longer current: `host/terminal_record.py` → `refusal_of`, asked by
  the command before it builds a drive.
- Printing the agents and the exit status: the command's.
- When `note_started` is called, and binding, resuming and committing the observations: the
  caller's.
- A wait after an `infra` failure: the agent is handed out again at once.
"""

import asyncio
import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchCounter,
    ExecutionLimits,
    Executor,
    Failed,
    Launch,
    NodeResult,
    RunSignals,
    return_violations,
)

from devscene_flow_host.host.agent_reply import judge_agent_result
from devscene_flow_host.host.claude_executor import AgentPromptBuilder, SessionUsage, UsageSink
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER
from devscene_flow_host.host.node_sessions import UNKNOWN, NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_control import UNDELIVERED_LIMIT, backoff_seconds
from devscene_flow_host.host.terminal_record import (
    HandOut,
    StoredResult,
    TerminalRecord,
    TerminalRecordStore,
    forget_return,
    new_step,
    place_digests,
    return_file,
)
from devscene_flow_host.records.git_tracked import uncommitted_changes
from devscene_flow_host.records.plugin_contracts import AgentContract
from devscene_flow_host.records.text import one_line

RETRIED_LINE: Final = (
    "{node} ({agent}): attempt {attempt} of {limit} failed, trying again: {reason}"
)
UNDELIVERED_LINE: Final = "{node} ({agent}): undelivered, trying again: {reason}"

# Per task, because the members of one set run at the same time.
_SAID_BEFORE: Final[ContextVar[bool]] = ContextVar("said_before", default=False)


class AgentsNeeded(Exception):
    """The walk needs the agents `TerminalDrive.pending` lists."""


class WaitNeeded(Exception):
    """The walk waits for a process; the message is one line that says what it waits for."""


@dataclass(frozen=True)
class PendingAgent:
    """`iteration` is the dispatch's `iteration` counter, `0` where the graph has none. `heartbeat`
    is the row's own line for the agent, `""` where the row gives none."""

    node: str
    agent: str
    prompt: str
    iteration: int = 0
    heartbeat: str = ""


@dataclass
class _Member:
    """One node of the step. `taken` is how many of `results` GraphScene has been given in this
    call; `owed` is true until the return the record waits for is taken."""

    agent: str
    results: list[NodeResult] = field(default_factory=list)
    taken: int = 0
    owed: bool = False
    replayed: bool = False
    settled: bool = False


class TerminalDrive:
    def __init__(
        self, repo_root: Path, state_dir: str, branch: str, *, narrate: Callable[[str], None]
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._narrate = narrate
        self._store = TerminalRecordStore(repo_root, state_dir, branch)
        self._members: dict[str, _Member] = {}
        self._pending: dict[str, PendingAgent] = {}
        self._consumed: dict[int, None] = {}
        record = self._store.read()
        self._flow = None if record is None else record.flow
        self._row_state: Mapping[str, object] = (
            MappingProxyType({}) if record is None else record.row_state
        )
        for item in () if record is None else record.handed_out:
            self._members[item.node] = _Member(
                item.agent, [stored.to_result() for stored in item.results], owed=item.waiting
            )
        self._owes_wait = record is not None and not record.handed_out
        self._counted = sum(len(each.results) + each.owed for each in self._members.values())

    def resumes(self, flow: str) -> bool:
        return self._flow == flow and not self._is_over()

    def row_state(self) -> Mapping[str, object]:
        return self._row_state

    def pending(self) -> tuple[PendingAgent, ...]:
        return tuple(self._pending.values())

    def note_started(self, observations: Observations) -> None:
        for agent in self._pending.values():
            observations.hand_out(agent.node, agent.agent)

    def note_consumed(self, indices: Iterable[int]) -> None:
        self._consumed.update(dict.fromkeys(indices))

    def consumed(self) -> tuple[int, ...]:
        return tuple(self._consumed)

    def abandon(self) -> None:
        self._members.clear()
        self._pending.clear()
        self._flow = None
        self._owes_wait = False
        self._counted = 0

    def narrate(self, line: str) -> None:
        if not _SAID_BEFORE.get():
            self._narrate(line)

    def wrap(self, executor: Executor) -> Executor:
        return _ReplayingExecutor(self, executor)

    def limits(self, limits: ExecutionLimits) -> ExecutionLimits:
        return replace(limits, backoff_seconds=0.0)

    def signals(self, inner: RunSignals) -> RunSignals:
        return _TerminalSignals(self, inner)

    def counter(self, inner: DispatchCounter) -> DispatchCounter:
        return _TerminalCounter(self, inner)

    def hold(self, flow: str, state: Mapping[str, object], *, checklist: str | None) -> None:
        for node in self._pending:
            forget_return(self._return_file(node))
        walk, progress = place_digests(self._repo_root, self._state_dir, self._branch, flow)
        self._store.write(
            TerminalRecord(
                step=new_step(),
                flow=flow,
                handed_out=tuple(
                    HandOut(
                        node=node,
                        agent=member.agent,
                        results=tuple(StoredResult.from_result(each) for each in member.results),
                        waiting=member.owed or node in self._pending,
                    )
                    for node, member in self._members.items()
                ),
                row_state=state,
                checklist=checklist,
                users_paths=tuple(uncommitted_changes(self._repo_root)),
                walk=walk,
                progress=progress,
            )
        )

    def hold_wait(self, flow: str, state: Mapping[str, object]) -> None:
        self.abandon()
        self.hold(flow, state, checklist=None)

    def wait_taken(self) -> None:
        if self._owes_wait:
            self.abandon()

    def owed_return(self, node: str) -> Path | None:
        member = self._members.get(node)
        path = self._return_file(node)
        return path if member is not None and member.owed and path.is_file() else None

    def return_taken(self, node: str) -> None:
        self._members[node].owed = False
        _SAID_BEFORE.set(False)

    def register(self, agent: PendingAgent) -> None:
        self._members.setdefault(agent.node, _Member(agent.agent))
        self._pending[agent.node] = agent

    def replayed(self, node: str) -> bool:
        member = self._members.get(node)
        return member is not None and member.replayed

    def launched(self, launch: Launch) -> None:
        result = launch.result
        self._members[launch.node].settled = (
            isinstance(result, Completed)
            or result.failure == "agent"
            or (result.failure == "infra" and launch.attempt >= launch.max_attempts)
        )

    def set_starts(self) -> None:
        if self._is_over():
            self.abandon()

    def holds_signals(self) -> bool:
        return self._owes_wait or any(
            each.owed or each.taken < len(each.results) for each in self._members.values()
        )

    def take_counted(self) -> int:
        """How many dispatches counted by an earlier call were still to come, this one included."""
        left = self._counted
        self._counted = max(0, left - 1)
        return left

    async def run(self, executor: Executor, dispatch: Dispatch) -> NodeResult:
        member = self._members.get(dispatch.node)
        if member is not None and member.taken < len(member.results):
            stored = member.results[member.taken]
            member.taken += 1
            member.replayed = True
            return stored
        said = _SAID_BEFORE.set(member is not None and member.owed)
        try:
            result = await executor.run(dispatch)
        finally:
            _SAID_BEFORE.reset(said)
        member = self._members.setdefault(dispatch.node, _Member(dispatch.agent))
        member.results.append(result)
        member.taken = len(member.results)
        # An outer executor may answer before it asks for the return.
        member.owed = False
        member.replayed = False
        if _undelivered(result) and self._undelivered_sets(member.taken) < UNDELIVERED_LIMIT:
            await asyncio.sleep(backoff_seconds())
        return result

    def _undelivered_sets(self, passes: int) -> int:
        # Every member of a pass was in each earlier pass of the step, so the n-th results of all
        # members are the n-th pass's.
        return sum(
            any(
                index < len(each.results) and _undelivered(each.results[index])
                for each in self._members.values()
            )
            for index in range(passes)
        )

    def _is_over(self) -> bool:
        return bool(self._members) and all(each.settled for each in self._members.values())

    def _return_file(self, node: str) -> Path:
        return return_file(self._repo_root, self._state_dir, self._branch, node)


def _undelivered(result: NodeResult) -> bool:
    return isinstance(result, Failed) and result.failure == "undelivered"


class _ReplayingExecutor:
    def __init__(self, drive: TerminalDrive, inner: Executor) -> None:
        self._drive = drive
        self._inner = inner

    async def run(self, dispatch: Dispatch) -> NodeResult:
        return await self._drive.run(self._inner, dispatch)


class _TerminalSignals:
    def __init__(self, drive: TerminalDrive, inner: RunSignals) -> None:
        self._drive = drive
        self._inner = inner

    def stop_requested(self) -> bool:
        self._drive.set_starts()
        return not self._drive.holds_signals() and self._inner.stop_requested()

    def pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool:
        return not self._drive.holds_signals() and self._inner.pause_requested(pending)


class _TerminalCounter:
    def __init__(self, drive: TerminalDrive, inner: DispatchCounter) -> None:
        self._drive = drive
        self._inner = inner

    def total(self) -> int:
        return self._inner.total()

    def increment(self) -> int:
        counted = self._drive.take_counted()
        return self._inner.total() - counted + 1 if counted else self._inner.increment()


class TerminalExecutor:
    """Takes each dispatched node's return, or asks for its agent, under this module's rule."""

    def __init__(
        self,
        *,
        contracts: Mapping[str, AgentContract],
        prompt_builder: AgentPromptBuilder,
        usage_sink: UsageSink,
        cwd: Path,
        drive: TerminalDrive,
        heartbeat: Callable[[Dispatch], str] | None = None,
    ) -> None:
        self._contracts: Mapping[str, AgentContract] = MappingProxyType(dict(contracts))
        self._prompt_builder = prompt_builder
        self._usage_sink = usage_sink
        self._cwd = cwd
        self._drive = drive
        self._heartbeat = heartbeat
        for contract in self._contracts.values():
            return_violations({}, contract.return_schema)

    async def run(self, dispatch: Dispatch) -> NodeResult:
        contract = self._contracts.get(dispatch.agent)
        if contract is None:
            raise LookupError(f"{dispatch.node}: no agent contract for '{dispatch.agent}'")
        path = self._drive.owed_return(dispatch.node)
        if path is not None:
            return self._taken(dispatch, contract, path)
        prompt = self._prompt_builder(dispatch)
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"{dispatch.node}: the agent prompt builder returned no agent prompt")
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        heartbeat = "" if self._heartbeat is None else self._heartbeat(dispatch)
        self._drive.register(
            PendingAgent(dispatch.node, dispatch.agent, prompt, iteration, heartbeat)
        )
        await asyncio.sleep(0)
        raise AgentsNeeded(f"{dispatch.node} needs its agent '{dispatch.agent}'")

    def _taken(self, dispatch: Dispatch, contract: AgentContract, path: Path) -> NodeResult:
        text = path.read_bytes().decode("utf-8", errors="replace")
        reading = judge_agent_result(text, contract, self._cwd)
        self._usage_sink.record(
            SessionUsage(
                node=dispatch.node,
                agent=dispatch.agent,
                agent_prompt="",
                session_id=None,
                started_at=datetime.now(UTC),
                duration_seconds=0.0,
                stalled=False,
                total_cost_usd=None,
                cache_creation_input_tokens=None,
                cache_read_input_tokens=None,
                model_usage=MappingProxyType({}),
                permission_denials=0,
                withheld_tools=(),
                stream=json.dumps({"type": "result", "result": reading.reply}) + "\n",
                stderr_tail="",
                returncode=None,
                return_document=reading.return_document,
                result=reading.result,
            )
        )
        forget_return(path)
        self._drive.return_taken(dispatch.node)
        return reading.result


class TerminalSessions(NodeSessions):
    def __init__(
        self,
        *,
        drive: TerminalDrive,
        log_path: Path,
        formatter: str,
        observations: Observations,
        narrate: Callable[[str], None],
        backoff_seconds: float,
        undelivered_limit: int,
        run_reports: RunReportsTarget | None = None,
        returns: Mapping[str, Mapping[str, object]] = MappingProxyType({}),
    ) -> None:
        super().__init__(
            log_path=log_path,
            formatter=formatter,
            observations=observations,
            narrate=narrate,
            backoff_seconds=backoff_seconds,
            undelivered_limit=undelivered_limit,
            run_reports=run_reports,
        )
        self._drive = drive
        self._returns.update(returns)
        # Each node's return taken in this call, until its `Launch`.
        self._unreported: dict[str, Mapping[str, object]] = {}

    def return_documents(self) -> Mapping[str, Mapping[str, object]]:
        return MappingProxyType(dict(self._returns))

    def record(self, item: SessionUsage | Launch) -> None:
        if isinstance(item, SessionUsage):
            if item.return_document is not None:
                self._returns[item.node] = item.return_document
                self._unreported[item.node] = item.return_document
            return
        self._results[item.node] = item.result
        self._track_attempts(item.node, item.attempt, item.max_attempts, item.result, str(item.seq))
        self._drive.launched(item)
        if self._drive.replayed(item.node):
            return
        document = self._unreported.pop(item.node, None)
        number = self._end_session(item)
        self._observe_launch(item, str(number), document)
        if isinstance(item.result, Completed):
            self._record_report(item.agent, document)
        self._narrate_retry(item)

    def _end_session(self, launch: Launch) -> int:
        number = self._observations.running_session(launch.node)
        if number is None:
            number = self._observations.hand_out(launch.node, launch.agent)
        result = launch.result
        shown = result.outcome if isinstance(result, Completed) else result.kind
        attempts = f"{launch.attempt}/{launch.max_attempts}"
        self._observations.session_ended(
            number,
            f"{number} {launch.node} {launch.agent} {attempts} {shown} {UNKNOWN} {UNKNOWN}",
        )
        return number

    def _narrate_retry(self, launch: Launch) -> None:
        result = launch.result
        if not isinstance(result, Failed):
            return
        reason = one_line(result.reason)
        if result.failure == "infra" and launch.attempt < launch.max_attempts:
            self._narrate(
                RETRIED_LINE.format(
                    node=launch.node,
                    agent=launch.agent,
                    attempt=launch.attempt,
                    limit=launch.max_attempts,
                    reason=reason,
                )
            )
        elif result.failure == "undelivered" and self._goes_out_again(launch):
            self._narrate(
                UNDELIVERED_LINE.format(node=launch.node, agent=launch.agent, reason=reason)
            )
