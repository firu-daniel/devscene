"""The rule this file exists to enforce: `NodeSessions` writes each usage record's stream to
`<log stem>.planning/<seq>-<node>.stream.jsonl` and appends it to `<log stem>.stream.jsonl`,
appends one compact `{"session_id","seq","node"}` manifest line with `seq` a string, pipes the
stream through the formatter into the log; numbers past the `<n>-*.stream.jsonl` files already
there; pairs a `Launch` with a pending usage of its node carrying an equal `result`, or, for a
`Launch` whose result is `Failed("infra", …)`, with one carrying a `Completed`; gives a
timeout `Launch` with no usage a `-` row and no exception; keeps each node's last `Launch` result;
keeps a node's attempt log only when its last attempt also failed for an infrastructure reason;
adds each per-session observation category once for its case; reports an opened session to
`session_started` and its row to `session_ended`, a timed-out one's under its opened seq;
passes a session's refused calls to `count_refused` and a completed plan writer's
`corpus_staleness` to `report_stale`; with a `RunReportsTarget`, adds a completed
`task-plan-writer` or `branch-reviewer` `returned`, or `skeptic-reviewer` `PASS` or `FAIL`, return's
`corpus_staleness` — `[]` when absent — to the run reports record, records no other return, and
narrates an unreadable record instead of raising; keeps that record's digest noted while the run
alone has written it, and drops it once a report is added over a user's edit; and observes and
narrates an undelivered `Launch` with its
`undelivered_strikes + 1` count, except the one reaching the limit; and, as a stream
sink, writes a live session's node file and formatted log lines before the session ends,
passing the formatter whole lines only when chunks of two streams interleave; and,
as a call sink, keeps a function node's `CallRun` result and attempt log as a `Launch`'s, writing
no file, row, observation or narration line.

Every log path is under `tmp_path`; the formatter is `cat` or `true` on `PATH`; `Observations` is
a recording stand-in; the live session is `fake_claude`, held open by a `wait_for` step. Every
expected value is a literal written from the task plan's contract, never taken from the code under
test.

Deliberately not covered:
- What the driver does with a `Failed` or a row: the driver's suites.
- Reading the manifest through `run-analytics.sh`: that script's own suite.
"""

import asyncio
import hashlib
import json
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    CallRun,
    CallSink,
    Completed,
    Dispatch,
    Failed,
    Launch,
    LaunchSink,
    NodeResult,
)

from devscene_flow_host.host.claude_executor import (
    ClaudeExecutor,
    SessionUsage,
    StreamSink,
    UsageSink,
)
from devscene_flow_host.host.closing_files import ClosingFilesRecord, closing_files_path
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.plugin_contracts import AgentContract
from fake_claude import plant
from round_fixtures import commit, init_repo
from session_events import init_event, result_event, return_block

_TOOLS = ("Read", "Write")
_CONTRACT = AgentContract(
    agent="reviewer",
    tools=_TOOLS,
    return_schema={
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "properties": {"outcome": {"const": "PASS"}},
        "required": ["outcome"],
        "additionalProperties": False,
    },
)
_MAX_POLLS = 2000


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []
        self.refused: list[tuple[str, int]] = []
        self.stale: list[list[str]] = []
        self.started: list[tuple[int, str, str]] = []
        self.ended: list[tuple[int | None, str]] = []

    def session_started(self, seq: int, node: str, agent: str) -> None:
        self.started.append((seq, node, agent))

    def session_ended(self, seq: int | None, row: str) -> None:
        self.ended.append((seq, row))

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))

    def count_refused(self, agent: str, calls: int) -> None:
        self.refused.append((agent, calls))

    def report_stale(self, items: Iterable[str]) -> None:
        self.stale.append(list(items))


