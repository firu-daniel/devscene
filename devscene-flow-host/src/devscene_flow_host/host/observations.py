"""The run driver's improvement observations: the owner of the branch's file
`<state_dir>/improvement_observations/<branch>.md` while a drive runs. The file is created on
request, rewritten whole on every change and committed as the `observations` artifact.

The rule:
- An entry is `## <problem>` / `- **category:**` / `- **evidence:**` / `- **cost this run:**`. The
  category must be one of `CATEGORIES`, each text is flattened to one line (`\\r` and `\\n` become
  spaces) and an empty problem is refused. `add` appends one; `put` replaces this drive's entry for
  its key in place; `add_once` adds nothing when the file already has the line `## <problem>`.
- `add_note` appends an entry as `add` does, unless the file or the record holds one equal in all
  four lines; then it adds nothing and returns `False`. The same `## <problem>` line alone does not
  count.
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
  drop is one `DROPPED_LINE` log line, but for a block this drive wrote, which it writes again. A
  failure to read the file at `HEAD` is one `observations: ` log line and drops nothing. A file
  with no such line is not compared with `HEAD`.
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

A target with `users_checkout` is a run typed in a terminal, whose one drive is spread over several
processes and whose file lies in the user's checkout. For it alone:
- The file is read but not written, created or trimmed until `release()`; `commit` and `finish`
  release by themselves. After that each write reads the file again and changes it in place: an
  entry it holds stays where it is, a `put` entry replaces the one with its `## ` line, any other
  goes to the end of its drive's section. A committed entry the file no longer holds stays out.
- The record is written on every change, also with an empty `text`, and holds the whole drive under
  `drive`, so that `resume()` in a later process goes on with it. `text` and `running` mean what
  they mean above, so a headless `start` reads the record as its own. A missing or undecodable
  `drive` is one log line, and `resume()` is then `start()`.
- `hand_over()` goes on with the recorded drive, writes every entry not yet committed into the file
  as a released write does, commits nothing and returns how many it added. It keeps a round block
  that `HEAD` does not hold. With nothing to add or replace it leaves the file as it is. A failed
  read or write of the file raises. Any other target, or none, is a `ValueError`.
- `hand_over` then marks the record `handed_over`, until an entry changes or a commit lands. A
  `start`, headless ones included, or a `resume` that finds the mark reads `HEAD`'s ledger. With
  `R5o` resolved there, whatever its round, the recorded entries and running sessions are dropped,
  from the record as well, and a new drive starts. Otherwise, and with a ledger that cannot be read,
  which is one log line, they are taken over as above.
- `suspend()` ends a call: it starts the drive when only held entries exist, saves the record and
  commits nothing.
- `hand_out` numbers the drive's sessions from 1, across its calls, and never by `Launch.seq`, which
  starts again between rows. A node has at most one session running, which `running_session` finds.
  `abandon_sessions` ends every running row as `abandoned`.
- `users_edit()` is whether the file differs from `HEAD` by anything but the run's own text. The
  run's are a bare `# Run driver — ` heading, a bare closing label and the entries the record holds
  under the same heading, each as often as it holds it. A `put` entry not yet committed counts by
  its `## ` line and its four-line form, because the record is written before the file. Everything
  `HEAD` holds must be there, unchanged and in order. A file only `HEAD` holds is the user's edit.
  A failure to read `HEAD` raises.
- `users_edit` with a round's label, and the entries the round's step writes under it, also counts
  as the run's that label line, once and only while `HEAD` lacks it, and each of those entries,
  once, under that label and equal in all four lines, unless `HEAD` holds its `## ` line there.
  Label and entries are compared rewritten and scrubbed, as the file holds them. Without them, and
  under any other round label, an uncommitted block is the user's edit.
- `finish` asks the same with the held entries this drive wrote into the file and has not committed,
  so a block that a refused commit left behind is the run's and is dropped by the rewrite. When the
  file has a change of the user's, it logs `EDITED_LINE` and writes and commits nothing.

Deliberately not covered:
- How a machine path is rewritten: `records/machine_paths.py`.
- Which events are observed: the callers of the public methods above.
- Pushing: the wrapper's `--push`, which `commit_artifact` passes.
- An edit another process makes to the file during a drive: the next change overwrites it.
- A `put` that replaced a committed entry and was then lost with its drive: both versions are in
  the file after the next `start`, since the record does not say what it replaced.
- A record left by an earlier run of the same branch name:
  `cli/templates/scripts/create-worktree.sh` removes it when it cuts the branch, and so does the
  watcher (`cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file`). For a branch cut
  by hand the user removes it (`docs/cli.md` §5).
- A round block that the session of a flow typed in a terminal left uncommitted: `start` drops it as
  well, and what only that session observed is lost.
- A round label whose text changed between two drives: it is a second block.
- With `users_checkout`, a refused-calls tally, stale item or session counted before `resume`: the
  drive's own takes its place.
- In `users_edit`, blank lines at the end of the file, a changed value in a `put` entry not yet
  committed, and an entry the user adds under the given round label in the exact words of a given
  one.
- A headless `start` over a file that a refused typed commit left untracked and whose `put` entry
  the record has since replaced: both versions are in the file.
"""

