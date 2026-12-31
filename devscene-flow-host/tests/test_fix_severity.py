"""The rule this file exists to enforce: `read_fix_severity` gives the severity of the index section
a finding's `### <K>. ` pointer sits under, as `ucl_severity` does, and `None` for a pointer under
no severity section or no pointer; `read_commit_type` gives the first line that is exactly one of
the two `**Commit type:**` forms, a trailing CR stripped, and `None` with no such line; a missing
file and one that is not UTF-8 are each a `RecordError` with one exact message.

Every file is planted under `tmp_path`; every expected value is written from the task plan's rules,
never taken from the code under test.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant one
  under `tmp_path`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.fix_severity import read_commit_type, read_fix_severity

_INDEX = (
    "# Fix plan\n"
    "\n"
    "### 9. Before any section\n"
    "## Must Fix\n"
    "### 1. A\n"
    "## Should Fix (2)\n"
    "### 12. B\n"
    "### 2. C\n"
    "## Nice to Have\n"
    "### 3. D\n"
    "## Must Fixes\n"
    "### 4. E\n"
    "## Must Fix\r\n"
    "### 5. F\n"
    "## Should Fix\n"
    "### 1. A repeated pointer\n"
    "### 6.No space\n"
)


def _plant(root: Path, content: bytes) -> Path:
    path = root / "file.md"
    path.write_bytes(content)
    return path


@pytest.mark.parametrize(
    ("finding_id", "expected"),
    [
        ("1", "must"),
        ("2", "should"),
        ("12", "should"),
        ("3", "nice"),
        ("4", None),
        ("5", None),
        ("6", None),
        ("7", None),
        ("9", None),
    ],
)
def test_a_findings_severity_is_its_pointers_section(
    tmp_path: Path, finding_id: str, expected: str | None
) -> None:
    index = _plant(tmp_path, _INDEX.encode("utf-8"))
    assert read_fix_severity(index, finding_id) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("### 2. C\n\n**Commit type:** refactor\n", "refactor"),
        ("### 2. C\n\n**Commit type:** chore", "chore"),
        ("### 2. C\r\n**Commit type:** refactor\r\n", "refactor"),
        ("**Commit type:** fix\n**Commit type:** chore\n**Commit type:** refactor\n", "chore"),
        ("- **Commit type:** chore\n**Commit type:** chore \n", None),
        ("### 2. C\n", None),
    ],
)
def test_the_commit_type_is_the_first_exact_line(
    tmp_path: Path, text: str, expected: str | None
) -> None:
    assert read_commit_type(_plant(tmp_path, text.encode("utf-8"))) == expected


def test_a_missing_index_is_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "file.md"
    with pytest.raises(RecordError) as caught:
        read_fix_severity(path, "1")
    assert str(caught.value) == f"the fix-plan index '{path}' does not exist"


def test_an_index_that_is_not_utf_8_is_a_record_error(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"## Must Fix\n### 1. \xff\n")
    with pytest.raises(RecordError) as caught:
        read_fix_severity(path, "1")
    assert str(caught.value) == f"{path}: not UTF-8 text"


def test_a_missing_finding_file_is_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "file.md"
    with pytest.raises(RecordError) as caught:
        read_commit_type(path)
    assert str(caught.value) == f"the finding file '{path}' does not exist"


def test_a_finding_file_that_is_not_utf_8_is_a_record_error(tmp_path: Path) -> None:
    path = _plant(tmp_path, b"**Commit type:** chore\n\xff\n")
    with pytest.raises(RecordError) as caught:
        read_commit_type(path)
    assert str(caught.value) == f"{path}: not UTF-8 text"
