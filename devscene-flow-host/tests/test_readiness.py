"""The rule this file exists to enforce: `read_readiness` reads only the lines between the line
equal to `## Phase 2 Readiness — Ordered Fix List` and the next line opening `## `, as
`ucl_entry_find` and `ucl_open_besides` do, and an entry there is digits, then
`. [ ] **<word> <id>** — ` or `. [x] **<word> <id>** — `; each entry's title has its
`_(layer: …)_` and `_(points: …)_` tags removed as `ucl_short_title` removes them, its layers are
the first layer tag's comma-split value, its points the first points tag's digits or `None`, and
an unreadable index is a `RecordError` with one exact message. `read_committed_readiness` reads the
index `HEAD` holds by the same rules, whatever the disk holds, and is `()` when `HEAD` holds none.

Every index is planted under `tmp_path`; every expected value is written from the rules in the task
plan, never taken from the output of the code under test.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant one
  under `tmp_path`.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import (
    ReadinessEntry,
    read_committed_readiness,
    read_readiness,
)
from round_fixtures import commit, git, init_repo


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _plant(root: Path, text: str) -> Path:
    path = root / "index.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_two_task_entries_read_with_their_marks_titles_and_layers(tmp_path: Path) -> None:
    path = _plant(
        tmp_path,
        "# Plan\n"
        "\n"
        "## Phase 2 Readiness — Ordered Fix List\n"
        "\n"
        "1. [x] **Task 1** — Add the reader _(layer: cli)_ _(points: 20)_\n"
        "2. [ ] **Task 2** — Wire the reader _(layer: devscene-flow-host)_ _(points: 10)_\n",
    )
    assert read_readiness(path) == (
        ReadinessEntry("Task", "1", False, "Add the reader", ("cli",), 1, 20),
        ReadinessEntry("Task", "2", True, "Wire the reader", ("devscene-flow-host",), 2, 10),
    )


def test_a_finding_with_two_layers_reads_both(tmp_path: Path) -> None:
    path = _plant(
        tmp_path,
        "## Phase 2 Readiness — Ordered Fix List\n"
        "3. [ ] **Finding 3** — Fix the parse _(layer: devscene-flow-host, general)_\n",
    )
    assert read_readiness(path) == (
        ReadinessEntry("Finding", "3", True, "Fix the parse", ("devscene-flow-host", "general"), 1),
    )


def test_an_entry_with_no_layer_tag_reads_no_layers(tmp_path: Path) -> None:
    path = _plant(
        tmp_path, "## Phase 2 Readiness — Ordered Fix List\n1. [ ] **Test 1.2** — Cover it\n"
    )
    assert read_readiness(path) == (ReadinessEntry("Test", "1.2", True, "Cover it", (), 1),)


def test_lines_outside_the_section_and_sub_step_bullets_are_ignored(tmp_path: Path) -> None:
    path = _plant(
        tmp_path,
        "1. [ ] **Task 9** — Before the section _(layer: cli)_\n"
        "## Phase 2 Readiness — Ordered Fix List\n"
        "Lead paragraph.\n"
        "- [ ] **Task 7** — A sub-step bullet _(layer: cli)_\n"
        "1. [ ] **Task 1** — The one entry _(layer: cli)_\n"
        "   - [ ] a sub-step under it\n"
        "2. [ ] **Story 2** — Not an entry word _(layer: cli)_\n"
        "## Next section\n"
        "3. [ ] **Task 3** — After the section _(layer: cli)_\n",
    )
    assert read_readiness(path) == (
        ReadinessEntry("Task", "1", True, "The one entry", ("cli",), 1),
    )


@pytest.mark.parametrize("tag", ["", " _(points: x)_", " _(points: )_"])
def test_an_entry_with_no_numeric_points_tag_reads_no_points(tmp_path: Path, tag: str) -> None:
    path = _plant(
        tmp_path, f"## Phase 2 Readiness — Ordered Fix List\n1. [ ] **Task 1** — Add it{tag}\n"
    )
    assert [entry.points for entry in read_readiness(path)] == [None]


def test_the_committed_entries_are_heads_whatever_the_disk_holds(tmp_path: Path) -> None:
    init_repo(tmp_path)
    heading = "## Phase 2 Readiness — Ordered Fix List\n"
    path = _plant(tmp_path, heading + "1. [ ] **Finding 1** — Fix it _(layer: cli)_\n")
    commit(tmp_path, [path], "one")
    _plant(tmp_path, heading + "1. [x] **Finding 1** — Fix it _(layer: cli)_\n")
    expected = (ReadinessEntry("Finding", "1", True, "Fix it", ("cli",), 1),)
    assert read_committed_readiness(tmp_path, "index.md") == expected
    path.unlink()
    assert read_committed_readiness(tmp_path, "index.md") == expected


def test_an_index_head_does_not_hold_has_no_committed_entries(tmp_path: Path) -> None:
    init_repo(tmp_path)
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "one")
    _plant(tmp_path, "## Phase 2 Readiness — Ordered Fix List\n1. [ ] **Finding 1** — Fix it\n")
    assert read_committed_readiness(tmp_path, "index.md") == ()


@pytest.mark.parametrize(
    ("data", "cause"),
    [
        (b"## Phase 2 Readiness \xff\n", "not UTF-8 text"),
        (b"# Plan\n", "no '## Phase 2 Readiness — Ordered Fix List' section"),
    ],
)
def test_an_unreadable_committed_index_is_a_record_error(
    tmp_path: Path, data: bytes, cause: str
) -> None:
    init_repo(tmp_path)
    path = tmp_path / "index.md"
    path.write_bytes(data)
    commit(tmp_path, [path], "one")
    _plant(tmp_path, "## Phase 2 Readiness — Ordered Fix List\n")
    with pytest.raises(RecordError) as error:
        read_committed_readiness(tmp_path, "index.md")
    assert str(error.value) == f"{tmp_path}/index.md: {cause}"


def test_a_missing_index_is_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "index.md"
    with pytest.raises(RecordError) as error:
        read_readiness(path)
    assert str(error.value) == f"the readiness index '{path}' does not exist"


def test_bytes_that_are_not_utf8_are_a_record_error(tmp_path: Path) -> None:
    path = tmp_path / "index.md"
    path.write_bytes(b"## Phase 2 Readiness \xff\n")
    with pytest.raises(RecordError) as error:
        read_readiness(path)
    assert str(error.value) == f"{path}: not UTF-8 text"


def test_an_index_with_no_readiness_heading_is_a_record_error(tmp_path: Path) -> None:
    path = _plant(tmp_path, "# Plan\n1. [ ] **Task 1** — Add it _(layer: cli)_\n")
    with pytest.raises(RecordError) as error:
        read_readiness(path)
    assert str(error.value) == f"{path}: no '## Phase 2 Readiness — Ordered Fix List' section"
