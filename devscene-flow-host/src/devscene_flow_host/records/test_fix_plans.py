"""Reads a branch's Run gates test fix plan indices: which exist, their text, and what it holds.

The rule: these readers read as `plugin/instructions/plan_orchestration_instructions_core.md` →
`### G.0 Resolve the round` steps 1-2 and its **Pending an answer.** paragraph read the indices.
Each takes a `<gate_key>`: the task engine's `TASK_GATE_KEY`, or `review_gate_key(<n>)`, the
user-review engine's `review_<n>` (`plugin/instructions/user_review_fixes_instructions_core.md` →
`## Setup` step 2), `<n>` at least 1 or a `ValueError`.
`test_fix_plan_path` is the core's `## Setup` step 2 `<test_fix_plan_path>` row,
`<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>.md`. `test_fix_findings_dir` and
`test_fix_review_folder` are the same step's `<test_fix_findings_dir>` and
`<test_fix_review_folder>` rows, `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>/` and
`<state_dir>/test_fix_plan_reviews/<branch>_<gate_key>_round_<j>/`, each with its trailing `/`.
`test_fix_findings_root` is the `<test_fix_findings_root>` row of
`plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup` step 2 and
`plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2,
`<state_dir>/test_fix_point_reviews/<branch>_<gate_key>_round_<gate_round>/`, with its trailing `/`.
`list_fix_plan_indices` lists the
directory holding round 1's path and keeps each file whose name fully matches round 1's with the
round number as all digits, sorted by number; a missing directory yields `()`. `read_index_text`
reads the working file as UTF-8. `has_open_entry` is step 2's `grep -cE '^[0-9]+\\. \\[ \\]'`,
`has_any_entry` the paragraph's `grep -cE '^[0-9]+\\. \\[[ x]\\]'`, `done_entry_count` the count of
`^[0-9]+\\. \\[x\\]` lines, and `has_park_answer_consumed` its `grep -c '^Park answer consumed:'`,
each over the text it is given; each matches the entry form only, never a bare `[ ]`, which the
index's lead paragraph names in prose. A missing index or one whose bytes are not UTF-8 is a
`RecordError`; any other `OSError` propagates. The module returns values and decides nothing about
the round.

Deliberately not covered:
- Which index git tracks: `records/git_tracked.py`'s.
- Which index is modified in the working tree: `records/worktree_status.py`'s.
- The round and its arm: `host/gate_rounds.py`'s.
"""

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.records.errors import RecordError

# The task engine's `<gate_key>`, the core's `## Setup` step 2 table's value cell.
TASK_GATE_KEY: Final = "task"
_REVIEW_GATE_KEY: Final = "review_{number}"
TEST_FIX_PLANS_DIRECTORY: Final = "test_fix_plans"
TEST_FIX_PLAN_REVIEWS_DIRECTORY: Final = "test_fix_plan_reviews"
TEST_FIX_POINT_REVIEWS_DIRECTORY: Final = "test_fix_point_reviews"
PARK_ANSWER_CONSUMED_PREFIX: Final = "Park answer consumed:"
_OPEN_ENTRY: Final = re.compile(r"^[0-9]+\. \[ \]", re.MULTILINE)
_ANY_ENTRY: Final = re.compile(r"^[0-9]+\. \[[ x]\]", re.MULTILINE)
_DONE_ENTRY: Final = re.compile(r"^[0-9]+\. \[x\]", re.MULTILINE)
_CONSUMED: Final = re.compile(rf"^{re.escape(PARK_ANSWER_CONSUMED_PREFIX)}", re.MULTILINE)


@dataclass(frozen=True)
class FixPlanIndex:
    """`rel` is the index's repo-relative path; `number` its round."""

    number: int
    rel: str


def review_gate_key(number: int) -> str:
    if number < 1:
        raise ValueError(f"review_gate_key takes a round of at least 1, not {number}")
    return _REVIEW_GATE_KEY.format(number=number)


def test_fix_plan_path(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    return PurePosixPath(
        state_dir, TEST_FIX_PLANS_DIRECTORY, f"{branch}_{gate_key}_round_{j}.md"
    ).as_posix()


def test_fix_findings_dir(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    return (
        PurePosixPath(
            state_dir, TEST_FIX_PLANS_DIRECTORY, f"{branch}_{gate_key}_round_{j}"
        ).as_posix()
        + "/"
    )


def test_fix_review_folder(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    return (
        PurePosixPath(
            state_dir, TEST_FIX_PLAN_REVIEWS_DIRECTORY, f"{branch}_{gate_key}_round_{j}"
        ).as_posix()
        + "/"
    )


def test_fix_findings_root(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    return (
        PurePosixPath(
            state_dir, TEST_FIX_POINT_REVIEWS_DIRECTORY, f"{branch}_{gate_key}_round_{j}"
        ).as_posix()
        + "/"
    )


def list_fix_plan_indices(
    repo_root: Path, state_dir: str, branch: str, gate_key: str
) -> tuple[FixPlanIndex, ...]:
    first = PurePosixPath(test_fix_plan_path(state_dir, branch, gate_key, 1))
    prefix = first.name.removesuffix("1.md")
    name = re.compile(rf"{re.escape(prefix)}([0-9]+){re.escape('.md')}")
    try:
        entries = list((repo_root / first.parent).iterdir())
    except (FileNotFoundError, NotADirectoryError):
        return ()
    found = [
        FixPlanIndex(number=int(match.group(1)), rel=(first.parent / entry.name).as_posix())
        for entry in entries
        if (match := name.fullmatch(entry.name)) and entry.is_file()
    ]
    return tuple(sorted(found, key=lambda index: index.number))


def read_index_text(repo_root: Path, rel: str) -> str:
    path = repo_root / rel
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"{path}: no such test fix plan index") from None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def has_open_entry(text: str) -> bool:
    return _OPEN_ENTRY.search(text) is not None


def has_any_entry(text: str) -> bool:
    return _ANY_ENTRY.search(text) is not None


def done_entry_count(text: str) -> int:
    return len(_DONE_ENTRY.findall(text))


def has_park_answer_consumed(text: str) -> bool:
    return _CONSUMED.search(text) is not None