def _usage(
    node: str,
    result: NodeResult,
    *,
    session_id: str | None = "s",
    stream: str = "",
    stderr_tail: str = "",
    denials: int = 0,
    cost: float | None = 0.5,
    return_document: dict[str, object] | None = None,
) -> SessionUsage:
    return SessionUsage(
        node=node,
        agent=f"{node}-agent",
        agent_prompt="",
        session_id=session_id,
        started_at=datetime(2026, 11, 27, tzinfo=UTC),
        duration_seconds=12.4,
        stalled=False,
        total_cost_usd=cost,
        cache_creation_input_tokens=None,
        cache_read_input_tokens=None,
        model_usage={},
        permission_denials=denials,
        withheld_tools=(),
        stream=stream,
        stderr_tail=stderr_tail,
        returncode=0,
        return_document=return_document,
        result=result,
    )


def _sessions(
    tmp_path: Path,
    formatter: str = "true",
    *,
    backoff_seconds: float = 0,
    run_reports: RunReportsTarget | None = None,
) -> tuple[NodeSessions, _RecordingObservations, list[str]]:
    observations = _RecordingObservations()
    narrated: list[str] = []
    sessions = NodeSessions(
        log_path=tmp_path / "run.log",
        formatter=formatter,
        observations=observations,
        narrate=narrated.append,
        backoff_seconds=backoff_seconds,
        undelivered_limit=3,
        run_reports=run_reports,
    )
    return sessions, observations, narrated


_RECORD: Final = "state/run_summaries/feat_x_reports.json"


def _reporting(tmp_path: Path) -> tuple[NodeSessions, _RecordingObservations, list[str]]:
    target = RunReportsTarget(repo_root=tmp_path, state_dir="state", branch="feat_x", needles=())
    return _sessions(tmp_path, run_reports=target)


def _returned(
    sessions: NodeSessions, agent: str, result: NodeResult, document: dict[str, object] | None
) -> None:
    sessions.record(_usage("node", result, return_document=document))
    sessions.record(Launch(1, "node", agent, 1, 3, result))


def _record(tmp_path: Path) -> object:
    return json.loads((tmp_path / _RECORD).read_text(encoding="utf-8"))


def test_it_answers_both_sink_protocols(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path)
    usage_sink: UsageSink = sessions
    launch_sink: LaunchSink = sessions
    stream_sink: StreamSink = sessions
    assert usage_sink is sessions
    assert launch_sink is sessions
    assert stream_sink is sessions


def test_a_live_session_reaches_the_node_file_and_the_log_before_it_ends(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path, formatter="cat")
    release = tmp_path / "release"
    init_line = init_event(_TOOLS)
    result_line = result_event(return_block({"outcome": "PASS"}))
    command = plant(
        tmp_path,
        {
            "steps": [
                {"stdout": init_line},
                {"wait_for": str(release)},
                {"stdout": result_line},
            ]
        },
    )
    executor = ClaudeExecutor(
        command=command,
        plugin_dir=tmp_path / "plugin",
        plugin_name="devscene",
        cwd=tmp_path,
        contracts={"reviewer": _CONTRACT},
        inactivity_limit_seconds=30.0,
        usage_sink=sessions,
        stream_sink=sessions,
        agent_prompt_builder=lambda dispatch: f"{dispatch.node}: review the plan.",
        kill_grace_seconds=2.0,
    )
    dispatch = Dispatch(
        node="plan_review",
        agent="reviewer",
        prompt_variant=None,
        counters={},
        round_number=None,
        converging=None,
        closed_round=(),
        passed=(),
    )
    log = tmp_path / "run.log"
    node_file = tmp_path / "run.planning" / "1-plan_review.stream.jsonl"

    def text(path: Path) -> str:
        return path.read_text(encoding="utf-8") if path.exists() else ""

    async def drive() -> NodeResult:
        task = asyncio.create_task(executor.run(dispatch))
        for _ in range(_MAX_POLLS):
            if init_line in text(log):
                break
            await asyncio.sleep(0.01)
        else:
            raise AssertionError("the init line never reached the log while the session ran")
        assert not task.done()
        assert result_line not in text(log)
        assert result_line not in text(node_file)
        assert init_line in text(node_file)
        release.write_text("", encoding="utf-8")
        return await task

    try:
        result = asyncio.run(drive())
    finally:
        sessions.close()
    assert result == Completed("PASS")
    assert text(log) == f"{init_line}\n{result_line}\n"
    assert text(tmp_path / "run.stream.jsonl") == f"{init_line}\n{result_line}\n"
    assert text(node_file) == f"{init_line}\n{result_line}\n"


