"""The `devscene-run-driver` command: one drive of a branch's run over an engine's phase table,
launched by the watcher, answering it with a status and its stdout lines.

The rule: the command line is
`--engine <engine> --branch --worktree --main-repo --plugin-dir --flows --log --formatter
[--plugin-dir-added] [--remote-skipped <ids>] -- <agent_cli> [<shared session flag>…]`, each
`REQUIRED_FLAGS` flag required with a non-empty value, a repeated flag keeping its last value, and
an `--engine` not in `ENGINES` — `task`, `user_review`, `docs` — a usage fault. `--remote-skipped`
is optional, with a non-empty value: `REMOTE_SKIPPED_NONE` is `()`, any other value is split on
`,` and each id must be in `host/ledger_creation.py` → `REMOTE_SKIPPABLE`; the ids reach the setup
row's `write_ledger` node, which records them on the ledger it creates. The command answers:
- `0`: the run handed off. Stdout is exactly `consumed:`, then ` <i>` per consumed index, then a
  newline, then `next: done` and a newline, on every engine.
- `3`: a clean stop, its files written. Stdout is exactly `stopped: <kind>` and a newline, `<kind>`
  one of `STOP_WORDS`' values — `unfinished`, `park`, `pause`, `budget`, `undelivered`, `stop`,
  `kill-switch` — `unfinished` being a docs catalog run that ended with a checklist entry left
  open, `phases.docs` found off included, which the next launch tries again, and `park` the
  engine's, the end-of-run step's or a held push's of the two checks below, and only the engine's
  may have a `held:` line;
  then, when `EngineOutcome.consumed` is non-empty, `consumed:`, ` <i>` per index and a newline;
  then, when `EngineOutcome.held` is non-empty — only on `park` — `held:`, ` <i>` per index and a
  newline.
- `2`: a fault — a `graph_stop` outcome, its cause the outcome's `detail`; a `UsageError`; a
  `RecordError`, `GraphError`, `CommitPointError` or `OSError`; a `ValueError` or `LookupError`;
  any other exception, as `internal error: <type>: <message>`. Stderr carries one
  `run-driver: <cause>` line, a newline in the cause flattened, stdout nothing, and once `--log` is
  known the cause is narrated to it.
No exception but `KeyboardInterrupt` and `SystemExit` escapes `main`. The steps run in order: the
command line; each setup row's and table row's graph, `graph_file(flows, phase)`, loaded and
declaring its row's flow; the worktree's `stateDir` and the main checkout's commit wrapper; a
scratch directory, removed file by file and then itself, never recursively; `Observations.bind`,
its record `RECORD_FILENAME` in the log's `planning_directory`, so it outlives a killed drive, and
its closing label the engine's row of `host/observations.py` → `CLOSING_LABELS` — skipped on the
`docs` engine, whose drive binds no observations and so writes and commits no observations file;
`run_engine`, which checks the branch, then calls `Observations.start`, then runs the rows, each
row's `NodeSessions` handed one `RunReportsTarget` over the worktree, `stateDir`, branch and
`machine_needles` of the roots `ObservationsTarget` names; then, whichever way the drive ends —
a park and a hand-off included — `Observations.finish`, which commits the file, then
`commit_run_reports` through the same wrapper, a returned line narrated under `DRIVE_NARRATION`,
so a resumed job finds the record committed. Each row's own commit of the record is
`run_engine`'s, so this drive-end commit commits whatever those left uncommitted: a record a
refused row commit left untracked, never the reports of a row whose refused commit put the record
back to its bytes at `HEAD`. Then, on every engine and only when the drive handed off, three steps
in this order: `held_push_paths`, since those two commits' pushes may be held and no row follows to
notice; the end-of-run step; and, only when that step passed, `held_push_paths` again, for the
fixes it committed. Either check finding a held push asks for it through `park_held_push`, narrated
under `DRIVE_NARRATION`, and answers `stopped: park`, the first with no end-of-run check run; after
a step that parked, the next drive's start finds the held push. A check's `PushPointError` is a
fault. STOP and PAUSE are not read here. The step, `run_end_of_run_step`, runs the configured
end-of-run checks, so they cover the files those two commits land and, on the `docs` engine, the
section of the run summary the documents row committed. `passed` answers the hand-off, `park`
answers `stopped: park`, each with the step's `consumed` added to the engine's without duplicates.
**Nothing that writes a file on the branch may run after the step**: the one file written after it
is a held push's question, under the ignored clarifications directory. Narration is appended to
`--log`: a row's lines under its phase's prefix — `[setup-drive] ` for the setup row,
whose `write_ledger` node creates the ledger on a fresh drive and which creates none on the `docs`
engine, `[catalog-drive] ` for that engine's documents row, `[plan-drive] ` for the planning row,
`[impl-drive] ` for the implementation row,
`[gates-drive] ` for the Run gates row, `[docs-drive] ` for the docs-survey row, `[stats-drive] `
for the statistics row, `[obs-drive] ` for the observations row, `[digest-drive] ` for the
clarification-digest row, `[complete-drive] ` for the run-complete row, and on the `user_review`
engine `[fixplan-drive] ` for the fix-planning row, `[fixes-drive] ` for the fix row,
`[uitests-drive] ` for the UI-test plan row, `[roundgates-drive] ` for the round's Run gates
row, `[rounddocs-drive] ` for the round's docs row, `[roundstats-drive] ` for the round's
statistics row, `[roundobs-drive] ` for the round's observations row, `[rounddigest-drive] ` for
the round's clarification-digest row and `[roundcomplete-drive] ` for the round's completion row —
the end-of-run step's under `END_OF_RUN_NARRATION`, `[checks-drive] `, and the driver's own lines,
a fault's cause included, under `DRIVE_NARRATION`, `[run-drive] `.

Deliberately not covered:
- The phase loop, the graph-change gate and acting on each row's exit: `host/engine_run.py`'s.
- Reading any record: `records`'.
- What the end-of-run step checks, fixes, commits and asks: `host/end_of_run_step.py`'s.
- When a push is held, and the question's text: `host/held_push.py`'s.
"""

