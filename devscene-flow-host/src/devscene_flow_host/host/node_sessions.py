"""The planning driver's node-session records: `NodeSessions`, the `StreamSink`, `UsageSink`,
`LaunchSink` and `CallSink` in one class, writing each node's stream, the run stream, the
`node-sessions.jsonl` manifest and the formatted log, pairing each usage record with its `Launch`
into a row of the drive's session table, and keeping each function node's `CallRun` result.

The rule:
- The numbering is the retired `pd_seq_init`'s (`cli/templates/scripts/lib/planning-driver-lib.sh`,
  read in its history before the bash driver's retirement): the first `seq` is one past the largest
  all-digit `<n>` of a `<n>-*.stream.jsonl` already in `${log%.log}.planning/`, else `1`, so a
  second drive never overwrites the first drive's files. `Launch.seq` is not used: the dispatch
  counter resets per drive. A seq is taken by `open`, or by `record(usage)` when no live stream of
  that node is open.
- `open(node, agent)` is the live half of the retired `pnl_launch`'s
  `tee "$stream" | "$PD_FORMATTER" >>"$log_path"`: it creates `<seq>-<node>.stream.jsonl` empty and
  returns a `LiveStream` whose `write` appends each chunk to it at once and passes only complete
  lines to the formatter; `close` passes a non-empty unterminated remainder with `\n` appended.
  One formatter process per `NodeSessions`, started on the first complete line with the log
  opened for append as its stdout, receives every live line, each block of whole lines in one
  `write` and `flush` on the event loop's thread, so lines from concurrent nodes are never split.
  A formatter that cannot be started is narrated once; one whose stdin breaks is dropped
  silently; either way live formatting stops for the drive and the node files are still
  written. `close()` closes its stdin and waits for it, so every formatted line is in the log.
- `record(usage)` is the retired `pnl_launch` / `pnl_reap` (`planning-node-lib.sh`, same history),
  in order: `usage.stream` to `<seq>-<node>.stream.jsonl`; the same bytes appended to
  `${log%.log}.stream.jsonl`; when `session_id` is set, one compact
  `{"session_id", "seq", "node"}` line appended to `MANIFEST_NAME`, `seq` a string; the formatter
  run as one argv word with the stream on stdin, its stdout appended to the log; a non-empty
  `stderr_tail` appended to the log. When a live stream of `usage.node` was opened, its seq is
  used and the node file and the formatter run are skipped, both having happened live. A
  formatter's exit status is ignored, as the bash pipeline ignored it, and a formatter that
  cannot be started is narrated, never raised. Any other `OSError` propagates. A usage whose
  `withheld_tools` is non-empty is then narrated as `WITHHELD_LINE`, the retired `pnl_reap`'s
  text; the session is never refused for it. Which omissions count is `judge_session`'s.
- `record(launch)` pairs the `Launch` with the oldest pending usage of `launch.node` whose
  `result` equals `launch.result`; failing that, a `Launch` whose result is `Failed("infra", …)`
  pairs with the oldest pending usage of that node whose result is a `Completed`, the one
  transformation `host/planning_executor.py` → `PlanningExecutor` makes after the usage was
  recorded. It then builds one row `<seq> <node> <agent>
  <attempt>/<max_attempts> <outcome, else the result kind> <duration>s <cost>`.
  A `Launch` with no such usage — a GraphScene total-run timeout, whose cancelled run reports
  none — is no fault: its row carries `-` for seq, duration and cost, and it is narrated.
- `open` calls `Observations.session_started`, and each row goes to
  `Observations.session_ended` under the paired seq, else the seq its node was opened with: a
  timed-out session has ended, so its `-` row replaces its `running` row.
- A paired session's refused calls go to `Observations.count_refused` under its agent, which keeps
  one tally per drive rather than one entry per session. A `Completed` `Launch` of
  `PLAN_WRITER` whose paired return document has a `CORPUS_STALENESS_KEY` list passes that list's
  strings to `Observations.report_stale`.
- With a `RunReportsTarget`, a `Completed` `Launch` whose paired return document is not `None` is
  added to the run reports record through `host/run_reports.py` → `record_report` when its agent
  and the return document's own `outcome` are a `records/run_reports.py` → `REPORTING_OUTCOMES`
  pair, and what it records is the `CORPUS_STALENESS_KEY` list's strings, `[]` when the field is
  absent or not a list. A return whose result the row's executor changed after the usage was
  recorded, such as one re-routed as `questions`, pairs with no usage and is not recorded;
  `host/terminal_drive.py` → `TerminalSessions` keeps returns by node and records it. A
  `RecordError`, `OSError` or `ValueError` from it is narrated as `NOT_RECORDED_PREFIX` and the
  flattened cause, never raised. Routing is never changed by it.
- Once a report is recorded, `ClosingFilesRecord` notes the digest of the run reports record when
  the bytes the report was added to were the run's own: what `HEAD` holds, its absence included, or
  bytes with the noted digest. Otherwise it forgets the digest, so a user's edit a report was added
  to stays the user's. An error of either is dropped with no narration: the digest then noted is not
  the file's, so at worst the run asks about the file.
- The other per-session observations are the retired `pd_reap_one`'s: a `Failed("infra", …)` with
  attempts left is `flow-efficiency`; a final `Failed` — `agent`, or `infra` on the last attempt,
  which the walk records as error — is `silent-failure`. A `Failed("undelivered", …)` is the
  retired `pd_undelivered`'s `flow-efficiency` observation, one per undelivered `Launch`, narrated
  as an immediate re-dispatch or, with a backoff above 0, as backing off first; its
  consecutive-set count is `Launch.undelivered_strikes + 1`, and the strike that reaches the
  undelivered limit adds neither, since the set halts and `host/run_exits.py` records the
  self-pause.
- The last return document each node's usage carried is kept for `return_document(node)`, and the
  result of each node's last `Launch` for `launch_result(node)`. Each node's `Failed("infra", …)`
  launches are logged as `attempt <k> of <max> (#<seq>): <reason>`, as the retired `pd_reap_one`
  logged them; a launch that ends the node's attempts keeps the log for `exhausted_attempts(node)`
  when it was the last `infra` attempt and clears it otherwise, and an undelivered launch touches
  neither.
- `record_call(run)` keeps `run.result` under `run.node` and tracks its attempts as a `Launch`'s,
  with `-` for the seq, so `launch_result(node)` and `exhausted_attempts(node)` answer for a
  function node as for a dispatch node. It writes no file, no row, no observation and no
  narration line.

Deliberately not covered:
- What the run does with a `Failed`: GraphScene's `AttemptBook` and the driver's exits.
- Deciding an outcome or running a function: this module writes and pairs only.
"""