def test_partial_chunks_of_two_live_streams_reach_the_log_as_whole_lines(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path, formatter="cat")
    a = sessions.open("plan_writer", "plan_writer-agent")
    b = sessions.open("plan_review", "plan_review-agent")
    a.write(b'{"a":')
    b.write(b'{"b":')
    a.write(b"1}\n")
    b.write(b"2}\n")
    a.close()
    b.close()
    sessions.close()
    planning = tmp_path / "run.planning"
    assert (tmp_path / "run.log").read_text(encoding="utf-8") == '{"a":1}\n{"b":2}\n'
    assert (planning / "1-plan_writer.stream.jsonl").read_bytes() == b'{"a":1}\n'
    assert (planning / "2-plan_review.stream.jsonl").read_bytes() == b'{"b":2}\n'


def test_two_sessions_write_their_streams_the_run_stream_and_the_manifest(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("done"), session_id="a1", stream="w\n"))
    sessions.record(_usage("plan_review", Completed("approved"), session_id="b2", stream="r\n"))
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, Completed("done")))
    sessions.record(Launch(2, "plan_review", "plan_review-agent", 1, 3, Completed("approved")))

    planning = tmp_path / "run.planning"
    assert (planning / "1-plan_writer.stream.jsonl").read_text(encoding="utf-8") == "w\n"
    assert (planning / "2-plan_review.stream.jsonl").read_text(encoding="utf-8") == "r\n"
    assert (tmp_path / "run.stream.jsonl").read_text(encoding="utf-8") == "w\nr\n"
    assert (planning / "node-sessions.jsonl").read_text(encoding="utf-8") == (
        '{"session_id":"a1","seq":"1","node":"plan_writer"}\n'
        '{"session_id":"b2","seq":"2","node":"plan_review"}\n'
    )
    assert [row for _, row in observations.ended] == [
        "1 plan_writer plan_writer-agent 1/3 done 12s 0.5",
        "2 plan_review plan_review-agent 1/3 approved 12s 0.5",
    ]


def test_a_session_without_an_id_writes_no_manifest_line(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("done"), session_id=None, stream="w\n"))
    assert not (tmp_path / "run.planning" / "node-sessions.jsonl").exists()


def test_a_second_drive_numbers_past_the_files_already_there(tmp_path: Path) -> None:
    planning = tmp_path / "run.planning"
    planning.mkdir()
    (planning / "3-x.stream.jsonl").write_text("", encoding="utf-8")
    sessions, _, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("done"), stream="w\n"))
    assert (planning / "4-plan_writer.stream.jsonl").read_text(encoding="utf-8") == "w\n"


def test_a_cat_formatter_puts_the_stream_and_the_stderr_tail_into_the_log(tmp_path: Path) -> None:
    (tmp_path / "run.log").write_text("before\n", encoding="utf-8")
    sessions, _, _ = _sessions(tmp_path, formatter="cat")
    sessions.record(_usage("plan_writer", Completed("done"), stream="w\n", stderr_tail="oops"))
    assert (tmp_path / "run.log").read_text(encoding="utf-8") == "before\nw\noops\n"


