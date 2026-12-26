"""The rule this file exists to enforce: a GraphScene run driven through `TerminalDrive` stops with
`AgentsNeeded` when it needs an agent and goes on, in a call with a new drive, with that agent's
return. The attempts, the overload count, STOP, PAUSE and the dispatch count come out as in one
headless run; a set is handed out whole and only its failed members go out again; a step never sees
an earlier step's result; and the record names what was uncommitted at each hand-out. One return is
one run report however many calls replay it, a call's used answers are kept once each, and an
abandoned step leaves nothing to the next one. An agent carries the heartbeat its row gives. A call
that waits for a process ends with `WaitNeeded` and no agent out, and the next one goes on at that
step, which sees a STOP or a PAUSE only once it has taken the wait. Each agent handed out has one
row in the observations' session table, ended by its own return whatever number the dispatch counter
gives it, and each return adds the entries a headless run adds for it, once.

Each call builds everything anew over a repository planted under `tmp_path`, as a process would, and
`PD_BACKOFF_SECS` is `0` throughout. No agent and no script is started: a test writes the return
file itself, and `git` is the only process. Every expected value is a literal written from the
rules.

Deliberately not covered:
- That an `undelivered` result waits, and that the last one does not: no case waits.
- Reading a return out of an `Agent` result: `test_agent_reply.py`.
- The record's file, its digests and its refusals: `test_terminal_record.py`.
- The rows over the real graphs.
"""

import asyncio
import json
import os
from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    AfterDispatch,
    Call,
    Completed,
    Dispatch,
    End,
    Executor,
    FlowGraph,
    Halt,
    HookCall,
    NodeResult,
    RunExit,
    RunSignals,
    Stop,
    continue_run,
    load_graph,
    start_run,
)

from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.node_sessions import RunReportsTarget
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.run_control import (
    FileDispatchCounter,
    FileRunSignals,
    planning_limits,
)
from devscene_flow_host.host.session_stream import reply_text
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    PendingAgent,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
    WaitNeeded,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.plugin_contracts import AgentContract
from round_fixtures import commit, git
from session_events import return_block

_BRANCH: Final = "feat_x"
_RECORD: Final = "state/.flow_walker_state/terminal_runs/feat_x.json"
_REPORTS: Final = "state/run_summaries/feat_x_reports.json"
_RETURNS: Final = "state/scratch/flow-walker-feat_x"
_UNREADABLE: Final = "I could not finish."
_OVERLOADED: Final = "API Error: 529 Overloaded"
_NO_BLOCK: Final = "the result carries no return block"
_HEADING: Final = "# Run driver — 2026-12-01T10:00:00Z\n\n"
_LABEL: Final = "# Task run (Phase D)\n"
_SCHEMA: Final[Mapping[str, object]] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": ["outcome"],
    "properties": {"outcome": {"enum": ["done", "more", "accepted", "rejected", "returned"]}},
}
_DRAFT: Final = PendingAgent("draft", "drafter", "Do draft as drafter.\n")
_CHECK: Final = PendingAgent("check", "checker", "Do check as checker.\n")
_LINT: Final = PendingAgent("lint", "linter", "Do lint as linter.\n")
_LICENSE: Final = PendingAgent("license", "licenser", "Do license as licenser.\n")
_SIZE: Final = PendingAgent("size", "sizer", "Do size as sizer.\n")
_PLAN: Final = PendingAgent("plan", "task-plan-writer", "Do plan as task-plan-writer.\n")


def _load(flow: str, start: str, nodes: Mapping[str, object]) -> FlowGraph:
    return load_graph(
        {
            "formatVersion": 6,
            "flow": flow,
            "description": "A planted graph.",
            "vocabulary": {
                "outcomes": {
                    "done": {},
                    "more": {},
                    "accepted": {"verdict": "pass"},
                    "rejected": {"verdict": "fail"},
                    "returned": {"verdict": "pass"},
                    "error": {"held": True},
                },
                "bindings": {
                    "<halt>": {"primitive": "stop", "reasons": ["failed", "crash"]},
                    "<finish>": {"primitive": "end"},
                },
                "predicates": {},
                "hooks": {"note": {}},
                "functions": {"run_suite": {}},
            },
            "start": start,
            "entries": [start],
            "counters": {},
            "paths": {},
            "reports": [],
            "nodes": {**nodes, "finished": {"kind": "terminal", "binding": "<finish>"}},
        }
    )


def _node(agent: str, outcomes: Mapping[str, str]) -> dict[str, object]:
    return {
        "kind": "dispatch",
        "agent": agent,
        "heartbeat": f"[{{iteration}}] → {agent}",
        "after": ["note"],
        "outcomes": {
            **{outcome: {"to": target} for outcome, target in outcomes.items()},
            "error": {"binding": "<halt>", "reason": "crash"},
        },
    }


