"""`terminal_call`: `devscene-flow-walker`'s `run` and `returned`, the two calls by which a session
in a terminal drives a docs catalog run. Each runs the engine until it needs an agent or an answer,
or until the run ends, and returns the one action to print.

The rule:
- Both hold the record's `lock()` for the whole call.
- `run` clears the record. Unless the kill switch or STOP is present, it then retires the unsafe
  parks and, with a question still open, answers `ask` with nothing driven.
- `returned` asks `host/terminal_record.py` → `refusal_of`, whose cause is a `TerminalRefusal` with
  nothing changed. This module makes no check of its own.
- The drive is `run_engine` with a new `TerminalDrive`, then `end_drive` with `users_checkout` set.
  It binds no observations. It is given no job deadline, which only a GitHub job has.
- The pairs that were answered when the drive began are archived whatever it ended in, agents needed
  included. A fault archives nothing.
- The text is one `note: <line>` per narrated line, then one action, each a `key: value` line:
  - `action: dispatch`; per agent `node:`, `agent: <plugin>:<agent>`, `heartbeat:` with its dispatch
    number, `return_file:` and `prompt: <<` followed by a token, the prompt's lines, and the token
    alone on a line; then `then:`, the `returned` command. The token is random per call, so no
    prompt can end its own block. One newline is added after each prompt.
  - `action: ask`; per open question `question:` and `answer_file:`; then `then:`, the `run`
    command.
  - `action: stopped`; `reason:`; `go_on:`, one sentence naming the file to delete or edit, if any,
    and the command to type; for `unsafe`, its `question:` lines.
  - `action: done`; `summary:` when `HEAD` holds the run's section.
  Every path is absolute.
- A `then:` command calls the `flow-walker.sh` beside `--flows`, each value quoted for a shell. It
  leaves out `--flows` and `--main-repo`, which that script adds from where it stands.
- A run with an unsafe park open is `unsafe`, whatever else is open: no reply lets it go on.

Deliberately not covered:
- The exit statuses and the stderr line: `commands/flow_walker.py`'s.
- The notes of a call that ends in a fault: they are not printed.
- An uncommitted run reports record another run left: no agent of a docs catalog run adds to it, so
  it is not committed here, where the run driver's last commit would take it.
"""

import asyncio
import os
import secrets
import shlex
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import DispatchNode, FlowGraph

