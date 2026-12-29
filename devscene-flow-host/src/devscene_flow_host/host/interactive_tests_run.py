"""`run_interactive_tests_row`: one call's drive of the interactive tests' walk, a task run's or a
user-review round's, typed in a terminal. A request without a `terminal` is a `ValueError`.

The rule: whose tests they are is `scope`'s, a `QaScope`, and a graph of another flow is a
`ValueError`. The open questions, the answered pairs, the testers' results, the test round and the
screened input files are the scope's alone; its `entry` opens the narrated lines and names the
pause phase, and its `reentry_command` is the one the STOP line names. Everything else is the same
for both.
- The entry, first match, a walk the store cannot read counting as none:
  - an open question of the scope is `park`, and nothing runs;
  - a drive that `resumes` the flow continues the saved `Dispatch` or `Call`; any other saved step
    is a `ValueError`. A `Dispatch` with no test due is a call killed after it stored the tester's
    result, so the drive is abandoned and the walk starts at `resolve`, which finds that result;
  - a function node's `Interrupt` that is answered, and a saved `Call` of `CONTINUED_FUNCTIONS`,
    continue there;
  - anything else starts at `resolve`.
- A drive that does not resume first runs `publish_landed`, then `reopen_index_ticks` over the
  UI-test index and the scope's last merged index.
- The scope's input files are checked by `ScreenedExecutor` before a tester's leftovers are moved
  and its prompt is built: the task prompt, or a user-review round's files, a newer round's aside.
  The executor is built at the first dispatch, so a walk with no test to run reads no plugin file.
- An owed wait is taken when `start_dev_server` runs again. From then on STOP, the kill switch and
  PAUSE reach the server's own wait first, which stops the server.
- The dev server outlives the call only after `AgentsNeeded` and after `DevServerStarting`, each
  once its `hold` or `hold_wait` is written; the latter becomes `WaitNeeded`. Every other end, a
  cancellation included, stops it.
- An `End` is `handed_off`, whether the scope's entry is ticked or a test round's findings wait for
  their fixes: the ledger tells which.
- Every question is written by `park_once`, raised by `<flow> <node>`, its body `scoped_body`'s. The
  texts are `host/test_round_parks.py`'s for `round_cap`, for the tester's two stops and for a
  server that is `not_started`; a `Stop` or an `Interrupt` at any other function node has
  `function_failure_park`'s.
- The scope's own answered pairs are used once the walk moves: they are the outcome's `consumed`,
  and `note_consumed` is given them however the call ends.

Deliberately not covered:
- Whether the row runs, and what follows an `End`: the engine's, `host/engine_run.py`.
- A tick of the scope's entry that no commit holds: `tick` commits it.
- A server whose call was killed outright: the next call stops it or goes on with it.
"""

import asyncio
import contextlib
from collections.abc import Callable
from typing import Final

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchCounter,
    End,
    Executor,
    Failed,
    FunctionHost,
    FunctionNode,
    Halt,
    Interrupt,
    NodeResult,
    RunExit,
    Step,
    Stop,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import session_env
from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    answered_function_interrupt,
    function_failure_park,
)
from devscene_flow_host.host.dev_server import BASE_URL, DevServerStarting
from devscene_flow_host.host.dev_server_record import DevServerStore, stop_dev_server
from devscene_flow_host.host.drive_start import publish_landed
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.planning_entry import NOTHING_TO_RESUME
from devscene_flow_host.host.planning_functions import PUSH_BRANCH
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.qa_scope import TASK_QA, QaScope
from devscene_flow_host.host.row_walk import (
    ASK_BINDING,
    NO_NODE,
    UNBOUND_EXIT,
    FirstDispatchExecutor,
    act_on_halt,
    park_once,
)
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    MAX_CONCURRENT_DISPATCHES,
    PAUSE_FILE,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    KillSwitchSignals,
    planning_limits,
)
from devscene_flow_host.host.run_exits import STILL_PARKED_LINE, StopKind
from devscene_flow_host.host.run_gates_run import ESCALATE_BINDING, path_cleaner
from devscene_flow_host.host.set_aside import reopen_index_ticks
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_docs_phase import ScreenedExecutor
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
    WaitNeeded,
)
from devscene_flow_host.host.test_dispatch import (
    BLOCKER_OUTCOME,
    NO_TEST_DUE,
    TEST_NODE,
    TesterExecutor,
    TesterPromptBuilder,
    tester_heartbeat,
)
from devscene_flow_host.host.test_results import RoundResultsStore
from devscene_flow_host.host.test_round_functions import (
    COMMIT_TEST_FINDINGS,
    COMMIT_TEST_PASS,
    NOT_STARTED_OUTCOME,
    ROUND_CAP_OUTCOME,
    SERVER_LEFT_LINE,
    START_DEV_SERVER,
    TICK_INTERACTIVE_TESTS,
    TestRoundFunctions,
)
from devscene_flow_host.host.test_round_parks import (
    blocker_park,
    error_park,
    not_started_park,
    round_cap_park,
    scoped_body,
)
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.branch_artifacts import UI_TEST_INDEX
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ui_test_rounds import merged_index_path

