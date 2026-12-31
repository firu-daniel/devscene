"""The rule this file exists to enforce: `read_unit_heading` returns the first line opening the
given prefix with its leading `### ` removed, and an absent file, text that is not UTF-8 and a file
with no line opening the prefix are each a `RecordError` with one exact message.

Every file is planted under `tmp_path`; every expected value is written from the rule, never taken
from `read_unit_heading`'s output.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant one
  under `tmp_path`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.unit_heading import read_unit_heading


def _plant(root: Path, text: str) -> Path:
    path = root / "task_2_plan.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_the_first_heading_line_is_read_without_its_prefix(tmp_path: Path) -> None:
    path = _plant(tmp_path, "intro\n### Task 2 — Build it\n\n### Later heading\n")
    assert read_unit_heading(path, "### ") == "Task 2 — Build it"


def test_an_id_prefix_skips_other_headings(tmp_path: Path) -> None:
    path = _plant(tmp_path, "## Must Fix\n\n### 2. Other\n\n### 3. Fix the thing\n")
    assert read_unit_heading(path, "### 3. ") == "3. Fix the thing"


def test_a_missing_file_is_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "task_2_plan.md"
    with pytest.raises(RecordError) as error:
        read_unit_heading(path, "### ")
    assert str(error.value) == f"the unit heading file '{path}' does not exist"


def test_bytes_that_are_not_utf8_are_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "task_2_plan.md"
    path.write_bytes(b"### Task 2 \xff\n")
    with pytest.raises(RecordError) as error:
        read_unit_heading(path, "### ")
    assert str(error.value) == f"{path}: not UTF-8 text"


def test_a_file_with_no_line_opening_the_prefix_is_a_record_error(tmp_path: Path) -> None:
    path = _plant(tmp_path, "## Task 2\n\nbody\n")
    with pytest.raises(RecordError) as error:
        read_unit_heading(path, "### ")
    assert str(error.value) == f"{path}: no line opening '### '"