import json
from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final, TypeVar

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
from devscene_flow_host.records.git_tracked import committed_bytes, committed_text
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    REVIEW_OBSERVATIONS_ENTRY,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
    read_committed_ledger_entries,
)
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
EDITED_LINE: Final = (
    "observations: '{rel}' has a change this run did not make; its observations are not committed"
)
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
RECORD_DRIVE_KEY: Final = "drive"
RECORD_HANDED_OVER_KEY: Final = "handed_over"
_SECTION_MARK: Final = "# "
_ENTRY_MARK: Final = "## "
_ENTRY_FIELDS: Final = ("- **category:** ", "- **evidence:** ", "- **cost this run:** ")
# A record's `text` has no keys, so an earlier drive's `put` entries are known by these.
_PUT_LINES: Final = frozenset(
    _ENTRY_MARK + problem
    for problem in (REFUSED_PROBLEM, STALE_PROBLEM, SESSIONS_PROBLEM, REDONE_PROBLEM)
)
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
    users_checkout: bool = False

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


@dataclass(frozen=True)
class _Own:
    """One entry of the run's under its drive's heading, as the file would hold it."""

    heading: str
    block: str
    is_put: bool
    committed: bool


@dataclass(frozen=True)
class _Drive:
    """The record's `drive`."""

    heading: str
    recovered: str
    entries: tuple[_Entry, ...]
    refused: Mapping[str, tuple[int, int]]
    stale: tuple[str, ...]
    table: tuple[tuple[int | None, str], ...]
    running: Mapping[int, tuple[str, str]]
    last_session: int
    interrupted: tuple[str, ...]
    restore_noted: bool
    created: bool


