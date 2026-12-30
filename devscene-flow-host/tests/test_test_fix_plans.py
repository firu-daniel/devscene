"""The rule this file exists to enforce: `test_fix_plan_path`, `test_fix_findings_dir`,
`test_fix_review_folder` and `test_fix_findings_root` spell the core's `<test_fix_plan_path>`,
`<test_fix_findings_dir>`, `<test_fix_review_folder>` and `<test_fix_findings_root>` rows;
`list_fix_plan_indices` returns one gate key's indices for one branch, in numeric round order,
and nothing else in the directory; `has_open_entry`, `has_any_entry` and
`has_park_answer_consumed` answer `### G.0 Resolve the round`'s three `grep -c` counts over the
text given, and `done_entry_count` counts its `[x]` entries, each matching the entry form only,
never a bare `[ ]` or `[x]` in prose; `review_gate_key` is `review_<n>`, and a round below 1 a
`ValueError`.
Each unreadable index raises `RecordError` with one exact line.

Every index is planted under `tmp_path`. Every expected value is a literal written from the task
plan's rules, never taken from the reader's output.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant one
  under `tmp_path`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.test_fix_plans import (
    FixPlanIndex,
    done_entry_count,
    has_any_entry,
    has_open_entry,
    has_park_answer_consumed,
    list_fix_plan_indices,
    read_index_text,
    review_gate_key,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_dir as fix_findings_dir,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_root as fix_findings_root,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_plan_path as fix_plan_path,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_review_folder as fix_review_folder,
)

_STATE = "harness-runs"
_DIR = "harness-runs/test_fix_plans"


def _plant(repo_root: Path, rel: str, data: bytes) -> None:
    path = repo_root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def test_the_review_gate_key_is_review_and_the_round() -> None:
    assert review_gate_key(1) == "review_1"
    assert review_gate_key(11) == "review_11"


def test_a_review_gate_key_below_round_1_raises() -> None:
    with pytest.raises(ValueError, match="^review_gate_key takes a round of at least 1, not 0$"):
        review_gate_key(0)


def test_the_path_is_the_setup_rows_spelling() -> None:
    assert fix_plan_path("harness-runs", "feat_x", "task", 2) == (
        "harness-runs/test_fix_plans/feat_x_task_round_2.md"
    )


def test_the_findings_dir_is_the_setup_rows_spelling() -> None:
    assert fix_findings_dir("harness-runs", "feat_x", "task", 2) == (
        "harness-runs/test_fix_plans/feat_x_task_round_2/"
    )


def test_the_findings_dir_of_a_branch_with_a_slash_keeps_the_slash() -> None:
    assert fix_findings_dir("harness-runs", "feat/x", "task", 1) == (
        "harness-runs/test_fix_plans/feat/x_task_round_1/"
    )


def test_the_review_folder_is_the_setup_rows_spelling() -> None:
    assert fix_review_folder("harness-runs", "feat_x", "task", 2) == (
        "harness-runs/test_fix_plan_reviews/feat_x_task_round_2/"
    )


def test_the_review_folder_of_a_branch_with_a_slash_keeps_the_slash() -> None:
    assert fix_review_folder("harness-runs", "feat/x", "task", 1) == (
        "harness-runs/test_fix_plan_reviews/feat/x_task_round_1/"
    )


def test_the_findings_root_is_the_setup_rows_spelling() -> None:
    assert fix_findings_root("harness-runs", "feat_x", "review_2", 3) == (
        "harness-runs/test_fix_point_reviews/feat_x_review_2_round_3/"
    )


def test_the_findings_root_of_the_task_gate_key() -> None:
    assert fix_findings_root("harness-runs", "feat_x", "task", 3) == (
        "harness-runs/test_fix_point_reviews/feat_x_task_round_3/"
    )


def test_the_findings_root_keeps_the_literal_templates() -> None:
    assert fix_findings_root("{state_dir}", "{branch}", "review_2", 3) == (
        "{state_dir}/test_fix_point_reviews/{branch}_review_2_round_3/"
    )


def test_no_directory_lists_no_index(tmp_path: Path) -> None:
    assert list_fix_plan_indices(tmp_path, _STATE, "feat_x", "task") == ()


def test_indices_come_in_numeric_order_and_strangers_are_skipped(tmp_path: Path) -> None:
    for name in (
        "feat_x_task_round_10.md",
        "feat_x_task_round_2.md",
        "feat_x_task_round_1.md",
        "feat_x_review_round_1.md",
        "feat_xy_task_round_1.md",
        "feat_x_task_round_1.md.bak",
        "feat_x_task_round_a.md",
    ):
        _plant(tmp_path, f"{_DIR}/{name}", b"# Index\n")
    assert list_fix_plan_indices(tmp_path, _STATE, "feat_x", "task") == (
        FixPlanIndex(number=1, rel="harness-runs/test_fix_plans/feat_x_task_round_1.md"),
        FixPlanIndex(number=2, rel="harness-runs/test_fix_plans/feat_x_task_round_2.md"),
        FixPlanIndex(number=10, rel="harness-runs/test_fix_plans/feat_x_task_round_10.md"),
    )


def test_a_branch_with_a_slash_is_listed_under_its_subdirectory(tmp_path: Path) -> None:
    _plant(tmp_path, f"{_DIR}/feat/x_task_round_1.md", b"# Index\n")
    assert list_fix_plan_indices(tmp_path, _STATE, "feat/x", "task") == (
        FixPlanIndex(number=1, rel="harness-runs/test_fix_plans/feat/x_task_round_1.md"),
    )


def test_an_open_entry_is_found() -> None:
    assert has_open_entry("## Phase 2 Readiness — Ordered Fix List\n\n1. [ ] **Fix 1** — a\n")


def test_a_ticked_entry_is_not_open() -> None:
    assert not has_open_entry("## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Fix 1** — a\n")


def test_a_bare_marker_in_the_lead_paragraph_is_not_an_entry() -> None:
    text = "# Index\n\nEach entry opens `[ ]` and is ticked `[x]` when it lands.\n"
    assert not has_open_entry(text)
    assert not has_any_entry(text)


def test_a_ticked_entry_is_an_entry() -> None:
    assert has_any_entry("2. [x] **Fix 2** — b\n")


def test_text_with_no_entry_has_none() -> None:
    assert not has_any_entry("## Not fixable on this branch\n\n- the network gate\n")


def test_the_done_entries_are_counted_and_prose_and_open_entries_are_not() -> None:
    text = "Lead: mark [x] when done.\n1. [x] **Finding 1** — a\n2. [ ] **Finding 2** — b\n"
    assert done_entry_count(text + "3. [x] **Finding 3** — c\n") == 2


def test_a_consumed_marker_is_found_at_line_start() -> None:
    assert has_park_answer_consumed("# Index\n\nPark answer consumed: q_1.md\n")


def test_a_consumed_marker_mid_line_is_not_found() -> None:
    assert not has_park_answer_consumed("# Index\n\nSee `Park answer consumed:` below.\n")


def test_the_working_text_is_read(tmp_path: Path) -> None:
    _plant(tmp_path, f"{_DIR}/feat_x_task_round_1.md", b"1. [ ] **Fix 1** \xe2\x80\x94 a\n")
    assert read_index_text(tmp_path, f"{_DIR}/feat_x_task_round_1.md") == "1. [ ] **Fix 1** — a\n"


def test_a_missing_index_raises(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as caught:
        read_index_text(tmp_path, f"{_DIR}/feat_x_task_round_1.md")
    assert str(caught.value) == (
        f"{tmp_path}/harness-runs/test_fix_plans/feat_x_task_round_1.md: "
        "no such test fix plan index"
    )


def test_an_index_that_is_not_utf8_raises(tmp_path: Path) -> None:
    _plant(tmp_path, f"{_DIR}/feat_x_task_round_1.md", b"\xff\xfe\n")
    with pytest.raises(RecordError) as caught:
        read_index_text(tmp_path, f"{_DIR}/feat_x_task_round_1.md")
    assert str(caught.value) == (
        f"{tmp_path}/harness-runs/test_fix_plans/feat_x_task_round_1.md: not UTF-8 text"
    )