import asyncio
import contextlib
import os
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, TextIO

from graphscene import FlowGraph, GraphError, load_graph_file

from devscene_flow_host.host.commit_points import CommitPointError, commit_wrapper_path
from devscene_flow_host.host.end_of_run_step import EndOfRunRequest, run_end_of_run_step
from devscene_flow_host.host.engine_run import (
    DRIVE_NARRATION,
    NEXT_DONE,
    EngineOutcome,
    EngineRequest,
    run_engine,
)
from devscene_flow_host.host.held_push import held_push_paths, park_held_push
from devscene_flow_host.host.ledger_creation import REMOTE_SKIPPABLE
from devscene_flow_host.host.node_sessions import RunReportsTarget, planning_directory
from devscene_flow_host.host.observations import (
    CLOSING_LABELS,
    RECORD_FILENAME,
    Observations,
    ObservationsTarget,
)
from devscene_flow_host.host.phases import (
    ENGINES,
    PHASE_TABLES,
    SETUP_TABLES,
    Phase,
    graph_file,
    table_graph_files,
)
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.run_reports import commit_run_reports
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import DOCS_ENGINE
from devscene_flow_host.records.machine_paths import machine_needles

PROGRAM: Final = "devscene-run-driver"
PREFIX: Final = "run-driver: "
ENGINE_FLAG: Final = "--engine"
SEPARATOR: Final = "--"
PLUGIN_DIR_ADDED: Final = "--plugin-dir-added"
REMOTE_SKIPPED_FLAG: Final = "--remote-skipped"
REMOTE_SKIPPED_NONE: Final = "none"
UNKNOWN_REMOTE_SKIPPED: Final = "unknown " + REMOTE_SKIPPED_FLAG + " id '{id}' (known: {known})"
REQUIRED_FLAGS: Final = (
    ENGINE_FLAG,
    "--branch",
    "--worktree",
    "--main-repo",
    "--plugin-dir",
    "--flows",
    "--log",
    "--formatter",
)
UNKNOWN_ENGINE: Final = "unknown engine '{engine}' (known: {known})"
CONSUMED_LINE: Final = "consumed:"
HELD_LINE: Final = "held:"
NEXT_LINE: Final = "next: {entry}"
STOPPED_LINE: Final = "stopped: {kind}"
STOP_WORDS: Final[Mapping[StopKind, str]] = {
    "unfinished": "unfinished",
    "park": "park",
    "pause": "pause",
    "budget": "budget",
    "undelivered": "undelivered",
    "stop": "stop",
    "kill_switch": "kill-switch",
}
HANDED_OFF_STATUS: Final = 0
FAULT_STATUS: Final = 2
STOPPED_STATUS: Final = 3
END_OF_RUN_NARRATION: Final = "[checks-drive] "