import contextlib
import json
import re
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import CallRun, Completed, Failed, Launch, NodeResult

from devscene_flow_host.host.claude_executor import LiveStream, SessionUsage
from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_reports import record_report
from devscene_flow_host.host.users_changes import bytes_at_head
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.machine_paths import Needle
from devscene_flow_host.records.run_reports import (
    CORPUS_STALENESS_KEY,
    OUTCOME_KEY,
    PLAN_WRITER,
    REPORTING_OUTCOMES,
    run_reports_path,
)
from devscene_flow_host.records.text import one_line

PLANNING_DIRECTORY_SUFFIX: Final = ".planning"
MANIFEST_NAME: Final = "node-sessions.jsonl"
RUN_STREAM_SUFFIX: Final = ".stream.jsonl"
UNKNOWN: Final = "-"
NOT_RECORDED_PREFIX: Final = "run-reports: not recorded — "
WITHHELD_LINE: Final = (
    "#{seq} {node} ({agent}): the init event lacks declared tools [{tools}] "
    "(a lacking tool is never refused)"
)
_SEQ_PATTERN: Final = re.compile(r"([0-9]+)-.*\.stream\.jsonl")


@dataclass(frozen=True)
class RunReportsTarget:
    repo_root: Path
    state_dir: str
    branch: str
    needles: tuple[Needle, ...]


def _log_stem(log_path: Path) -> str:
    return str(log_path).removesuffix(".log")


def planning_directory(log_path: Path) -> Path:
    return Path(_log_stem(log_path) + PLANNING_DIRECTORY_SUFFIX)


