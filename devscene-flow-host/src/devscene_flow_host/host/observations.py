"""The run driver's improvement observations: the owner of the branch's file
`<state_dir>/improvement_observations/<branch>.md` while a drive runs. The file is created on
request, rewritten whole on every change and committed as the `observations` artifact.

The rule:
- An entry is `## <problem>` / `- **category:**` / `- **evidence:**` / `- **cost this run:**`. The
  category must be one of `CATEGORIES`, each text is flattened to one line (`\\r` and `\\n` become
  spaces) and an empty problem is refused. `add` appends one; `put` replaces this drive's entry for
  its key in place; `add_once` adds nothing when the file already has the line `## <problem>`.
- `add_closing` holds one entry under a round label, a line opening `ROUND_LABEL_PREFIX`; any other
  label is a `ValueError`. It adds nothing and returns `False` when the entry's `## <problem>` line
  is already in that label's block: the lines after the line equal to the label in what the file
  held before this drive, up to the next line opening `# `, or this drive's held entries under the
  same label. The same line anywhere else does not count.
- `count_refused` and `report_stale` each keep one `tooling-gap` entry per drive through `put`. The
  first tallies refused calls and the sessions that had them per agent, in agent name order. The
  second joins the drive's distinct stale or missing conventions-document items with `; `, less any
  item whose text, rewritten as below, the file held before this drive; with none left it adds
  nothing. Both live here because one drive builds a `NodeSessions` per row.
- `session_started` and `session_ended` keep one `flow-efficiency` entry per drive through `put`,
  the session table: a session's row is `<seq> <node> <agent> running` until `session_ended`
  replaces it. An end with no seq, or whose seq has no row, appends its row.
- The drive's work redone after a resume is one `flow-efficiency` entry through `put`. `start` puts
  it when `interrupted()` is not empty. Only the first `note_restore` of a drive acts, also when its
  line is `None`: a line joins that evidence, or makes the entry alone. A later row's restore
  follows work this same drive did, so later calls do nothing.
- `bind` does no I/O. Until `start`, entries stay in memory. After it, each change writes the record
  and then the file before the call returns, with no `await` between, so concurrent tasks lose
  nothing. On an unbound object `start` and `finish` do nothing and `commit` is a
  `CommitPointError`.
- The file is what it held before this drive, less a trailing `closing_label`; then this drive's
  section, `# Run driver — <UTC ts>` and its entries, present only once it has an entry or when this
  drive created the file; then each round label's held entries, at the end of that label's block
  where the earlier text holds the label line, otherwise as the label line, a blank line and the
  entries; then the target's `closing_label`. With an empty closing label no label line is
  written, and one the file already holds stays where it is. A file that needs no change is not
  rewritten. A held entry and its label line are rewritten and scrubbed as every entry is.
- A held entry reaches no commit but `commit`'s: the record never holds one, and `finish` first
  drops every held entry not yet committed and rewrites the file without it; when that rewrite
  fails it commits nothing. `commit` lands held entries like any other and `put_back` treats them
  like any other.
- `start` drops from the file each line opening `ROUND_LABEL_PREFIX` that the file at `HEAD` does
  not hold as a line, a file `HEAD` does not hold holding none, with every line after it up to the
  next line opening `# `, before the text becomes this drive's base, and rewrites the file. Each
  drop is one `DROPPED_LINE` log line. A failure to read the file at `HEAD` is one `observations: `
  log line and drops nothing. A file with no such line is not compared with `HEAD`.
- `CLOSING_LABELS` maps an engine to the label its file ends on, empty for none.
- The whole text passes through `rewrite_machine_paths`. This drive's entries pass through it and
  then through `scrub_absolute_paths` first, in that order, so a path under a needle keeps its
  repo-relative form.
- The record is a JSON object `{"text": …}` outside the run copy, holding every entry not yet
  committed under its drive's heading. The stall watchdog resets the run copy to its last commit,
  which drops an uncommitted change to the tracked file but not the record. `start` puts back each
  recorded entry that the file's section of the same heading lacks. An unreadable record is logged
  and ignored.
- The record's `running` is the `<node> (<agent>)` of each session started and not ended, the key
  left out when there is none. `start` keeps the list it finds as `interrupted()`: the sessions a
  killed drive left running, never this drive's own.
- A landed commit, or the wrapper's nothing-to-commit, takes out of the record only what the file
  held when the wrapper was called; an empty record is removed.
- Every replacement is `records/atomic_file.py` → `replace_file`'s. A failed read or write is one
  `observations: ` log line, never an exception, and the next change tries again.
- `finish` and `put_back` never raise. When `finish`'s commit fails, `put_back` runs: the file goes
  back to its bytes at `HEAD`, because `refresh-branch.sh` refuses a dirty tracked file; an
  untracked one stays. After a ref lock, which leaves the refused file staged, one more wrapper call
  with no flip and no push stages the restored bytes; a file `HEAD` does not hold stays staged,
  since no wrapper call can clear it. A failure to put it back is one `observations: ` log line and
  changes nothing else. On an unbound object `put_back` does nothing. The record keeps the entries,
  so the next write and commit carry them again.

Deliberately not covered:
- How a machine path is rewritten: `records/machine_paths.py`.
- Which events are observed: the callers of the public methods above.
- Pushing: the wrapper's `--push`, which `commit_artifact` passes.
- An edit another process makes to the file during a drive: the next change overwrites it.
- A `put` that replaced a committed entry and was then lost with its drive: both versions are in
  the file after the next `start`, since the record does not say what it replaced.
- A record left by an earlier run of the same branch name: the watcher removes it when it cuts the
  branch (`cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file`).
- An engine session's own round block that a killed session left uncommitted: `start` drops it as
  well, since a resumed session writes its own block again.
- A round label whose text changed between two drives: it is a second block.
"""

