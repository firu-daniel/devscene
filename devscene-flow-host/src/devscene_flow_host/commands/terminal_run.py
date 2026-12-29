"""`terminal_call`: `devscene-flow-walker`'s `run` and `returned`, the two calls by which a session
in a terminal drives a docs catalog run, a task run or a user-review round to its end.
Each runs the engine until it needs an agent or an answer, until its time is up while a gate round
runs or a dev server starts, or until the drive ends, and returns the one action to print.

The rule:
- `run` and `returned` hold the record's `lock()` for the whole call.
- On `task` and `user_review`, a `run` calls `stop_dev_server` before anything else, with STOP
  present, a question open or `E` or `R4` resolved too, since a session that was cut may have left
  its server. Its line is a `note:`. A `returned` never does: its tester, or its wait, still uses
  the server.
- `run` clears the record. Unless the kill switch or STOP is present, it then retires the unsafe
  parks and, with a question still open, answers `ask` with nothing driven.
- `returned` asks `host/terminal_record.py` → `refusal_of`, whose cause is a `TerminalRefusal` with
  nothing changed. This module makes no check of its own.
- The drive is `run_engine` with a new `TerminalDrive`, over the engine's whole table. It is given
  no job deadline, which only a GitHub job has.
  - On `docs` it binds no observations, and `end_drive` with `users_checkout` set follows it.
  - On `task`, with `E` open after the reviews, it runs the interactive tests, one tester at a time.
    The findings of a failed round are fixed in the same drive, one implementer at a time: one call
    goes from the failed round to the first fix, and one from the last fix to the next round. The
    call that ticks `E` goes on to the gates. With `E` resolved, one call goes from the last review
    to the gates. The call that sees them pass goes on to the docs row. The call that ends that row
    goes on to the four closing rows: the statistics, whose writer is their one agent, the
    observations, the clarification digest and the run-complete row. A tick set by hand at `Ds` to
    `D` counts as that step being done.
  - On `user_review` it runs the round's start, its fix planning, its fixes, its UI-test plan
    update, its interactive tests, one tester at a time, its gates, its documentation phase, its
    statistics, its observations, its clarification digest and its completion. Its one hand-over is
    at `R4`, once a failed test round's findings are committed: the session has them fixed and types
    the command again, which starts the next test round. While a fix is open that command hands over
    again, with no server, tester or commit. The call that ticks `R4` goes on to the gates, the call
    that sees them pass goes on to the docs row, and the call that ends that row goes on to the four
    closing rows: the statistics, whose writer is their one agent, the observations, which that row
    writes into the branch's file and commits with `R5o`'s tick, and the digest and the completion,
    which start no agent. All four are of the ledger's round, also beside a newer review file, whose
    round starts with the first `run` after the ledger's round has ended. A mark of `R5s`, `R5o`,
    `R5c` or `R5` the user committed counts as that step being done, unless a walk of the row is
    saved at a function node. The call that ends the completion goes on to the end-of-run checks,
    and the round is at work until they have passed: a `run` after a question of theirs, or after a
    call that was killed, goes on with that round, also beside a newer review file.
- A `task` or a `user_review` drive's observations are bound with `users_checkout`. Their record is
  the one a headless run of the branch uses, `RECORD_FILENAME` in the `planning_directory` of the
  log `autonomous-watcher.sh` writes in the main checkout, so either route finds what the other
  left. A `run` starts a drive of them and a `returned` goes on with it.
- However `run_engine` ended on `task` or `user_review`, a fault included,
  `host/terminal_observations.py` → `end_call` is awaited once, after `TerminalDrive.note_started`
  when agents are needed, and handed what `header_at_work` read before a round's drive. It commits
  what is left of the observations once the run's own step, `Do` or this round's `R5o`, is resolved
  in the ledger at `HEAD`, and until then keeps them in their record. Then, in the headless order:
  - `commit_run_reports`, at every end but agents needed, a wait and a fault;
  - only after a hand-off with no entry open, `end_drive` with `users_checkout` and `own_changes`,
    whose consumed pairs are archived too. On `user_review` it is also given `ends_round`, and
    `own_changes` the ledger's round.
- A gate round still running, or a dev server still starting, `CALL_SECONDS` after the call began
  ends the call, not the round or the server. The time counts from the call's start, since a call
  may commit and push before its round. `call_seconds` reads `CALL_SECONDS_ENV` through
  `host/run_control.py` → `capped_seconds`, capped at `CALL_SECONDS`.
- A drive archives its answers whatever it ended in, agents needed and a wait included. A fault
  archives nothing.
  - On `docs`, the pairs that were answered when the drive began.
  - On `task` and `user_review`, exactly `TerminalDrive.consumed()`: the session reads a pair
    another phase raised later, a writer has used its pair only once it returned, and a fix's
    agent, the UI-test plan's writer or the test fix plan's writer only once that fix, update or
    plan is committed. An answer about the switched-off docs phase is used once the phase acted on
    it.
- The text is one `note: <line>` per narrated line, then one action, each a `key: value` line:
  - `action: dispatch`; per agent `node:`, `agent: <plugin>:<agent>`, `heartbeat:` with its dispatch
    number, `return_file:` and `prompt: <<` followed by a token, the prompt's lines, and the token
    alone on a line; then `then:`, the `returned` command. The token is random per call, so no
    prompt can end its own block. One newline is added after each prompt. The heartbeat is
    `PendingAgent.heartbeat` where the row set one; else, on `task` and `user_review`, the graph
    node's with `PendingAgent.iteration`.
  - `action: wait`; `waiting_for:` with `WaitNeeded`'s line, which for a dev server is
    `DevServerStarting`'s; then `then:`, the `returned` command with the new step's token. No agent
    is out.
  - `action: ask`; per open question `question:` and `answer_file:`; then `then:`, the `run`
    command.
  - `action: stopped`; `reason:`; `go_on:`, one sentence naming the file to delete or edit, if any,
    and the command to type; for `unsafe`, its `question:` lines, the file being the checklist on
    `docs` and the task prompt on `task`. On `user_review` it is every file the parks name, each
    once, and the round's review file for a park that names none. An answer `stop` to changed graphs
    is `graph-change` on `task` and `user_review`, its last `note:` the outcome's detail; on `docs`
    it is a fault.
  - `action: done`; on `user_review`, `next:` with the entry handed over, then `findings:` with the
    merged list of the last failed test round of the ledger's round, a fault when none of its
    entries is open; with no entry handed over, on every engine, `summary:` when `HEAD` holds the
    section of the run, or of the round the ledger's first line names, never of a newer review
    file's.
  Every path is absolute, except the one in `REVIEW_WAITS`.
- A round whose checks have passed, one that was already finished included, narrates
  `host/round_test_report.py` → `report_lines` of the ledger's round. An error reading them is the
  one line `REPORT_UNREADABLE`.
- A round whose checks have passed while a review file of a later round is there narrates
  `REVIEW_WAITS`, naming the newest one.
- A `run` whose outcome has `already_finished` has `ALREADY_FINISHED` as its last `note:`.
- A `then:` command calls the `flow-walker.sh` beside `--flows`, each value quoted for a shell. It
  leaves out `--flows` and `--main-repo`, which that script adds from where it stands.
- A run with an unsafe park open is `unsafe`, whatever else is open: no reply lets it go on.

Deliberately not covered:
- The exit statuses and the stderr lines: `commands/flow_walker.py`'s.
- The notes of a call that ends in a fault: they are not printed.
- An uncommitted run reports record another run left before a docs catalog run: no agent of that run
  adds to it, so it is not committed here, where the run driver's last commit would take it.
"""

