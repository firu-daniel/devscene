"""A round's `RoundResume`, built from its files on disk for GraphScene's `Walker.start`.

The rule: `round_resume` reads as `flow-walker.sh`'s `start_round` and `start_record`. The entry is
a round's writer (role writer) or a round node (role set); any other entry has no resume. Then:
- no round file opens round 0's whole set;
- a round with files missing, whose evidence is consistent, records the present gates and opens
  only the missing ones;
- any other incomplete round opens the whole set at that round;
- a complete round that is unreadable or has no FAIL is reviewed again;
- a FAIL with the next revision note on disk opens the next round;
- a FAIL without the note records every verdict, so the round closes at once.
Convergence is never inferred from files. A recorded gate's file is repo-relative, as
`start_record` stores `round.findings.<gate>`.
`round_resume` carries no counters, as bash's `start` does. `rebuild_resume` rebuilds the round
node's counter from the round files, counting from the last fresh budget:
- its base is the greatest round `b`, `1 ≤ b ≤ r`, whose revision note is absent, else `0` — a
  writer's revised round carries its note and every `start` begins a fresh budget without one;
- the seed is the resume's number minus the base;
- a resume that closes its round `FAIL` at once with `seed + 1 ≥ cap` already took `onCap`, so the
  walk is rebuilt as that park's answer started it: at the writer, with no counters;
- an entry with no round, or a round declaring no `counter` or no `revisionNote`, gets
  `round_resume`'s result unchanged.
With `budget_start`, the round the limit counts from, `rebuild_resume` differs in four ways:
- the base is `budget_start`, whichever notes are absent;
- a spent limit is not restarted at the writer: the round closes `FAIL` from its files with its
  seed, so the walk takes `onCap` again;
- the next revision note counts only when `HEAD` holds it: an uncommitted one is what a killed
  writer left, and the plan beside it is not a finished revision;
- a resume numbered below `budget_start` opens `budget_start`'s whole set with the counter at 0: the
  plan that round reviews is already written, and the files left are an earlier round's.

Deliberately not covered:
- The prompt variants and the refusal count: a lost walk still loses them.
- Picking the entry: the caller's, from the ledger.
"""

from dataclasses import dataclass, replace
from pathlib import Path

from graphscene import DispatchNode, FlowGraph, GateRecord, PredicateHost, RoundNode, RoundResume

from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.reviewers import round_of_writer
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.round_evidence import (
    ROUND_PLACEHOLDER,
    GateEvidence,
    RoundEvidence,
    read_round_evidence,
)


def _skipped(graph: FlowGraph, host: PredicateHost, gate: str) -> bool:
    node = graph.nodes[gate]
    if not isinstance(node, DispatchNode):
        return False
    for entry in node.skip or ():
        answer = host.answer(entry.when, gate)
        if answer is None:
            # `Walker.start` refuses this predicate itself on arrival.
            return False
        if answer:
            return True
    return False


def _folder(graph: FlowGraph, repo_root: Path, state_dir: str, branch: str, gate: str) -> Path:
    node = graph.nodes[gate]
    if not isinstance(node, DispatchNode) or node.findings_folder is None:
        raise ValueError(f"round gate '{gate}' declares no findingsFolder")
    return repo_root / render_path(node.findings_folder, state_dir, branch).rstrip("/")


def _records(repo_root: Path, gates: tuple[GateEvidence, ...]) -> tuple[GateRecord, ...]:
    return tuple(
        GateRecord(item.gate, item.status, item.file.relative_to(repo_root).as_posix())
        for item in gates
        if item.status in ("PASS", "FAIL")
    )


@dataclass(frozen=True)
class _Read:
    round_node: RoundNode
    writer: bool
    note_template: str | None
    evidence: RoundEvidence