class Observations:
    def __init__(self) -> None:
        self._target: ObservationsTarget | None = None
        self._started = False
        self._released = False
        self._heading = ""
        self._entries: list[_Entry] = []
        self._needles: tuple[Needle, ...] = ()
        # Each agent's refused calls and the sessions that had them.
        self._refused: dict[str, tuple[int, int]] = {}
        self._stale: list[str] = []
        self._table: list[tuple[int | None, str]] = []
        # Each running session's node and agent.
        self._running: dict[int, tuple[str, str]] = {}
        self._last_session = 0
        self._interrupted: tuple[str, ...] = ()
        self._restore_noted = False
        # What the file held before this drive, recovered entries included; `None` until it is read.
        # With `users_checkout`, what it held when last read, this drive's entries included.
        self._base: str | None = None
        self._created = False
        self._recovered = ""
        self._recovered_in_file = False
        self._unwritten = False
        self._handed_over = False
        self._keeps_rounds = False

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

    def add_note(self, category: str, problem: str, evidence: str, cost: str) -> bool:
        entry = _Entry(None, _block(category, problem, evidence, cost))
        lines = self._rendered(entry).rstrip("\n")
        # The base includes the recovered text, but there is no base when the file cannot be read.
        held = (self._base or "") + self._recovered
        held += "".join(self._rendered(other) for other in self._entries)
        if f"\n{lines}\n" in f"\n{held}":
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
        self._running[seq] = (node, agent)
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

    def hand_out(self, node: str, agent: str) -> int:
        running = self.running_session(node)
        if running is not None:
            return running
        self._last_session += 1
        self.session_started(self._last_session, node, agent)
        return self._last_session

    def running_session(self, node: str) -> int | None:
        return next((seq for seq, (held, _) in self._running.items() if held == node), None)

    def abandon_sessions(self) -> None:
        for seq, (node, agent) in list(self._running.items()):
            self.session_ended(seq, f"{seq} {node} {agent} abandoned")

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
        self._heading = target.heading
        self._needles = _needles(target)
        self._recovered, self._interrupted = _read_record(target)
        marked = _read_mark(target)
        dropped = marked and _step_landed(target)
        if dropped:
            self._recovered, self._interrupted = "", ()
        self._handed_over = marked and not dropped and not self._entries
        if self._interrupted:
            self._put_redone(None)
        # A dropped record left in place would be recovered once the next round's ledger is at HEAD.
        if self._entries or target.users_checkout or dropped:
            self._save_record(target)
        self._write(target)

    def resume(self) -> None:
        target = self._target
        if target is None or self._started:
            return
        marked = _read_mark(target)
        drive = None if marked and _step_landed(target) else _read_drive(target)
        if drive is None:
            self.start()
            return
        self._started = True
        self._needles = _needles(target)
        self._heading = drive.heading
        self._recovered = drive.recovered
        self._refused = dict(drive.refused)
        self._stale = list(drive.stale)
        self._table = list(drive.table)
        self._running = dict(drive.running)
        self._last_session = drive.last_session
        self._interrupted = drive.interrupted
        self._restore_noted = drive.restore_noted
        self._created = drive.created
        added = self._entries
        self._handed_over = marked and not added
        self._entries = list(drive.entries)
        keys = {entry.key for entry in self._entries if entry.key is not None}
        self._entries += [entry for entry in added if entry.key not in keys]
        self._unwritten = any(not entry.committed for entry in self._entries)
        self._save_record(target)
        self._write(target)

    def suspend(self) -> None:
        target = self._target
        if target is None or not (self._started or self._entries):
            return
        self.start()
        self._save_record(target)

    def release(self) -> None:
        target = self._target
        if target is None or not target.users_checkout or self._released:
            return
        self._released = True
        if self._started:
            self._catch_up(target)

    def hand_over(self) -> int:
        target = self._target
        if target is None or not target.users_checkout:
            raise ValueError("only the observations of a run typed in a terminal are handed over")
        if not (self._started or self._entries or target.record.exists()):
            return 0
        self._keeps_rounds = True
        self.resume()
        if all(own.committed for own in self._owned()):
            return 0
        held = _held_text(target)
        self._base = self._base_from(target, held)
        before = _kept(rewrite_machine_paths(held or "", self._needles), target.closing_label)
        text = self._composed(target, self._base)
        after = _kept(text, target.closing_label)
        if after != before:
            self._replace(target, text)
        self._handed_over = True
        self._save_record(target)
        return _entry_count(after) - _entry_count(before)

    def users_edit(
        self, label: str | None = None, entries: Sequence[tuple[str, str, str, str]] = ()
    ) -> bool:
        """Each of `entries` is an `add_closing` call's category, problem, evidence and cost."""
        return self._is_edited(
            {} if label is None else {label: [_block(*entry) for entry in entries]}
        )

    def _is_edited(self, rounds: Mapping[str, Sequence[str]]) -> bool:
        """`users_edit` over each round label's entry blocks, neither rewritten yet."""
        target = self._target
        if target is None:
            return False
        self.start()
        committed = committed_bytes(target.repo_root, target.rel)
        try:
            held = target.path.read_bytes()
        except FileNotFoundError:
            return committed is not None
        if held == committed:
            return False
        before = self._comparable(target, committed or b"")
        # The step adds neither a label nor an entry heading that `HEAD` already holds.
        in_head = {(segment.section, _first_line(segment.text)) for segment in before}
        labels: set[str] = set()
        written: list[_Own] = []
        for label, blocks in rounds.items():
            heading = self._rewritten(label)
            if (heading, heading) not in in_head:
                labels.add(heading)
            for block in blocks:
                own = _Own(heading, self._rewritten(block), is_put=False, committed=False)
                if (heading, _first_line(own.block)) not in in_head:
                    written.append(own)
        return not _only_adds(
            before,
            self._comparable(target, held),
            self._owned() + written,
            target.closing_label,
            labels,
        )

    async def commit(self, flip: str | None = None) -> CommitResult:
        target = self._target
        if target is None:
            raise CommitPointError("the observations are bound to no branch")
        self._released = True
        self._catch_up(target)
        return await self._land(target, flip)

    async def finish(self) -> None:
        target = self._target
        if target is None:
            return
        rounds: dict[str, list[str]] = {}
        for entry in self._entries:
            if entry.label is not None and entry.in_file and not entry.committed:
                rounds.setdefault(entry.label, []).append(entry.block)
        kept = [entry for entry in self._entries if entry.label is None or entry.committed]
        held = len(kept) != len(self._entries)
        if held:
            self._entries = kept
            self._unwritten = True
        if not (self._started or self._entries):
            return
        try:
            if target.users_checkout and self._is_edited(rounds):
                target.log(EDITED_LINE.format(rel=target.rel))
                return
            self._released = True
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
        self._handed_over = False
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
        text = self._recovered + (f"{self._heading}\n\n{pending}" if pending else "")
        try:
            if text or target.users_checkout:
                document: dict[str, object] = {RECORD_TEXT_KEY: text}
                if self._running:
                    document[RECORD_RUNNING_KEY] = [
                        f"{node} ({agent})" for node, agent in self._running.values()
                    ]
                if target.users_checkout:
                    document[RECORD_DRIVE_KEY] = self._drive_document()
                if self._handed_over:
                    document[RECORD_HANDED_OVER_KEY] = True
                replace_file(target.record, json.dumps(document).encode("utf-8"))
            else:
                target.record.unlink(missing_ok=True)
        except OSError as error:
            target.log(f"observations: cannot write the record of '{target.rel}': {error}")

    def _drive_document(self) -> dict[str, object]:
        return {
            "heading": self._heading,
            "recovered": self._recovered,
            "entries": [
                {"key": entry.key, "block": entry.block, "committed": entry.committed}
                for entry in self._entries
                if entry.label is None
            ],
            "refused": self._refused,
            "stale": self._stale,
            "table": self._table,
            "running": [[seq, node, agent] for seq, (node, agent) in self._running.items()],
            "last_session": self._last_session,
            "interrupted": self._interrupted,
            "restore_noted": self._restore_noted,
            "created": self._created,
        }

    def _recovered_entries(self) -> list[_Own]:
        return [
            _Own(heading, f"{entry}\n\n", _first_line(entry) in _PUT_LINES, committed=False)
            for heading, entries in _sections(self._recovered)
            for entry in entries
        ]

    def _owned(self) -> list[_Own]:
        """What the record holds: the earlier drives' recovered entries, then this drive's."""
        return self._recovered_entries() + [
            _Own(self._heading, self._rendered(entry), entry.key is not None, entry.committed)
            for entry in self._entries
            if entry.label is None
        ]

    def _comparable(self, target: ObservationsTarget, raw: bytes) -> list["_Segment"]:
        """The text as a write would carry it over, so what a write changes in it is no edit."""
        text = rewrite_machine_paths(raw.decode("utf-8", errors="surrogateescape"), self._needles)
        return _segments(_kept(text, target.closing_label))

    def _read_base(self, target: ObservationsTarget) -> str | None:
        try:
            held = _held_text(target)
        except OSError as error:
            target.log(f"observations: cannot read '{target.rel}': {error}")
            return None
        return self._base_from(target, held)

    def _base_from(self, target: ObservationsTarget, held: str | None) -> str:
        if held is None:
            self._created = self._created or not self._recovered
            self._unwritten = True
            return _with_recovered("", self._recovered)
        if not self._keeps_rounds:
            undropped = held
            held = self._uncommitted_blocks_dropped(target, held)
            if held != undropped:
                self._unwritten = True
        kept = _kept(held, target.closing_label)
        if target.users_checkout:
            base = _with_owned(kept, self._recovered_entries())
        else:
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
        # `_composed` writes this drive's own block again, so nothing of it is lost.
        rewritten = {
            self._rewritten(entry.label)
            for entry in self._entries
            if entry.label is not None and entry.in_file
        }
        kept: list[str] = []
        dropping = False
        for line in lines:
            if line.startswith(_SECTION_MARK):
                dropping = line.startswith(ROUND_LABEL_PREFIX) and line not in committed_lines
                if dropping and line not in rewritten:
                    target.log(DROPPED_LINE.format(rel=target.rel, label=line))
            if not dropping:
                kept.append(line)
        return "\n".join(kept)

    def _write(self, target: ObservationsTarget) -> None:
        in_place = target.users_checkout
        if self._base is None or (in_place and self._released):
            self._base = self._read_base(target)
        if self._base is None or not self._unwritten or (in_place and not self._released):
            return
        text = self._composed(target, self._base)
        try:
            self._replace(target, text)
        except (OSError, UnicodeError) as error:
            target.log(f"observations: cannot write '{target.rel}': {error}")

    def _composed(self, target: ObservationsTarget, base: str) -> str:
        """`base` with this drive's section, the held entries and the closing label."""
        if target.users_checkout:
            base = _with_owned(base, [own for own in self._owned() if own.heading == self._heading])
            bare = self._created and self._heading not in base.split("\n")
            section = f"{self._heading}\n\n" if bare else ""
        else:
            entries = "".join(
                self._rendered(entry) for entry in self._entries if entry.label is None
            )
            section = f"{self._heading}\n\n{entries}" if entries or self._created else ""
        rounds = ""
        held: dict[str, str] = {}
        for entry in self._entries:
            if entry.label is not None:
                label = self._rewritten(entry.label)
                block = self._rendered(entry)
                # With `users_checkout` the base may hold what an earlier write put under a
                # committed label.
                if _first_line(block) not in _block_lines(base, label):
                    held[label] = held.get(label, "") + block
        for label, blocks in held.items():
            if label in base.split("\n"):
                base = _appended(base, label, blocks)
            else:
                rounds += f"{label}\n\n{blocks}"
        closing = f"{target.closing_label}\n" if target.closing_label else ""
        return rewrite_machine_paths(f"{base}{section}{rounds}{closing}", self._needles)

    def _replace(self, target: ObservationsTarget, text: str) -> None:
        replace_file(target.path, text.encode("utf-8", errors="surrogateescape"))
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
        self._handed_over = False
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