import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    commit_artifact_retrying,
)
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import (
    OBSERVATIONS_DIRECTORY as OBSERVATIONS_DIRECTORY,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import TASK_ENGINE, USER_REVIEW_ENGINE
from devscene_flow_host.records.machine_paths import (
    Needle,
    machine_needles,
    rewrite_machine_paths,
    scrub_absolute_paths,
)
from devscene_flow_host.records.text import one_line

CATEGORIES: Final = (
    "tooling-gap",
    "silent-failure",
    "flow-efficiency",
    "optimization",
    "agent-contract",
    "shared-state",
    "convention",
)
CLOSING_LABEL: Final = "# Task run (Phase D)"
CLOSING_LABELS: Final[Mapping[str, str]] = MappingProxyType(
    {TASK_ENGINE: CLOSING_LABEL, USER_REVIEW_ENGINE: ""}
)
OBSERVATIONS_ARTIFACT: Final = "observations"
SECTION_HEADING: Final = "# Run driver — "
ROUND_LABEL_PREFIX: Final = "# User-review fix round "
DROPPED_LINE: Final = "observations: '{rel}': the uncommitted block '{label}' was dropped"
REFUSED_PROBLEM: Final = "Agent sessions had refused tool calls"
STALE_PROBLEM: Final = "The plan writer reported stale or missing conventions documents"
SESSIONS_PROBLEM: Final = "Agent sessions of this drive"
REDONE_PROBLEM: Final = "Work was redone after a resume"
REDONE_SESSIONS: Final = "still running when the last drive was killed: {sessions}"
REDONE_COST: Final = "the uncommitted work is done again"
SESSIONS_COLUMNS: Final = "seq node agent attempt result duration cost: "
RECORD_FILENAME: Final = "observations.json"
RECORD_TEXT_KEY: Final = "text"
RECORD_RUNNING_KEY: Final = "running"
_SECTION_MARK: Final = "# "
_ENTRY_MARK: Final = "## "
_TIMESTAMP_FORMAT: Final = "%Y-%m-%dT%H:%M:%SZ"
_BLANK_CHARACTERS: Final = " \t\r"


def observations_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / state_dir / OBSERVATIONS_DIRECTORY / f"{branch}.md"


@dataclass(frozen=True)
class ObservationsTarget:
    repo_root: Path
    main_repo: Path
    state_dir: str
    branch: str
    wrapper: Path
    record: Path
    home: str | None
    now: datetime
    log: Callable[[str], None]
    closing_label: str = CLOSING_LABEL

    @property
    def path(self) -> Path:
        return observations_path(self.repo_root, self.state_dir, self.branch)

    @property
    def rel(self) -> str:
        return f"{self.state_dir}/{OBSERVATIONS_DIRECTORY}/{self.branch}.md"

    @property
    def heading(self) -> str:
        now = self.now.astimezone(UTC) if self.now.tzinfo is not None else self.now
        return SECTION_HEADING + now.strftime(_TIMESTAMP_FORMAT)


@dataclass
class _Entry:
    key: str | None
    block: str
    in_file: bool = False
    committed: bool = False
    # The round label a held entry is written under; `None` for this drive's section.
    label: str | None = None


class Observations:
    def __init__(self) -> None:
        self._target: ObservationsTarget | None = None
        self._started = False
        self._entries: list[_Entry] = []
        self._needles: tuple[Needle, ...] = ()
        # Each agent's refused calls and the sessions that had them.
        self._refused: dict[str, tuple[int, int]] = {}
        self._stale: list[str] = []
        self._table: list[tuple[int | None, str]] = []
        self._running: dict[int, str] = {}
        self._interrupted: tuple[str, ...] = ()
        self._restore_noted = False
        # What the file held before this drive, recovered entries included; `None` until it is read.
        self._base: str | None = None
        self._created = False
        self._recovered = ""
        self._recovered_in_file = False
        self._unwritten = False

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self._append(_Entry(None, _block(category, problem, evidence, cost)))

    def put(self, key: str, category: str, problem: str, evidence: str, cost: str) -> None:
        entry = _Entry(key, _block(category, problem, evidence, cost))
        for index, held in enumerate(self._entries):
            if held.key == key:
                if held.block != entry.block:
                    self._entries[index] = entry
                    self._changed()
                return
        self._append(entry)

    def add_once(self, category: str, problem: str, evidence: str, cost: str) -> bool:
        entry = _Entry(None, _block(category, problem, evidence, cost))
        heading = self._rendered(entry).split("\n", 1)[0]
        held = (self._base or "") + "".join(self._rendered(other) for other in self._entries)
        if heading in held.split("\n"):
            return False
        self._append(entry)
        return True

    def add_closing(
        self, label: str, category: str, problem: str, evidence: str, cost: str
    ) -> bool:
        if not label.startswith(ROUND_LABEL_PREFIX):
            raise ValueError(f"'{label}' is not a round label")
        entry = _Entry(None, _block(category, problem, evidence, cost), label=label)
        heading = _first_line(self._rendered(entry))
        held = _block_lines(self._base or "", self._rewritten(label))
        held += [
            _first_line(self._rendered(other)) for other in self._entries if other.label == label
        ]
        if heading in held:
            return False
        self._append(entry)
        return True

    def count_refused(self, agent: str, calls: int) -> None:
        held_calls, held_sessions = self._refused.get(agent, (0, 0))
        self._refused[agent] = (held_calls + calls, held_sessions + 1)
        evidence = "; ".join(
            f"{name}: {count} call(s) in {sessions} session(s)"
            for name, (count, sessions) in sorted(self._refused.items())
        )
        total = sum(count for count, _ in self._refused.values())
        self.put(
            REFUSED_PROBLEM,
            "tooling-gap",
            REFUSED_PROBLEM,
            evidence,
            f"{total} refused tool call(s)",
        )

    def report_stale(self, items: Iterable[str]) -> None:
        for item in items:
            text = self._rewritten(one_line(item))
            if text not in self._stale and text not in (self._base or ""):
                self._stale.append(text)
        if self._stale:
            self.put(
                STALE_PROBLEM,
                "tooling-gap",
                STALE_PROBLEM,
                "; ".join(self._stale),
                f"{len(self._stale)} reported item(s)",
            )

    def session_started(self, seq: int, node: str, agent: str) -> None:
        self._running[seq] = f"{node} ({agent})"
        self._table.append((seq, f"{seq} {node} {agent} running"))
        self._put_sessions()

    def session_ended(self, seq: int | None, row: str) -> None:
        if seq is not None:
            self._running.pop(seq, None)
        seqs = [held for held, _ in self._table]
        if seq is not None and seq in seqs:
            self._table[seqs.index(seq)] = (seq, row)
        else:
            self._table.append((seq, row))
        self._put_sessions()

    def interrupted(self) -> tuple[str, ...]:
        return self._interrupted

    def note_restore(self, line: str | None) -> None:
        if self._restore_noted:
            return
        self._restore_noted = True
        if line is not None:
            self._put_redone(line)

    def bind(self, target: ObservationsTarget) -> None:
        self._target = target

    def start(self) -> None:
        target = self._target
        if target is None or self._started:
            return
        self._started = True
        self._needles = machine_needles(
            worktree=str(target.repo_root),
            main_repo=str(target.main_repo),
            home=target.home,
            log=target.log,
        )
        self._recovered, self._interrupted = _read_record(target)
        if self._interrupted:
            self._put_redone(None)
        if self._entries:
            self._save_record(target)
        self._write(target)

    async def commit(self, flip: str | None = None) -> CommitResult:
        target = self._target
        if target is None:
            raise CommitPointError("the observations are bound to no branch")
        self._catch_up(target)
        return await self._land(target, flip)

    async def finish(self) -> None:
        target = self._target
        if target is None:
            return
        kept = [entry for entry in self._entries if entry.label is None or entry.committed]
        held = len(kept) != len(self._entries)
        if held:
            self._entries = kept
            self._unwritten = True
        if not (self._started or self._entries):
            return
        try:
            self._catch_up(target)
            if not target.path.exists() or (held and self._unwritten):
                return
            try:
                await self._land(target, None)
            except Exception as error:
                target.log(f"observations: the commit of '{target.rel}' failed: {error}")
                await self.put_back(left_staged=isinstance(error, CommitRefLockError))
        except Exception as error:
            target.log(
                f"observations: '{target.rel}' not finished: {type(error).__name__}: {error}"
            )

    async def put_back(self, *, left_staged: bool) -> None:
        target = self._target
        if target is None:
            return
        try:
            if self._put_back_committed(target) and left_staged:
                # Exit 4 left the refused bytes staged; this call exits 3 and syncs the index.
                await commit_artifact(
                    target.wrapper, target.repo_root, OBSERVATIONS_ARTIFACT, push=False
                )
        except Exception as error:
            target.log(f"observations: '{target.rel}' not put back: {one_line(str(error))}")

    def _put_redone(self, restored: str | None) -> None:
        facts: list[str] = []
        if self._interrupted:
            facts.append(REDONE_SESSIONS.format(sessions=", ".join(self._interrupted)))
        if restored is not None:
            facts.append(restored)
        self.put(REDONE_PROBLEM, "flow-efficiency", REDONE_PROBLEM, "; ".join(facts), REDONE_COST)

    def _put_sessions(self) -> None:
        self.put(
            SESSIONS_PROBLEM,
            "flow-efficiency",
            SESSIONS_PROBLEM,
            SESSIONS_COLUMNS + "; ".join(row for _, row in self._table),
            f"{len(self._table)} agent session(s)",
        )

    def _append(self, entry: _Entry) -> None:
        self._entries.append(entry)
        self._changed()

    def _changed(self) -> None:
        self._unwritten = True
        if self._target is not None and self._started:
            self._save_record(self._target)
            self._write(self._target)

    def _catch_up(self, target: ObservationsTarget) -> None:
        if not self._started:
            self.start()
        elif self._unwritten or self._base is None:
            self._write(target)

    def _rendered(self, entry: _Entry) -> str:
        return self._rewritten(entry.block)

    def _rewritten(self, text: str) -> str:
        return scrub_absolute_paths(rewrite_machine_paths(text, self._needles))

    def _save_record(self, target: ObservationsTarget) -> None:
        pending = "".join(
            self._rendered(entry)
            for entry in self._entries
            if not entry.committed and entry.label is None
        )
        text = self._recovered + (f"{target.heading}\n\n{pending}" if pending else "")
        try:
            if text:
                document: dict[str, object] = {RECORD_TEXT_KEY: text}
                if self._running:
                    document[RECORD_RUNNING_KEY] = list(self._running.values())
                replace_file(target.record, json.dumps(document).encode("utf-8"))
            else:
                target.record.unlink(missing_ok=True)
        except OSError as error:
            target.log(f"observations: cannot write the record of '{target.rel}': {error}")

    def _read_base(self, target: ObservationsTarget) -> str | None:
        try:
            held = target.path.read_bytes().decode("utf-8", errors="surrogateescape")
        except FileNotFoundError:
            self._created = not self._recovered
            self._unwritten = True
            return _with_recovered("", self._recovered)
        except OSError as error:
            target.log(f"observations: cannot read '{target.rel}': {error}")
            return None
        undropped = held
        held = self._uncommitted_blocks_dropped(target, held)
        if held != undropped:
            self._unwritten = True
        kept = _kept(held, target.closing_label)
        base = _with_recovered(kept, self._recovered)
        if base == kept:
            self._recovered_in_file = True
        else:
            self._unwritten = True
        return base

    def _uncommitted_blocks_dropped(self, target: ObservationsTarget, text: str) -> str:
        lines = text.split("\n")
        if not any(line.startswith(ROUND_LABEL_PREFIX) for line in lines):
            return text
        try:
            committed = committed_text(target.repo_root, target.rel)
        except (RecordError, OSError) as error:
            target.log(f"observations: cannot read '{target.rel}' at HEAD: {one_line(str(error))}")
            return text
        committed_lines = set(committed.split("\n")) if committed is not None else set()
        kept: list[str] = []
        dropping = False
        for line in lines:
            if line.startswith(_SECTION_MARK):
                dropping = line.startswith(ROUND_LABEL_PREFIX) and line not in committed_lines
                if dropping:
                    target.log(DROPPED_LINE.format(rel=target.rel, label=line))
            if not dropping:
                kept.append(line)
        return "\n".join(kept)

    def _write(self, target: ObservationsTarget) -> None:
        if self._base is None:
            self._base = self._read_base(target)
        if self._base is None or not self._unwritten:
            return
        entries = "".join(self._rendered(entry) for entry in self._entries if entry.label is None)
        section = f"{target.heading}\n\n{entries}" if entries or self._created else ""
        base = self._base
        rounds = ""
        held: dict[str, str] = {}
        for entry in self._entries:
            if entry.label is not None:
                label = self._rewritten(entry.label)
                held[label] = held.get(label, "") + self._rendered(entry)
        for label, blocks in held.items():
            if label in base.split("\n"):
                base = _appended(base, label, blocks)
            else:
                rounds += f"{label}\n\n{blocks}"
        closing = f"{target.closing_label}\n" if target.closing_label else ""
        text = rewrite_machine_paths(f"{base}{section}{rounds}{closing}", self._needles)
        try:
            replace_file(target.path, text.encode("utf-8", errors="surrogateescape"))
        except (OSError, UnicodeError) as error:
            target.log(f"observations: cannot write '{target.rel}': {error}")
            return
        self._unwritten = False
        self._recovered_in_file = True
        for entry in self._entries:
            entry.in_file = True

    async def _land(self, target: ObservationsTarget, flip: str | None) -> CommitResult:
        landing = [entry for entry in self._entries if entry.in_file]
        recovered_landing = self._recovered_in_file
        result = await commit_artifact_retrying(
            target.wrapper, target.repo_root, OBSERVATIONS_ARTIFACT, flip=flip, push=True
        )
        for entry in landing:
            entry.committed = True
        if recovered_landing:
            self._recovered = ""
        self._save_record(target)
        return result

    def _put_back_committed(self, target: ObservationsTarget) -> bool:
        """Whether `HEAD` holds the file, which is then put back."""
        committed = committed_text(target.repo_root, target.rel)
        if committed is None:
            return False
        replace_file(target.path, committed.encode("utf-8"))
        self._unwritten = True
        self._recovered_in_file = False
        for entry in self._entries:
            entry.in_file = entry.committed
        return True


def _block(category: str, problem: str, evidence: str, cost: str) -> str:
    if category not in CATEGORIES:
        raise ValueError(f"'{category}' is not an observation category")
    problem = one_line(problem)
    if not problem:
        raise ValueError("an observation needs a problem statement")
    block = (
        f"{_ENTRY_MARK}{problem}\n"
        f"- **category:** {category}\n"
        f"- **evidence:** {one_line(evidence)}\n"
        f"- **cost this run:** {one_line(cost)}\n\n"
    )
    # A lone surrogate, which a session's JSON can carry, would make every later write fail.
    return block.encode("utf-8", errors="replace").decode("utf-8")


def _first_line(text: str) -> str:
    return text.split("\n", 1)[0]


def _block_lines(text: str, label: str) -> list[str]:
    """The lines after the first line equal to `label`, up to the next line opening `# `."""
    lines = text.split("\n")
    if label not in lines:
        return []
    block: list[str] = []
    for line in lines[lines.index(label) + 1 :]:
        if line.startswith(_SECTION_MARK):
            break
        block.append(line)
    return block


def _read_record(target: ObservationsTarget) -> tuple[str, tuple[str, ...]]:
    """The recorded text, and the sessions recorded as running."""
    try:
        document = json.loads(target.record.read_bytes())
    except FileNotFoundError:
        return "", ()
    except (OSError, ValueError) as error:
        target.log(f"observations: the record of '{target.rel}' is unreadable; ignored: {error}")
        return "", ()
    text = document.get(RECORD_TEXT_KEY) if isinstance(document, dict) else None
    if not isinstance(text, str):
        target.log(f"observations: the record of '{target.rel}' holds no text; ignored")
        return "", ()
    running = document.get(RECORD_RUNNING_KEY)
    if not isinstance(running, list):
        return text, ()
    return text, tuple(session for session in running if isinstance(session, str))


def _sections(text: str) -> list[tuple[str, list[str]]]:
    sections: list[tuple[str, list[str]]] = []
    for line in text.split("\n"):
        if line.startswith(_SECTION_MARK):
            sections.append((line, []))
        elif sections and line.startswith(_ENTRY_MARK):
            sections[-1][1].append(line)
        elif sections and sections[-1][1]:
            sections[-1][1][-1] += "\n" + line
    return [(heading, [entry.rstrip("\n") for entry in entries]) for heading, entries in sections]


def _with_recovered(base: str, recovered: str) -> str:
    for heading, entries in _sections(recovered):
        held = [entry for name, found in _sections(base) if name == heading for entry in found]
        missing: list[str] = []
        for entry in entries:
            if entry in held:
                held.remove(entry)
            else:
                missing.append(entry)
        if missing:
            base = _appended(base, heading, "".join(f"{entry}\n\n" for entry in missing))
    return base


def _appended(base: str, heading: str, entries: str) -> str:
    lines = base.split("\n")
    if heading not in lines:
        return f"{base}{heading}\n\n{entries}"
    start = lines.index(heading) + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith(_SECTION_MARK)),
        None,
    )
    if end is None:
        return base + entries
    return "\n".join(lines[:end]) + "\n" + entries + "\n".join(lines[end:])


def _is_blank(line: str) -> bool:
    return not line.strip(_BLANK_CHARACTERS)


def _kept(text: str, closing_label: str) -> str:
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    last = len(lines)
    while last > 0 and _is_blank(lines[last - 1]):
        last -= 1
    if last > 0 and lines[last - 1] == closing_label:
        last -= 1
    while last > 0 and _is_blank(lines[last - 1]):
        last -= 1
    if last == 0:
        return ""
    return "".join(line + "\n" for line in lines[:last]) + "\n"