CONTINUED_FUNCTIONS: Final = frozenset(
    {COMMIT_TEST_PASS, COMMIT_TEST_FINDINGS, TICK_INTERACTIVE_TESTS, PUSH_BRANCH}
)
NO_TERMINAL: Final = "the interactive tests run only in a run typed in a terminal"
OTHER_FLOW: Final = "the graph of '{flow}' is not that of the interactive tests '{expected}'"
NO_SERVER: Final = "no dev server is recorded for the tester to use"
ALREADY_PARKED_NARRATION: Final = (
    "{entry}: the park raised by {node} is still unanswered; not written again"
)


async def run_interactive_tests_row(
    request: RowRequest, *, call_ends: Callable[[], bool], scope: QaScope = TASK_QA
) -> RowOutcome:
    """`call_ends` turns true once a starting server must be left to a later call."""
    if request.terminal is None:
        raise ValueError(NO_TERMINAL)
    if request.graph.flow != scope.flow:
        raise ValueError(OTHER_FLOW.format(flow=request.graph.flow, expected=scope.flow))
    return await _Row(request, request.terminal, call_ends, scope).run()


class _ServerFunctions:
    def __init__(self, inner: FunctionHost, drive: TerminalDrive) -> None:
        self._inner = inner
        self._drive = drive

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        if call.function == START_DEV_SERVER:
            self._drive.wait_taken()
        return await self._inner.run(call)