def _needles(target: ObservationsTarget) -> tuple[Needle, ...]:
    return machine_needles(
        worktree=str(target.repo_root),
        main_repo=str(target.main_repo),
        home=target.home,
        log=target.log,
    )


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


def _held_text(target: ObservationsTarget) -> str | None:
    try:
        return target.path.read_bytes().decode("utf-8", errors="surrogateescape")
    except FileNotFoundError:
        return None


def _entry_count(text: str) -> int:
    return sum(line.startswith(_ENTRY_MARK) for line in text.split("\n"))


def _read_mark(target: ObservationsTarget) -> bool:
    """`False` with no log line for a record that cannot be read, since its other readers log it."""
    try:
        document = json.loads(target.record.read_bytes())
    except (OSError, ValueError):
        return False
    return isinstance(document, dict) and document.get(RECORD_HANDED_OVER_KEY) is True


def _step_landed(target: ObservationsTarget) -> bool:
    """Whether the ledger `HEAD` holds has the round's observations step resolved."""
    try:
        entries = read_committed_ledger_entries(target.repo_root, target.state_dir, target.branch)
    except (RecordError, OSError) as error:
        target.log(
            f"observations: cannot read the ledger of '{target.branch}' at HEAD: "
            f"{one_line(str(error))}"
        )
        return False
    return any(
        entry.id == REVIEW_OBSERVATIONS_ENTRY and entry.mark in RESOLVED_VALUES for entry in entries
    )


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


