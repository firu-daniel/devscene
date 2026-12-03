"""The rule this file exists to enforce: `read_run_mode` reads the run mode's skipped ids as the
bash walker's `fw_run_mode_skipped` does — the ledger's `## Run mode` block wins, the caller's ids
are used only when no ledger exists, and neither answering is a `RunModeUnresolved` with one exact
reason — and `parse_skipped` reads a list as `fw_id_in_list` does; and `read_planning_marks` reads
the `P1`-`P3` marks as `pd_ledger_read` does — a line opening with a mark and `<entry>.` sets the
mark, the last such line wins, no such line is `None`, and an unreadable ledger is a `RecordError`
with one exact message; and `read_run_mode_entries` reads the `## Run mode` section's `- skipped:`
value and `- ignored:` entries as `pd_run_mode_line` did, and nothing outside that section; and
`read_recorded_graph_hash` reads the last `- graph-hash:` line inside that same section, `None`
without one, and a malformed value is a `RecordError` with one exact message; and
`read_ledger_entries` reads every entry line with its mark, in order of first appearance, a repeated
id taking its last mark; and `require_ledger` passes an existing ledger and raises for a missing one
with the message every reader gives.

Every ledger is planted under `tmp_path`; every expected value is written from the rules in the
task plan, never taken from the output of the code under test.

Deliberately not covered:
- An `OSError` other than a missing ledger, which propagates unwrapped: no portable way to plant
  one under `tmp_path`.
"""

from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    IgnoredEntry,
    LedgerEntry,
    PlanningMarks,
    RunMode,
    RunModeEntries,
    RunModeUnresolved,
    ledger_path,
    parse_skipped,
    read_ledger_entries,
    read_planning_marks,
    read_recorded_graph_hash,
    read_run_mode,
    read_run_mode_entries,
    require_ledger,
)

_NO_SKIPPED_LINE = RunModeUnresolved(
    "the flow-progress ledger for 'feat_x' has no '- skipped:' line under '## Run mode'"
)
_NO_RECORD = RunModeUnresolved(
    "no run-mode record: no flow-progress ledger for 'feat_x' and no skipped ids given"
)
_HASH: Final = "sha256:" + "0123456789abcdef" * 4
_OTHER_HASH: Final = "sha256:" + "fedcba9876543210" * 4

# `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **Task engine**,
# with marks planted on `P0`-`P3` and `A`-`D` and a `screened:` line under `P0`.
_TASK_ENGINE_LEDGER: Final = """# Flow progress — feat_x   (engine: task)

## Run mode
Source: state/task_prompts/feat_x_task_prompt.md → `### Run mode`
- skipped: qa
- phases: parity=false, qa=true, docs=false
- remote-skipped: none

## Planning
- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)
  - [x] screened: state/task_prompts/feat_x_task_prompt.md
- [x] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)
- [-] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui
- [x] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)

## Implementation
- [x] A.      Tasks implemented (story-index readiness all [x])
- [-] A1.5g.  Branch parity review resolved (index committed — or PASS with no findings)
- [-] A1.5f.  Parity findings fixed (findings index all [x] — or no index)
- [ ] A2g.    Branch architecture review resolved (index committed — or PASS with no findings)
- [ ] A2f.    Architecture findings fixed (findings index all [x] — or no index)
- [ ] Bg.     Branch review generated & committed
- [ ] Bm.     Review-plan meta-review PASS (B.2)
- [ ] C.      Code-review findings fixed
- [ ] C2g.    Skeptic review resolved (index committed — or PASS with no net-new findings)
- [ ] C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)
- [ ] C2f.    Skeptic findings fixed (findings index all [x] — or no index)
- [-] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)
- [ ] G.      Run gates passed (the Run gates wrapper printed pass)
- [ ] D.      Branch statistics committed & pushed
"""


def _plant(root: Path, data: bytes) -> Path:
    path = ledger_path(root, "state", "feat_x")
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    return path


def test_the_ledger_path_is_under_the_state_dir(tmp_path: Path) -> None:
    assert ledger_path(tmp_path, "state", "feat_x") == (
        tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    )


def test_the_ledger_as_the_harness_writes_it(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        b"## Run mode\n"
        b"Source: state/task_prompts/feat_x_task_prompt.md \xe2\x86\x92 `### Run mode`\n"
        b"- skipped: none\n"
        b"- phases: parity=false, qa=true, docs=false\n"
        b"\n"
        b"## Planning\n"
        b"- P1 done\n",
    )
    assert read_run_mode(tmp_path, "state", "feat_x", None) == RunMode(frozenset(), "ledger")


