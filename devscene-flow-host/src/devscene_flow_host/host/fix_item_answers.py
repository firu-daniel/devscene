"""`FixItemAnswers`: each answered question of a user-review round's fix loop, or of its test-fix
loop, handed to the one fix of the one round it names, and the pairs a drive is finished with.

The rule:
- It takes the branch's top-level and archived answered pairs whose `Raised by: ` line opens with
  the graph's flow and one of its nodes; a pair of any other origin is never taken. A stopped
  run's watcher archives an answered pair whose fix has not landed, so an archived pair is delivered
  like a top-level one. Where an index sits in both places the top-level pair is taken.
- With `round_line`, the pairs are `records/round_parks.py` → `read_round_pairs` for that line, and
  a pair is archived when its index is not a top-level answered pair's. With `nodes`, a pair is
  kept only when `call_failures.origin_node` reads one of them from its origin.
- A question names a fix when `names` holds for its escalation unit, except that one raised at a
  node of `undelivered` names none. It is for the nodes reached after the commit, where the open fix
  a question names is already the next one.
- The defaults — `names_fix`, no `round_line`, no `nodes`, no `undelivered` — are the fixes row's.
- `notes_for` and `unit_committed` are `host/loop_answers.py` → `UnitAnswers`' over the kept pairs
  not raised at an `undelivered` node, with `function_parks=True`.
- `answered_after(unit, layer)` is the highest review number `records/review_limit.py` →
  `parse_review_limit` reads, for that layer, from a question naming that fix; `-1` with none.
- `consumed(pending_nodes)` is top-level indices only, ascending: a pair naming a fix that landed
  in this drive or is not open in the row's index, an earlier round's fix included; and a pair
  naming no fix, unless its node is in `pending_nodes`, the nodes the walk still waits at. The
  index is read on each call. One that cannot be read closes no fix, so the drive still reports
  its exit.
- A `RecordError` from reading a pair propagates.

Deliberately not covered:
- Writing a question: `host/loop_exits.py`.
- Archiving a consumed pair: the watcher's, from the command's `consumed:` line.
"""

from collections.abc import Callable, Collection
from dataclasses import dataclass
from pathlib import Path

from graphscene import FlowGraph

from devscene_flow_host.host.call_failures import origin_node
from devscene_flow_host.host.entry_loop import LoopRow, loop_path, park_unit
from devscene_flow_host.host.fix_item_row import names_fix
from devscene_flow_host.host.loop_answers import UnitAnswers, escalation_unit
from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    read_answered_pairs,
    read_archived_pairs,
    read_pair_text,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.review_limit import parse_review_limit
from devscene_flow_host.records.round_parks import read_round_pairs


@dataclass(frozen=True)
class _Question:
    """`fix` is the `park_unit` name of the fix the question names, `None` when it names none."""

    index: int
    node: str
    fix: str | None
    limit: tuple[str, int] | None
    archived: bool


class FixItemAnswers:
    def __init__(
        self,
        graph: FlowGraph,
        row: LoopRow,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        names: Callable[[str], bool] = names_fix,
        round_line: str | None = None,
        nodes: Collection[str] | None = None,
        undelivered: Collection[str] = (),
    ) -> None:
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._names = names
        self._undelivered = frozenset(undelivered)
        if round_line is None:
            top_level = {
                pair.index: pair
                for pair in read_answered_pairs(repo_root, state_dir, branch)
                if _raised_by_graph(graph, pair)
            }
            archived = {
                pair.index: pair
                for pair in read_archived_pairs(repo_root, state_dir, branch)
                if _raised_by_graph(graph, pair)
            }
            read = [pair for _, pair in sorted({**archived, **top_level}.items())]
        else:
            top_level = {
                pair.index: pair for pair in read_answered_pairs(repo_root, state_dir, branch)
            }
            read = [
                pair
                for pair in read_round_pairs(repo_root, state_dir, branch, graph.flow, round_line)
                if _raised_by_graph(graph, pair)
            ]
        pairs = [
            pair for pair in read if nodes is None or origin_node(graph, pair.raised_by) in nodes
        ]
        delivered = [
            pair for pair in pairs if origin_node(graph, pair.raised_by) not in self._undelivered
        ]
        self._units = UnitAnswers(
            delivered, graph, row.row, repo_root=repo_root, function_parks=True
        )
        self._questions = [
            self._question(graph, pair, archived=pair.index not in top_level) for pair in pairs
        ]

    def notes_for(self, label: str) -> str:
        return self._units.notes_for(label)

    def unit_committed(self, label: str) -> None:
        self._units.unit_committed(label)

    def answered_after(self, unit: str, layer: str) -> int:
        return max(
            (
                question.limit[1]
                for question in self._questions
                if question.fix == unit
                and question.limit is not None
                and question.limit[0] == layer
            ),
            default=-1,
        )

    def consumed(self, pending_nodes: Collection[str]) -> tuple[int, ...]:
        landed = self._units.consumed()
        open_fixes = self._open_fixes()
        finished: list[int] = []
        for question in self._questions:
            if question.archived:
                continue
            if question.fix is None:
                done = question.node not in pending_nodes
            else:
                done = question.index in landed or (
                    open_fixes is not None and question.fix not in open_fixes
                )
            if done:
                finished.append(question.index)
        return tuple(finished)

    def _question(self, graph: FlowGraph, pair: AnsweredPair, *, archived: bool) -> _Question:
        text = read_pair_text(self._repo_root, pair.question)
        node = origin_node(graph, pair.raised_by)
        unit = None if node in self._undelivered else escalation_unit(text, self._row.row)
        return _Question(
            index=pair.index,
            node=node,
            fix=unit if unit is not None and self._names(unit) else None,
            limit=parse_review_limit(text),
            archived=archived,
        )

    def _open_fixes(self) -> frozenset[str] | None:
        """`None` when the index cannot be read."""
        index = loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)
        try:
            entries = read_readiness(self._repo_root / index)
        except RecordError:
            return None
        return frozenset(park_unit(self._row, entry) for entry in entries if entry.open)


def _raised_by_graph(graph: FlowGraph, pair: AnsweredPair) -> bool:
    # `origin_node` also reads a bare node name, which a planning graph's park carries.
    if not (pair.raised_by or "").startswith(f"{graph.flow} "):
        return False
    return origin_node(graph, pair.raised_by) in graph.nodes
