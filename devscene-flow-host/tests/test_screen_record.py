"""The rule this file exists to enforce: `append_screened_line` writes one §1.3 record line,
`  - screened: <path> sha256=<sha>`, under the engine's screen entry, after the entry's existing
record lines; a line already there returns `False` with the ledger byte-identical; a section with
no entry line first gains `- [x] <entry text>` as its first line; the written ledger has mode
`0o644` and no temporary file is left beside it; a missing ledger and a missing section heading
raise `RecordError` with their exact messages; and the docs engine writes nothing.
`mark_screened_entry` flips a `[ ]` entry line to `[x]` and returns `True`; an `[x]` one returns
`False` with the ledger byte-identical; a section with no entry line gains `- [x] <entry text>` as
its first line; a `[-]` one raises `RecordError` with its exact message; and the docs engine
returns `False` without reading the ledger.

Every ledger is planted under `tmp_path` from `plugin/instructions/autonomous_pause_and_ledger.md`
→ `### 1.3 Templates`; every expected value is a literal written from the task plan's rules, never
taken from the code under test.

Deliberately not covered:
- The commit of the written ledger: `host/screen_functions.py`'s.
"""

import stat
from pathlib import Path

import pytest

from devscene_flow_host.host.screen_record import append_screened_line, mark_screened_entry
from devscene_flow_host.records.errors import RecordError

_STATE_DIR = "devscene"
_BRANCH = "feat_x"
_LEDGER_REL = "devscene/flow_progress/feat_x_progress.md"
_SHA_A = "a" * 64
_SHA_B = "b" * 64

_TASK_HEAD = (
    "# Flow progress — feat_x   (engine: task)\n\n## Run mode\n- skipped: none\n\n## Planning\n"
)
_TASK_TAIL = (
    "- [ ] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)\n"
    "- [ ] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui\n"
    "\n"
    "## Implementation\n"
    "- [ ] A.      Tasks implemented (story-index readiness all [x])\n"
)
_P0 = "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"


def _plant_ledger(tmp_path: Path, text: str) -> Path:
    ledger = tmp_path / _LEDGER_REL
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_bytes(text.encode("utf-8"))
    return ledger


def _append(tmp_path: Path, engine: str, path: str, sha: str) -> bool:
    return append_screened_line(tmp_path, _STATE_DIR, _BRANCH, engine, path=path, sha=sha)


def test_the_line_lands_under_p0_after_the_earlier_record_line(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path,
        _TASK_HEAD
        + _P0
        + f"  - screened: devscene/task_prompts/feat_x_task_prompt.md sha256={_SHA_A}\n"
        + _TASK_TAIL,
    )
    assert _append(tmp_path, "task", "devscene/clarifications/feat_x/answer_1.md", _SHA_B) is True
    assert ledger.read_text(encoding="utf-8") == (
        _TASK_HEAD
        + _P0
        + f"  - screened: devscene/task_prompts/feat_x_task_prompt.md sha256={_SHA_A}\n"
        + f"  - screened: devscene/clarifications/feat_x/answer_1.md sha256={_SHA_B}\n"
        + _TASK_TAIL
    )
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o644
    assert sorted(entry.name for entry in ledger.parent.iterdir()) == ["feat_x_progress.md"]


def test_a_line_already_recorded_returns_false_and_leaves_the_bytes(tmp_path: Path) -> None:
    text = (
        _TASK_HEAD
        + _P0
        + f"  - screened: devscene/task_prompts/feat_x_task_prompt.md sha256={_SHA_A}\n"
        + _TASK_TAIL
    )
    ledger = _plant_ledger(tmp_path, text)
    ledger.chmod(0o600)
    assert _append(tmp_path, "task", "devscene/task_prompts/feat_x_task_prompt.md", _SHA_A) is False
    assert ledger.read_bytes() == text.encode("utf-8")
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o600


def test_a_second_call_returns_false_with_the_bytes_unchanged(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, _TASK_HEAD + _P0 + _TASK_TAIL)
    assert _append(tmp_path, "task", "devscene/a.md", _SHA_A) is True
    written = ledger.read_bytes()
    assert _append(tmp_path, "task", "devscene/a.md", _SHA_A) is False
    assert ledger.read_bytes() == written