class UsageError(Exception):
    """A refused command line; its message is the cause without `PREFIX`."""


class GraphStopped(Exception):
    """A `graph_stop` outcome; its message is the outcome's `detail`."""


@dataclass(frozen=True)
class Invocation:
    engine: str
    branch: str
    worktree: Path
    main_repo: Path
    plugin_dir: Path
    flows: Path
    log: Path
    formatter: str
    plugin_dir_added: bool
    remote_skipped: tuple[str, ...]
    command: tuple[str, ...]
    shared_args: tuple[str, ...]


def parse(argv: Sequence[str]) -> Invocation:
    values: dict[str, str] = {}
    added = False
    rest = list(argv)
    while rest and rest[0] != SEPARATOR:
        flag = rest.pop(0)
        if flag == PLUGIN_DIR_ADDED:
            added = True
            continue
        if flag not in REQUIRED_FLAGS and flag != REMOTE_SKIPPED_FLAG:
            raise UsageError(f"unknown flag '{flag}'")
        if not rest or rest[0] == SEPARATOR:
            raise UsageError(f"{flag} needs a value")
        values[flag] = rest.pop(0)
    if not rest:
        raise UsageError(f"missing '{SEPARATOR}' and the agent CLI after it")
    rest.pop(0)
    if not rest or not rest[0]:
        raise UsageError(f"missing the agent CLI after '{SEPARATOR}'")
    for flag in REQUIRED_FLAGS:
        if flag not in values:
            raise UsageError(f"missing {flag}")
        if not values[flag]:
            raise UsageError(f"{flag} needs a non-empty value")
    engine = values[ENGINE_FLAG]
    if engine not in ENGINES:
        raise UsageError(UNKNOWN_ENGINE.format(engine=engine, known=", ".join(ENGINES)))
    remote_skipped = _remote_skipped(values.get(REMOTE_SKIPPED_FLAG))
    return Invocation(
        engine=engine,
        branch=values["--branch"],
        worktree=Path(values["--worktree"]),
        main_repo=Path(values["--main-repo"]),
        plugin_dir=Path(values["--plugin-dir"]),
        flows=Path(values["--flows"]),
        log=Path(values["--log"]),
        formatter=values["--formatter"],
        plugin_dir_added=added,
        remote_skipped=remote_skipped,
        command=(rest[0],),
        shared_args=tuple(rest[1:]),
    )


def _remote_skipped(value: str | None) -> tuple[str, ...]:
    if value is None or value == REMOTE_SKIPPED_NONE:
        return ()
    if not value:
        raise UsageError(f"{REMOTE_SKIPPED_FLAG} needs a non-empty value")
    ids = tuple(value.split(","))
    for phase_id in ids:
        if phase_id not in REMOTE_SKIPPABLE:
            raise UsageError(
                UNKNOWN_REMOTE_SKIPPED.format(id=phase_id, known=", ".join(REMOTE_SKIPPABLE))
            )
    return ids


