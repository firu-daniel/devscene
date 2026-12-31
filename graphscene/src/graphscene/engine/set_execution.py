"""Running one set under the execution rules: `execute_set`, which fans a set of dispatches and
calls out through the caller's `Executor` and `FunctionHost`, settles each result through
`AttemptBook` and re-runs what the rules send back, returning a `SetResult`.

The rule:

- A set holding a `Call` with no `functions` given is refused with `ValueError` before anything is
  cleared.
- Every pass, the first being the whole set, is cleared by `clear_set`, with `pause_exempt` as
  given, before anything of it goes out; a `Halt` from it is returned with the records settled so
  far, and nothing of that pass is launched. Each pass's members are what `pause_requested` is
  handed, so a retry pass hands only its retried members.
- Each member of a cleared pass starts in set order, at most
  `ExecutionLimits.max_concurrent_dispatches` at once; the next one starts as soon as a running one
  finishes, after the results found finished with it are handled. A dispatch takes its
  `Launch.seq` from `DispatchCounter.increment` and its attempt from `AttemptBook.attempt` when it
  starts, never when its pass is cleared. A call takes its attempt the same way and no `seq`: it
  never calls `increment`.
- The whole of a cleared pass goes out: a STOP or PAUSE raised while a pass runs holds back none of
  its queued members and is honoured by `clear_set` at the next pass.
- With `ExecutionLimits.run_timeout_seconds` set, each run's total time is under that deadline,
  which runs from the run's start and never counts the wait for a slot; a run that passes it is
  cancelled and becomes `Failed("infra", "timed out: no result within <run_timeout_seconds>s")`.
  A timeout is an `infra` failure. A dispatch's run is `Executor.run`, a call's `FunctionHost.run`.
- With `before_dispatch` given, each dispatch that starts awaits
  `before_dispatch(BeforeDispatch(dispatch, seq, attempt))` after taking its `seq` and attempt,
  inside its own task, before `Executor.run` and outside the `run_timeout_seconds` deadline, so a
  hook's time never counts against the run. It is awaited once per attempt: a retried or
  redispatched node awaits it again with its new `seq` and attempt. With `before_call` given, each
  call that starts awaits `before_call(BeforeCall(call, attempt))` the same way, before
  `FunctionHost.run`.
- Results are handled in finish order; runs found finished together are taken in set order. A
  dispatch's result writes one `Launch` row to the `LaunchSink`; a call's writes one
  `CallRun(node, function, attempt, max_attempts, result)` to `call_sink` when one is given, and no
  `Launch` row. Each is then settled: a `Recorded` from a `Completed` joins the outcomes, a
  `Recorded` from a `Failed` joins the held failures, and a `Retry` or `Redispatch` sends its node
  to the next pass.
- A `Failed("undelivered")` from a call is a defect: the outstanding runs are cancelled and
  awaited, then `ValueError("function '<function>' at node '<node>' returned an undelivered
  failure, which a call never returns")` is raised, and that call writes no row.
- Each `Launch` row carries `Launch.undelivered_strikes`, the breaker's strikes as they stood when
  its pass was cleared, so every row of one pass carries the same value.
- A failing node never cancels a sibling; a pass ends when every run of it has finished.
- After a pass that had a `Redispatch`, `UndeliveredBreaker.observe(True)` is called, and once the
  breaker is tripped `Halt("undelivered", "<strikes> consecutive sets had an undelivered result")`
  is returned; its limit is the breaker's own. A pass whose every node was recorded calls
  `observe(False)`. A pass with a `Retry` and no `Redispatch` leaves the breaker unchanged. It adds
  no strike, because the breaker counts only sets that had an `undelivered` result and an `infra`
  failure is already bounded by its node's own `max_attempts`. It does not reset the strikes,
  because the retried node has recorded nothing yet, so the pass is not a delivered set.
- The next pass is the retried and redispatched nodes' original members, together, in set order,
  after `ExecutionLimits.backoff_seconds` when it is above 0.
- `SetResult.records` is always the outcomes, then the held failures, each in finish order.
- If `execute_set` is cancelled, it cancels its outstanding runs, awaits them and re-raises.
- An exception out of `Executor.run`, `FunctionHost.run`, `before_dispatch` or `before_call` is a
  defect: the outstanding runs are cancelled and awaited, then it propagates. A member whose hook
  raised runs nothing and writes no row, though a dispatch has taken its `seq`.
- On either, a member not yet started is never started: it takes no `seq` and writes no row.

Deliberately not covered:

- Recording the records through the walker, and acting on a `Halt`: the caller's.
- Persisting the book, the breaker and the counter across processes: the host's.
- Usage: the host's, through its executor's usage sink.
- Detecting a stalled (inactive) session: the executor's, since only the executor sees the
  session's activity, and it returns that stall as `Failed("infra", …)`.
- A `Launch` row for a run cancelled because `execute_set` was cancelled or another run raised:
  such a run has taken its `seq` from `DispatchCounter.increment` but returns no `NodeResult`,
  so it writes no row. The same holds for a call's `CallRun` row.
- Recording the records through the walker and driving the walk: graphscene.engine.run_loop.
- Which hooks a node runs, which set is exempt from PAUSE, and every hook other than the
  `before_dispatch` and `before_call` calls: the caller's (graphscene.engine.run_loop).
"""