def test_the_ledger_wins_over_the_given_ids(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: parity, qa\n")
    assert read_run_mode(tmp_path, "state", "feat_x", "architecture") == RunMode(
        frozenset({"parity", "qa"}), "ledger"
    )


def test_trailing_whitespace_and_carriage_returns_are_tolerated(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode \r\n- skipped: qa\r\n")
    assert read_run_mode(tmp_path, "state", "feat_x", None) == RunMode(frozenset({"qa"}), "ledger")


def test_a_skipped_line_outside_the_run_mode_block_is_not_read(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Planning\n- skipped: qa\n")
    assert read_run_mode(tmp_path, "state", "feat_x", "qa") == _NO_SKIPPED_LINE


def test_a_run_mode_block_without_a_skipped_line_is_unresolved(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- phases: parity=false\n## Planning\n- skipped: qa\n")
    assert read_run_mode(tmp_path, "state", "feat_x", None) == _NO_SKIPPED_LINE


def test_an_empty_skipped_value_is_unresolved(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: \n")
    assert read_run_mode(tmp_path, "state", "feat_x", "qa") == _NO_SKIPPED_LINE


def test_without_a_ledger_the_given_ids_are_used(tmp_path: Path) -> None:
    assert read_run_mode(tmp_path, "state", "feat_x", "architecture") == RunMode(
        frozenset({"architecture"}), "argument"
    )


@pytest.mark.parametrize("skipped", [None, ""])
def test_without_a_ledger_or_ids_the_run_mode_is_unresolved(
    tmp_path: Path, skipped: str | None
) -> None:
    assert read_run_mode(tmp_path, "state", "feat_x", skipped) == _NO_RECORD


def test_a_ledger_that_is_not_utf8_raises(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"## Run mode\n- skipped: \xff\n")
    with pytest.raises(RecordError) as raised:
        read_run_mode(tmp_path, "state", "feat_x", None)
    assert str(raised.value) == f"{path}: not UTF-8 text"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("none", frozenset()),
        (" a , none, b ", frozenset({"a", "b"})),
        ("", frozenset()),
    ],
)
def test_parse_skipped(value: str, expected: frozenset[str]) -> None:
    assert parse_skipped(value) == expected


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (b"- [x] P1. a\n- [-] P2. b\n- [ ] P3. c\n", PlanningMarks(p1="x", p2="-", p3=" ")),
        (b"- [-] P1. a\n- [ ] P2. b\n- [x] P3. c\n", PlanningMarks(p1="-", p2=" ", p3="x")),
        (b"- [ ] P1. a\n- [x] P2. b\n- [-] P3. c\n", PlanningMarks(p1=" ", p2="x", p3="-")),
    ],
)
def test_each_mark_is_read_for_each_entry(
    tmp_path: Path, data: bytes, expected: PlanningMarks
) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: none\n\n## Planning\n" + data)
    assert read_planning_marks(tmp_path, "state", "feat_x") == expected


def test_an_entry_with_no_line_is_none(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Planning\n- [x] P1. plan\n- [x] P3. ui\n")
    assert read_planning_marks(tmp_path, "state", "feat_x") == PlanningMarks(
        p1="x", p2=None, p3="x"
    )


def test_the_last_line_for_an_entry_wins(tmp_path: Path) -> None:
    _plant(tmp_path, b"- [x] P2. first\n- [ ] P2. second\n")
    assert read_planning_marks(tmp_path, "state", "feat_x") == PlanningMarks(
        p1=None, p2=" ", p3=None
    )


def test_a_mark_after_leading_text_does_not_match(tmp_path: Path) -> None:
    _plant(tmp_path, b"note: - [x] P1. plan\n  - [x] P1. plan\n")
    assert read_planning_marks(tmp_path, "state", "feat_x") == PlanningMarks(
        p1=None, p2=None, p3=None
    )


def test_a_missing_ledger_raises_for_the_planning_marks(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_planning_marks(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_a_ledger_that_is_not_utf8_raises_for_the_planning_marks(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"- [x] P1. \xff\n")
    with pytest.raises(RecordError) as raised:
        read_planning_marks(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"{path}: not UTF-8 text"


def test_the_skipped_value_is_cut_before_its_comment(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: qa, docs   (from the task prompt)\n")
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="qa, docs", ignored=()
    )


def test_a_skipped_none_is_read_as_none(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: none\n")
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="none", ignored=()
    )


def test_no_skipped_line_reads_as_empty(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- phases: qa=true\n")
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="", ignored=()
    )


def test_a_later_skipped_line_overwrites_an_earlier_one(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: qa\n- skipped: docs\n")
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="docs", ignored=()
    )


def test_ignored_entries_split_at_the_last_reason(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        b"## Run mode\n"
        b"- skipped: none\n"
        b"- ignored: skip the (whole) review (not a directive (see run-mode))\n"
        b"- ignored: go fast\n",
    )
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="none",
        ignored=(
            IgnoredEntry(
                text="skip the (whole) review (not a directive",
                reason="see run-mode))",
            ),
            IgnoredEntry(text="go fast", reason=None),
        ),
    )


def test_lines_under_a_later_heading_are_not_read(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        b"- skipped: early\n"
        b"## Run mode\n"
        b"- skipped: qa\n"
        b"## Planning\n"
        b"- skipped: docs\n"
        b"- ignored: late\n",
    )
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="qa", ignored=()
    )


def test_a_crlf_ledger_is_read_without_its_carriage_returns(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\r\n- skipped: qa\r\n- ignored: go fast (vague)\r\n")
    assert read_run_mode_entries(tmp_path, "state", "feat_x") == RunModeEntries(
        skipped="qa", ignored=(IgnoredEntry(text="go fast", reason="vague)"),)
    )


def test_a_missing_ledger_raises_for_the_run_mode_entries(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_run_mode_entries(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_a_ledger_that_is_not_utf8_raises_for_the_run_mode_entries(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"## Run mode\n- skipped: \xff\n")
    with pytest.raises(RecordError) as raised:
        read_run_mode_entries(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"{path}: not UTF-8 text"


def test_an_existing_ledger_is_required_without_raising(tmp_path: Path) -> None:
    _plant(tmp_path, b"")
    require_ledger(tmp_path, "state", "feat_x")


def test_a_missing_ledger_raises_when_required(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        require_ledger(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_the_recorded_graph_hash_is_read(tmp_path: Path) -> None:
    _plant(tmp_path, f"## Run mode\n- skipped: none\n- graph-hash: {_HASH}  \n".encode())
    assert read_recorded_graph_hash(tmp_path, "state", "feat_x") == _HASH


def test_no_graph_hash_line_is_none(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- skipped: none\n")
    assert read_recorded_graph_hash(tmp_path, "state", "feat_x") is None


def test_the_last_graph_hash_line_wins(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        f"## Run mode\r\n- graph-hash: {_HASH}\r\n- graph-hash: {_OTHER_HASH}\r\n".encode(),
    )
    assert read_recorded_graph_hash(tmp_path, "state", "feat_x") == _OTHER_HASH


def test_a_graph_hash_line_outside_the_run_mode_section_is_none(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        f"- graph-hash: {_HASH}\n## Run mode\n- skipped: none\n"
        f"## Planning\n- graph-hash: {_OTHER_HASH}\n".encode(),
    )
    assert read_recorded_graph_hash(tmp_path, "state", "feat_x") is None


def test_a_malformed_graph_hash_raises(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"## Run mode\n- graph-hash: sha256:ABC\n")
    with pytest.raises(RecordError) as raised:
        read_recorded_graph_hash(tmp_path, "state", "feat_x")
    assert str(raised.value) == (
        f"{path}: the '- graph-hash:' line under '## Run mode' is not 'sha256:<64 hex>': "
        "'sha256:ABC'"
    )


def test_a_missing_ledger_raises_for_the_recorded_graph_hash(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_recorded_graph_hash(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_a_ledger_that_is_not_utf8_raises_for_the_recorded_graph_hash(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"## Run mode\n- graph-hash: \xff\n")
    with pytest.raises(RecordError) as raised:
        read_recorded_graph_hash(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"{path}: not UTF-8 text"


def test_the_task_engine_ledger_entries_are_read_in_order(tmp_path: Path) -> None:
    _plant(tmp_path, _TASK_ENGINE_LEDGER.encode())
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (
        LedgerEntry(id="P0", mark="x"),
        LedgerEntry(id="P1", mark="x"),
        LedgerEntry(id="P2", mark="-"),
        LedgerEntry(id="P3", mark="x"),
        LedgerEntry(id="A", mark="x"),
        LedgerEntry(id="A1.5g", mark="-"),
        LedgerEntry(id="A1.5f", mark="-"),
        LedgerEntry(id="A2g", mark=" "),
        LedgerEntry(id="A2f", mark=" "),
        LedgerEntry(id="Bg", mark=" "),
        LedgerEntry(id="Bm", mark=" "),
        LedgerEntry(id="C", mark=" "),
        LedgerEntry(id="C2g", mark=" "),
        LedgerEntry(id="C2m", mark=" "),
        LedgerEntry(id="C2f", mark=" "),
        LedgerEntry(id="E", mark="-"),
        LedgerEntry(id="G", mark=" "),
        LedgerEntry(id="D", mark=" "),
    )


def test_a_repeated_entry_keeps_its_first_position_and_its_last_mark(tmp_path: Path) -> None:
    _plant(tmp_path, b"- [ ] P1. plan\r\n- [ ] P2. ui\r\n- [x] P1. plan\r\n")
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (
        LedgerEntry(id="P1", mark="x"),
        LedgerEntry(id="P2", mark=" "),
    )


def test_a_missing_ledger_raises_for_the_ledger_entries(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_ledger_entries(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_a_ledger_that_is_not_utf8_raises_for_the_ledger_entries(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"- [x] P1. \xff\n")
    with pytest.raises(RecordError) as raised:
        read_ledger_entries(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"{path}: not UTF-8 text"
