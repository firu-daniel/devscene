"""The graph-change gate: at every drive start, the digest of the run's graph files is held to the
one the ledger's `## Run mode` block recorded, so a run's graphs and its ledger stay in step.

The rule: `check_graphs` computes the digest (`records/graph_hash.py` → `read_graph_hash`), reads
the recorded one (`records/ledger.py` → `read_recorded_graph_hash`) and the top-level answered
pairs raised by `GRAPH_CHANGE_RAISER`, each a change pair or a commit pair by its question's first
line, `# ` + `CHANGE_TITLE` or `# ` + `COMMIT_TITLE`; the latest of a kind is its highest index.
Then, in this order:
1. An answered commit pair: its index is consumed whatever follows. With the recorded digest equal
   to the computed one, the record-and-commit step re-runs alone; on success it is `recorded`, or
   `accepted` with the latest answered change pair's index also consumed. Otherwise fall through.
2. No line recorded: record and commit, `recorded`.
3. Equal: `unchanged`, consuming the latest answered change pair if there is one.
4. Different, no answered change pair: one change park, `parked`.
5. Different, answered: the answer's word — the first whitespace-delimited token of its first
   non-blank line, lower-cased, one trailing `.` removed, after a leading `Q<k>` label (optionally
   followed by `:`, `.` or `)`), a lone `-`, `—` or `:`, and surrounding `` ` ``, `*`, `_`, `"`
   and `'` are skipped. `continue` discards the records kept beside the walk, every hashed flow's
   walk and the old-layout walk (`legacy_walk_state_path`), under `RefusalStore`'s lock and then
   each walk store's, as `host/re_entry.py` → `start_walk` takes them, then records and commits:
   `accepted`. `stop` is
   `stop`, writing nothing. Any other word is a new change park quoting it: `parked`. Each consumes
   the change pair's index, except a `continue` whose commit failed.
The record-and-commit step writes the line (`write_graph_hash`) and commits it through
`commit_artifact(…, GRAPH_HASH_ARTIFACT, push=False)`, retrying a `CommitRefLockError` alone up to
`MAX_ATTEMPTS` attempts with `backoff_seconds()` between them (`harness-runs/lessons.md` →
`## Unattended control loops`, the bounded infrastructure-class retry). A last ref lock, any other
`CommitPointError` or a commit that landed wrong fails it: the gate writes one commit park, whose
any answer re-runs this step alone (the same lessons section, the failed deterministic step), and
returns `parked`. No `CommitPointError` escapes; a landed commit is never reverted.
`write_graph_hash` replaces the section's last `GRAPH_HASH_PREFIX` line, or inserts one after its
last non-blank line, and replaces the ledger atomically with mode `0o644`; a ledger with no
`## Run mode` heading is a `RecordError`. Graph files are quoted relative to the worktree where
they lie inside it, else as given.

Deliberately not covered:
- An unanswered `graph-hash` park: the watcher runs no drive while a top-level question is
  unanswered, so this module never looks for one.
- The run-mode skips: every graph of the table is hashed, whichever phase the run mode skips.
- An `OSError` launching the wrapper, and a `RecordError` reading a record: both propagate.
- Pushing the commit: the drive start's publish, or the engine session's next push.
"""

import asyncio
import contextlib
import os
import re
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypeAlias

from graphscene import FileStateStore

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    commit_artifact,
    landed_wrong_reason,
)
from devscene_flow_host.host.printed_reads import PrintedReadsStore
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.revision_findings import RevisionFindingsStore
from devscene_flow_host.host.run_control import MAX_ATTEMPTS, backoff_seconds
from devscene_flow_host.host.run_records import write_park
from devscene_flow_host.host.store import legacy_walk_state_path, walk_state_path, walk_store
from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    read_answered_pairs,
    read_pair_text,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.graph_hash import read_graph_hash
from devscene_flow_host.records.ledger import (
    GRAPH_HASH_PREFIX,
    RUN_MODE_HEADING,
    ledger_path,
    read_recorded_graph_hash,
    require_ledger,
)