import asyncio
import os
import secrets
import shlex
import sys
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import DispatchNode, FlowGraph

from devscene_flow_host.commands.arguments import RETURNED_COMMAND, RUN_COMMAND, Invocation
from devscene_flow_host.commands.run_driver import (
    NEXT_LINE,
    STOP_WORDS,
    phase_graph,
    remove_scratch,
)
from devscene_flow_host.host.closing_files import runs_closing_changes
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.dev_server_record import stop_dev_server
from devscene_flow_host.host.docs_documents_dispatch import agent_heartbeat
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.drive_end import end_drive
from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.held_push import answered_held_push
from devscene_flow_host.host.node_sessions import RunReportsTarget, planning_directory
from devscene_flow_host.host.observations import (
    CLOSING_LABELS,
    RECORD_FILENAME,
    Observations,
    ObservationsTarget,
)
from devscene_flow_host.host.phases import (
    PHASE_TABLES,
    REVIEW_COMPLETE_PHASE,
    SETUP_TABLES,
    table_graph_files,
)
from devscene_flow_host.host.round_at_work import ledgers_round, waiting_round
from devscene_flow_host.host.round_test_report import report_lines
from devscene_flow_host.host.run_control import (
    KILL_SWITCH_FILE,
    PAUSE_FILE,
    STOP_FILE,
    FileDispatchCounter,
    FileRunSignals,
    capped_seconds,
    kill_switch_present,
)
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.run_reports import commit_run_reports
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    PendingAgent,
    TerminalDrive,
    WaitNeeded,
)
from devscene_flow_host.host.terminal_observations import end_call, header_at_work
from devscene_flow_host.host.terminal_questions import (
    archive_answered,
    questions_to_ask,
    retire_unsafe_parks,
    unsafe_parks,
)
from devscene_flow_host.host.terminal_record import (
    TerminalRecord,
    TerminalRecordStore,
    refusal_of,
    return_file,
)
from devscene_flow_host.host.time_budget import DEADLINE_ENV
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST, TASK_PROMPT
from devscene_flow_host.records.clarifications import (
    OpenQuestion,
    read_answered_pairs,
    read_screened_files,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import (
    DOCS_ENGINE,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
    LedgerHeader,
)
from devscene_flow_host.records.machine_paths import machine_needles
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_rounds import active_review_round, round_review_path
from devscene_flow_host.records.run_reports import (
    DOCS_CATALOG_HEADING,
    REVIEW_ROUND_HEADING,
    TASK_RUN_HEADING,
    holds_section,
    run_summary_path,
)
from devscene_flow_host.records.text import encodable_line
from devscene_flow_host.records.ui_test_rounds import read_review_test_round

WALKER_SCRIPT: Final = "flow-walker.sh"
# The directory under the main checkout's state directory where
# `cli/templates/scripts/autonomous-watcher.sh` → `LOGS_DIR` puts a headless run's log.
RUN_LOGS_DIRECTORY: Final = "autonomous_logs"
NOTE_LINE: Final = "note: {line}"
UNSAFE_REASON: Final = "unsafe"
GRAPH_CHANGE_REASON: Final = "graph-change"
GO_ON: Final = "Type {command} to go on."
GO_ON_AFTER_DELETING: Final = "Delete {path}, then type {command} to go on."
GO_ON_AFTER_EDITING: Final = "Edit {path}, then type {command} to go on."
NO_OPEN_QUESTION: Final = "the run is parked and no question is open; type {command} again"
ALREADY_FINISHED: Final = "the run was already finished"
REVIEW_WAITS: Final = "the review file {path} waits: type {command} to start its round"
FINDINGS_LINE: Final = "findings: {path}"
NO_OPEN_FINDING: Final = "the round was handed over at {entry} and no finding of its tests is open"
REPORT_UNREADABLE: Final = "what the interactive tests left to report cannot be read: {cause}"
# The one file an engine's screen reads. A user-review round's reads several: its parks name them.
_SCREENED_FILES: Final[Mapping[str, str]] = {
    DOCS_ENGINE: DOCS_CHECKLIST,
    TASK_ENGINE: TASK_PROMPT,
}
# The heading of each engine's section in the run summary, a round's before its number is filled in.
_SUMMARY_HEADINGS: Final[Mapping[str, str]] = {
    DOCS_ENGINE: DOCS_CATALOG_HEADING,
    TASK_ENGINE: TASK_RUN_HEADING,
    USER_REVIEW_ENGINE: REVIEW_ROUND_HEADING,
}
CALL_SECONDS: Final = 300.0
CALL_SECONDS_ENV: Final = "PD_TERMINAL_CALL_SECS"
_TOKEN_BYTES: Final = 8


class TerminalRefusal(Exception):
    """A `returned` call that may not go on; its message is the one-line cause."""


def call_seconds(environ: Mapping[str, str]) -> float:
    return capped_seconds(environ, CALL_SECONDS_ENV, CALL_SECONDS)


def terminal_call(invocation: Invocation, repo_root: Path) -> str:
    ends_at = time.monotonic() + call_seconds(os.environ)
    call = _Call(
        verb=invocation.command,
        engine=_given(invocation.engine),
        repo_root=repo_root,
        state_dir=read_config(repo_root).state_dir,
        branch=_given(invocation.branch),
        plugin_dir=repo_root / _given(invocation.plugin_dir),
        main_repo=repo_root / _given(invocation.main_repo),
        flows=repo_root / _given(invocation.flows),
        ends_at=ends_at,
    )
    store = TerminalRecordStore(repo_root, call.state_dir, call.branch)
    said: list[str] = []
    with store.lock():
        if invocation.command == RETURNED_COMMAND:
            cause = refusal_of(
                store.read(),
                step=_given(invocation.step),
                repo_root=repo_root,
                state_dir=call.state_dir,
                branch=call.branch,
                reentry_command=call.reentry_command,
            )
            if cause is not None:
                raise TerminalRefusal(cause)
        else:
            if call.engine != DOCS_ENGINE:
                left = asyncio.run(stop_dev_server(repo_root, call.state_dir, call.branch))
                if left is not None:
                    said.append(left)
            store.clear()
            if not call.halted():
                retire_unsafe_parks(repo_root, call.state_dir, call.branch)
                if questions_to_ask(repo_root, call.state_dir, call.branch):
                    return _text([*_notes(said), *call.ask()])
        return call.drive(said)


@dataclass(frozen=True)
class _Call:
    """One call's verb, engine and places; every path is absolute. `ends_at` is on
    `time.monotonic`'s clock."""

    verb: str
    engine: str
    repo_root: Path
    state_dir: str
    branch: str
    plugin_dir: Path
    main_repo: Path
    flows: Path
    ends_at: float

    @property
    def reentry_command(self) -> str:
        return REENTRY_COMMANDS[self.engine]

    def halted(self) -> bool:
        signals = FileRunSignals(self.repo_root, self.state_dir)
        return kill_switch_present(self.main_repo) or signals.stop_requested()

    def drive(self, said: Sequence[str]) -> str:
        """`said` are the lines to note before the drive's own."""
        rows = SETUP_TABLES[self.engine] + PHASE_TABLES[self.engine]
        graphs = {phase.flow: phase_graph(self.flows, phase) for phase in rows}
        run = (self.repo_root, self.state_dir, self.branch)
        answered = [pair.index for pair in read_answered_pairs(*run)]
        narrated = list(said)
        terminal = TerminalDrive(*run, narrate=narrated.append)
        scratch = Path(tempfile.mkdtemp(prefix="devscene-terminal-run."))
        ended: EngineOutcome | AgentsNeeded | WaitNeeded
        try:
            ended = asyncio.run(self._driven(terminal, graphs, scratch))
        except (AgentsNeeded, WaitNeeded) as needed:
            ended = needed
        finally:
            remove_scratch(scratch)
        archive_answered(*run, answered if self.engine == DOCS_ENGINE else terminal.consumed())
        if isinstance(ended, AgentsNeeded):
            action = self._dispatch(terminal.pending(), graphs)
        elif isinstance(ended, WaitNeeded):
            action = self._wait(ended)
        else:
            action = self._ended(ended)
            if ended.kind == "graph_stop" and ended.detail is not None:
                narrated.append(ended.detail)
            if ended.kind == "handed_off" and ended.next_entry is None:
                narrated.extend(self._tests_report())
                narrated.extend(self._waiting_review())
            if ended.already_finished and self.verb == RUN_COMMAND:
                narrated.append(ALREADY_FINISHED)
        return _text([*_notes(narrated), *action])

    async def _driven(
        self, terminal: TerminalDrive, graphs: Mapping[str, FlowGraph], scratch: Path
    ) -> EngineOutcome:
        setup, table = SETUP_TABLES[self.engine], PHASE_TABLES[self.engine]
        environ = {name: value for name, value in os.environ.items() if name != DEADLINE_ENV}
        observations = Observations()
        if self.engine != DOCS_ENGINE:
            observations.bind(self._observations_target(environ.get("HOME"), terminal.narrate))
        request = EngineRequest(
            branch=self.branch,
            worktree=self.repo_root,
            main_repo=self.main_repo,
            plugin_dir=self.plugin_dir,
            # A terminal drive writes no log, starts no formatter and launches no session.
            log_path=scratch / "run.log",
            formatter="",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            environ=environ,
            venv=Path(sys.prefix) if sys.prefix != sys.base_prefix else None,
            scratch=scratch,
            observations=observations,
            engine=self.engine,
            table=table,
            setup=setup,
            graphs=graphs,
            graph_files=table_graph_files(self.flows, setup + table),
            narrator=lambda _prefix: terminal.narrate,
            run_reports=RunReportsTarget(
                repo_root=self.repo_root,
                state_dir=self.state_dir,
                branch=self.branch,
                needles=machine_needles(
                    worktree=str(self.repo_root),
                    main_repo=str(self.main_repo),
                    home=environ.get("HOME"),
                    log=lambda _line: None,
                ),
            ),
            terminal=terminal,
            call_ends=lambda: time.monotonic() >= self.ends_at,
        )
        if self.engine == DOCS_ENGINE:
            return await self._checked(await run_engine(request), request, terminal)
        return await self._observed(request, terminal)

    def _observations_target(
        self, home: str | None, log: Callable[[str], None]
    ) -> ObservationsTarget:
        logs = self.main_repo / read_config(self.main_repo).state_dir / RUN_LOGS_DIRECTORY
        return ObservationsTarget(
            repo_root=self.repo_root,
            main_repo=self.main_repo,
            state_dir=self.state_dir,
            branch=self.branch,
            wrapper=commit_wrapper_path(self.main_repo),
            record=planning_directory(logs / f"{self.branch}.log") / RECORD_FILENAME,
            home=home,
            now=datetime.now(UTC),
            log=log,
            closing_label=CLOSING_LABELS[self.engine],
            users_checkout=True,
        )

    async def _observed(self, request: EngineRequest, terminal: TerminalDrive) -> EngineOutcome:
        """The drive of an engine that records observations: a task run's or a round's."""
        run = (self.repo_root, self.state_dir, self.branch)
        observations = request.observations
        at_work_before = None
        if self.engine == USER_REVIEW_ENGINE:
            at_work_before = await asyncio.to_thread(self._header_at_work, request.graphs)
        try:
            outcome = await run_engine(request)
        except AgentsNeeded:
            terminal.note_started(observations)
            raise
        finally:
            await end_call(
                observations,
                repo_root=self.repo_root,
                state_dir=self.state_dir,
                branch=self.branch,
                engine=self.engine,
                at_work_before=at_work_before,
            )
        not_committed = await commit_run_reports(commit_wrapper_path(self.main_repo), *run)
        if not_committed is not None:
            terminal.narrate(not_committed)
        ended_its_table = outcome.kind == "handed_off" and outcome.next_entry is None
        if not ended_its_table:
            return outcome
        review_round = ledgers_round(*run) if self.engine == USER_REVIEW_ENGINE else None

        def own_changes() -> tuple[str, ...]:
            return runs_closing_changes(
                *run,
                main_repo=self.main_repo,
                home=request.environ.get("HOME"),
                observations=observations,
                graphs=request.graphs,
                review_round=review_round,
            )

        ended = await self._checked(outcome, request, terminal, own_changes)
        terminal.note_consumed(ended.consumed)
        return ended

    def _header_at_work(self, graphs: Mapping[str, FlowGraph]) -> LedgerHeader | None:
        run = (self.repo_root, self.state_dir, self.branch)
        graph = graphs[REVIEW_COMPLETE_PHASE.flow]
        return header_at_work(*run, graph, push_answered=bool(answered_held_push(*run)))

    async def _checked(
        self,
        outcome: EngineOutcome,
        request: EngineRequest,
        terminal: TerminalDrive,
        own_changes: Callable[[], tuple[str, ...]] | None = None,
    ) -> EngineOutcome:
        return await end_drive(
            outcome,
            worktree=self.repo_root,
            main_repo=self.main_repo,
            state_dir=self.state_dir,
            branch=self.branch,
            environ=request.environ,
            drive_narrate=terminal.narrate,
            checks_narrate=terminal.narrate,
            users_checkout=True,
            own_changes=own_changes,
            ends_round=self.engine == USER_REVIEW_ENGINE,
        )

    # --- The actions ----------------------------------------------------------------------------

    def ask(self) -> list[str]:
        questions = questions_to_ask(self.repo_root, self.state_dir, self.branch)
        if not questions:
            raise ValueError(NO_OPEN_QUESTION.format(command=self.reentry_command))
        lines = ["action: ask"]
        for question in questions:
            lines += [
                f"question: {self.repo_root / question.question}",
                f"answer_file: {self.repo_root / question.answer}",
            ]
        return [*lines, f"then: {self._command(RUN_COMMAND)}"]

    def _dispatch(
        self, agents: Sequence[PendingAgent], graphs: Mapping[str, FlowGraph]
    ) -> list[str]:
        record = self._record()
        plugin = read_plugin_name(self.plugin_dir)
        # The agents handed out by this call were the last ones counted.
        before = FileDispatchCounter(self.repo_root, self.state_dir).total() - len(agents)
        token = secrets.token_hex(_TOKEN_BYTES)
        lines = ["action: dispatch"]
        for number, agent in enumerate(agents, start=before + 1):
            node = graphs[record.flow].nodes.get(agent.node)
            if not isinstance(node, DispatchNode):
                raise ValueError(f"graph has no dispatch node '{agent.node}'")
            path = return_file(self.repo_root, self.state_dir, self.branch, agent.node)
            lines += [
                f"node: {agent.node}",
                f"agent: {plugin}:{agent.agent}",
                f"heartbeat: {self._heartbeat(agent, node)}  (#{number})",
                f"return_file: {path}",
                f"prompt: <<{token}",
                agent.prompt,
                token,
            ]
        return [*lines, self._then_returned(record)]

    def _wait(self, waiting: WaitNeeded) -> list[str]:
        return ["action: wait", f"waiting_for: {waiting}", self._then_returned(self._record())]

    def _record(self) -> TerminalRecord:
        record = TerminalRecordStore(self.repo_root, self.state_dir, self.branch).read()
        if record is None:
            raise ValueError("a step is open and the terminal record cannot be read")
        return record

    def _then_returned(self, record: TerminalRecord) -> str:
        return f"then: {self._command(RETURNED_COMMAND, '--step', record.step)}"

    def _heartbeat(self, agent: PendingAgent, node: DispatchNode) -> str:
        if agent.heartbeat:
            return agent.heartbeat
        if self.engine != DOCS_ENGINE:
            return node.heartbeat.replace("{iteration}", str(agent.iteration))
        progress = DocsProgressStore(self.repo_root, self.state_dir, self.branch)
        return agent_heartbeat(agent.node, node, progress)

    def _ended(self, outcome: EngineOutcome) -> list[str]:
        if outcome.kind == "handed_off":
            return self._done(outcome.next_entry)
        if outcome.kind == "park":
            unsafe = unsafe_parks(self.repo_root, self.state_dir, self.branch)
            if not unsafe:
                return self.ask()
            files = ", ".join(str(self.repo_root / rel) for rel in self._unsafe_files(unsafe))
            return [
                *self._stopped(UNSAFE_REASON, GO_ON_AFTER_EDITING, files),
                *(f"question: {self.repo_root / park.question}" for park in unsafe),
            ]
        if outcome.kind == "graph_stop":
            if self.engine != DOCS_ENGINE:
                return self._stopped(GRAPH_CHANGE_REASON, GO_ON)
            raise ValueError(outcome.detail or "the run's graphs have changed")
        reason = STOP_WORDS[outcome.kind]
        state = self.repo_root / self.state_dir
        if outcome.kind == "kill_switch":
            main_state = self.main_repo / read_config(self.main_repo).state_dir
            return self._stopped(reason, GO_ON_AFTER_DELETING, main_state / KILL_SWITCH_FILE)
        if outcome.kind == "stop":
            return self._stopped(reason, GO_ON_AFTER_DELETING, state / STOP_FILE)
        if outcome.kind == "pause":
            return self._stopped(reason, GO_ON_AFTER_DELETING, state / PAUSE_FILE)
        return self._stopped(reason, GO_ON)

    def _unsafe_files(self, parks: Sequence[OpenQuestion]) -> list[str]:
        """The repo-relative files to edit, each once."""
        if self.engine != USER_REVIEW_ENGINE:
            screened = _SCREENED_FILES[self.engine]
            return [screened.format(state_dir=self.state_dir, branch=self.branch)]
        # Only a review file removed during the call leaves no active round.
        review = round_review_path(self.state_dir, self.branch, self._active_round() or 1)
        named = [read_screened_files(self.repo_root, park.question) or (review,) for park in parks]
        return list(dict.fromkeys(rel for rels in named for rel in rels))

    def _active_round(self) -> int | None:
        return active_review_round(self.repo_root, self.state_dir, self.branch)

    def _tests_report(self) -> Sequence[str]:
        if self.engine != USER_REVIEW_ENGINE:
            return ()
        run = (self.repo_root, self.state_dir, self.branch)
        try:
            number = ledgers_round(*run)
            return () if number is None else report_lines(*run, number)
        except (OSError, ValueError, RecordError) as error:
            return (REPORT_UNREADABLE.format(cause=error),)

    def _waiting_review(self) -> list[str]:
        if self.engine != USER_REVIEW_ENGINE:
            return []
        waiting = waiting_round(self.repo_root, self.state_dir, self.branch)
        if waiting is None:
            return []
        path = round_review_path(self.state_dir, self.branch, waiting)
        return [REVIEW_WAITS.format(path=path, command=self.reentry_command)]

    def _stopped(self, reason: str, go_on: str, path: Path | str | None = None) -> list[str]:
        sentence = go_on.format(path=path, command=self.reentry_command)
        return ["action: stopped", f"reason: {reason}", f"go_on: {sentence}"]

    def _done(self, next_entry: str | None) -> list[str]:
        if next_entry is not None:
            findings = self.repo_root / self._open_findings(next_entry)
            return [
                "action: done",
                NEXT_LINE.format(entry=next_entry),
                FINDINGS_LINE.format(path=findings),
            ]
        summary = run_summary_path(self.repo_root, self.state_dir, self.branch)
        text = committed_text(self.repo_root, summary.relative_to(self.repo_root).as_posix())
        heading = _SUMMARY_HEADINGS[self.engine]
        if self.engine == USER_REVIEW_ENGINE:
            number = ledgers_round(self.repo_root, self.state_dir, self.branch)
            heading = heading.format(number=number)
        if text is None or not holds_section(text, heading):
            return ["action: done"]
        return ["action: done", f"summary: {summary}"]

    def _open_findings(self, entry: str) -> str:
        """The repo-relative list the session has to have fixed."""
        run = (self.repo_root, self.state_dir, self.branch)
        number = ledgers_round(*run)
        fixing = None if number is None else read_review_test_round(*run, number).fixing
        if fixing is None:
            raise ValueError(NO_OPEN_FINDING.format(entry=entry))
        return fixing

    def _command(self, verb: str, *more: str) -> str:
        return shlex.join(
            [
                "bash",
                str(self.flows.parent / WALKER_SCRIPT),
                verb,
                *("--engine", self.engine),
                *("--branch", self.branch),
                *("--plugin-dir", str(self.plugin_dir)),
                *more,
            ]
        )


def _notes(lines: Sequence[str]) -> list[str]:
    return [NOTE_LINE.format(line=encodable_line(" ".join(line.splitlines()))) for line in lines]


def _text(lines: Sequence[str]) -> str:
    return "".join(line + "\n" for line in lines)


def _given(value: str | None) -> str:
    """A value `parse` guarantees for the verb."""
    if value is None:
        raise ValueError("a required flag reached the command without a value")
    return value