def run_stream_path(log_path: Path) -> Path:
    return Path(_log_stem(log_path) + RUN_STREAM_SUFFIX)


def _first_seq(directory: Path) -> int:
    seq = 1
    if not directory.is_dir():
        return seq
    for entry in directory.iterdir():
        match = _SEQ_PATTERN.fullmatch(entry.name)
        if match is not None:
            seq = max(seq, int(match.group(1)) + 1)
    return seq


def _append(path: Path, data: bytes) -> None:
    with path.open("ab") as handle:
        handle.write(data)


def _reports_file(target: RunReportsTarget) -> str:
    path = run_reports_path(target.repo_root, target.state_dir, target.branch)
    return path.relative_to(target.repo_root).as_posix()


def _reports_are_runs(target: RunReportsTarget) -> bool:
    """Whether the run reports record on disk holds nothing but what the run left in it."""
    try:
        rel = _reports_file(target)
        path = target.repo_root / rel
        digest = document_digest(path)
        noted = ClosingFilesRecord(target.repo_root, target.state_dir, target.branch).read()
        if digest is not None and noted.get(rel) == digest:
            return True
        held = None if digest is None else path.read_bytes()
        return held == bytes_at_head(target.repo_root, rel)
    except Exception:
        return False


def _note_reports(target: RunReportsTarget, *, runs: bool) -> None:
    with contextlib.suppress(Exception):
        record = ClosingFilesRecord(target.repo_root, target.state_dir, target.branch)
        if runs:
            record.note(_reports_file(target))
        else:
            record.forget(_reports_file(target))


class _NodeStream:
    def __init__(self, path: Path, format_lines: Callable[[bytes], None]) -> None:
        self._path = path
        self._format_lines = format_lines
        self._partial = b""
        self._closed = False

    def write(self, chunk: bytes) -> None:
        _append(self._path, chunk)
        pending = self._partial + chunk
        end = pending.rfind(b"\n") + 1
        self._partial = pending[end:]
        if end:
            self._format_lines(pending[:end])

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._partial:
            self._format_lines(self._partial + b"\n")
            self._partial = b""