GRAPH_CHANGE_RAISER: Final = "graph-hash"
GRAPH_HASH_ARTIFACT: Final = "graph-hash"
CONTINUE_ANSWER: Final = "continue"
STOP_ANSWER: Final = "stop"
CHANGE_TITLE: Final = "The run's graphs changed since this run recorded them"
COMMIT_TITLE: Final = "The graph hash could not be committed"
CHANGE_BODY: Final = (
    "The graphs this run drives changed since this run recorded them.\n"
    "\n"
    "- recorded: `{recorded}`\n"
    "- now: `{digest}`\n"
    "\n"
    "The graph files hashed:\n"
    "\n"
    "{files}\n"
    "\n"
    "Nothing has run: no phase started on the changed graphs.\n"
    "\n"
    "## Q1 — Continue on the new graphs, or stop the run?\n"
    "\n"
    "Answer `continue` to accept the new graphs: the saved walk is discarded, rebuilt from the "
    "ledger, and the new digest recorded. Answer `stop` to end the run.\n"
)
REASK_BODY: Final = (
    "The graphs this run drives changed since this run recorded them, and the last answer was "
    "neither `continue` nor `stop`:\n"
    "\n"
    "```text\n{answer}\n```\n"
    "\n"
    "- recorded: `{recorded}`\n"
    "- now: `{digest}`\n"
    "\n"
    "The graph files hashed:\n"
    "\n"
    "{files}\n"
    "\n"
    "Nothing has run: no phase started on the changed graphs.\n"
    "\n"
    "## Q1 — Continue on the new graphs, or stop the run?\n"
    "\n"
    "Answer `continue` to accept the new graphs: the saved walk is discarded, rebuilt from the "
    "ledger, and the new digest recorded. Answer `stop` to end the run.\n"
)
COMMIT_BODY: Final = (
    "The graph hash `{digest}` could not be committed:\n"
    "\n"
    "```text\n{cause}\n```\n"
    "\n"
    "The `- graph-hash:` line is written in the worktree's ledger but not committed. "
    "No phase has run.\n"
    "\n"
    "## Q1 — Re-run the graph-hash commit?\n"
    "\n"
    "Answer once the cause is cleared; any answer re-runs the record-and-commit step alone.\n"
)
RECORDED_NARRATION: Final = "graph: recorded {digest}"
CHANGED_NARRATION: Final = "graph: changed from {recorded} to {digest}; parked"
CONTINUED_NARRATION: Final = (
    "graph: changed; continuing on the new graphs, the saved walk discarded"
)
COMMIT_FAILED_NARRATION: Final = "graph: the graph-hash commit failed ({cause}); parked"
STOP_DETAIL: Final = (
    "the run's graphs changed ({recorded} to {digest}) and the park was answered '{answer}'"
)
_LEDGER_MODE: Final = 0o644
_QUESTION_LABEL: Final = re.compile(r"q[0-9]+[:.)]?")
_WORD_DECORATION: Final = "`*_\"'"
_SEPARATORS: Final = frozenset({"-", "—", ":"})

GateKind: TypeAlias = Literal["unchanged", "recorded", "accepted", "parked", "stop"]


@dataclass(frozen=True)
class GraphGate:
    kind: GateKind
    digest: str
    consumed: tuple[int, ...]
    detail: str | None


async def check_graphs(
    *,
    worktree: Path,
    state_dir: str,
    branch: str,
    graphs: Sequence[tuple[str, Path]],
    wrapper: Path,
    narrate: Callable[[str], None],
) -> GraphGate:
    digest = read_graph_hash(graphs)
    recorded = read_recorded_graph_hash(worktree, state_dir, branch)
    change_pairs, commit_pairs = _graph_pairs(worktree, state_dir, branch)
    change = change_pairs[-1] if change_pairs else None
    consumed: list[int] = []

    async def record() -> GraphGate | None:
        cause = await _record(worktree, state_dir, branch, digest, wrapper)
        if cause is None:
            return None
        write_park(
            worktree,
            state_dir,
            branch,
            raised_by=GRAPH_CHANGE_RAISER,
            title=COMMIT_TITLE,
            body=COMMIT_BODY.format(digest=digest, cause=cause),
        )
        narrate(COMMIT_FAILED_NARRATION.format(cause=cause))
        return GraphGate("parked", digest, tuple(consumed), None)

    if commit_pairs:
        consumed.append(commit_pairs[-1].index)
        if recorded == digest:
            if (failed := await record()) is not None:
                return failed
            narrate(RECORDED_NARRATION.format(digest=digest))
            if change is not None:
                consumed.append(change.index)
                return GraphGate("accepted", digest, tuple(consumed), None)
            return GraphGate("recorded", digest, tuple(consumed), None)

    if recorded is None:
        if (failed := await record()) is not None:
            return failed
        narrate(RECORDED_NARRATION.format(digest=digest))
        return GraphGate("recorded", digest, tuple(consumed), None)

    if recorded == digest:
        if change is not None:
            consumed.append(change.index)
        return GraphGate("unchanged", digest, tuple(consumed), None)

    files = "\n".join(f"- `{_quoted_path(worktree, path)}`" for _, path in graphs)
    if change is None:
        write_park(
            worktree,
            state_dir,
            branch,
            raised_by=GRAPH_CHANGE_RAISER,
            title=CHANGE_TITLE,
            body=CHANGE_BODY.format(recorded=recorded, digest=digest, files=files),
        )
        narrate(CHANGED_NARRATION.format(recorded=recorded, digest=digest))
        return GraphGate("parked", digest, tuple(consumed), None)

    word = _answer_word(read_pair_text(worktree, change.answer))
    if word == CONTINUE_ANSWER:
        _discard_walk(worktree, state_dir, branch, [flow for flow, _ in graphs])
        if (failed := await record()) is not None:
            return failed
        narrate(CONTINUED_NARRATION)
        consumed.append(change.index)
        return GraphGate("accepted", digest, tuple(consumed), None)
    consumed.append(change.index)
    if word == STOP_ANSWER:
        detail = STOP_DETAIL.format(recorded=recorded, digest=digest, answer=STOP_ANSWER)
        return GraphGate("stop", digest, tuple(consumed), detail)
    write_park(
        worktree,
        state_dir,
        branch,
        raised_by=GRAPH_CHANGE_RAISER,
        title=CHANGE_TITLE,
        body=REASK_BODY.format(answer=word, recorded=recorded, digest=digest, files=files),
    )
    narrate(CHANGED_NARRATION.format(recorded=recorded, digest=digest))
    return GraphGate("parked", digest, tuple(consumed), None)


