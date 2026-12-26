"""`terminal_call`: `devscene-flow-walker`'s `run` and `returned`, the two calls by which a session
in a terminal drives a docs catalog run, or a task run until its Run gates passed. Each runs the
engine until it needs an agent or an answer, until its time is up while a gate round runs, or until
the drive ends, and returns the one action to print.

The rule:
- Both hold the record's `lock()` for the whole call.
- `run` clears the record. Unless the kill switch or STOP is present, it then retires the unsafe
  parks and, with a question still open, answers `ask` with nothing driven.
- `returned` asks `host/terminal_record.py` → `refusal_of`, whose cause is a `TerminalRefusal` with
  nothing changed. This module makes no check of its own.
- The drive is `run_engine` with a new `TerminalDrive`. It binds no observations. It is given no job
  deadline, which only a GitHub job has.
  - On `docs` it runs the engine's whole table, then `end_drive` with `users_checkout` set.
  - On `task` it runs the setup row, the planning row, the implementation row and the parity,
    architecture, code and skeptic review rows and the Run gates row. It hands off at `E` when that
    entry is open after the reviews, since the interactive tests are the session's, which ticks `E`
    and types the command again; and once `G` is resolved, every row after it being the session's.
    With `E` skipped, one call goes from the last review to the gates. `graph_files` covers the
    whole table, as the ledger's graph hash does. `commit_run_reports` follows every end but agents
    needed, a wait and a fault. `end_drive` never runs, since the session goes on with the run.
- A gate round still running `CALL_SECONDS` after the call began ends the call, not the round. The
  time counts from the call's start, since a call may commit and push before its round.
  `call_seconds` reads `CALL_SECONDS_ENV` as `host/gate_round.py` → `gate_poll_seconds` reads its
  own: unset, empty or not a run of decimal digits is `CALL_SECONDS`, and a larger value is capped
  to it. It is a test-only override; a real run never sets it.
- A drive archives its answers whatever it ended in, agents needed and a wait included. A fault
  archives nothing.
  - On `docs`, the pairs that were answered when the drive began.
  - On `task`, exactly `TerminalDrive.consumed()`: the session reads a pair another phase raised
    later, and a writer has used its pair only once it returned.
- The text is one `note: <line>` per narrated line, then one action, each a `key: value` line:
  - `action: dispatch`; per agent `node:`, `agent: <plugin>:<agent>`, `heartbeat:` with its dispatch
    number, `return_file:` and `prompt: <<` followed by a token, the prompt's lines, and the token
    alone on a line; then `then:`, the `returned` command. The token is random per call, so no
    prompt can end its own block. One newline is added after each prompt. The heartbeat is
    `PendingAgent.heartbeat` where the row set one; else, on `task`, the graph node's with
    `PendingAgent.iteration`.
  - `action: wait`; `waiting_for:` with `WaitNeeded`'s line; then `then:`, the `returned` command
    with the new step's token. No agent is out.
  - `action: ask`; per open question `question:` and `answer_file:`; then `then:`, the `run`
    command.
  - `action: stopped`; `reason:`; `go_on:`, one sentence naming the file to delete or edit, if any,
    and the command to type; for `unsafe`, its `question:` lines, the file being the checklist on
    `docs` and the task prompt on `task`. An answer `stop` to changed graphs is `graph-change` on
    `task`, its last `note:` the outcome's detail; on `docs` it is a fault.
  - `action: done`; on `docs`, `summary:` when `HEAD` holds the run's section; on `task`, `next:`
    with the entry handed over: `E`, or the ledger's first open entry after `G`, when one is open.
  Every path is absolute.
- A `then:` command calls the `flow-walker.sh` beside `--flows`, each value quoted for a shell. It
  leaves out `--flows` and `--main-repo`, which that script adds from where it stands.
- A run with an unsafe park open is `unsafe`, whatever else is open: no reply lets it go on.

Deliberately not covered:
- The exit statuses and the stderr line: `commands/flow_walker.py`'s.
- The notes of a call that ends in a fault: they are not printed.
- An uncommitted run reports record another run left before a docs catalog run: no agent of that run
  adds to it, so it is not committed here, where the run driver's last commit would take it.
"""

