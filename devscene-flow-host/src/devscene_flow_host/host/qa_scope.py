"""`QaScope`, whose interactive tests are meant: `TASK_QA`, the task run's, or `round_qa(number)`,
those of a user-review round.

The rule:
- A scope holds everything in which the two differ, so one loop serves both.
- `test_round` counts the task run's rounds over the whole branch, and a user-review round's own
  alone.
- `require_screened` raises `PromptEdited`. For a user-review round, a review file of a later round
  changes nothing.
- `open_nodes` and `answered_pairs` are `host/row_walk.py` → `open_park_nodes` and
  `host/single_row.py` → `own_answered_pairs`. For a user-review round only a question that also has
  a line equal to `park_line` counts, so an answer never reaches another round.

Deliberately not covered:
- The testers' results: `host/test_results.py` takes `review_round`.
- A `RecordError` of a record read here: it propagates.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import FlowGraph

from devscene_flow_host.host.interactive_tests_flow import (
    INTERACTIVE_TESTS_FLOW,
    REVIEW_INTERACTIVE_TESTS_FLOW,
)
from devscene_flow_host.host.row_walk import open_park_nodes
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX
from devscene_flow_host.host.screened_prompt import (
    require_screened_fixes,
    require_screened_prompt,
)
from devscene_flow_host.host.single_row import own_answered_pairs
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.ledger import (
    QA_ENTRY,
    REVIEW_QA_ENTRY,
    TASK_ENGINE,
    USER_REVIEW_ENGINE,
)
from devscene_flow_host.records.round_parks import (
    INTERACTIVE_TESTS_PARK_LINE,
    read_open_round_parks,
    read_round_pairs,
)
from devscene_flow_host.records.ui_test_rounds import (
    TestRound,
    read_review_test_round,
    read_test_round,
)

TASK_TITLE_PREFIX: Final = "Phase E"
ROUND_TITLE_PREFIX: Final = "Interactive tests of user-review round {number}"


@dataclass(frozen=True)
class QaScope:
    """`entry` is the ledger entry; it also opens the row's narrated lines and names its pause
    phase. `review_round` is the number of the user-review round, `None` for the task run.
    `title_prefix` opens a question's title. `park_line` is the line each question of the round
    carries, `None` for the task run."""

    flow: str
    entry: str
    review_round: int | None
    heartbeat_tag: str
    title_prefix: str
    park_line: str | None
    reentry_command: str

    def test_round(self, repo_root: Path, state_dir: str, branch: str) -> TestRound:
        if self.review_round is None:
            return read_test_round(repo_root, state_dir, branch)
        return read_review_test_round(repo_root, state_dir, branch, self.review_round)

    def require_screened(self, repo_root: Path, state_dir: str, branch: str) -> None:
        if self.review_round is None:
            require_screened_prompt(repo_root, state_dir, branch)
        else:
            require_screened_fixes(repo_root, state_dir, branch, self.review_round)

    def open_nodes(
        self, graph: FlowGraph, repo_root: Path, state_dir: str, branch: str
    ) -> tuple[str, ...]:
        if self.park_line is None:
            return open_park_nodes(graph, repo_root, state_dir, branch)
        parks = read_open_round_parks(repo_root, state_dir, branch, graph.flow, self.park_line)
        raisers = {f"{graph.flow} {node}{RAISED_BY_SUFFIX}": node for node in graph.nodes}
        nodes = (raisers.get(park.raised_by or "") for park in parks)
        return tuple(dict.fromkeys(node for node in nodes if node is not None))

    def answered_pairs(
        self, graph: FlowGraph, repo_root: Path, state_dir: str, branch: str
    ) -> list[AnsweredPair]:
        pairs = own_answered_pairs(graph, repo_root, state_dir, branch)
        if self.park_line is None:
            return pairs
        rounds = read_round_pairs(repo_root, state_dir, branch, graph.flow, self.park_line)
        return [pair for pair in pairs if pair in rounds]


TASK_QA: Final = QaScope(
    flow=INTERACTIVE_TESTS_FLOW,
    entry=QA_ENTRY,
    review_round=None,
    heartbeat_tag="E",
    title_prefix=TASK_TITLE_PREFIX,
    park_line=None,
    reentry_command=REENTRY_COMMANDS[TASK_ENGINE],
)


def round_qa(number: int) -> QaScope:
    return QaScope(
        flow=REVIEW_INTERACTIVE_TESTS_FLOW,
        entry=REVIEW_QA_ENTRY,
        review_round=number,
        heartbeat_tag="QA",
        title_prefix=ROUND_TITLE_PREFIX.format(number=number),
        park_line=INTERACTIVE_TESTS_PARK_LINE.format(number=number),
        reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE],
    )