def _read(
    graph: FlowGraph, host: PredicateHost, repo_root: Path, state_dir: str, branch: str, entry: str
) -> _Read | None:
    rn = round_of_writer(graph, entry)
    writer = rn is not None
    if rn is None:
        node = graph.nodes.get(entry)
        if not isinstance(node, RoundNode):
            return None
        rn = node

    note_template = (
        None
        if rn.revision_note is None
        else str(repo_root / render_path(graph.paths[rn.revision_note], state_dir, branch))
    )
    plan_paths = [repo_root / render_path(graph.paths[p], state_dir, branch) for p in rn.plan or ()]
    gates = [
        (g, _folder(graph, repo_root, state_dir, branch, g))
        for g in rn.gates
        if writer or not _skipped(graph, host, g)
    ]
    try:
        evidence = read_round_evidence(repo_root, note_template, plan_paths, gates)
    except RecordError as error:
        raise RecordError(f"cannot read the round evidence of '{rn.id}': {error}") from error
    return _Read(rn, writer, note_template, evidence)


def _closes_at_once(read: _Read) -> bool:
    statuses = {item.status for item in read.evidence.gates}
    return (
        not read.writer
        and not statuses & {"missing", "unreadable"}
        and "FAIL" in statuses
        and not read.evidence.note_present
    )


def _resume(repo_root: Path, read: _Read) -> RoundResume | None:
    rn, evidence = read.round_node, read.evidence
    r = evidence.round
    if r is None:
        return None
    if read.writer:
        return RoundResume(rn.id, r + 1)
    statuses = {item.status for item in evidence.gates}
    if "missing" in statuses:
        if "unreadable" not in statuses and evidence.plan == "not-newer":
            return RoundResume(rn.id, r, _records(repo_root, evidence.gates))
        return RoundResume(rn.id, r)
    if "unreadable" in statuses or "FAIL" not in statuses:
        return RoundResume(rn.id, r)
    if evidence.note_present:
        return RoundResume(rn.id, r + 1)
    return RoundResume(rn.id, r, _records(repo_root, evidence.gates))


def round_resume(
    graph: FlowGraph,
    host: PredicateHost,
    repo_root: Path,
    state_dir: str,
    branch: str,
    entry: str | None = None,
) -> RoundResume | None:
    read = _read(graph, host, repo_root, state_dir, branch, entry or graph.start)
    return None if read is None else _resume(repo_root, read)


def _budget_base(note_template: str, r: int) -> int:
    for b in range(r, 0, -1):
        if not Path(note_template.replace(ROUND_PLACEHOLDER, str(b), 1)).exists():
            return b
    return 0


def _with_committed_note(repo_root: Path, read: _Read) -> _Read:
    """`read`, its next revision note counted as absent when `HEAD` does not hold it."""
    r = read.evidence.round
    if r is None or not read.note_template or not read.evidence.note_present:
        return read
    note = Path(read.note_template.replace(ROUND_PLACEHOLDER, str(r + 1), 1))
    if committed_bytes(repo_root, note.relative_to(repo_root).as_posix()) is not None:
        return read
    return replace(read, evidence=replace(read.evidence, note_present=False))


def rebuild_resume(
    graph: FlowGraph,
    host: PredicateHost,
    repo_root: Path,
    state_dir: str,
    branch: str,
    entry: str,
    *,
    budget_start: int | None = None,
) -> tuple[str, RoundResume | None]:
    read = _read(graph, host, repo_root, state_dir, branch, entry)
    if read is None:
        return entry, None
    if budget_start is not None:
        read = _with_committed_note(repo_root, read)
    resume = _resume(repo_root, read)
    rn, r = read.round_node, read.evidence.round
    if resume is None or r is None or rn.counter is None or not read.note_template:
        return entry, resume
    if budget_start is not None:
        if resume.number < budget_start:
            return entry, RoundResume(rn.id, budget_start, counters={rn.counter: 0})
        return entry, replace(resume, counters={rn.counter: resume.number - budget_start})
    seed = resume.number - _budget_base(read.note_template, r)
    spent = _closes_at_once(read) and seed + 1 >= graph.counters[rn.counter].cap
    if spent and rn.writer is not None:
        return rn.writer, round_resume(graph, host, repo_root, state_dir, branch, rn.writer)
    return entry, replace(resume, counters={rn.counter: seed})
