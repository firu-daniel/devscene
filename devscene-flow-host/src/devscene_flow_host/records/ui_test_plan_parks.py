"""Reads the clarification questions, answered and open, that one user-review round's UI-test plan
update raised.

The rule: `read_update_pairs` and `read_open_update_parks` are `records/round_parks.py` →
`read_round_pairs` and `read_open_round_parks` with `UI_TEST_PLAN_PARK_LINE` for `number`, under
that module's rule. No bash reader of this line exists.

Deliberately not covered:
- A park an engine session raised while it updated the plan itself: its origin names no flow, so it
  is never returned.
- Which answers the writer gets.
- Writing a park.
"""

from pathlib import Path
from typing import Final

from devscene_flow_host.records.clarifications import AnsweredPair, OpenQuestion
from devscene_flow_host.records.round_parks import read_open_round_parks, read_round_pairs

UI_TEST_PLAN_PARK_LINE: Final = "UI-test plan update: user-review round {number}"


def read_update_pairs(
    repo_root: Path, state_dir: str, branch: str, flow: str, number: int
) -> tuple[AnsweredPair, ...]:
    return read_round_pairs(
        repo_root, state_dir, branch, flow, UI_TEST_PLAN_PARK_LINE.format(number=number)
    )


def read_open_update_parks(
    repo_root: Path, state_dir: str, branch: str, flow: str, number: int
) -> tuple[OpenQuestion, ...]:
    return read_open_round_parks(
        repo_root, state_dir, branch, flow, UI_TEST_PLAN_PARK_LINE.format(number=number)
    )