class _Row:
    def __init__(
        self,
        request: RowRequest,
        drive: TerminalDrive,
        call_ends: Callable[[], bool],
        scope: QaScope,
    ) -> None:
        self._request = request
        self._drive = drive
        self._scope = scope
        self._graph = request.graph
        self._place = (request.worktree, request.state_dir, request.branch)
        self._walker = open_walker(request.worktree, request.branch, request.graph)
        self._store = RoundResultsStore(*self._place, scope.review_round)
        self._clean = path_cleaner(request)
        self._consumed: tuple[int, ...] = ()
        self._tester: TesterExecutor | None = None
        self._signals = KillSwitchSignals(
            FileRunSignals(
                request.worktree,
                request.state_dir,
                budget=TimeBudget(read_deadline(request.environ)),
                boundary=EverySet(MAX_CONCURRENT_DISPATCHES),
            ),
            request.main_repo,
        )
        self._limits = drive.limits(planning_limits())
        self._sessions = TerminalSessions(
            drive=drive,
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrate,
            backoff_seconds=self._limits.backoff_seconds,
            undelivered_limit=UNDELIVERED_LIMIT,
            run_reports=request.run_reports,
        )
        self._functions = TestRoundFunctions(
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=request.state_dir,
            branch=request.branch,
            plugin_dir=request.plugin_dir,
            environ=session_env(request.environ, venv=request.venv),
            halted=self._halted,
            call_ends=call_ends,
            observations=request.observations,
            clean=self._clean,
            narrate=request.narrate,
            scope=scope,
        )

    def _halted(self) -> bool:
        pause = self._request.worktree / self._request.state_dir / PAUSE_FILE
        return self._signals.stop_requested() or pause.exists()

    # --- the call ---------------------------------------------------------------------------------

    async def run(self) -> RowOutcome:
        flow = self._graph.flow
        server_stays = False
        try:
            try:
                return RowOutcome(await self._drive_walk(), self._consumed)
            except AgentsNeeded:
                await asyncio.to_thread(self._drive.hold, flow, {}, checklist=None)
                server_stays = True
                raise
            except DevServerStarting as starting:
                await asyncio.to_thread(self._drive.hold_wait, flow, {})
                server_stays = True
                raise WaitNeeded(str(starting)) from None
        finally:
            self._drive.note_consumed(self._consumed)
            if not server_stays:
                await self._stop_server()

    async def _stop_server(self) -> None:
        left = await stop_dev_server(*self._place)
        if left is not None:
            line = SERVER_LEFT_LINE.format(entry=self._scope.entry, line=self._clean(left))
            self._request.narrate(line)

    async def _drive_walk(self) -> StopKind:
        request = self._request
        standing = await asyncio.to_thread(self._scope.open_nodes, self._graph, *self._place)
        if standing:
            nodes = ", ".join(standing)
            request.narrate(STILL_PARKED_LINE.format(branch=request.branch, nodes=nodes))
            return "park"
        try:
            saved = await asyncio.to_thread(self._walker.current)
        except ValueError:
            saved = None
        if self._drive.resumes(self._graph.flow):
            if not isinstance(saved, (Call, Dispatch)):
                raise ValueError(NOTHING_TO_RESUME.format(flow=self._graph.flow))
            if isinstance(saved, Call) or await asyncio.to_thread(self._due_test) is not None:
                return await self._act(await self._walk(continuing=True, outcome=None))
            self._drive.abandon()
        push_script = push_script_path(request.main_repo)
        await publish_landed(push_script, request.worktree, request.narrate, request.observations)
        await asyncio.to_thread(self._reopen_ticks)
        continuing, outcome = await asyncio.to_thread(self._entry, saved)
        return await self._act(await self._walk(continuing=continuing, outcome=outcome))

    def _reopen_ticks(self) -> None:
        worktree, state_dir, branch = self._place
        reopen_index_ticks(worktree, UI_TEST_INDEX.format(state_dir=state_dir, branch=branch))
        # `resolve` meets the same unreadable file and asks about it.
        with contextlib.suppress(RecordError):
            last = self._scope.test_round(worktree, state_dir, branch).last_failed
            if last:
                reopen_index_ticks(worktree, merged_index_path(state_dir, branch, last))

    def _entry(self, saved: Step | None) -> tuple[bool, str | None]:
        """Whether the saved step goes on, and with which outcome."""
        if isinstance(saved, Interrupt):
            pairs = self._scope.answered_pairs(self._graph, *self._place)
            if answered_function_interrupt(self._graph, saved, pairs):
                return True, saved.resume_outcome
        return isinstance(saved, Call) and saved.function in CONTINUED_FUNCTIONS, None

    def _due_test(self) -> int | None:
        held = self._store.read()
        return None if held is None else held.current

    def _test(self) -> int:
        test = self._due_test()
        if test is None:
            raise ValueError(NO_TEST_DUE)
        return test

    # --- the walk ---------------------------------------------------------------------------------

    async def _walk(self, *, continuing: bool, outcome: str | None) -> RunExit:
        pairs = await asyncio.to_thread(self._scope.answered_pairs, self._graph, *self._place)
        self._consumed = tuple(pair.index for pair in pairs)
        worktree, state_dir, _ = self._place
        file_counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            file_counter.reset()
        counter: DispatchCounter = self._drive.counter(file_counter)
        executor = self._drive.wrap(FirstDispatchExecutor(self._executor))
        signals = self._drive.signals(self._signals)
        functions = _ServerFunctions(self._functions, self._drive)
        try:
            if continuing:
                return await continue_run(
                    self._walker,
                    executor,
                    signals=signals,
                    counter=counter,
                    sink=self._sessions,
                    limits=self._limits,
                    failure_outcome=FAILURE_OUTCOME,
                    undelivered_limit=UNDELIVERED_LIMIT,
                    outcome=outcome,
                    functions=functions,
                    call_sink=self._sessions,
                )
            return await start_run(
                self._walker,
                executor,
                signals=signals,
                counter=counter,
                sink=self._sessions,
                limits=self._limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                functions=functions,
                call_sink=self._sessions,
            )
        finally:
            self._sessions.close()

    def _executor(self) -> Executor:
        request, drive = self._request, self._drive
        worktree, state_dir, branch = self._place
        agents = TerminalExecutor(
            contracts=graph_contracts(self._graph, request.plugin_dir),
            prompt_builder=TesterPromptBuilder(
                self._graph,
                plugin_dir=request.plugin_dir,
                state_dir=state_dir,
                branch=branch,
                store=self._store,
                base_url=self._base_url,
            ),
            usage_sink=self._sessions,
            cwd=worktree,
            drive=drive,
            heartbeat=lambda _dispatch: tester_heartbeat(self._test(), self._scope),
        )
        self._tester = TesterExecutor(
            agents,
            store=self._store,
            documents=self._sessions.return_document,
            owed=lambda: drive.owed_return(TEST_NODE) is not None,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            clean=self._clean,
            narrate=request.narrate,
        )
        return ScreenedExecutor(
            self._tester,
            drive=drive,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            require_screened=self._scope.require_screened,
        )

    def _base_url(self) -> str:
        record = DevServerStore(*self._place).read()
        if record is None:
            raise ValueError(NO_SERVER)
        return BASE_URL.format(port=record.port)

    # --- the exit ---------------------------------------------------------------------------------

    async def _act(self, exit_: RunExit) -> StopKind:
        request = self._request
        if isinstance(exit_, End):
            return "handed_off"
        if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
            return await act_on_halt(
                exit_,
                graph=self._graph,
                walker=self._walker,
                signals=self._signals,
                phase=self._scope.entry,
                repo_root=request.worktree,
                main_repo=request.main_repo,
                state_dir=request.state_dir,
                branch=request.branch,
                observations=request.observations,
                narrate=request.narrate,
                reentry_command=self._scope.reentry_command,
            )
        if isinstance(exit_, (Interrupt, Stop)) and exit_.binding in (
            ASK_BINDING,
            ESCALATE_BINDING,
        ):
            title, body = await asyncio.to_thread(self._question, exit_)
            await park_once(
                graph=self._graph,
                node=exit_.node,
                title=title,
                body=body,
                repo_root=request.worktree,
                state_dir=request.state_dir,
                branch=request.branch,
                narrate=request.narrate,
                already_parked=ALREADY_PARKED_NARRATION.format(
                    entry=self._scope.entry, node=exit_.node
                ),
            )
            return "park"
        raise _unbound(self._graph.flow, exit_)

    def _question(self, exit_: Interrupt | Stop) -> tuple[str, str]:
        """The title and the body."""
        scope = self._scope
        result = self._sessions.launch_result(exit_.node)
        if isinstance(exit_, Stop) and exit_.reason == ROUND_CAP_OUTCOME:
            test_round = scope.test_round(*self._place)
            index = merged_index_path(
                self._request.state_dir, self._request.branch, test_round.last_failed
            )
            park = round_cap_park(test_round.failed, index, scope)
            return park.title, park.body
        if exit_.node == TEST_NODE:
            if isinstance(exit_, Stop) and exit_.reason == BLOCKER_OUTCOME:
                blocker = None if self._tester is None else self._tester.blocker()
                park = blocker_park(self._test(), self._clean(blocker or ""), scope)
            else:
                attempts = _attempts(self._sessions, result)
                park = error_park(self._test(), [self._clean(each) for each in attempts], scope)
            return park.title, park.body
        if isinstance(result, Completed) and result.outcome == NOT_STARTED_OUTCOME:
            log = self._clean(self._functions.start_log())
            park = not_started_park(result.detail or "", log, scope)
            return park.title, park.body
        node = self._graph.nodes.get(exit_.node)
        if not isinstance(node, FunctionNode):
            raise _unbound(self._graph.flow, exit_)
        failure = function_failure_park(node, result)
        return failure.title, scoped_body(scope, failure.body)


def _attempts(sessions: NodeSessions, result: NodeResult | None) -> tuple[str, ...]:
    exhausted = sessions.exhausted_attempts(TEST_NODE)
    if exhausted is not None:
        return exhausted[1]
    return (result.reason,) if isinstance(result, Failed) else ()


def _unbound(flow: str, exit_: RunExit) -> ValueError:
    node = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    return ValueError(UNBOUND_EXIT.format(flow=flow, exit=f"{type(exit_).__name__} at '{node}'"))