import asyncio
from collections import deque
from collections.abc import Awaitable, Callable, Sequence

from graphscene.engine.attempts import AttemptBook
from graphscene.engine.breaker import UndeliveredBreaker
from graphscene.engine.safety import clear_set
from graphscene.model.execution import Completed, Executor, Failed, FunctionHost, NodeResult
from graphscene.model.hooks import BeforeCall, BeforeDispatch
from graphscene.model.run_control import (
    CallRun,
    CallSink,
    DispatchCounter,
    ExecutionLimits,
    Halt,
    Launch,
    LaunchSink,
    NodeRecord,
    Recorded,
    RunSignals,
    SetResult,
)
from graphscene.model.walk_actions import Call, Dispatch

_Member = Dispatch | Call


async def execute_set(
    members: Sequence[Dispatch | Call],
    executor: Executor,
    *,
    signals: RunSignals,
    counter: DispatchCounter,
    sink: LaunchSink,
    book: AttemptBook,
    breaker: UndeliveredBreaker,
    limits: ExecutionLimits,
    failure_outcome: str,
    before_dispatch: Callable[[BeforeDispatch], Awaitable[None]] | None = None,
    functions: FunctionHost | None = None,
    call_sink: CallSink | None = None,
    before_call: Callable[[BeforeCall], Awaitable[None]] | None = None,
    pause_exempt: bool = False,
) -> SetResult:
    if functions is None:
        call = next((m for m in members if isinstance(m, Call)), None)
        if call is not None:
            raise ValueError(
                f"execute_set: node '{call.node}' is a call and no function host was given"
            )
    outcomes: list[NodeRecord] = []
    held: list[NodeRecord] = []
    current: tuple[_Member, ...] = tuple(members)
    runner = _Runner(executor, functions, limits.run_timeout_seconds, before_dispatch, before_call)
    while True:
        halt = clear_set(current, signals, counter, limits, pause_exempt=pause_exempt)
        if halt is not None:
            return SetResult((*outcomes, *held), halt)
        again, undelivered = await _run_pass(
            current,
            runner,
            counter,
            sink,
            call_sink,
            book,
            limits,
            failure_outcome,
            outcomes,
            held,
            breaker.strikes,
        )
        if undelivered:
            breaker.observe(True)
            if breaker.tripped:
                detail = f"{breaker.strikes} consecutive sets had an undelivered result"
                return SetResult((*outcomes, *held), Halt("undelivered", detail))
        elif not again:
            breaker.observe(False)
        current = tuple(m for m in current if m.node in again)
        if not current:
            return SetResult((*outcomes, *held), None)
        if limits.backoff_seconds > 0:
            await asyncio.sleep(limits.backoff_seconds)


