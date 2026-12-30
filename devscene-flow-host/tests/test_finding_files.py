"""The rule this file exists to enforce: `read_finding_file` answers the file a finding's pointer
names, never one derived from the finding's number: the first `.md` path after the index's folder
in the finding's own section, written from the repository root or from the folder's own name, else
the target of the section's first line that is not blank; and it refuses an index or a pointer it
cannot use with one exact message naming the index and the finding.

Every file is planted under `tmp_path`; every expected value is a literal written from
`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_detail_file` and the task's rules, never taken
from the output of the code under test.

Deliberately not covered:
- `pointer_target`, `pointed_file` and `is_readable_path` on a test's own index:
  `test_test_findings.py` has them.
- Running `ucl_detail_file` over the same index.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.finding_files import read_finding_file

_FOLDER = "runs/qa_reviews/feat_x_qa_review"
_INDEX = f"{_FOLDER}/qa_review_0.md"
_FILE = f"{_FOLDER}/finding_t3_1.md"


def _plant(root: Path, rel: str, text: str = "x\n") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _plant_index(root: Path, under_finding_2: str) -> None:
    _plant(
        root,
        _INDEX,
        "## Must Fix\n\n### 1. First\n→ [finding_t2_1.md](feat_x_qa_review/finding_t2_1.md)\n\n"
        f"### 2. Second\n{under_finding_2}\n"
        "### 3. Third\n→ [finding_t3_2.md](feat_x_qa_review/finding_t3_2.md)\n",
    )
    # `finding_2.md` is the file a guess from the number would take.
    for name in ("finding_t2_1", "finding_t3_1", "finding_t3_2", "finding_2"):
        _plant(root, f"{_FOLDER}/{name}.md")


@pytest.mark.parametrize(
    "text",
    [
        f"→ [finding_t3_1.md]({_FILE})\n",
        f"Seen on every page.\n\nDetail: `{_FILE}`.\n",
        "→ [finding_t3_1.md](feat_x_qa_review/finding_t3_1.md)\n",
        "\n→ [finding_t3_1.md](finding_t3_1.md)\n",
        "→ [2](finding_2.md)\nSee feat_x_qa_review/finding_t3_1.md\n",
    ],
    ids=["from-the-root", "in-prose", "from-the-folders-name", "bare", "a-path-before-a-bare-one"],
)
def test_a_findings_file_is_the_one_its_section_points_to(tmp_path: Path, text: str) -> None:
    _plant_index(tmp_path, text)
    assert read_finding_file(tmp_path, _INDEX, "2") == _FILE


@pytest.mark.parametrize(
    ("text", "cause"),
    [
        ("", "has no pointer under its heading"),
        ("See the file.\n", "has no pointer under its heading"),
        (
            "→ [x](feat_x_qa_review/finding_t9_9.md)\n",
            "points to 'feat_x_qa_review/finding_t9_9.md', no file in the index's folder",
        ),
        (
            "→ [x](../feat_x_qa_review_2/finding_t3_1.md)\n",
            "points to '../feat_x_qa_review_2/finding_t3_1.md', no file in the index's folder",
        ),
    ],
    ids=["empty-section", "no-pointer", "no-file", "outside-the-folder"],
)
def test_a_pointer_that_cannot_be_used_is_refused(tmp_path: Path, text: str, cause: str) -> None:
    _plant_index(tmp_path, text)
    _plant(tmp_path, "runs/qa_reviews/feat_x_qa_review_2/finding_t3_1.md")
    with pytest.raises(RecordError) as error:
        read_finding_file(tmp_path, _INDEX, "2")
    assert str(error.value) == f"{tmp_path / _INDEX}: Finding 2 {cause}"


def test_a_finding_with_no_heading_is_refused(tmp_path: Path) -> None:
    _plant_index(tmp_path, "")
    with pytest.raises(RecordError) as error:
        read_finding_file(tmp_path, _INDEX, "4")
    assert str(error.value) == f"{tmp_path / _INDEX}: Finding 4 has no heading"


def test_an_absent_index_is_refused(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as error:
        read_finding_file(tmp_path, _INDEX, "2")
    assert str(error.value) == f"the index '{tmp_path / _INDEX}' of Finding 2 does not exist"


def test_an_index_that_is_not_utf_8_is_refused(tmp_path: Path) -> None:
    _plant_index(tmp_path, "")
    (tmp_path / _INDEX).write_bytes(b"### 2. \xff\n")
    with pytest.raises(RecordError) as error:
        read_finding_file(tmp_path, _INDEX, "2")
    assert str(error.value) == f"{tmp_path / _INDEX}: not UTF-8 text, so Finding 2 has no file"