def test_a_formatter_that_cannot_start_is_narrated(tmp_path: Path) -> None:
    missing = str(tmp_path / "no-such-formatter")
    sessions, _, narrated = _sessions(tmp_path, formatter=missing)
    sessions.record(_usage("plan_writer", Completed("done"), stream="w\n"))
    assert len(narrated) == 1
    assert narrated[0].startswith(f"the formatter '{missing}' could not run: ")


def test_a_timeout_launch_without_usage_gives_its_row_and_no_exception(tmp_path: Path) -> None:
    sessions, observations, narrated = _sessions(tmp_path)
    timeout = Failed("infra", "timed out: no result within 5s")
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, timeout))
    assert [row for _, row in observations.ended] == [
        "- plan_writer plan_writer-agent 1/3 failed - -"
    ]
    assert narrated == ["no usage record for plan_writer (total-run timeout)"]


def test_an_opened_session_is_reported_started_and_ended_with_its_row(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    sessions.open("plan_writer", "plan_writer-agent")
    assert observations.started == [(1, "plan_writer", "plan_writer-agent")]
    sessions.record(_usage("plan_writer", Completed("done")))
    assert observations.ended == []
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, Completed("done")))
    row = "1 plan_writer plan_writer-agent 1/3 done 12s 0.5"
    assert observations.ended == [(1, row)]


def test_a_timed_out_session_is_ended_under_its_opened_seq(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    timeout = Failed("infra", "timed out: no result within 5s")
    sessions.open("plan_writer", "plan_writer-agent")
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, timeout))
    sessions.record(Launch(2, "plan_writer", "plan_writer-agent", 2, 3, timeout))
    assert observations.ended == [
        (1, "- plan_writer plan_writer-agent 1/3 failed - -"),
        (None, "- plan_writer plan_writer-agent 2/3 failed - -"),
    ]


def test_a_mismatched_result_is_not_paired(tmp_path: Path) -> None:
    sessions, observations, narrated = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("done")))
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, Completed("other")))
    assert [row for _, row in observations.ended] == [
        "- plan_writer plan_writer-agent 1/3 other - -"
    ]
    assert narrated == ["no usage record for plan_writer (total-run timeout)"]


def test_a_completed_usage_pairs_with_the_infra_failure_the_planning_executor_made(
    tmp_path: Path,
) -> None:
    sessions, observations, narrated = _sessions(tmp_path)
    sessions.record(_usage("plan_review", Completed("PASS")))
    refused = Failed("infra", "PASS carries no findings_file")
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, refused))
    assert [row for _, row in observations.ended] == [
        "1 plan_review plan_review-agent 1/3 failed 12s 0.5"
    ]
    assert narrated == []


def test_a_missing_cost_is_a_dash(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("done"), cost=None))
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, Completed("done")))
    assert [row for _, row in observations.ended] == [
        "1 plan_writer plan_writer-agent 1/3 done 12s -"
    ]


def test_the_last_return_document_is_kept_per_node(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("done"), return_document={"n": 1}))
    sessions.record(_usage("plan_writer", Completed("done"), return_document={"n": 2}))
    sessions.record(_usage("plan_writer", Completed("done")))
    assert sessions.return_document("plan_writer") == {"n": 2}
    assert sessions.return_document("plan_review") is None


def test_the_last_launch_result_is_kept_per_node(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path)
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, Failed("infra", "crash")))
    sessions.record(Launch(2, "plan_review", "plan_review-agent", 2, 3, Failed("agent", "no doc")))
    assert sessions.launch_result("plan_review") == Failed("agent", "no doc")
    assert sessions.launch_result("plan_writer") is None


def test_a_node_whose_every_attempt_failed_for_infra_keeps_its_attempt_log(
    tmp_path: Path,
) -> None:
    sessions, _, _ = _sessions(tmp_path)
    for attempt, reason in (
        (1, "launch failed"),
        (2, "PASS carries no findings_file"),
        (3, "stalled"),
    ):
        failed = Failed("infra", reason)
        sessions.record(_usage("plan_review", failed))
        sessions.record(Launch(attempt, "plan_review", "plan_review-agent", attempt, 3, failed))
    assert sessions.exhausted_attempts("plan_review") == (
        3,
        (
            "attempt 1 of 3 (#1): launch failed",
            "attempt 2 of 3 (#2): PASS carries no findings_file",
            "attempt 3 of 3 (#3): stalled",
        ),
    )