_T = TypeVar("_T")


def _typed(value: object, kind: type[_T]) -> _T:
    if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
        raise TypeError(f"not {kind.__name__}: {value!r}")
    return value


def _strings(value: object) -> tuple[str, ...]:
    return tuple(_typed(item, str) for item in _typed(value, list))


def _read_drive(target: ObservationsTarget) -> _Drive | None:
    """`None` with no log line for a record `start` cannot read either, since `start` logs that."""
    try:
        document = json.loads(target.record.read_bytes())
    except FileNotFoundError:
        document = {RECORD_TEXT_KEY: ""}
    except (OSError, ValueError):
        return None
    if not isinstance(document, dict) or not isinstance(document.get(RECORD_TEXT_KEY), str):
        return None
    if RECORD_DRIVE_KEY not in document:
        target.log(f"observations: the record of '{target.rel}' holds no drive; a new one starts")
        return None
    try:
        return _drive_of(_typed(document[RECORD_DRIVE_KEY], dict))
    except (KeyError, TypeError, ValueError) as error:
        target.log(
            f"observations: the drive in the record of '{target.rel}' is unreadable; "
            f"a new one starts: {one_line(f'{type(error).__name__}: {error}')}"
        )
        return None


def _drive_of(held: Mapping[str, object]) -> _Drive:
    heading = _typed(held["heading"], str)
    if not heading.startswith(SECTION_HEADING) or "\n" in heading:
        raise ValueError(f"not a drive's heading: {heading!r}")
    entries: list[_Entry] = []
    for item in _typed(held["entries"], list):
        entry = _typed(item, dict)
        key = None if entry["key"] is None else _typed(entry["key"], str)
        committed = _typed(entry["committed"], bool)
        entries.append(_Entry(key, _typed(entry["block"], str), committed, committed))
    refused: dict[str, tuple[int, int]] = {}
    for name, counts in _typed(held["refused"], dict).items():
        calls, sessions = _typed(counts, list)
        refused[name] = (_typed(calls, int), _typed(sessions, int))
    table: list[tuple[int | None, str]] = []
    for item in _typed(held["table"], list):
        seq, row = _typed(item, list)
        table.append((None if seq is None else _typed(seq, int), _typed(row, str)))
    running: dict[int, tuple[str, str]] = {}
    for item in _typed(held["running"], list):
        seq, node, agent = _typed(item, list)
        running[_typed(seq, int)] = (_typed(node, str), _typed(agent, str))
    return _Drive(
        heading=heading,
        recovered=_typed(held["recovered"], str),
        entries=tuple(entries),
        refused=refused,
        stale=_strings(held["stale"]),
        table=tuple(table),
        running=running,
        last_session=_typed(held["last_session"], int),
        interrupted=_strings(held["interrupted"]),
        restore_noted=_typed(held["restore_noted"], bool),
        created=_typed(held["created"], bool),
    )