def test_a_ledger_with_no_p0_gains_it_first(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, _TASK_HEAD + _TASK_TAIL)
    assert _append(tmp_path, "task", "devscene/a.md", _SHA_A) is True
    assert ledger.read_text(encoding="utf-8") == (
        _TASK_HEAD
        + "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        + f"  - screened: devscene/a.md sha256={_SHA_A}\n"
        + _TASK_TAIL
    )


def test_a_user_review_ledger_records_under_r0(tmp_path: Path) -> None:
    head = (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n"
        "\n"
        "## Run mode\n"
        "- skipped: none\n"
        "\n"
        "## Fix planning\n"
        "- [x] R0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    )
    tail = "- [ ] R1. Fix plan written & converged (parity + architecture gates PASS)\n## Fixing\n"
    ledger = _plant_ledger(tmp_path, head + tail)
    assert _append(tmp_path, "user_review", "devscene/reviews/feat_x_review_2.md", _SHA_A) is True
    assert ledger.read_text(encoding="utf-8") == (
        head + f"  - screened: devscene/reviews/feat_x_review_2.md sha256={_SHA_A}\n" + tail
    )


def test_a_missing_ledger_is_a_record_error(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as caught:
        _append(tmp_path, "task", "devscene/a.md", _SHA_A)
    assert str(caught.value) == (
        "the ledger 'devscene/flow_progress/feat_x_progress.md' does not exist"
    )


def test_a_missing_section_heading_is_a_record_error(tmp_path: Path) -> None:
    text = "# Flow progress — feat_x   (engine: task)\n\n## Run mode\n- skipped: none\n"
    ledger = _plant_ledger(tmp_path, text)
    with pytest.raises(RecordError) as caught:
        _append(tmp_path, "task", "devscene/a.md", _SHA_A)
    assert str(caught.value) == (
        "the ledger 'devscene/flow_progress/feat_x_progress.md' carries no '## Planning' heading"
    )
    assert ledger.read_bytes() == text.encode("utf-8")


def test_the_docs_engine_writes_nothing(tmp_path: Path) -> None:
    text = _TASK_HEAD + _P0 + _TASK_TAIL
    ledger = _plant_ledger(tmp_path, text)
    assert _append(tmp_path, "docs", "devscene/a.md", _SHA_A) is False
    assert ledger.read_bytes() == text.encode("utf-8")


def _mark(tmp_path: Path, engine: str) -> bool:
    return mark_screened_entry(tmp_path, _STATE_DIR, _BRANCH, engine)


def test_an_open_p0_is_flipped_to_done(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path,
        _TASK_HEAD
        + "- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        + f"  - screened: devscene/task_prompts/feat_x_task_prompt.md sha256={_SHA_A}\n"
        + _TASK_TAIL,
    )
    assert _mark(tmp_path, "task") is True
    assert ledger.read_text(encoding="utf-8") == (
        _TASK_HEAD
        + "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        + f"  - screened: devscene/task_prompts/feat_x_task_prompt.md sha256={_SHA_A}\n"
        + _TASK_TAIL
    )
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o644
    assert sorted(entry.name for entry in ledger.parent.iterdir()) == ["feat_x_progress.md"]


def test_a_done_p0_returns_false_and_leaves_the_bytes(tmp_path: Path) -> None:
    text = _TASK_HEAD + _P0 + _TASK_TAIL
    ledger = _plant_ledger(tmp_path, text)
    ledger.chmod(0o600)
    assert _mark(tmp_path, "task") is False
    assert ledger.read_bytes() == text.encode("utf-8")
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o600


def test_a_ledger_with_no_p0_gains_it_done_first(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, _TASK_HEAD + _TASK_TAIL)
    assert _mark(tmp_path, "task") is True
    assert ledger.read_text(encoding="utf-8") == (
        _TASK_HEAD
        + "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        + _TASK_TAIL
    )


def test_a_skipped_p0_is_a_record_error(tmp_path: Path) -> None:
    text = (
        _TASK_HEAD
        + "- [-] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        + _TASK_TAIL
    )
    ledger = _plant_ledger(tmp_path, text)
    with pytest.raises(RecordError) as caught:
        _mark(tmp_path, "task")
    assert str(caught.value) == (
        "the ledger 'devscene/flow_progress/feat_x_progress.md' marks its screen entry 'P0' skipped"
    )
    assert ledger.read_bytes() == text.encode("utf-8")


def test_the_docs_engine_marks_nothing_and_reads_no_ledger(tmp_path: Path) -> None:
    assert _mark(tmp_path, "docs") is False
    assert not (tmp_path / "devscene").exists()