def test_a_node_that_recovers_after_an_infra_failure_keeps_no_attempt_log(
    tmp_path: Path,
) -> None:
    sessions, _, _ = _sessions(tmp_path)
    failed = Failed("infra", "launch failed")
    sessions.record(_usage("plan_review", failed))
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, failed))
    sessions.record(_usage("plan_review", Completed("PASS", "r.md")))
    sessions.record(Launch(2, "plan_review", "plan_review-agent", 2, 3, Completed("PASS", "r.md")))
    assert sessions.exhausted_attempts("plan_review") is None


def test_a_call_run_keeps_its_result_and_writes_no_line(tmp_path: Path) -> None:
    sessions, observations, narrated = _sessions(tmp_path)
    call_sink: CallSink = sessions
    failed = Failed("agent", "commit_plan_round at 'commit_round_fail' carries no closed round")
    call_sink.record_call(CallRun("commit_round_fail", "commit_plan_round", 1, 3, failed))
    sessions.close()
    assert sessions.launch_result("commit_round_fail") == failed
    assert sessions.exhausted_attempts("commit_round_fail") is None
    assert observations.ended == []
    assert observations.added == []
    assert narrated == []
    assert not (tmp_path / "run.log").exists()
    assert not (tmp_path / "run.stream.jsonl").exists()
    assert not (tmp_path / "run.planning").exists()


def test_a_call_whose_every_attempt_failed_for_infra_keeps_its_attempt_log(
    tmp_path: Path,
) -> None:
    sessions, _, _ = _sessions(tmp_path)
    for attempt in (1, 2):
        sessions.record_call(
            CallRun("flip_p2_no_ui", "flip_ledger", attempt, 2, Failed("infra", "disk full"))
        )
    assert sessions.exhausted_attempts("flip_p2_no_ui") == (
        2,
        ("attempt 1 of 2 (#-): disk full", "attempt 2 of 2 (#-): disk full"),
    )


def test_only_a_session_with_refused_calls_is_counted(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    failed = Failed("agent", "gave up")
    sessions.record(_usage("plan_writer", Completed("done"), denials=2))
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, Completed("done")))
    sessions.record(_usage("plan_review", Completed("PASS")))
    sessions.record(Launch(2, "plan_review", "plan_review-agent", 1, 3, Completed("PASS")))
    sessions.record(_usage("implement", failed, denials=1))
    sessions.record(Launch(3, "implement", "implement-agent", 1, 3, failed))
    assert observations.refused == [("plan_writer-agent", 2), ("implement-agent", 1)]
    assert [entry[1] for entry in observations.added] == ["An agent session ended in error"]


@pytest.mark.parametrize(
    ("document", "stale"),
    [
        (None, []),
        ({"outcome": "returned"}, []),
        ({"corpus_staleness": "stale-rule: a"}, []),
        ({"corpus_staleness": []}, [[]]),
        (
            {"corpus_staleness": ["stale-rule: a", 1, "undescribed-layer: b"]},
            [["stale-rule: a", "undescribed-layer: b"]],
        ),
    ],
)
def test_a_plan_writers_reported_staleness_is_passed_on(
    tmp_path: Path, document: dict[str, object] | None, stale: list[list[str]]
) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_writer", Completed("returned"), return_document=document))
    sessions.record(Launch(1, "plan_writer", "task-plan-writer", 1, 3, Completed("returned")))
    assert observations.stale == stale
    assert observations.added == []


