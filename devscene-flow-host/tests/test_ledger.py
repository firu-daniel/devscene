"""The rule this file exists to enforce: `read_planning_marks` reads the `P1`-`P3` marks as
`pd_ledger_read` does — a line opening with a mark and `<entry>.` sets the mark, the last such line
wins, no such line is `None`, and an unreadable ledger is a `RecordError` with one exact message;
`read_recorded_graph_hash` reads the last `- graph-hash:` line inside the `## Run mode` section,
`None` without one, and a malformed value is a `RecordError` with one exact message;
`read_ledger_entries` reads every entry line with its mark, in order of first appearance, a repeated
id taking its last mark; `require_ledger` passes an existing ledger and raises for a missing one
with the message every reader gives; and the `## Run mode` section's other lines — including a
pre-branch ledger's `Source:`, `- skipped:` and `- ignored:` — change no reader's answer; and
`BRANCH_REVIEW_ENTRIES`, `CODE_REVIEW_ENTRY`, `SKEPTIC_REVIEW_ENTRIES`, `RUN_GATES_ENTRY`,
`STATISTICS_ENTRY`, `OBSERVATIONS_ENTRY` and `CLARIFICATION_DIGEST_ENTRY` name the task-engine
template's `Bg`, `Bm`, `C`, `C2g`, `C2m`, `C2f`, `G`, `Ds`, `Do` and `Dc`, and `UI_TEST_PLAN_ENTRY`,
`USER_REVIEW_RUN_GATES_ENTRY`, `REVIEW_QA_ENTRY`, `REVIEW_DOCS_ENTRY`, `REVIEW_STATISTICS_ENTRY`,
`REVIEW_OBSERVATIONS_ENTRY` and `ROUND_COMPLETE_ENTRY` the user-review template's `RU`, `RG`, `R4`,
`R5d`, `R5s`, `R5o` and `R5`;
`read_recorded_run_mode` reads the last `- phases:` and `- remote-skipped:` lines of `## Run mode`,
each value up to its comment, `{}` and `()` without a line, and a malformed value is a
`RecordError` with one exact message; `read_ledger_entry_texts` maps each entry id to its last
line's trimmed text;
`read_ledger_header` reads the first line's engine and round, `None` for any other first line, and
`parse_ledger_header` reads the same from a ledger's text; and
`read_screened_lines` returns the lines of exactly the screening record's form, wherever they sit,
in file order, a repeated line once; and `read_committed_ledger_entries` reads the entries of the
ledger `HEAD` holds, whatever the disk holds, `()` when it holds none; and `read_ledger_at_commit`
reads the header and the entries of the ledger a given commit holds, whatever `HEAD` and the disk
hold, `None` when that commit holds none, `entries` `()` when the ledger there has no entry, and a
`RecordError` with one exact message when it is not UTF-8; and `round_start_commit` is the oldest
commit of the unbroken run of ledger commits, back from `HEAD`, whose ledger is the given
user-review round's, `None` when `HEAD`'s is not.

Every ledger is planted under `tmp_path`; every expected value is written from the rules in the
task plan, never taken from the output of the code under test.

Deliberately not covered:
- An `OSError` other than a missing ledger, which propagates unwrapped: no portable way to plant
  one under `tmp_path`.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    BRANCH_REVIEW_ENTRIES,
    CLARIFICATION_DIGEST_ENTRY,
    CODE_REVIEW_ENTRY,
    OBSERVATIONS_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_QA_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    RUN_GATES_ENTRY,
    SKEPTIC_REVIEW_ENTRIES,
    STATISTICS_ENTRY,
    TASK_ENGINE,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_ENGINE,
    USER_REVIEW_RUN_GATES_ENTRY,
    CommittedLedger,
    LedgerEntry,
    LedgerHeader,
    PlanningMarks,
    RecordedRunMode,
    ledger_path,
    parse_ledger_header,
    read_committed_ledger_entries,
    read_ledger_at_commit,
    read_ledger_entries,
    read_ledger_entry_texts,
    read_ledger_header,
    read_planning_marks,
    read_recorded_graph_hash,
    read_recorded_run_mode,
    read_screened_lines,
    require_ledger,
    round_start_commit,
)
from round_fixtures import commit, git, init_repo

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
- [-] Dd.     Docs phase resolved (docs committed, nothing to write, or failed)
- [ ] Ds.     Branch statistics resolved (committed & pushed, or none written with the cause logged)
- [ ] Do.     Improvement observations resolved (committed & pushed, none to write, or failed)
- [ ] Dc.     Clarification digest resolved (committed & pushed, nothing to digest, or failed)
- [ ] D.      Run complete (completion check passed; the Done summary follows)
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _plant(root: Path, data: bytes) -> Path:
    path = ledger_path(root, "state", "feat_x")
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    return path


def test_the_ledger_path_is_under_the_state_dir(tmp_path: Path) -> None:
    assert ledger_path(tmp_path, "state", "feat_x") == (
        tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    )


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
        LedgerEntry(id="Dd", mark="-"),
        LedgerEntry(id="Ds", mark=" "),
        LedgerEntry(id="Do", mark=" "),
        LedgerEntry(id="Dc", mark=" "),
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


_PRE_BRANCH_HASH: Final = "sha256:" + "a1b2c3d4e5f60718" * 4

# A ledger written before the run mode was removed: its `## Run mode` section still carries
# `Source:`, `- skipped:` and `- ignored:` lines.
_PRE_BRANCH_LEDGER: Final = f"""# Flow progress — feat_x   (engine: task)