class _Runner:
    """Runs one member's attempt: its before-hook, then its run under the deadline."""

    def __init__(
        self,
        executor: Executor,
        functions: FunctionHost | None,
        run_timeout_seconds: float | None,
        before_dispatch: Callable[[BeforeDispatch], Awaitable[None]] | None,
        before_call: Callable[[BeforeCall], Awaitable[None]] | None,
    ) -> None:
        self._executor = executor
        self._functions = functions
        self._timeout = run_timeout_seconds
        self._before_dispatch = before_dispatch
        self._before_call = before_call

    async def dispatch(self, dispatch: Dispatch, seq: int, attempt: int) -> NodeResult:
        if self._before_dispatch is not None:
            await self._before_dispatch(BeforeDispatch(dispatch, seq, attempt))
        return await self._timed(lambda: self._executor.run(dispatch))

    async def call(self, call: Call, attempt: int) -> NodeResult:
        if self._before_call is not None:
            await self._before_call(BeforeCall(call, attempt))
        functions = self._functions
        # `execute_set` refused a set holding a call with no function host.
        assert functions is not None
        return await self._timed(lambda: functions.run(call))

    async def _timed(self, run: Callable[[], Awaitable[NodeResult]]) -> NodeResult:
        if self._timeout is None:
            return await run()
        deadline = asyncio.timeout(self._timeout)
        try:
            async with deadline:
                return await run()
        except TimeoutError:
            if not deadline.expired():
                raise
            return Failed("infra", f"timed out: no result within {self._timeout}s")


async def _run_pass(
    current: tuple[_Member, ...],
    runner: _Runner,
    counter: DispatchCounter,
    sink: LaunchSink,
    call_sink: CallSink | None,
    book: AttemptBook,
    limits: ExecutionLimits,
    failure_outcome: str,
    outcomes: list[NodeRecord],
    held: list[NodeRecord],
    strikes: int,
) -> tuple[set[str], bool]:
    again: set[str] = set()
    undelivered = False
    queued: deque[_Member] = deque(current)
    launched: dict[asyncio.Task[NodeResult], tuple[_Member, int | None, int]] = {}
    outstanding: set[asyncio.Task[NodeResult]] = set()
    try:
        while True:
            while queued and len(outstanding) < limits.max_concurrent_dispatches:
                member = queued.popleft()
                seq: int | None
                if isinstance(member, Dispatch):
                    seq = counter.increment()
                    attempt = book.attempt(member.node)
                    task = asyncio.create_task(runner.dispatch(member, seq, attempt))
                else:
                    seq = None
                    attempt = book.attempt(member.node)
                    task = asyncio.create_task(runner.call(member, attempt))
                launched[task] = (member, seq, attempt)
                outstanding.add(task)
            if not outstanding:
                break
            done, outstanding = await asyncio.wait(outstanding, return_when=asyncio.FIRST_COMPLETED)
            for task in [t for t in launched if t in done]:
                member, seq, attempt = launched[task]
                result = task.result()
                if isinstance(member, Dispatch):
                    assert seq is not None
                    sink.record(
                        Launch(
                            seq,
                            member.node,
                            member.agent,
                            attempt,
                            limits.max_attempts,
                            result,
                            strikes,
                        )
                    )
                else:
                    if isinstance(result, Failed) and result.failure == "undelivered":
                        raise ValueError(
                            f"function '{member.function}' at node '{member.node}' returned an "
                            "undelivered failure, which a call never returns"
                        )
                    if call_sink is not None:
                        call_sink.record_call(
                            CallRun(
                                member.node, member.function, attempt, limits.max_attempts, result
                            )
                        )
                settlement = book.settle(member.node, result, limits, failure_outcome)
                if isinstance(settlement, Recorded):
                    (outcomes if isinstance(result, Completed) else held).append(settlement.record)
                else:
                    again.add(settlement.node)
                    if settlement.kind == "redispatch":
                        undelivered = True
    except BaseException:
        for task in launched:
            task.cancel()
        await asyncio.gather(*launched, return_exceptions=True)
        raise
    return again, undelivered