def test_staleness_of_another_agent_or_a_failed_plan_writer_is_never_reported(
    tmp_path: Path,
) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    document: dict[str, object] = {"corpus_staleness": ["stale-rule: a"]}
    done, failed = Completed("returned"), Failed("infra", "no story index")
    sessions.record(_usage("plan_review", done, return_document=document))
    sessions.record(Launch(1, "plan_review", "task-plan-reviewer", 1, 3, done))
    sessions.record(_usage("plan_writer", done, return_document=document))
    sessions.record(Launch(2, "plan_writer", "task-plan-writer", 1, 3, failed))
    assert observations.stale == []


@pytest.mark.parametrize(
    ("agent", "outcome"),
    [
        ("task-plan-writer", "returned"),
        ("branch-reviewer", "returned"),
        ("skeptic-reviewer", "PASS"),
        ("skeptic-reviewer", "FAIL"),
    ],
)
def test_each_recorded_agent_and_outcome_writes_the_record(
    tmp_path: Path, agent: str, outcome: str
) -> None:
    sessions, _, narrated = _reporting(tmp_path)
    document: dict[str, object] = {
        "outcome": outcome,
        "corpus_staleness": ["stale-rule: a", 1, "undescribed-layer: b"],
    }
    _returned(sessions, agent, Completed(outcome), document)
    assert _record(tmp_path) == {
        "reports": {
            agent: {"corpus_staleness": ["stale-rule: a", "undescribed-layer: b"], "returns": 1}
        }
    }
    assert narrated == []


def test_an_absent_field_records_the_return_with_an_empty_list(tmp_path: Path) -> None:
    sessions, _, _ = _reporting(tmp_path)
    _returned(sessions, "branch-reviewer", Completed("returned"), {"outcome": "returned"})
    assert _record(tmp_path) == {
        "reports": {"branch-reviewer": {"corpus_staleness": [], "returns": 1}}
    }


@pytest.mark.parametrize(
    ("agent", "result", "document"),
    [
        pytest.param(
            "skeptic-reviewer",
            Completed("blocker"),
            {"outcome": "blocker", "blocker": "x"},
            id="blocker",
        ),
        pytest.param(
            "layer-implementer",
            Completed("implemented"),
            {"outcome": "implemented", "corpus_staleness": ["stale-rule: a"]},
            id="unrecorded-agent",
        ),
        pytest.param(
            "task-plan-writer",
            Failed("infra", "no story index"),
            {"outcome": "returned", "corpus_staleness": ["stale-rule: a"]},
            id="failed",
        ),
        pytest.param("task-plan-writer", Completed("returned"), None, id="no-document"),
    ],
)
def test_a_return_outside_the_recorded_ones_records_nothing(
    tmp_path: Path, agent: str, result: NodeResult, document: dict[str, object] | None
) -> None:
    sessions, _, narrated = _reporting(tmp_path)
    _returned(sessions, agent, result, document)
    assert not (tmp_path / _RECORD).exists()
    assert [line for line in narrated if line.startswith("run-reports:")] == []


@pytest.mark.parametrize(
    ("agent", "document"),
    [
        pytest.param(
            "branch-reviewer",
            {"outcome": "returned", "questions": ["q"], "corpus_staleness": ["stale-rule: a"]},
            id="branch-reviewer",
        ),
        pytest.param(
            "skeptic-reviewer",
            {"outcome": "FAIL", "questions": ["q"], "corpus_staleness": ["stale-rule: a"]},
            id="skeptic-reviewer",
        ),
    ],
)
def test_a_return_rerouted_as_questions_is_still_recorded(
    tmp_path: Path, agent: str, document: dict[str, object]
) -> None:
    sessions, _, narrated = _reporting(tmp_path)
    _returned(sessions, agent, Completed("questions"), document)
    assert _record(tmp_path) == {
        "reports": {agent: {"corpus_staleness": ["stale-rule: a"], "returns": 1}}
    }
    assert [line for line in narrated if line.startswith("run-reports:")] == []