class NodeSessions:
    def __init__(
        self,
        *,
        log_path: Path,
        formatter: str,
        observations: Observations,
        narrate: Callable[[str], None],
        backoff_seconds: float,
        undelivered_limit: int,
        run_reports: RunReportsTarget | None = None,
    ) -> None:
        self._run_reports = run_reports
        self._log_path = log_path
        self._formatter = formatter
        self._observations = observations
        self._narrate = narrate
        self._backoff_seconds = backoff_seconds
        self._undelivered_limit = undelivered_limit
        self._directory = planning_directory(log_path)
        self._next_seq = _first_seq(self._directory)
        self._pending: dict[str, list[tuple[int, SessionUsage]]] = {}
        self._returns: dict[str, Mapping[str, object]] = {}
        self._results: dict[str, NodeResult] = {}
        self._attempt_log: dict[str, list[str]] = {}
        self._exhausted: dict[str, tuple[int, tuple[str, ...]]] = {}
        self._live: dict[str, int] = {}
        # Each node's opened seq until its `Launch`; `_live` keeps it only until its usage.
        self._opened: dict[str, int] = {}
        self._formatter_process: subprocess.Popen[bytes] | None = None
        self._live_formatting = True

    def return_document(self, node: str) -> Mapping[str, object] | None:
        return self._returns.get(node)

    def launch_result(self, node: str) -> NodeResult | None:
        return self._results.get(node)

    def exhausted_attempts(self, node: str) -> tuple[int, tuple[str, ...]] | None:
        return self._exhausted.get(node)

    def open(self, node: str, agent: str) -> LiveStream:
        seq = self._take_seq()
        self._live[node] = seq
        self._directory.mkdir(parents=True, exist_ok=True)
        path = self._directory / f"{seq}-{node}{RUN_STREAM_SUFFIX}"
        path.write_bytes(b"")
        self._opened[node] = seq
        self._observations.session_started(seq, node, agent)
        return _NodeStream(path, self._format_live)

    def close(self) -> None:
        process = self._formatter_process
        if process is None:
            return
        self._formatter_process = None
        if process.stdin is not None:
            with contextlib.suppress(OSError):
                process.stdin.close()
        process.wait()

    def record(self, item: SessionUsage | Launch) -> None:
        if isinstance(item, Launch):
            self._record_launch(item)
        else:
            self._record_usage(item)

    def record_call(self, run: CallRun) -> None:
        self._results[run.node] = run.result
        self._track_attempts(run.node, run.attempt, run.max_attempts, run.result, UNKNOWN)

    def _take_seq(self) -> int:
        seq = self._next_seq
        self._next_seq += 1
        return seq

    def _record_usage(self, usage: SessionUsage) -> None:
        live_seq = self._live.pop(usage.node, None)
        seq = self._take_seq() if live_seq is None else live_seq
        data = usage.stream.encode("utf-8")
        self._directory.mkdir(parents=True, exist_ok=True)
        if live_seq is None:
            (self._directory / f"{seq}-{usage.node}{RUN_STREAM_SUFFIX}").write_bytes(data)
        _append(run_stream_path(self._log_path), data)
        if usage.session_id:
            line = json.dumps(
                {"session_id": usage.session_id, "seq": str(seq), "node": usage.node},
                separators=(",", ":"),
                ensure_ascii=False,
            )
            _append(self._directory / MANIFEST_NAME, (line + "\n").encode("utf-8"))
        if live_seq is None:
            self._format(data)
        tail = usage.stderr_tail
        if tail:
            _append(self._log_path, (tail if tail.endswith("\n") else tail + "\n").encode("utf-8"))
        if usage.withheld_tools:
            self._narrate(
                WITHHELD_LINE.format(
                    seq=seq,
                    node=usage.node,
                    agent=usage.agent,
                    tools=", ".join(usage.withheld_tools),
                )
            )
        self._pending.setdefault(usage.node, []).append((seq, usage))
        if usage.return_document is not None:
            self._returns[usage.node] = usage.return_document

    def _format(self, data: bytes) -> None:
        with self._log_path.open("ab") as log:
            try:
                subprocess.run([self._formatter], input=data, stdout=log, check=False)
            except OSError as error:
                self._narrate(f"the formatter '{self._formatter}' could not run: {error}")

    def _format_live(self, lines: bytes) -> None:
        if not self._live_formatting:
            return
        process = self._formatter_process
        if process is None:
            try:
                with self._log_path.open("ab") as log:
                    process = subprocess.Popen([self._formatter], stdin=subprocess.PIPE, stdout=log)
            except OSError as error:
                self._live_formatting = False
                self._narrate(f"the formatter '{self._formatter}' could not run: {error}")
                return
            self._formatter_process = process
        assert process.stdin is not None
        try:
            process.stdin.write(lines)
            process.stdin.flush()
        except OSError:
            # The formatter exited early (the tests' `true` does at once); its status is ignored.
            self._live_formatting = False

    def _pair(self, launch: Launch) -> tuple[int, SessionUsage] | None:
        pending = self._pending.get(launch.node, [])
        for index, (_, usage) in enumerate(pending):
            if usage.result == launch.result:
                return pending.pop(index)
        if isinstance(launch.result, Failed) and launch.result.failure == "infra":
            for index, (_, usage) in enumerate(pending):
                if isinstance(usage.result, Completed):
                    return pending.pop(index)
        return None

    def _record_launch(self, launch: Launch) -> None:
        paired = self._pair(launch)
        ended = self._opened.pop(launch.node, None)
        result = launch.result
        self._results[launch.node] = result
        shown = result.outcome if isinstance(result, Completed) else result.kind
        attempts = f"{launch.attempt}/{launch.max_attempts}"
        if paired is None:
            seq_text, duration, cost = UNKNOWN, UNKNOWN, UNKNOWN
            self._narrate(f"no usage record for {launch.node} (total-run timeout)")
        else:
            ended, usage = paired
            seq_text = str(ended)
            duration = f"{round(usage.duration_seconds)}s"
            cost = UNKNOWN if usage.total_cost_usd is None else str(usage.total_cost_usd)
        self._track_attempts(
            launch.node, launch.attempt, launch.max_attempts, launch.result, seq_text
        )
        row = f"{seq_text} {launch.node} {launch.agent} {attempts} {shown} {duration} {cost}"
        self._observations.session_ended(ended, row)
        self._observe(launch, seq_text, paired)

    def _record_report(self, agent: str, document: Mapping[str, object] | None) -> None:
        target = self._run_reports
        if target is None or document is None:
            return
        outcome = document.get(OUTCOME_KEY)
        if not isinstance(outcome, str) or outcome not in REPORTING_OUTCOMES.get(
            agent, frozenset()
        ):
            return
        reported = document.get(CORPUS_STALENESS_KEY)
        entries = (
            [item for item in reported if isinstance(item, str)]
            if isinstance(reported, list)
            else []
        )
        runs = _reports_are_runs(target)
        try:
            record_report(
                target.repo_root, target.state_dir, target.branch, agent, entries, target.needles
            )
        except (RecordError, OSError, ValueError) as error:
            self._narrate(NOT_RECORDED_PREFIX + one_line(str(error)))
            return
        _note_reports(target, runs=runs)

    def _track_attempts(
        self, node: str, attempt: int, max_attempts: int, result: NodeResult, seq_text: str
    ) -> None:
        if isinstance(result, Failed) and result.failure == "undelivered":
            return
        log = self._attempt_log.setdefault(node, [])
        if isinstance(result, Failed) and result.failure == "infra":
            log.append(f"attempt {attempt} of {max_attempts} (#{seq_text}): {result.reason}")
            if attempt < max_attempts:
                return
            self._exhausted[node] = (max_attempts, tuple(log))
        else:
            self._exhausted.pop(node, None)
        self._attempt_log[node] = []

    def _observe(
        self, launch: Launch, seq_text: str, paired: tuple[int, SessionUsage] | None
    ) -> None:
        denials = 0 if paired is None else paired[1].permission_denials
        if denials > 0:
            self._observations.count_refused(launch.agent, denials)
        document = None if paired is None else paired[1].return_document
        self._observe_launch(launch, seq_text, document)
        result = launch.result
        if isinstance(result, Completed):
            self._record_report(launch.agent, document)
        elif result.failure == "undelivered" and self._goes_out_again(launch):
            if self._backoff_seconds > 0:
                self._narrate(
                    f"undelivered: backing off {self._backoff_seconds:g}s "
                    f"before re-dispatching {launch.node}"
                )
            else:
                self._narrate(f"undelivered: re-dispatching {launch.node} at once")

    def _goes_out_again(self, launch: Launch) -> bool:
        """Whether an undelivered `launch` is below the undelivered limit."""
        return launch.undelivered_strikes + 1 < self._undelivered_limit

    def _observe_launch(
        self, launch: Launch, seq_text: str, document: Mapping[str, object] | None
    ) -> None:
        """The observations a headless and a typed drive both make of one launch."""
        who = f"#{seq_text} {launch.node} ({launch.agent})"
        result = launch.result
        if launch.agent == PLAN_WRITER and isinstance(result, Completed) and document is not None:
            reported = document.get(CORPUS_STALENESS_KEY)
            if isinstance(reported, list):
                self._observations.report_stale(
                    [item for item in reported if isinstance(item, str)]
                )
        if not isinstance(result, Failed):
            return
        if result.failure == "undelivered":
            if not self._goes_out_again(launch):
                return
            count = launch.undelivered_strikes + 1
            self._observations.add(
                "flow-efficiency",
                "An undelivered dispatch was re-dispatched",
                f"nodes: {launch.node}; consecutive undelivered sets: {count}; "
                f"reason: {result.reason}",
                "one re-dispatch per node",
            )
            return
        attempts = f"attempt {launch.attempt} of {launch.max_attempts}"
        if result.failure == "infra" and launch.attempt < launch.max_attempts:
            self._observations.add(
                "flow-efficiency",
                "An agent session failed for an infrastructure reason and was re-dispatched",
                f"{who}: {attempts}: {result.reason}",
                f"one re-dispatch of {launch.node}",
            )
            return
        self._observations.add(
            "silent-failure",
            "An agent session ended in error",
            f"{who}: {result.reason or 'no reason'}",
            "one dispatch recorded as error",
        )