def main(
    argv: Sequence[str] | None = None,
    *,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    arguments = list(sys.argv[1:] if argv is None else argv)
    narrator: Callable[[str], Callable[[str], None]] | None = None
    try:
        invocation = parse(arguments)
        narrator = _narrator(invocation.log)
        status, text = _run(invocation, narrator)
    except Exception as error:
        cause = " ".join(failure(error).splitlines())
        if narrator is not None:
            with contextlib.suppress(OSError):
                narrator(DRIVE_NARRATION)(cause)
        err.write(PREFIX + cause + "\n")
        return FAULT_STATUS
    out.write(text)
    return status


def failure(error: BaseException) -> str:
    if isinstance(error, GraphError):
        return str(error.violations[0])
    if isinstance(
        error,
        (
            GraphStopped,
            UsageError,
            RecordError,
            CommitPointError,
            OSError,
            ValueError,
            LookupError,
        ),
    ):
        return str(error)
    return f"internal error: {type(error).__name__}: {error}"


def answer(outcome: EngineOutcome) -> tuple[int, str]:
    """Raises `GraphStopped` for a `graph_stop` outcome, which `main` answers as a fault."""
    consumed = CONSUMED_LINE + "".join(f" {i}" for i in outcome.consumed) + "\n"
    if outcome.kind == "graph_stop":
        raise GraphStopped(outcome.detail or "")
    if outcome.kind == "handed_off":
        return HANDED_OFF_STATUS, consumed + NEXT_LINE.format(entry=NEXT_DONE) + "\n"
    text = STOPPED_LINE.format(kind=STOP_WORDS[outcome.kind]) + "\n"
    if outcome.consumed:
        text += consumed
    if outcome.held:
        text += HELD_LINE + "".join(f" {i}" for i in outcome.held) + "\n"
    return STOPPED_STATUS, text


def _narrator(log: Path) -> Callable[[str], Callable[[str], None]]:
    def narrator(prefix: str) -> Callable[[str], None]:
        def narrate(line: str) -> None:
            with log.open("a", encoding="utf-8") as handle:
                handle.write(prefix + line + "\n")

        return narrate

    return narrator


def _run(
    invocation: Invocation, narrator: Callable[[str], Callable[[str], None]]
) -> tuple[int, str]:
    table = PHASE_TABLES[invocation.engine]
    setup = SETUP_TABLES[invocation.engine]
    graphs = {phase.flow: _graph(invocation.flows, phase) for phase in setup + table}
    state_dir = read_config(invocation.worktree).state_dir
    wrapper = commit_wrapper_path(invocation.main_repo)
    scratch = Path(tempfile.mkdtemp(prefix=PROGRAM + "."))
    try:
        return asyncio.run(
            _drive(invocation, setup, table, graphs, state_dir, wrapper, scratch, narrator)
        )
    finally:
        _remove_scratch(scratch)


async def _drive(
    invocation: Invocation,
    setup: tuple[Phase, ...],
    table: tuple[Phase, ...],
    graphs: Mapping[str, FlowGraph],
    state_dir: str,
    wrapper: Path,
    scratch: Path,
    narrator: Callable[[str], Callable[[str], None]],
) -> tuple[int, str]:
    drive = narrator(DRIVE_NARRATION)
    home = os.environ.get("HOME")
    observations = Observations()
    if invocation.engine != DOCS_ENGINE:
        observations.bind(
            ObservationsTarget(
                repo_root=invocation.worktree,
                main_repo=invocation.main_repo,
                state_dir=state_dir,
                branch=invocation.branch,
                wrapper=wrapper,
                record=planning_directory(invocation.log) / RECORD_FILENAME,
                home=home,
                now=datetime.now(UTC),
                log=drive,
                closing_label=CLOSING_LABELS[invocation.engine],
            )
        )
    run_reports = RunReportsTarget(
        repo_root=invocation.worktree,
        state_dir=state_dir,
        branch=invocation.branch,
        # `Observations.start` logs a dropped needle of these same roots; logging it here too
        # would repeat the line.
        needles=machine_needles(
            worktree=str(invocation.worktree),
            main_repo=str(invocation.main_repo),
            home=home,
            log=lambda _line: None,
        ),
    )
    request = EngineRequest(
        branch=invocation.branch,
        worktree=invocation.worktree,
        main_repo=invocation.main_repo,
        plugin_dir=invocation.plugin_dir,
        log_path=invocation.log,
        formatter=invocation.formatter,
        plugin_dir_added=invocation.plugin_dir_added,
        remote_skipped=invocation.remote_skipped,
        command=invocation.command,
        shared_args=invocation.shared_args,
        environ=os.environ,
        venv=Path(sys.prefix) if sys.prefix != sys.base_prefix else None,
        scratch=scratch,
        observations=observations,
        engine=invocation.engine,
        table=table,
        setup=setup,
        graphs=graphs,
        graph_files=table_graph_files(invocation.flows, setup + table),
        narrator=narrator,
        run_reports=run_reports,
    )
    try:
        outcome = await run_engine(request)
    finally:
        await observations.finish()
        not_committed = await commit_run_reports(
            wrapper, invocation.worktree, state_dir, invocation.branch
        )
        if not_committed is not None:
            drive(not_committed)
    if outcome.kind == "handed_off":
        outcome = await _park_if_push_held(outcome, invocation, state_dir, drive)
    if outcome.kind == "handed_off":
        outcome = await _end_of_run(
            outcome,
            EndOfRunRequest(
                worktree=invocation.worktree,
                main_repo=invocation.main_repo,
                state_dir=state_dir,
                branch=invocation.branch,
                environ=os.environ,
                narrate=narrator(END_OF_RUN_NARRATION),
            ),
        )
        if outcome.kind == "handed_off":
            outcome = await _park_if_push_held(outcome, invocation, state_dir, drive)
    return answer(outcome)


async def _park_if_push_held(
    outcome: EngineOutcome,
    invocation: Invocation,
    state_dir: str,
    narrate: Callable[[str], None],
) -> EngineOutcome:
    paths = await held_push_paths(invocation.main_repo, invocation.worktree, narrate)
    if not paths:
        return outcome
    park_held_push(
        repo_root=invocation.worktree,
        state_dir=state_dir,
        branch=invocation.branch,
        paths=paths,
        narrate=narrate,
    )
    return EngineOutcome("park", consumed=outcome.consumed)


async def _end_of_run(outcome: EngineOutcome, request: EndOfRunRequest) -> EngineOutcome:
    step = await run_end_of_run_step(request)
    consumed = tuple(dict.fromkeys((*outcome.consumed, *step.consumed)))
    if step.kind == "park":
        return EngineOutcome("park", consumed=consumed)
    return replace(outcome, consumed=consumed)


def _graph(flows: Path, phase: Phase) -> FlowGraph:
    path = graph_file(flows, phase)
    if not path.is_file():
        raise FileNotFoundError(f"no planning graph at {path}")
    try:
        graph = load_graph_file(path)
    except GraphError as error:
        raise ValueError(f"cannot load {path}: {failure(error)}") from None
    if graph.flow != phase.flow:
        raise ValueError(f"graph {path} declares flow '{graph.flow}', not '{phase.flow}'")
    return graph


def _remove_scratch(scratch: Path) -> None:
    with contextlib.suppress(OSError):
        for entry in scratch.iterdir():
            with contextlib.suppress(OSError):
                entry.unlink()
        scratch.rmdir()


if __name__ == "__main__":
    raise SystemExit(main())