def test_no_target_records_nothing(tmp_path: Path) -> None:
    sessions, _, _ = _sessions(tmp_path)
    _returned(sessions, "task-plan-writer", Completed("returned"), {"outcome": "returned"})
    assert not (tmp_path / _RECORD).exists()


def test_an_unreadable_record_is_narrated_not_raised(tmp_path: Path) -> None:
    record = tmp_path / _RECORD
    record.parent.mkdir(parents=True)
    record.write_text("{not json", encoding="utf-8")
    sessions, observations, narrated = _reporting(tmp_path)
    document: dict[str, object] = {"outcome": "returned", "corpus_staleness": ["stale-rule: a"]}
    _returned(sessions, "task-plan-writer", Completed("returned"), document)
    assert narrated == [f"run-reports: not recorded — {record}: not valid JSON"]
    assert record.read_text(encoding="utf-8") == "{not json"
    assert observations.stale == [["stale-rule: a"]]


def _write_record(tmp_path: Path, text: str) -> Path:
    path = tmp_path / _RECORD
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _planted_repo(tmp_path: Path, record: str | None = None) -> None:
    init_repo(tmp_path)
    paths = [tmp_path / "a.md"]
    paths[0].write_text("a\n", encoding="utf-8")
    if record is not None:
        paths.append(_write_record(tmp_path, record))
    commit(tmp_path, paths, "chore: Plant")


def _report_once(tmp_path: Path) -> list[str]:
    sessions, _, narrated = _reporting(tmp_path)
    _returned(sessions, "task-plan-writer", Completed("returned"), {"outcome": "returned"})
    return narrated


def _noted(tmp_path: Path) -> dict[str, str]:
    return ClosingFilesRecord(tmp_path, "state", "feat_x").read()


def _on_disk(tmp_path: Path) -> dict[str, str]:
    return {_RECORD: hashlib.sha256((tmp_path / _RECORD).read_bytes()).hexdigest()}


@pytest.mark.parametrize("committed", [None, '{"reports": {}}\n'], ids=["new", "tracked"])
def test_each_report_leaves_the_digest_of_the_record_on_disk_noted(
    tmp_path: Path, committed: str | None
) -> None:
    _planted_repo(tmp_path, committed)
    assert _report_once(tmp_path) == []
    first = _on_disk(tmp_path)
    assert _noted(tmp_path) == first
    assert _report_once(tmp_path) == []
    assert _on_disk(tmp_path) != first
    assert _noted(tmp_path) == _on_disk(tmp_path)


def test_a_report_added_over_a_users_edit_leaves_no_digest_noted(tmp_path: Path) -> None:
    _planted_repo(tmp_path)
    _report_once(tmp_path)
    text = (tmp_path / _RECORD).read_text(encoding="utf-8")
    _write_record(tmp_path, text.replace('"returns": 1', '"returns": 7'))
    assert _report_once(tmp_path) == []
    assert '"returns": 8' in (tmp_path / _RECORD).read_text(encoding="utf-8")
    assert _noted(tmp_path) == {}
    # The edit is still in the file, so the next report does not make it the run's.
    _report_once(tmp_path)
    assert _noted(tmp_path) == {}


def test_a_report_added_after_the_user_deleted_the_record_leaves_no_digest_noted(
    tmp_path: Path,
) -> None:
    _planted_repo(tmp_path, '{"reports": {}}\n')
    (tmp_path / _RECORD).unlink()
    _report_once(tmp_path)
    assert _noted(tmp_path) == {}


@pytest.mark.parametrize("fault", ["no-repository", "store-not-writable"])
def test_a_digest_that_cannot_be_kept_changes_neither_the_record_nor_the_narration(
    tmp_path: Path, fault: str
) -> None:
    if fault == "store-not-writable":
        _planted_repo(tmp_path)
        store = closing_files_path(tmp_path, "state", "feat_x").parent
        store.parent.mkdir(parents=True)
        store.write_text("a file where the folder goes\n", encoding="utf-8")
    assert _report_once(tmp_path) == []
    assert _record(tmp_path) == {
        "reports": {"task-plan-writer": {"corpus_staleness": [], "returns": 1}}
    }