def _steps() -> FlowGraph:
    return _load(
        "steps",
        "draft",
        {
            "draft": _node("drafter", {"done": "check", "more": "draft"}),
            "check": _node("checker", {"done": "finished"}),
        },
    )


def _waiting() -> FlowGraph:
    """An agent, a step that waits for a process, and an agent."""
    return _load(
        "waiting",
        "draft",
        {
            "draft": _node("drafter", {"done": "suite"}),
            "suite": {
                "kind": "function",
                "function": "run_suite",
                "outcomes": {
                    "done": {"to": "check"},
                    "error": {"binding": "<halt>", "reason": "crash"},
                },
            },
            "check": _node("checker", {"done": "finished"}),
        },
    )


def _round() -> FlowGraph:
    verdicts = {"accepted": "checks", "rejected": "checks"}
    return _load(
        "round",
        "checks",
        {
            "lint": _node("linter", verdicts),
            "license": _node("licenser", verdicts),
            "size": _node("sizer", verdicts),
            "checks": {
                "kind": "round",
                "parallel": True,
                "gates": ["lint", "license", "size"],
                "outcomes": {
                    "accepted": {"to": "finished"},
                    "rejected": {"binding": "<halt>", "reason": "failed"},
                },
            },
        },
    )


def _reporting_round() -> FlowGraph:
    """A writer beside a gate, so that a failed gate replays the writer's result."""
    return _load(
        "reporting",
        "checks",
        {
            "plan": _node("task-plan-writer", {"returned": "checks", "rejected": "checks"}),
            "lint": _node("linter", {"accepted": "checks", "rejected": "checks"}),
            "checks": {
                "kind": "round",
                "parallel": True,
                "gates": ["plan", "lint"],
                "outcomes": {
                    "accepted": {"to": "finished"},
                    "rejected": {"binding": "<halt>", "reason": "failed"},
                },
            },
        },
    )


class _Notes:
    """Every record the walk took, as `(node, outcome, detail)`."""

    def __init__(self) -> None:
        self.taken: list[tuple[str, str, str | None]] = []

    def provides(self, hook: str) -> bool:
        return hook == "note"

    async def run(self, hook: str, call: HookCall) -> None:
        assert isinstance(call, AfterDispatch)
        self.taken.append((call.record.node, call.record.outcome, call.record.detail))


class _Announcing:
    """A row's own executor around the drive's: one line before the agent and one after."""

    def __init__(self, inner: Executor, drive: TerminalDrive) -> None:
        self._inner = inner
        self._drive = drive

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self._drive.narrate(f"asking {dispatch.agent}")
        result = await self._inner.run(dispatch)
        self._drive.narrate(f"{dispatch.agent} answered")
        return result


class _Sink:
    def __init__(self, sessions: TerminalSessions) -> None:
        self._sessions = sessions
        self.usages: list[SessionUsage] = []

    def record(self, usage: SessionUsage) -> None:
        self.usages.append(usage)
        self._sessions.record(usage)


class _Suite:
    """The waiting step. `seen` is what the drive's signals answered for STOP and PAUSE before and
    after it took the wait; the process it waits for ends once `running` is false."""

    def __init__(self) -> None:
        self.running = True
        self.seen: list[tuple[bool, bool]] = []

    def bind(self, drive: TerminalDrive, signals: RunSignals) -> None:
        self._drive = drive
        self._signals = signals

    def provides(self, function: str) -> bool:
        return function == "run_suite"

    async def run(self, call: Call) -> NodeResult:
        self._look(call)
        self._drive.wait_taken()
        self._look(call)
        if self.running:
            self._drive.hold_wait("waiting", {"wait": "round 1"})
            raise WaitNeeded("round 1 is still running")
        return Completed("done")

    def _look(self, call: Call) -> None:
        self.seen.append((self._signals.stop_requested(), self._signals.pause_requested([call])))