@dataclass(frozen=True)
class _Segment:
    """A `# ` or `## ` line with what follows it up to the next, under its `# ` line."""

    section: str
    text: str

    @property
    def is_bare(self) -> bool:
        return self.text.rstrip("\n") == self.section

    @property
    def is_entry(self) -> bool:
        fields = self.text.rstrip("\n").split("\n")[1:]
        return len(fields) == len(_ENTRY_FIELDS) and all(
            field.startswith(mark) for field, mark in zip(fields, _ENTRY_FIELDS, strict=True)
        )

    def holds(self, own: _Own) -> bool:
        return self.section == own.heading and self.text.rstrip("\n") == own.block.rstrip("\n")

    def is_older(self, own: _Own) -> bool:
        """Whether this may be `own` as it was before a later `put`."""
        return (
            own.is_put
            and not own.committed
            and self.section == own.heading
            and self.is_entry
            and _first_line(self.text) == _first_line(own.block)
        )


def _segments(text: str) -> list[_Segment]:
    """The whole of `text`, cut before each `# ` and each `## ` line."""
    segments: list[_Segment] = []
    section = ""
    lines = text.split("\n")
    for index, line in enumerate(lines):
        piece = line if index == len(lines) - 1 else line + "\n"
        if line.startswith(_SECTION_MARK):
            section = line
        if not segments or line.startswith((_SECTION_MARK, _ENTRY_MARK)):
            segments.append(_Segment(section, piece))
        else:
            segments[-1] = replace(segments[-1], text=segments[-1].text + piece)
    return segments