def test_a_recorded_plan_writer_still_reports_its_staleness_to_the_observations(
    tmp_path: Path,
) -> None:
    sessions, observations, _ = _reporting(tmp_path)
    document: dict[str, object] = {"outcome": "returned", "corpus_staleness": ["stale-rule: a"]}
    _returned(sessions, "task-plan-writer", Completed("returned"), document)
    assert observations.stale == [["stale-rule: a"]]
    assert observations.added == []


def test_an_infra_failure_with_attempts_left_is_flow_efficiency(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    failed = Failed("infra", "crashed")
    sessions.record(_usage("plan_writer", failed))
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 1, 3, failed))
    assert observations.added == [
        (
            "flow-efficiency",
            "An agent session failed for an infrastructure reason and was re-dispatched",
            "#1 plan_writer (plan_writer-agent): attempt 1 of 3: crashed",
            "one re-dispatch of plan_writer",
        )
    ]


def test_a_final_failure_is_a_silent_failure(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    failed = Failed("infra", "crashed")
    sessions.record(_usage("plan_writer", failed))
    sessions.record(Launch(1, "plan_writer", "plan_writer-agent", 3, 3, failed))
    agent_failed = Failed("agent", "gave up")
    sessions.record(_usage("plan_review", agent_failed))
    sessions.record(Launch(2, "plan_review", "plan_review-agent", 1, 3, agent_failed))
    assert observations.added == [
        (
            "silent-failure",
            "An agent session ended in error",
            "#1 plan_writer (plan_writer-agent): crashed",
            "one dispatch recorded as error",
        ),
        (
            "silent-failure",
            "An agent session ended in error",
            "#2 plan_review (plan_review-agent): gave up",
            "one dispatch recorded as error",
        ),
    ]


def test_a_completed_session_adds_no_observation(tmp_path: Path) -> None:
    sessions, observations, _ = _sessions(tmp_path)
    sessions.record(_usage("plan_review", Completed("approved")))
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, Completed("approved")))
    assert observations.added == []


def test_an_undelivered_launch_with_a_backoff_is_observed_and_narrated_as_backing_off(
    tmp_path: Path,
) -> None:
    sessions, observations, narrated = _sessions(tmp_path, backoff_seconds=60)
    undelivered = Failed("undelivered", "no result event")
    sessions.record(_usage("plan_review", undelivered))
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, undelivered, 0))
    assert observations.added == [
        (
            "flow-efficiency",
            "An undelivered dispatch was re-dispatched",
            "nodes: plan_review; consecutive undelivered sets: 1; reason: no result event",
            "one re-dispatch per node",
        )
    ]
    assert narrated == ["undelivered: backing off 60s before re-dispatching plan_review"]


def test_an_undelivered_launch_with_no_backoff_is_narrated_as_re_dispatched_at_once(
    tmp_path: Path,
) -> None:
    sessions, _, narrated = _sessions(tmp_path, backoff_seconds=0)
    undelivered = Failed("undelivered", "no result event")
    sessions.record(_usage("plan_review", undelivered))
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, undelivered, 0))
    assert narrated == ["undelivered: re-dispatching plan_review at once"]


def test_the_undelivered_launch_that_reaches_the_limit_is_neither_observed_nor_narrated(
    tmp_path: Path,
) -> None:
    sessions, observations, narrated = _sessions(tmp_path, backoff_seconds=60)
    undelivered = Failed("undelivered", "no result event")
    sessions.record(_usage("plan_review", undelivered))
    sessions.record(Launch(1, "plan_review", "plan_review-agent", 1, 3, undelivered, 2))
    assert observations.added == []
    assert narrated == []