def _graph_pairs(
    worktree: Path, state_dir: str, branch: str
) -> tuple[list[AnsweredPair], list[AnsweredPair]]:
    change: list[AnsweredPair] = []
    commit: list[AnsweredPair] = []
    for pair in read_answered_pairs(worktree, state_dir, branch):
        if (pair.raised_by or "").split(" ", 1)[0] != GRAPH_CHANGE_RAISER:
            continue
        first = read_pair_text(worktree, pair.question).split("\n", 1)[0].removesuffix("\r")
        if first == f"# {CHANGE_TITLE}":
            change.append(pair)
        elif first == f"# {COMMIT_TITLE}":
            commit.append(pair)
    return change, commit


def _answer_word(text: str) -> str:
    for line in text.split("\n"):
        tokens = [token.strip(_WORD_DECORATION).lower() for token in line.split()]
        tokens = [token for token in tokens if token and token not in _SEPARATORS]
        if tokens and _QUESTION_LABEL.fullmatch(tokens[0]):
            tokens = tokens[1:]
        if tokens:
            return tokens[0].removesuffix(".")
    return ""


def _quoted_path(worktree: Path, path: Path) -> str:
    try:
        return path.relative_to(worktree).as_posix()
    except ValueError:
        return path.as_posix()


def _discard_walk(worktree: Path, state_dir: str, branch: str, flows: Sequence[str]) -> None:
    refusals = RefusalStore(worktree, state_dir, branch)
    with refusals.lock():
        refusals.clear()
        RevisionFindingsStore(worktree, state_dir, branch).clear()
        PrintedReadsStore(worktree, state_dir, branch).clear()
        for flow in flows:
            with walk_store(worktree, state_dir, branch, flow).lock():
                walk_state_path(worktree, state_dir, branch, flow).unlink(missing_ok=True)
        legacy = legacy_walk_state_path(worktree, state_dir, branch)
        with FileStateStore(legacy).lock():
            legacy.unlink(missing_ok=True)


async def _record(
    worktree: Path, state_dir: str, branch: str, digest: str, wrapper: Path
) -> str | None:
    """The step's failure cause, or `None` when the line is committed or had nothing to commit."""
    write_graph_hash(worktree, state_dir, branch, digest)
    attempt = 1
    while True:
        try:
            result = await commit_artifact(wrapper, worktree, GRAPH_HASH_ARTIFACT, push=False)
        except CommitRefLockError as error:
            if attempt >= MAX_ATTEMPTS:
                return str(error)
            attempt += 1
            await asyncio.sleep(backoff_seconds())
            continue
        except CommitPointError as error:
            return str(error)
        return landed_wrong_reason(result, flip=None)


def write_graph_hash(repo_root: Path, state_dir: str, branch: str, digest: str) -> None:
    require_ledger(repo_root, state_dir, branch)
    path = ledger_path(repo_root, state_dir, branch)
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    lines = text.split("\n")
    heading = next(
        (i for i, line in enumerate(lines) if line.removesuffix("\r") == RUN_MODE_HEADING), None
    )
    if heading is None:
        raise RecordError(f"{path}: no '{RUN_MODE_HEADING}' heading to record the graph hash under")
    end = next(
        (i for i in range(heading + 1, len(lines)) if lines[i].startswith("## ")), len(lines)
    )
    new_line = GRAPH_HASH_PREFIX + digest
    existing = [i for i in range(heading + 1, end) if lines[i].startswith(GRAPH_HASH_PREFIX)]
    if existing:
        lines[existing[-1]] = new_line
    else:
        last = max((i for i in range(heading + 1, end) if lines[i].strip()), default=heading)
        lines.insert(last + 1, new_line)
    _replace(path, "\n".join(lines))


def _replace(path: Path, text: str) -> None:
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".progress.")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(text.encode("utf-8"))
        os.chmod(temporary, _LEDGER_MODE)
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)
        raise