def _with_owned(base: str, owned: Sequence[_Own]) -> str:
    """`base` with each entry of `owned` once, less a committed one that was taken out of it."""
    segments = _segments(base)
    free = list(range(len(segments)))
    missing: list[_Own] = []
    # A committed entry takes its place first, so an equal one not yet committed is still added.
    for own in sorted(owned, key=lambda own: not own.committed):
        found = next((index for index in free if segments[index].holds(own)), None)
        if found is None:
            found = next((index for index in free if segments[index].is_older(own)), None)
            if found is not None:
                segments[found] = _Segment(own.heading, own.block)
        if found is not None:
            free.remove(found)
        elif not own.committed:
            missing.append(own)
    text = "".join(segment.text for segment in segments)
    for own in missing:
        text = _appended(text, own.heading, own.block)
    return text


def _only_adds(
    before: Sequence[_Segment],
    now: Sequence[_Segment],
    owned: Sequence[_Own],
    closing_label: str,
    round_labels: Collection[str],
) -> bool:
    """Whether `now` is `before`, whole and in order, with only the run's own text added, each of
    `round_labels` at most once."""
    labels_left = set(round_labels)
    expected = [segment for segment in before if segment.text]
    in_head = Counter((segment.section, segment.text.rstrip("\n")) for segment in expected)
    left: list[_Own] = []
    for own in owned:
        place = (own.heading, own.block.rstrip("\n"))
        if own.committed and in_head[place]:
            in_head[place] -= 1
        else:
            left.append(own)
    for segment in now:
        if not segment.text:
            continue
        if expected and segment == expected[0]:
            expected.pop(0)
            continue
        if segment.is_bare and (
            segment.section.startswith(SECTION_HEADING) or segment.section == closing_label
        ):
            continue
        if segment.is_bare and segment.section in labels_left:
            labels_left.remove(segment.section)
            continue
        mine = next((own for own in left if segment.holds(own)), None)
        if mine is None:
            mine = next((own for own in left if segment.is_older(own)), None)
        if mine is None:
            return False
        left.remove(mine)
        if expected and expected[0].is_older(mine):
            expected.pop(0)
    return not expected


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