## Run mode
Source: state/task_prompts/feat_x_task_prompt.md → `### Run mode`
- skipped: architecture
- ignored: skip the docs (not a planning entry)
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: {_PRE_BRANCH_HASH}

## Planning
- [x] P1. Task plan converged
- [-] P2. UI-test plan converged — or no_ui
- [ ] P3. Plans committed & pushed

## Implementation
- [x] A.      Tasks implemented
- [-] A2g.    Branch architecture review resolved
- [-] A2f.    Architecture findings fixed
"""


def test_a_pre_branch_run_mode_block_reads_as_before(tmp_path: Path) -> None:
    _plant(tmp_path, _PRE_BRANCH_LEDGER.encode())
    assert read_recorded_graph_hash(tmp_path, "state", "feat_x") == (
        "sha256:a1b2c3d4e5f60718a1b2c3d4e5f60718a1b2c3d4e5f60718a1b2c3d4e5f60718"
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (
        LedgerEntry(id="P1", mark="x"),
        LedgerEntry(id="P2", mark="-"),
        LedgerEntry(id="P3", mark=" "),
        LedgerEntry(id="A", mark="x"),
        LedgerEntry(id="A2g", mark="-"),
        LedgerEntry(id="A2f", mark="-"),
    )
    assert read_planning_marks(tmp_path, "state", "feat_x") == PlanningMarks(p1="x", p2="-", p3=" ")


def test_the_branch_review_entries_are_the_generating_then_the_meta_review_entry() -> None:
    assert BRANCH_REVIEW_ENTRIES == ("Bg", "Bm")


def test_the_code_review_entry_is_c() -> None:
    assert CODE_REVIEW_ENTRY == "C"


def test_the_skeptic_review_entries_are_the_generating_the_meta_review_then_the_fix_entry() -> None:
    assert SKEPTIC_REVIEW_ENTRIES == ("C2g", "C2m", "C2f")


def test_the_run_gates_entry_is_the_templates_g_line(tmp_path: Path) -> None:
    # `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, verbatim.
    _plant(
        tmp_path,
        b"- [ ] G.      Run gates passed (the Run gates wrapper printed pass: test passed, "
        b"typecheck passed or not run for <none>)\n",
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (LedgerEntry(id="G", mark=" "),)
    assert RUN_GATES_ENTRY == "G"


def test_the_statistics_entry_is_the_templates_ds_line(tmp_path: Path) -> None:
    # `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, verbatim.
    _plant(
        tmp_path,
        b"- [ ] Ds.     Branch statistics resolved (committed & pushed, or none written with the "
        b"cause logged)\n",
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (LedgerEntry(id="Ds", mark=" "),)
    assert STATISTICS_ENTRY == "Ds"


def test_the_observations_entry_is_the_templates_do_line(tmp_path: Path) -> None:
    # `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, verbatim.
    _plant(
        tmp_path,
        b"- [ ] Do.     Improvement observations resolved (committed & pushed, none to write, or "
        b"failed with the cause logged)\n",
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (LedgerEntry(id="Do", mark=" "),)
    assert OBSERVATIONS_ENTRY == "Do"


def test_the_clarification_digest_entry_is_the_templates_dc_line(tmp_path: Path) -> None:
    # `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, verbatim.
    _plant(
        tmp_path,
        b"- [ ] Dc.     Clarification digest resolved (committed & pushed, nothing to digest, or "
        b"failed with the cause logged)\n",
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (LedgerEntry(id="Dc", mark=" "),)
    assert CLARIFICATION_DIGEST_ENTRY == "Dc"


def test_the_ui_test_plan_entry_is_the_user_review_templates_ru_line(tmp_path: Path) -> None:
    # `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → the user-review
    # engine's lines from `RU` on, verbatim.
    _plant(
        tmp_path,
        b"- [ ] RU. UI-test plan updated for the fixes (augment committed, nothing to add, or "
        b"no_ui)\n"
        b"- [ ] RG. Run gates passed (the Run gates wrapper printed pass: test passed, typecheck "
        b"passed or not run for <none>)\n"
        b"- [ ] R5d. Docs phase resolved (docs committed, nothing to write, or failed with the "
        b"cause logged)\n"
        b"- [ ] R5s. Post-user-review statistics resolved (committed & pushed, or none written "
        b"with the cause logged)\n"
        b"- [ ] R5o. Improvement observations resolved (committed & pushed, none to write, or "
        b"failed with the cause logged)\n"
        b"- [ ] R5c. Clarification digest resolved (committed & pushed, nothing to digest, or "
        b"failed with the cause logged)\n"
        b"- [ ] R5. Round complete (completion check passed; the Done summary follows)\n",
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (
        LedgerEntry(id="RU", mark=" "),
        LedgerEntry(id="RG", mark=" "),
        LedgerEntry(id="R5d", mark=" "),
        LedgerEntry(id="R5s", mark=" "),
        LedgerEntry(id="R5o", mark=" "),
        LedgerEntry(id="R5c", mark=" "),
        LedgerEntry(id="R5", mark=" "),
    )
    assert UI_TEST_PLAN_ENTRY == "RU"
    assert USER_REVIEW_RUN_GATES_ENTRY == "RG"
    assert REVIEW_STATISTICS_ENTRY == "R5s"
    assert REVIEW_OBSERVATIONS_ENTRY == "R5o"
    assert REVIEW_DOCS_ENTRY == "R5d"
    assert ROUND_COMPLETE_ENTRY == "R5"


def test_the_rounds_qa_entry_is_the_user_review_templates_r4_line(tmp_path: Path) -> None:
    # `host/ledger_templates/user_review.md`, verbatim.
    _plant(
        tmp_path,
        b"- [ ] R4. QA passed (UI-test index all [x], or only blocked tests left / no_ui)\n",
    )
    assert read_ledger_entries(tmp_path, "state", "feat_x") == (LedgerEntry(id="R4", mark=" "),)
    assert REVIEW_QA_ENTRY == "R4"


def test_the_recorded_run_mode_is_read_from_a_rendered_template_line(tmp_path: Path) -> None:
    # `host/ledger_templates/task.md`'s two lines as `render_ledger` fills them, comments kept.
    _plant(
        tmp_path,
        b"## Run mode\n"
        b"- phases: parity=true, qa=false, docs=true   (from devscene.config.json, read at this "
        b"write; an unset flag is false)\n"
        b"- remote-skipped: qa   (from the launch prompt's headless-run clause, read at this "
        b"write; `none` for a session started from a terminal)\n",
    )
    recorded = read_recorded_run_mode(tmp_path, "state", "feat_x")
    assert recorded == RecordedRunMode(
        phases={"parity": True, "qa": False, "docs": True}, remote_skipped=("qa",)
    )
    assert list(recorded.phases) == ["parity", "qa", "docs"]


def test_a_remote_skipped_none_is_no_id(tmp_path: Path) -> None:
    _plant(tmp_path, _TASK_ENGINE_LEDGER.encode())
    assert read_recorded_run_mode(tmp_path, "state", "feat_x") == RecordedRunMode(
        phases={"parity": False, "qa": True, "docs": False}, remote_skipped=()
    )


def test_no_run_mode_lines_read_as_empty(tmp_path: Path) -> None:
    _plant(tmp_path, b"## Run mode\n- graph-hash: x\n## Planning\n- phases: qa=true\n")
    assert read_recorded_run_mode(tmp_path, "state", "feat_x") == RecordedRunMode(
        phases={}, remote_skipped=()
    )


def test_the_last_run_mode_line_wins(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        b"## Run mode\r\n- phases: qa=true\r\n- phases: qa=false\r\n"
        b"- remote-skipped: none\r\n- remote-skipped: qa, docs\r\n",
    )
    assert read_recorded_run_mode(tmp_path, "state", "feat_x") == RecordedRunMode(
        phases={"qa": False}, remote_skipped=("qa", "docs")
    )


@pytest.mark.parametrize("value", ["parity=yes", "parity=true,", "", "qa"])
def test_a_malformed_phases_line_raises(tmp_path: Path, value: str) -> None:
    path = _plant(tmp_path, f"## Run mode\n- phases: {value}\n".encode())
    with pytest.raises(RecordError) as raised:
        read_recorded_run_mode(tmp_path, "state", "feat_x")
    assert str(raised.value) == (
        f"{path}: the '- phases:' line under '## Run mode' is not '<name>=<true|false>, …': "
        f"'{value}'"
    )


@pytest.mark.parametrize("value", ["", "qa,", "qa docs"])
def test_a_malformed_remote_skipped_line_raises(tmp_path: Path, value: str) -> None:
    path = _plant(tmp_path, f"## Run mode\n- remote-skipped: {value}\n".encode())
    with pytest.raises(RecordError) as raised:
        read_recorded_run_mode(tmp_path, "state", "feat_x")
    assert str(raised.value) == (
        f"{path}: the '- remote-skipped:' line under '## Run mode' is not 'none' or "
        f"comma-separated ids: '{value}'"
    )


def test_a_missing_ledger_raises_for_the_recorded_run_mode(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_recorded_run_mode(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_the_engines_are_named_as_the_header_names_them() -> None:
    assert TASK_ENGINE == "task"
    assert USER_REVIEW_ENGINE == "user_review"


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("(engine: task)", LedgerHeader(engine="task", round_number=None)),
        ("(engine: task)\r", LedgerHeader(engine="task", round_number=None)),
        ("(engine: user_review, round 1)", LedgerHeader(engine="user_review", round_number=1)),
        ("(engine: user_review, round 010)", LedgerHeader(engine="user_review", round_number=10)),
        ("(engine: user_review)", None),
        ("(engine: user_review, round )", None),
        ("(engine: user_review, round two)", None),
        ("(engine: user_review, round 2", None),
        ("(engine: docs)", None),
        ("", None),
    ],
)
def test_the_header_is_the_first_lines_engine_and_round(
    tmp_path: Path, header: str, expected: LedgerHeader | None
) -> None:
    _plant(tmp_path, f"# Flow progress — feat_x   {header}\n\n(engine: task)\n".encode())
    assert read_ledger_header(tmp_path, "state", "feat_x") == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "# Flow progress — feat_x   (engine: task)\n\n(engine: user_review, round 2)\n",
            LedgerHeader(engine="task", round_number=None),
        ),
        (
            "# Flow progress — feat_x   (engine: user_review, round 2)\n\n(engine: task)\n",
            LedgerHeader(engine="user_review", round_number=2),
        ),
        ("# Flow progress — feat_x   (engine: user_review, round 2b)\n", None),
        ("", None),
    ],
)
def test_the_header_is_parsed_from_a_ledgers_text(text: str, expected: LedgerHeader | None) -> None:
    assert parse_ledger_header(text) == expected


def test_a_missing_ledger_raises_for_the_header(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_ledger_header(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_the_screened_lines_are_read_in_file_order_a_repeated_one_once(tmp_path: Path) -> None:
    prompt = "  - screened: state/task_prompts/feat_x_task_prompt.md sha256=" + "0a" * 32
    review = "  - screened: state/user_reviews/feat_x_review.md sha256=" + "1b" * 32
    _plant(
        tmp_path,
        f"## Planning\n- [x] P0. Untrusted input screened\n{prompt}\n"
        f"## Fix planning\n- [x] R0. Untrusted input screened\n{review}\n{prompt}\n".encode(),
    )
    assert read_screened_lines(tmp_path, "state", "feat_x") == (prompt, review)


@pytest.mark.parametrize(
    "line",
    [
        "- screened: a.md sha256=" + "0a" * 32,
        "    - screened: a.md sha256=" + "0a" * 32,
        "  - [x] screened: a.md sha256=" + "0a" * 32,
        "  - screened: a.md sha256=" + "0A" * 32,
        "  - screened: a.md sha256=" + "0a" * 31,
        "  - screened: a.md sha256=" + "0a" * 33,
        "  - screened: a.md sha256=" + "0a" * 32 + " ",
        "  - screened: a.md sha256=" + "0a" * 32 + "\r",
        "  - screened:  sha256=" + "0a" * 32,
        "  - screened: a.md",
    ],
)
def test_a_near_miss_is_not_a_screened_line(tmp_path: Path, line: str) -> None:
    _plant(tmp_path, f"- [x] R0. Untrusted input screened\n{line}\n".encode())
    assert read_screened_lines(tmp_path, "state", "feat_x") == ()


def test_a_missing_ledger_raises_for_the_screened_lines(tmp_path: Path) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as raised:
        read_screened_lines(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"the flow-progress ledger '{path}' does not exist"


def test_the_committed_entries_are_heads_whatever_the_disk_holds(tmp_path: Path) -> None:
    init_repo(tmp_path)
    path = _plant(tmp_path, b"- [x] R2. Plan committed\n- [ ] R3. Fixes\n")
    commit(tmp_path, [path], "one")
    path.write_bytes(b"- [x] R2. Plan committed\n- [x] R3. Fixes\n- [-] RU. UI\n")
    expected = (LedgerEntry(id="R2", mark="x"), LedgerEntry(id="R3", mark=" "))
    assert read_committed_ledger_entries(tmp_path, "state", "feat_x") == expected
    path.unlink()
    assert read_committed_ledger_entries(tmp_path, "state", "feat_x") == expected


def test_a_ledger_head_does_not_hold_has_no_committed_entries(tmp_path: Path) -> None:
    init_repo(tmp_path)
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "one")
    _plant(tmp_path, b"- [x] R3. Fixes\n")
    assert read_committed_ledger_entries(tmp_path, "state", "feat_x") == ()


def test_a_committed_ledger_that_is_not_utf8_raises(tmp_path: Path) -> None:
    init_repo(tmp_path)
    path = _plant(tmp_path, b"- [x] R3. \xff\n")
    commit(tmp_path, [path], "one")
    path.write_bytes(b"- [x] R3. Fixes\n")
    with pytest.raises(RecordError) as raised:
        read_committed_ledger_entries(tmp_path, "state", "feat_x")
    assert str(raised.value) == f"{tmp_path}/state/flow_progress/feat_x_progress.md: not UTF-8 text"


def test_the_ledger_at_a_commit_is_that_commits_whatever_head_and_the_disk_hold(
    tmp_path: Path,
) -> None:
    init_repo(tmp_path)
    path = _plant(
        tmp_path,
        b"# Flow progress (engine: user_review, round 1)\n- [x] R3. Fixes\n- [ ] R5. End\n",
    )
    commit(tmp_path, [path], "one")
    older = git(tmp_path, "rev-parse", "HEAD").strip()
    path.write_bytes(b"# Flow progress (engine: user_review, round 2)\n- [-] R5. End\n")
    commit(tmp_path, [path], "two")
    path.write_bytes(b"# Flow progress (engine: task)\n- [x] D. End\n")

    assert read_ledger_at_commit(tmp_path, "state", "feat_x", older) == CommittedLedger(
        header=LedgerHeader(engine="user_review", round_number=1),
        entries=(LedgerEntry(id="R3", mark="x"), LedgerEntry(id="R5", mark=" ")),
    )
    assert read_ledger_at_commit(tmp_path, "state", "feat_x", "HEAD") == CommittedLedger(
        header=LedgerHeader(engine="user_review", round_number=2),
        entries=(LedgerEntry(id="R5", mark="-"),),
    )


def test_a_commit_with_no_ledger_is_none_and_one_with_no_entry_is_not(tmp_path: Path) -> None:
    init_repo(tmp_path)
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "one")
    without = git(tmp_path, "rev-parse", "HEAD").strip()
    path = _plant(tmp_path, b"# Flow progress\n")
    commit(tmp_path, [path], "two")
    empty = git(tmp_path, "rev-parse", "HEAD").strip()

    assert read_ledger_at_commit(tmp_path, "state", "feat_x", without) is None
    assert read_ledger_at_commit(tmp_path, "state", "feat_x", empty) == CommittedLedger(
        header=None, entries=()
    )


def test_a_ledger_at_a_commit_that_is_not_utf8_raises(tmp_path: Path) -> None:
    init_repo(tmp_path)
    path = _plant(tmp_path, b"- [x] R3. \xff\n")
    commit(tmp_path, [path], "one")
    older = git(tmp_path, "rev-parse", "HEAD").strip()
    path.write_bytes(b"- [x] R3. Fixes\n")
    commit(tmp_path, [path], "two")
    with pytest.raises(RecordError) as raised:
        read_ledger_at_commit(tmp_path, "state", "feat_x", older)
    assert str(raised.value) == (
        f"{tmp_path}/state/flow_progress/feat_x_progress.md at {older}: not UTF-8 text"
    )


def _commit_ledger(root: Path, header: str, mark: str) -> str:
    path = ledger_path(root, "state", "feat_x")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# Flow progress — feat_x   ({header})\n- [{mark}] R3. Fixes\n", "utf-8")
    commit(root, [path], header)
    return git(root, "rev-parse", "HEAD").strip()


def test_a_round_starts_at_its_first_ledger_until_a_later_rounds_replaces_it(
    tmp_path: Path,
) -> None:
    init_repo(tmp_path)
    _commit_ledger(tmp_path, "engine: task", " ")
    first = _commit_ledger(tmp_path, "engine: user_review, round 1", " ")
    _commit_ledger(tmp_path, "engine: user_review, round 1", "x")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "no ledger change")
    assert round_start_commit(tmp_path, "state", "feat_x", 1) == first

    second = _commit_ledger(tmp_path, "engine: user_review, round 2", " ")
    _commit_ledger(tmp_path, "engine: user_review, round 2", "x")
    assert round_start_commit(tmp_path, "state", "feat_x", 2) == second
    assert round_start_commit(tmp_path, "state", "feat_x", 1) is None


def test_a_ledger_that_is_not_the_rounds_has_no_start_commit(tmp_path: Path) -> None:
    init_repo(tmp_path)
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "no ledger")
    assert round_start_commit(tmp_path, "state", "feat_x", 1) is None
    _commit_ledger(tmp_path, "engine: task", " ")
    assert round_start_commit(tmp_path, "state", "feat_x", 1) is None


def test_each_entry_maps_to_its_last_lines_trimmed_text(tmp_path: Path) -> None:
    _plant(
        tmp_path,
        b"- [ ] A.      Tasks implemented  \r\n- [x] G.      Run gates passed\n"
        b"- [x] A.      Tasks implemented again\n",
    )
    assert dict(read_ledger_entry_texts(tmp_path, "state", "feat_x")) == {
        "A": "Tasks implemented again",
        "G": "Run gates passed",
    }
