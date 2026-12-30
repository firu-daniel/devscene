"""The rule this file exists to enforce: `read_workflow_change` returns a detail file's
`### Workflow change (applied by hand)` section, its heading line included and its trailing blank
lines dropped, ending at the next `# `, `## ` or `### ` line outside a code fence; a file with no
such heading is `None`; an absent file and text that is not UTF-8 are each a `RecordError` with one
exact message. `plugin/agents/layer-implementer.md` spells the heading and the blocker's opening as
this package does.

Every detail file is planted under `tmp_path`; the agent definition is read-only input. Every
expected value is written from the rule, never taken from the reader's output.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates: `tests/test_loop_exits.py` covers what
  the park shows for one.
"""

from pathlib import Path

import pytest

from devscene_flow_host.host.loop_exits import WORKFLOW_PARK_PREFIX
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.workflow_change import (
    WORKFLOW_CHANGE_HEADING,
    read_workflow_change,
)

_IMPLEMENTER = Path(__file__).resolve().parents[2] / "plugin" / "agents" / "layer-implementer.md"


def _plant(root: Path, text: str) -> Path:
    path = root / "task_2_plan.md"
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("following", ["# Top", "## Part", "### Targets"])
def test_a_section_between_two_others_ends_at_the_next_heading(
    tmp_path: Path, following: str
) -> None:
    path = _plant(
        tmp_path,
        "### Task 2 — Pin it\n\nintro\n\n### Workflow change (applied by hand)\n\n"
        f"`.github/workflows/ci.yml`: deleted\n\n#### Why\n\nunused\n\n\n{following}\n\nnone\n",
    )
    assert read_workflow_change(path) == (
        "### Workflow change (applied by hand)\n\n"
        "`.github/workflows/ci.yml`: deleted\n\n#### Why\n\nunused"
    )


def test_a_section_at_the_end_of_the_file_is_read_to_its_last_line(tmp_path: Path) -> None:
    path = _plant(
        tmp_path, "### Task 2\n\n### Workflow change (applied by hand)\n\nci.yml: deleted\n\n"
    )
    assert read_workflow_change(path) == (
        "### Workflow change (applied by hand)\n\nci.yml: deleted"
    )


@pytest.mark.parametrize(
    ("opening", "inner", "closing"),
    [("```yaml", "~~~", "```"), ("~~~~", "~~~", "~~~~~"), ("````diff", "```", "````")],
)
def test_a_heading_line_inside_a_fence_is_content(
    tmp_path: Path, opening: str, inner: str, closing: str
) -> None:
    section = (
        "### Workflow change (applied by hand)\n\n"
        f"{opening}\n### not a heading\n{inner}\n# a comment\n{closing}"
    )
    path = _plant(tmp_path, f"{section}\n\n### Targets\n\nnone\n")
    assert read_workflow_change(path) == section


def test_a_fenced_copy_of_the_heading_does_not_open_the_section(tmp_path: Path) -> None:
    path = _plant(
        tmp_path,
        "```\n### Workflow change (applied by hand)\nan example\n```\n\n"
        "### Workflow change (applied by hand)\n\nthe change\n",
    )
    assert read_workflow_change(path) == "### Workflow change (applied by hand)\n\nthe change"


def test_a_file_with_no_section_is_none(tmp_path: Path) -> None:
    path = _plant(tmp_path, "### Task 2\n\nSee ### Workflow change (applied by hand)\n")
    assert read_workflow_change(path) is None


def test_a_missing_file_is_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "task_2_plan.md"
    with pytest.raises(RecordError) as error:
        read_workflow_change(path)
    assert str(error.value) == f"the workflow change file '{path}' does not exist"


def test_bytes_that_are_not_utf8_are_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "task_2_plan.md"
    path.write_bytes(b"### Workflow change (applied by hand)\n\n\xff\n")
    with pytest.raises(RecordError) as error:
        read_workflow_change(path)
    assert str(error.value) == f"{path}: not UTF-8 text"


def test_the_implementer_spells_the_heading_and_the_blockers_opening() -> None:
    definition = _IMPLEMENTER.read_text(encoding="utf-8")
    assert WORKFLOW_CHANGE_HEADING == "### Workflow change (applied by hand)"
    assert WORKFLOW_CHANGE_HEADING in definition
    assert WORKFLOW_PARK_PREFIX == "workflow park point: "
    assert "`workflow park point: " in definition