class _Run:
    """One planted run; `call` is one process of it."""

    def __init__(
        self,
        tmp_path: Path,
        graph: FlowGraph,
        *,
        concurrent: int = 5,
        reports: bool = False,
        observed: bool = False,
    ) -> None:
        self.root = tmp_path / "repo"
        self.log = tmp_path / "logs" / "run.log"
        self.graph = graph
        self.notes = _Notes()
        self.suite = _Suite()
        self.lines: list[str] = []
        self.returns: Mapping[str, Mapping[str, object]] = {}
        self.observed = tmp_path / "logs" / "observations.json"
        self._main = tmp_path / "main"
        self._observes = observed
        self._concurrent = concurrent
        self._reports = (
            RunReportsTarget(repo_root=self.root, state_dir="state", branch=_BRANCH, needles=())
            if reports
            else None
        )
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", _BRANCH)
        config = {"defaultBranch": "main", "stateDir": "state", "scriptsDir": "tools"}
        self.write("devscene.config.json", json.dumps(config))
        self.write(".gitignore", "state/\n")
        self.write("notes.md", "committed\n")
        commit(self.root, [self.root], "one")
        (self.root / "state").mkdir()
        FileDispatchCounter(self.root, "state").reset()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def answer(self, node: str, text: str) -> None:
        self.write(f"{_RETURNS}/{node}.md", text)

    def outcome(self, node: str, outcome: str) -> None:
        self.answer(node, return_block({"outcome": outcome}))

    def _observations(self) -> Observations:
        observations = Observations()
        if self._observes:
            observations.bind(
                ObservationsTarget(
                    repo_root=self.root,
                    main_repo=self._main,
                    state_dir="state",
                    branch=_BRANCH,
                    wrapper=self._main / "no-such-wrapper",
                    record=self.observed,
                    home=None,
                    now=datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC),
                    log=lambda _line: None,
                    users_checkout=True,
                )
            )
            observations.resume()
        return observations

    def observations_text(self) -> str:
        """The branch's observations file as the drive's calls so far leave it."""
        self._observations().release()
        path = self.root / "state/improvement_observations" / f"{_BRANCH}.md"
        return path.read_text(encoding="utf-8")

    def call(self, *, abandon: bool = False) -> RunExit | tuple[PendingAgent, ...]:
        self.lines.clear()
        self.drive = TerminalDrive(self.root, "state", _BRANCH, narrate=self.lines.append)
        if abandon:
            self.drive.abandon()
        return asyncio.run(self._call())

    async def _call(self) -> RunExit | tuple[PendingAgent, ...]:
        drive = self.drive
        limits = drive.limits(
            replace(planning_limits(), max_concurrent_dispatches=self._concurrent)
        )
        observations = self._observations()
        self.sessions = TerminalSessions(
            drive=drive,
            log_path=self.log,
            formatter="no-such-formatter",
            observations=observations,
            narrate=drive.narrate,
            backoff_seconds=limits.backoff_seconds,
            undelivered_limit=3,
            run_reports=self._reports,
            returns=self.returns,
        )
        self.sink = _Sink(self.sessions)
        agents = ("drafter", "checker", "linter", "licenser", "sizer", "task-plan-writer")
        inner = TerminalExecutor(
            contracts={agent: AgentContract(agent, (), _SCHEMA) for agent in agents},
            prompt_builder=lambda d: f"Do {d.node} as {d.agent}.\n",
            usage_sink=self.sink,
            cwd=self.root,
            drive=drive,
        )
        signals = drive.signals(FileRunSignals(self.root, "state"))
        self.suite.bind(drive, signals)
        run = continue_run if drive.resumes(self.graph.flow) else start_run
        try:
            return await run(
                open_walker(self.root, _BRANCH, self.graph),
                drive.wrap(_Announcing(inner, drive)),
                signals=signals,
                counter=drive.counter(FileDispatchCounter(self.root, "state")),
                sink=self.sessions,
                limits=limits,
                failure_outcome="error",
                undelivered_limit=3,
                hooks=self.notes,
                functions=self.suite,
            )
        except AgentsNeeded:
            drive.hold(self.graph.flow, {"entry": "one"}, checklist="c1")
            drive.note_started(observations)
            return drive.pending()

    def record(self) -> dict[str, object]:
        document = json.loads((self.root / _RECORD).read_bytes())
        assert isinstance(document, dict)
        return document

    def counted(self) -> str:
        return (self.root / "state/.dispatch_counter").read_text(encoding="utf-8")

    def next_node(self) -> str:
        step = open_walker(self.root, _BRANCH, self.graph).current()
        assert isinstance(step, Dispatch)
        return step.node


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def test_an_answered_agent_moves_the_walk_on(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    assert run.call() == (_DRAFT,)
    assert run.notes.taken == []
    run.outcome("draft", "done")
    assert run.call() == (_CHECK,)
    assert run.notes.taken == [("draft", "done", None)]
    run.outcome("check", "done")
    assert isinstance(run.call(), End)
    assert run.notes.taken == [("draft", "done", None), ("check", "done", None)]


def test_a_return_is_one_usage_whose_stream_carries_the_reply(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    assert run.sink.usages == []
    run.outcome("draft", "done")
    run.call()
    [usage] = run.sink.usages
    assert (usage.node, usage.agent) == ("draft", "drafter")
    assert usage.stream.count("\n") == 1
    assert json.loads(usage.stream) == {
        "type": "result",
        "result": 'Done.\n\n```json\n{"outcome": "done"}\n```\n',
    }
    assert reply_text(usage.stream) == 'Done.\n\n```json\n{"outcome": "done"}\n```\n'
    assert (usage.session_id, usage.total_cost_usd) == (None, None)
    assert (usage.cache_creation_input_tokens, usage.cache_read_input_tokens) == (None, None)
    assert run.sessions.return_document("draft") == {"outcome": "done"}
    assert not (run.root / _RETURNS / "draft.md").exists()


def test_two_unreadable_returns_then_a_good_one_succeed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    assert run.call() == (_DRAFT,)
    for _ in range(2):
        run.answer("draft", _UNREADABLE)
        assert run.call() == (_DRAFT,)
    assert run.notes.taken == []
    run.outcome("draft", "done")
    assert run.call() == (_CHECK,)
    assert run.notes.taken == [("draft", "done", None)]
    assert run.sessions.exhausted_attempts("draft") is None


def test_a_third_unreadable_return_is_the_nodes_error(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    assert run.call() == (_DRAFT,)
    for _ in range(2):
        run.answer("draft", _UNREADABLE)
        assert run.call() == (_DRAFT,)
    run.answer("draft", _UNREADABLE)
    assert isinstance(run.call(), Stop)
    assert run.notes.taken == [
        (
            "draft",
            "error",
            "all 3 attempts failed for an infrastructure reason\n"
            f"attempt 1 of 3: {_NO_BLOCK}\n"
            f"attempt 2 of 3: {_NO_BLOCK}\n"
            f"attempt 3 of 3: {_NO_BLOCK}",
        )
    ]
    assert run.sessions.exhausted_attempts("draft") == (
        3,
        (
            f"attempt 1 of 3 (#1): {_NO_BLOCK}",
            f"attempt 2 of 3 (#2): {_NO_BLOCK}",
            f"attempt 3 of 3 (#3): {_NO_BLOCK}",
        ),
    )


def test_three_overloads_halt_the_run(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    assert run.call() == (_DRAFT,)
    for _ in range(2):
        run.answer("draft", _OVERLOADED)
        assert run.call() == (_DRAFT,)
        assert "draft (drafter): undelivered, trying again: API error: " + _OVERLOADED in run.lines
    run.answer("draft", _OVERLOADED)
    assert run.call() == Halt("undelivered", "3 consecutive sets had an undelivered result")
    assert run.lines == ["drafter answered"]
    assert run.notes.taken == []


def test_an_overload_uses_up_no_attempt(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    for text in (_UNREADABLE, _OVERLOADED, _UNREADABLE):
        run.answer("draft", text)
        assert run.call() == (_DRAFT,)
    assert "draft (drafter): attempt 2 of 3 failed, trying again: " + _NO_BLOCK in run.lines
    run.outcome("draft", "done")
    assert run.call() == (_CHECK,)


@pytest.mark.parametrize(("name", "reason"), [("STOP", "stop"), ("PAUSE", "pause")])
def test_a_stop_or_pause_waits_for_the_answer_of_an_agent_already_out(
    tmp_path: Path, name: str, reason: str
) -> None:
    run = _Run(tmp_path, _steps())
    assert run.call() == (_DRAFT,)
    run.write(f"state/{name}", "")
    run.outcome("draft", "done")
    halt = run.call()
    assert isinstance(halt, Halt)
    assert halt.reason == reason
    assert run.notes.taken == [("draft", "done", None)]
    assert run.next_node() == "check"
    assert run.drive.pending() == ()


def test_a_stop_is_honoured_before_a_failed_agent_goes_out_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    run.write("state/STOP", "")
    run.answer("draft", _UNREADABLE)
    assert run.call() == Halt("stop", "stop requested before a set of 1")
    assert run.drive.pending() == ()


def test_a_stop_is_honoured_before_the_first_agent(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.write("state/STOP", "")
    assert run.call() == Halt("stop", "stop requested before a set of 1")
    assert not (run.root / _RECORD).exists()


def test_a_node_asked_for_again_by_the_next_step_starts_with_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    run.answer("draft", _UNREADABLE)
    run.call()
    run.outcome("draft", "more")
    assert run.call() == (_DRAFT,)
    assert run.notes.taken == [("draft", "more", None)]
    assert run.record()["handed_out"] == [
        {"node": "draft", "agent": "drafter", "results": [], "waiting": True}
    ]
    run.outcome("draft", "done")
    assert run.call() == (_CHECK,)
    assert run.notes.taken == [("draft", "more", None), ("draft", "done", None)]


def test_the_counter_rises_by_one_per_hand_out(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    assert run.counted() == "1\n"
    run.answer("draft", _UNREADABLE)
    run.call()
    assert run.counted() == "2\n"
    run.outcome("draft", "done")
    run.call()
    assert run.counted() == "3\n"
    run.outcome("check", "done")
    assert isinstance(run.call(), End)
    assert run.counted() == "3\n"


def test_a_round_goes_out_whole_and_only_its_bad_gate_goes_out_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, _round())
    assert run.call() == (_LINT, _LICENSE, _SIZE)
    assert run.counted() == "3\n"
    run.outcome("lint", "accepted")
    run.answer("license", _UNREADABLE)
    run.outcome("size", "accepted")
    assert run.call() == (_LICENSE,)
    assert run.counted() == "4\n"
    assert run.notes.taken == []
    assert [
        (item["node"], len(item["results"]), item["waiting"])
        for item in json.loads((run.root / _RECORD).read_bytes())["handed_out"]
    ] == [("lint", 1, False), ("license", 1, True), ("size", 1, False)]
    run.outcome("license", "accepted")
    assert isinstance(run.call(), End)
    assert sorted(run.notes.taken) == [
        ("license", "accepted", None),
        ("lint", "accepted", None),
        ("size", "accepted", None),
    ]
    assert run.counted() == "4\n"


def test_a_gate_that_waited_for_a_slot_joins_its_siblings_step(tmp_path: Path) -> None:
    run = _Run(tmp_path, _round(), concurrent=2)
    assert run.call() == (_LINT, _LICENSE)
    run.outcome("lint", "accepted")
    run.outcome("license", "accepted")
    assert run.call() == (_SIZE,)
    run.outcome("size", "accepted")
    assert isinstance(run.call(), End)
    assert len(run.notes.taken) == 3
    assert run.counted() == "3\n"


def test_a_line_already_said_is_not_repeated(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    assert run.lines == ["asking drafter"]
    run.answer("draft", _UNREADABLE)
    run.call()
    assert run.lines == [
        "drafter answered",
        f"draft (drafter): attempt 1 of 3 failed, trying again: {_NO_BLOCK}",
        "asking drafter",
    ]
    run.outcome("draft", "done")
    run.call()
    assert run.lines == ["drafter answered", "asking checker"]


def test_the_sessions_write_no_file(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    run.answer("draft", _UNREADABLE)
    run.call()
    run.outcome("draft", "done")
    run.call()
    run.sessions.close()
    assert not run.log.parent.exists()


def test_the_row_state_and_the_place_come_back_until_the_step_is_over(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    assert run.drive.row_state() == {}
    record = run.record()
    assert (record["flow"], record["row_state"], record["checklist"]) == (
        "steps",
        {"entry": "one"},
        "c1",
    )
    resumed = TerminalDrive(run.root, "state", _BRANCH, narrate=run.lines.append)
    assert resumed.resumes("steps") is True
    assert resumed.resumes("round") is False
    assert resumed.row_state() == {"entry": "one"}
    run.outcome("draft", "done")
    run.call()
    assert run.drive.resumes("steps") is False
    assert run.record()["step"] != record["step"]


def test_a_return_left_from_an_earlier_run_is_not_taken(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.outcome("draft", "done")
    assert run.call() == (_DRAFT,)
    assert not (run.root / _RETURNS / "draft.md").exists()


def test_the_record_names_what_was_uncommitted_at_each_hand_out(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.write("notes.md", "edited\n")
    run.write("draft one.md", "untracked\n")
    run.call()
    assert run.record()["users_paths"] == ["draft one.md", "notes.md"]
    run.write("third.md", "untracked\n")
    run.outcome("draft", "done")
    run.call()
    assert run.record()["users_paths"] == ["draft one.md", "notes.md", "third.md"]


def test_a_clean_tree_names_no_path(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    assert run.record()["users_paths"] == []


def test_a_return_is_reported_once_however_often_it_is_replayed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _reporting_round(), reports=True)
    assert run.call() == (_PLAN, _LINT)
    assert not (run.root / _REPORTS).exists()
    run.answer("plan", return_block({"outcome": "returned", "corpus_staleness": ["stale-rule: a"]}))
    expected = {
        "reports": {"task-plan-writer": {"returns": 1, "corpus_staleness": ["stale-rule: a"]}}
    }
    for _ in range(2):
        run.answer("lint", _UNREADABLE)
        assert run.call() == (_LINT,)
        assert json.loads((run.root / _REPORTS).read_bytes()) == expected
    run.outcome("lint", "accepted")
    assert isinstance(run.call(), End)
    assert json.loads((run.root / _REPORTS).read_bytes()) == expected


def test_a_gates_return_adds_no_report(tmp_path: Path) -> None:
    run = _Run(tmp_path, _round(), reports=True)
    run.call()
    for gate in ("lint", "license", "size"):
        run.outcome(gate, "accepted")
    assert isinstance(run.call(), End)
    assert not (run.root / _REPORTS).exists()


def test_with_no_target_a_writers_return_writes_no_record(tmp_path: Path) -> None:
    run = _Run(tmp_path, _reporting_round())
    run.call()
    run.outcome("plan", "returned")
    run.outcome("lint", "accepted")
    assert isinstance(run.call(), End)
    assert not (run.root / _REPORTS).exists()


def _entry(category: str, problem: str, evidence: str, cost: str) -> str:
    return (
        f"## {problem}\n- **category:** {category}\n- **evidence:** {evidence}\n"
        f"- **cost this run:** {cost}\n\n"
    )


def _table(*rows: str) -> str:
    return _entry(
        "flow-efficiency",
        "Agent sessions of this drive",
        "seq node agent attempt result duration cost: " + "; ".join(rows),
        f"{len(rows)} agent session(s)",
    )


def _tried_again(number: int, attempt: int) -> str:
    return _entry(
        "flow-efficiency",
        "An agent session failed for an infrastructure reason and was re-dispatched",
        f"#{number} draft (drafter): attempt {attempt} of 3: {_NO_BLOCK}",
        "one re-dispatch of draft",
    )


def _undelivered(sets: int) -> str:
    return _entry(
        "flow-efficiency",
        "An undelivered dispatch was re-dispatched",
        f"nodes: draft; consecutive undelivered sets: {sets}; reason: API error: {_OVERLOADED}",
        "one re-dispatch per node",
    )


def test_a_hand_out_and_its_return_in_two_calls_are_one_ended_row(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps(), observed=True)
    run.call()
    assert run.observations_text() == _HEADING + _table("1 draft drafter running") + _LABEL
    run.outcome("draft", "done")
    run.call()
    run.outcome("check", "done")
    assert isinstance(run.call(), End)
    rows = ("1 draft drafter 1/3 done - -", "2 check checker 1/3 done - -")
    assert run.observations_text() == _HEADING + _table(*rows) + _LABEL


def test_each_failed_attempt_has_its_own_row_and_entry(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps(), observed=True)
    run.call()
    for _ in range(2):
        run.answer("draft", _UNREADABLE)
        run.call()
    run.outcome("draft", "done")
    assert run.call() == (_CHECK,)
    rows = (
        "1 draft drafter 1/3 failed - -",
        "2 draft drafter 2/3 failed - -",
        "3 draft drafter 3/3 done - -",
        "4 check checker running",
    )
    assert run.observations_text() == (
        _HEADING + _table(*rows) + _tried_again(1, 1) + _tried_again(2, 2) + _LABEL
    )


def test_a_last_failed_attempt_is_one_silent_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps(), observed=True)
    run.call()
    for _ in range(2):
        run.answer("draft", _UNREADABLE)
        run.call()
    run.answer("draft", _UNREADABLE)
    assert isinstance(run.call(), Stop)
    rows = (
        "1 draft drafter 1/3 failed - -",
        "2 draft drafter 2/3 failed - -",
        "3 draft drafter 3/3 failed - -",
    )
    ended = _entry(
        "silent-failure",
        "An agent session ended in error",
        f"#3 draft (drafter): {_NO_BLOCK}",
        "one dispatch recorded as error",
    )
    assert run.observations_text() == (
        _HEADING + _table(*rows) + _tried_again(1, 1) + _tried_again(2, 2) + ended + _LABEL
    )


def test_each_undelivered_set_below_the_limit_is_one_entry(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps(), observed=True)
    run.call()
    for _ in range(2):
        run.answer("draft", _OVERLOADED)
        run.call()
    run.answer("draft", _OVERLOADED)
    assert isinstance(run.call(), Halt)
    rows = (
        "1 draft drafter 1/3 failed - -",
        "2 draft drafter 1/3 failed - -",
        "3 draft drafter 1/3 failed - -",
    )
    assert run.observations_text() == (
        _HEADING + _table(*rows) + _undelivered(1) + _undelivered(2) + _LABEL
    )


def test_a_replayed_return_adds_no_row_and_no_entry(tmp_path: Path) -> None:
    run = _Run(tmp_path, _reporting_round(), observed=True)
    run.call()
    run.answer("plan", return_block({"outcome": "returned", "corpus_staleness": ["stale-rule: a"]}))
    for _ in range(2):
        run.answer("lint", _UNREADABLE)
        assert run.call() == (_LINT,)
    run.outcome("lint", "accepted")
    assert isinstance(run.call(), End)
    text = run.observations_text()
    rows = (
        "1 plan task-plan-writer 1/3 returned - -",
        "2 lint linter 1/3 failed - -",
        "3 lint linter 2/3 failed - -",
        "4 lint linter 3/3 accepted - -",
    )
    stale = _entry(
        "tooling-gap",
        "The plan writer reported stale or missing conventions documents",
        "stale-rule: a",
        "1 reported item(s)",
    )
    assert _table(*rows) in text
    assert stale in text
    # The table, the stale item and the linter's two failures.
    assert text.count("\n## ") == 4


def test_agents_out_after_a_counter_reset_end_their_own_rows(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps(), observed=True)
    run.call()
    run.outcome("draft", "done")
    run.call()
    run.outcome("check", "done")
    assert isinstance(run.call(), End)
    earlier = ("1 draft drafter 1/3 done - -", "2 check checker 1/3 done - -")

    FileDispatchCounter(run.root, "state").reset()
    run.graph = _reporting_round()
    assert run.call(abandon=True) == (_PLAN, _LINT)
    assert run.counted() == "2\n"
    out = ("3 plan task-plan-writer running", "4 lint linter running")
    assert run.observations_text() == _HEADING + _table(*earlier, *out) + _LABEL

    run.outcome("plan", "returned")
    assert run.call() == (_LINT,)
    out = ("3 plan task-plan-writer 1/3 returned - -", "4 lint linter running")
    assert run.observations_text() == _HEADING + _table(*earlier, *out) + _LABEL

    run.outcome("lint", "accepted")
    assert isinstance(run.call(), End)
    out = ("3 plan task-plan-writer 1/3 returned - -", "4 lint linter 1/3 accepted - -")
    assert run.observations_text() == _HEADING + _table(*earlier, *out) + _LABEL


def test_a_return_whose_row_was_lost_still_gets_one(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps(), observed=True)
    run.call()
    run.observed.unlink()
    run.outcome("draft", "done")
    run.call()
    rows = ("1 draft drafter 1/3 done - -", "2 check checker running")
    assert run.observations_text() == _HEADING + _table(*rows) + _LABEL


def test_an_earlier_calls_returns_are_answered_beside_this_calls(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    assert run.sessions.return_documents() == {}
    run.returns = {"check": {"outcome": "more"}}
    run.outcome("draft", "done")
    run.call()
    assert run.sessions.return_document("check") == {"outcome": "more"}
    assert run.sessions.return_documents() == {
        "check": {"outcome": "more"},
        "draft": {"outcome": "done"},
    }
    assert run.returns == {"check": {"outcome": "more"}}


def test_the_used_answers_are_kept_once_each_in_first_seen_order(tmp_path: Path) -> None:
    drive = TerminalDrive(tmp_path, "state", _BRANCH, narrate=print)
    assert drive.consumed() == ()
    drive.note_consumed([3, 1])
    drive.note_consumed([1, 2, 3])
    assert drive.consumed() == (3, 1, 2)
    drive.abandon()
    assert drive.consumed() == (3, 1, 2)


def test_an_abandoned_step_leaves_nothing_to_the_next_one(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    run.answer("draft", _UNREADABLE)
    assert run.call() == (_DRAFT,)
    assert run.counted() == "2\n"
    assert run.call(abandon=True) == (_DRAFT,)
    assert run.record()["handed_out"] == [
        {"node": "draft", "agent": "drafter", "results": [], "waiting": True}
    ]
    assert run.counted() == "3\n"


def test_abandoning_a_step_touches_no_file(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    assert run.call() == (_DRAFT,)
    run.outcome("draft", "done")
    record = (run.root / _RECORD).read_bytes()
    assert run.drive.pending() == (_DRAFT,)
    run.drive.abandon()
    assert run.drive.pending() == ()
    resumed = TerminalDrive(run.root, "state", _BRANCH, narrate=run.lines.append)
    assert resumed.resumes("steps") is True
    resumed.abandon()
    assert resumed.resumes("steps") is False
    assert (run.root / _RECORD).read_bytes() == record
    assert (run.root / _RETURNS / "draft.md").is_file()


def _wait(run: _Run) -> None:
    """The first agent's answer is taken, and the next step waits."""
    assert run.call() == (_DRAFT,)
    run.outcome("draft", "done")
    with pytest.raises(WaitNeeded) as raised:
        run.call()
    assert str(raised.value) == "round 1 is still running"


def test_a_wait_hands_no_agent_out_and_the_next_call_goes_on_at_its_step(tmp_path: Path) -> None:
    run = _Run(tmp_path, _waiting())
    _wait(run)
    first = run.record()
    assert (first["flow"], first["handed_out"], first["row_state"], first["checklist"]) == (
        "waiting",
        [],
        {"wait": "round 1"},
        None,
    )
    assert run.drive.pending() == ()
    with pytest.raises(WaitNeeded):
        run.call()
    assert run.drive.row_state() == {"wait": "round 1"}
    assert run.record()["handed_out"] == []
    assert run.record()["step"] != first["step"]
    run.suite.running = False
    assert run.call() == (_CHECK,)
    assert run.notes.taken == [("draft", "done", None)]
    run.outcome("check", "done")
    assert isinstance(run.call(), End)
    assert run.notes.taken == [("draft", "done", None), ("check", "done", None)]


def test_a_wait_is_no_dispatch(tmp_path: Path) -> None:
    run = _Run(tmp_path, _waiting())
    _wait(run)
    assert run.counted() == "1\n"
    with pytest.raises(WaitNeeded):
        run.call()
    assert run.counted() == "1\n"
    run.suite.running = False
    assert run.call() == (_CHECK,)
    assert run.counted() == "2\n"


@pytest.mark.parametrize(
    ("name", "after", "reason"),
    [("STOP", (True, False), "stop"), ("PAUSE", (False, True), "pause")],
)
def test_a_stop_or_pause_is_unseen_until_the_wait_is_taken(
    tmp_path: Path, name: str, after: tuple[bool, bool], reason: str
) -> None:
    run = _Run(tmp_path, _waiting())
    _wait(run)
    run.write(f"state/{name}", "")
    run.suite.running = False
    run.suite.seen.clear()
    halt = run.call()
    assert run.suite.seen == [(False, False), after]
    assert isinstance(halt, Halt)
    assert halt.reason == reason
    assert run.next_node() == "check"


def test_a_drive_over_a_wait_resumes_its_flow_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, _waiting())
    _wait(run)
    resumed = TerminalDrive(run.root, "state", _BRANCH, narrate=run.lines.append)
    assert resumed.resumes("waiting") is True
    assert resumed.resumes("steps") is False
    resumed.wait_taken()
    assert resumed.resumes("waiting") is False


def test_a_settled_agents_result_does_not_come_back_with_a_wait(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    run.outcome("draft", "done")
    run.call()
    run.outcome("check", "done")
    # No set follows the last agent, so the drive still holds its settled result.
    assert isinstance(run.call(), End)
    run.drive.hold_wait("steps", {})
    assert run.record()["handed_out"] == []


def test_taking_a_wait_that_is_not_owed_keeps_the_agents_out(tmp_path: Path) -> None:
    run = _Run(tmp_path, _steps())
    run.call()
    run.drive.wait_taken()
    assert run.drive.pending() == (_DRAFT,)
    resumed = TerminalDrive(run.root, "state", _BRANCH, narrate=run.lines.append)
    resumed.wait_taken()
    assert resumed.resumes("steps") is True


@pytest.mark.parametrize(
    ("heartbeat", "registered"),
    [(lambda dispatch: f"[Task 3] → {dispatch.agent}", "[Task 3] → drafter"), (None, "")],
    ids=["given", "not-given"],
)
def test_an_agent_carries_the_heartbeat_its_row_gives(
    tmp_path: Path, heartbeat: Callable[[Dispatch], str] | None, registered: str
) -> None:
    drive = TerminalDrive(tmp_path, "state", _BRANCH, narrate=print)

    class _NoUsage:
        def record(self, usage: SessionUsage) -> None:
            pytest.fail("no return was taken")

    executor = TerminalExecutor(
        contracts={"drafter": AgentContract("drafter", (), _SCHEMA)},
        prompt_builder=lambda dispatch: "Do it.",
        usage_sink=_NoUsage(),
        cwd=tmp_path,
        drive=drive,
        heartbeat=heartbeat,
    )
    with pytest.raises(AgentsNeeded):
        asyncio.run(executor.run(Dispatch("draft", "drafter", None, {}, None, None, (), ())))
    assert [agent.heartbeat for agent in drive.pending()] == [registered]


@pytest.mark.parametrize(
    ("agents", "prompt", "error", "message"),
    [
        ((), "Do it.", LookupError, "draft: no agent contract for 'drafter'"),
        (
            ("drafter",),
            " \n",
            ValueError,
            "draft: the agent prompt builder returned no agent prompt",
        ),
    ],
    ids=["no-contract", "blank-prompt"],
)
def test_a_dispatch_that_cannot_go_out_is_refused(
    tmp_path: Path, agents: tuple[str, ...], prompt: str, error: type[Exception], message: str
) -> None:
    drive = TerminalDrive(tmp_path, "state", _BRANCH, narrate=print)
    usages: list[SessionUsage] = []

    class _Usages:
        def record(self, usage: SessionUsage) -> None:
            usages.append(usage)

    executor = drive.wrap(
        TerminalExecutor(
            contracts={agent: AgentContract(agent, (), _SCHEMA) for agent in agents},
            prompt_builder=lambda dispatch: prompt,
            usage_sink=_Usages(),
            cwd=tmp_path,
            drive=drive,
        )
    )
    dispatch = Dispatch("draft", "drafter", None, {}, None, None, (), ())
    with pytest.raises(error) as raised:
        asyncio.run(executor.run(dispatch))
    assert str(raised.value.args[0]) == message
    assert drive.pending() == ()
    assert usages == []