from devscene_flow_host.commands.arguments import RETURNED_COMMAND, RUN_COMMAND, Invocation
from devscene_flow_host.commands.run_driver import STOP_WORDS, phase_graph, remove_scratch
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.drive_end import end_drive
from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.node_sessions import RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import (
    DOCS_CATALOG_PHASE,
    PHASE_TABLES,
    SETUP_TABLES,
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
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_questions import (
    archive_answered,
    questions_to_ask,
    retire_unsafe_parks,
    unsafe_parks,
)
from devscene_flow_host.host.terminal_record import TerminalRecordStore, refusal_of, return_file
from devscene_flow_host.host.time_budget import DEADLINE_ENV
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import DOCS_ENGINE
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
GO_ON: Final = "Type {command} to go on."
GO_ON_AFTER_DELETING: Final = "Delete {path}, then type {command} to go on."
GO_ON_AFTER_EDITING: Final = "Edit {path}, then type {command} to go on."
NO_OPEN_QUESTION: Final = "the run is parked and no question is open; type {command} again"
_COMMAND: Final = REENTRY_COMMANDS[DOCS_ENGINE]
_TOKEN_BYTES: Final = 8


class TerminalRefusal(Exception):
    """A `returned` call that may not go on; its message is the one-line cause."""


def terminal_call(invocation: Invocation, repo_root: Path) -> str:
    call = _Call(
        repo_root=repo_root,
        state_dir=read_config(repo_root).state_dir,
        branch=_given(invocation.branch),
        plugin_dir=repo_root / _given(invocation.plugin_dir),
        main_repo=repo_root / _given(invocation.main_repo),
        flows=repo_root / _given(invocation.flows),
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
                reentry_command=_COMMAND,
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
    """One call's places; every path is absolute."""

    repo_root: Path
    state_dir: str
    branch: str
    plugin_dir: Path
    main_repo: Path
    flows: Path

    def halted(self) -> bool:
        signals = FileRunSignals(self.repo_root, self.state_dir)
        return kill_switch_present(self.main_repo) or signals.stop_requested()

    def drive(self) -> str:
        rows = SETUP_TABLES[DOCS_ENGINE] + PHASE_TABLES[DOCS_ENGINE]
        graphs = {phase.flow: phase_graph(self.flows, phase) for phase in rows}
        run = (self.repo_root, self.state_dir, self.branch)
        answered = [pair.index for pair in read_answered_pairs(*run)]
        narrated: list[str] = []
        terminal = TerminalDrive(*run, narrate=narrated.append)
        scratch = Path(tempfile.mkdtemp(prefix="devscene-terminal-run."))
        outcome: EngineOutcome | None
        try:
            outcome = asyncio.run(self._driven(terminal, graphs, scratch))
        except AgentsNeeded:
            outcome = None
        finally:
            remove_scratch(scratch)
        archive_answered(*run, answered)
        if outcome is None:
            action = self._dispatch(terminal.pending(), graphs)
        else:
            action = self._ended(outcome)
        notes = [
            NOTE_LINE.format(line=encodable_line(" ".join(line.splitlines()))) for line in narrated
        ]
        return _text([*notes, *action])

    async def _driven(
        self, terminal: TerminalDrive, graphs: Mapping[str, FlowGraph], scratch: Path
    ) -> EngineOutcome:
        setup, table = SETUP_TABLES[DOCS_ENGINE], PHASE_TABLES[DOCS_ENGINE]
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
                engine=DOCS_ENGINE,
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
            )
        )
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
            raise ValueError(NO_OPEN_QUESTION.format(command=_COMMAND))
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
        record = TerminalRecordStore(self.repo_root, self.state_dir, self.branch).read()
        if record is None:
            raise ValueError("an agent is needed and the terminal record cannot be read")
        plugin = read_plugin_name(self.plugin_dir)
        iteration = str(self._iteration(record.flow))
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
                f"heartbeat: {node.heartbeat.replace('{iteration}', iteration)}  (#{number})",
                f"return_file: {path}",
                f"prompt: <<{token}",
                agent.prompt,
                token,
            ]
        return [*lines, f"then: {self._command(RETURNED_COMMAND, '--step', record.step)}"]

    def _iteration(self, flow: str) -> int:
        """The revisions the document has had, as the documents row's own heartbeat counts them."""
        if flow != DOCS_CATALOG_PHASE.flow:
            return 0
        progress = DocsProgressStore(self.repo_root, self.state_dir, self.branch).read()
        return 0 if progress is None else progress.fixes

    def _ended(self, outcome: EngineOutcome) -> list[str]:
        if outcome.kind == "handed_off":
            return self._done()
        if outcome.kind == "park":
            unsafe = unsafe_parks(self.repo_root, self.state_dir, self.branch)
            if not unsafe:
                return self.ask()
            checklist = DOCS_CHECKLIST.format(state_dir=self.state_dir, branch=self.branch)
            return [
                *_stopped(UNSAFE_REASON, GO_ON_AFTER_EDITING, self.repo_root / checklist),
                *(f"question: {self.repo_root / park.question}" for park in unsafe),
            ]
        if outcome.kind == "graph_stop":
            raise ValueError(outcome.detail or "the run's graphs have changed")
        reason = STOP_WORDS[outcome.kind]
        state = self.repo_root / self.state_dir
        if outcome.kind == "kill_switch":
            main_state = self.main_repo / read_config(self.main_repo).state_dir
            return _stopped(reason, GO_ON_AFTER_DELETING, main_state / KILL_SWITCH_FILE)
        if outcome.kind == "stop":
            return _stopped(reason, GO_ON_AFTER_DELETING, state / STOP_FILE)
        if outcome.kind == "pause":
            return _stopped(reason, GO_ON_AFTER_DELETING, state / PAUSE_FILE)
        return _stopped(reason, GO_ON)

    def _done(self) -> list[str]:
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
                *("--engine", DOCS_ENGINE),
                *("--branch", self.branch),
                *("--plugin-dir", str(self.plugin_dir)),
                *more,
            ]
        )


def _stopped(reason: str, go_on: str, path: Path | None = None) -> list[str]:
    sentence = go_on.format(path=path, command=_COMMAND)
    return ["action: stopped", f"reason: {reason}", f"go_on: {sentence}"]


def _text(lines: Sequence[str]) -> str:
    return "".join(line + "\n" for line in lines)


def _given(value: str | None) -> str:
    """A value `parse` guarantees for the verb."""
    if value is None:
        raise ValueError("a required flag reached the command without a value")
    return value