import asyncio
import os
import re
import secrets
import shlex
import sys
import tempfile
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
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
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.docs_documents_dispatch import agent_heartbeat
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.drive_end import end_drive
from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.node_sessions import RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import (
    ARCHITECTURE_REVIEW_PHASE,
    BRANCH_REVIEW_PHASE,
    IMPLEMENTATION_PHASE,
    PARITY_REVIEW_PHASE,
    PHASE_TABLES,
    PLANNING_PHASE,
    RUN_GATES_PHASE,
    SETUP_TABLES,
    SKEPTIC_REVIEW_PHASE,
    Phase,
    table_graph_files,
)
from devscene_flow_host.host.run_control import (
    KILL_SWITCH_FILE,
    PAUSE_FILE,
    STOP_FILE,
    FileDispatchCounter,
    FileRunSignals,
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
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import DOCS_ENGINE, TASK_ENGINE
from devscene_flow_host.records.machine_paths import machine_needles
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.run_reports import (
    DOCS_CATALOG_HEADING,
    holds_section,
    run_summary_path,
)
from devscene_flow_host.records.text import encodable_line

WALKER_SCRIPT: Final = "flow-walker.sh"
NOTE_LINE: Final = "note: {line}"
UNSAFE_REASON: Final = "unsafe"
GRAPH_CHANGE_REASON: Final = "graph-change"
GO_ON: Final = "Type {command} to go on."
GO_ON_AFTER_DELETING: Final = "Delete {path}, then type {command} to go on."
GO_ON_AFTER_EDITING: Final = "Edit {path}, then type {command} to go on."
NO_OPEN_QUESTION: Final = "the run is parked and no question is open; type {command} again"
# The rows a terminal drives of each engine's table.
_TABLES: Final[Mapping[str, tuple[Phase, ...]]] = {
    DOCS_ENGINE: PHASE_TABLES[DOCS_ENGINE],
    TASK_ENGINE: (
        PLANNING_PHASE,
        IMPLEMENTATION_PHASE,
        PARITY_REVIEW_PHASE,
        ARCHITECTURE_REVIEW_PHASE,
        BRANCH_REVIEW_PHASE,
        SKEPTIC_REVIEW_PHASE,
        RUN_GATES_PHASE,
    ),
}
# The file each engine's screen reads.
_SCREENED_FILES: Final[Mapping[str, str]] = {
    DOCS_ENGINE: DOCS_CHECKLIST,
    TASK_ENGINE: TASK_PROMPT,
}
CALL_SECONDS: Final = 300.0
CALL_SECONDS_ENV: Final = "PD_TERMINAL_CALL_SECS"
_TOKEN_BYTES: Final = 8
_DECIMAL: Final = re.compile("[0-9]+")


class TerminalRefusal(Exception):
    """A `returned` call that may not go on; its message is the one-line cause."""


def call_seconds(environ: Mapping[str, str]) -> float:
    raw = environ.get(CALL_SECONDS_ENV, "")
    if _DECIMAL.fullmatch(raw) is None:
        return CALL_SECONDS
    return min(float(int(raw, 10)), CALL_SECONDS)


def terminal_call(invocation: Invocation, repo_root: Path) -> str:
    ends_at = time.monotonic() + call_seconds(os.environ)
    call = _Call(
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
            store.clear()
            if not call.halted():
                retire_unsafe_parks(repo_root, call.state_dir, call.branch)
                if questions_to_ask(repo_root, call.state_dir, call.branch):
                    return _text(call.ask())
        return call.drive()


@dataclass(frozen=True)
class _Call:
    """One call's engine and places; every path is absolute. `ends_at` is on `time.monotonic`'s
    clock."""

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

    def drive(self) -> str:
        rows = SETUP_TABLES[self.engine] + _TABLES[self.engine]
        graphs = {phase.flow: phase_graph(self.flows, phase) for phase in rows}
        run = (self.repo_root, self.state_dir, self.branch)
        answered = [pair.index for pair in read_answered_pairs(*run)]
        narrated: list[str] = []
        terminal = TerminalDrive(*run, narrate=narrated.append)
        scratch = Path(tempfile.mkdtemp(prefix="devscene-terminal-run."))
        ended: EngineOutcome | AgentsNeeded | WaitNeeded
        try:
            ended = asyncio.run(self._driven(terminal, graphs, scratch))
        except (AgentsNeeded, WaitNeeded) as needed:
            ended = needed
        finally:
            remove_scratch(scratch)
        archive_answered(*run, terminal.consumed() if self.engine == TASK_ENGINE else answered)
        if isinstance(ended, AgentsNeeded):
            action = self._dispatch(terminal.pending(), graphs)
        elif isinstance(ended, WaitNeeded):
            action = self._wait(ended)
        else:
            action = self._ended(ended)
            if ended.kind == "graph_stop" and ended.detail is not None:
                narrated.append(ended.detail)
        notes = [
            NOTE_LINE.format(line=encodable_line(" ".join(line.splitlines()))) for line in narrated
        ]
        return _text([*notes, *action])

    async def _driven(
        self, terminal: TerminalDrive, graphs: Mapping[str, FlowGraph], scratch: Path
    ) -> EngineOutcome:
        setup = SETUP_TABLES[self.engine]
        environ = {name: value for name, value in os.environ.items() if name != DEADLINE_ENV}
        outcome = await run_engine(
            EngineRequest(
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
                observations=Observations(),
                engine=self.engine,
                table=_TABLES[self.engine],
                setup=setup,
                graphs=graphs,
                graph_files=table_graph_files(self.flows, setup + PHASE_TABLES[self.engine]),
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
        )
        if self.engine == TASK_ENGINE:
            not_committed = await commit_run_reports(
                commit_wrapper_path(self.main_repo), self.repo_root, self.state_dir, self.branch
            )
            if not_committed is not None:
                terminal.narrate(not_committed)
            return outcome
        return await end_drive(
            outcome,
            worktree=self.repo_root,
            main_repo=self.main_repo,
            state_dir=self.state_dir,
            branch=self.branch,
            environ=environ,
            drive_narrate=terminal.narrate,
            checks_narrate=terminal.narrate,
            users_checkout=True,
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
        if self.engine == TASK_ENGINE:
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
            screened = _SCREENED_FILES[self.engine].format(
                state_dir=self.state_dir, branch=self.branch
            )
            return [
                *self._stopped(UNSAFE_REASON, GO_ON_AFTER_EDITING, self.repo_root / screened),
                *(f"question: {self.repo_root / park.question}" for park in unsafe),
            ]
        if outcome.kind == "graph_stop":
            if self.engine == TASK_ENGINE:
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

    def _stopped(self, reason: str, go_on: str, path: Path | None = None) -> list[str]:
        sentence = go_on.format(path=path, command=self.reentry_command)
        return ["action: stopped", f"reason: {reason}", f"go_on: {sentence}"]

    def _done(self, next_entry: str | None) -> list[str]:
        if self.engine == TASK_ENGINE:
            following = [] if next_entry is None else [NEXT_LINE.format(entry=next_entry)]
            return ["action: done", *following]
        summary = run_summary_path(self.repo_root, self.state_dir, self.branch)
        text = committed_text(self.repo_root, summary.relative_to(self.repo_root).as_posix())
        if text is None or not holds_section(text, DOCS_CATALOG_HEADING):
            return ["action: done"]
        return ["action: done", f"summary: {summary}"]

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


def _text(lines: Sequence[str]) -> str:
    return "".join(line + "\n" for line in lines)


def _given(value: str | None) -> str:
    """A value `parse` guarantees for the verb."""
    if value is None:
        raise ValueError("a required flag reached the command without a value")
    return value
