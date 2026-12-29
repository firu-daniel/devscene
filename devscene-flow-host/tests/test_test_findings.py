"""The rule this file exists to enforce: `read_test_findings` pairs a test index's readiness entries
with its `### K. Title` headings one to one, carries each entry's text unchanged, and refuses an
index it cannot pair, or whose pointer names no file in the round's folder or one the commit wrapper
cannot read back, with one exact message; and `merged_index_text` lists every finding of the round's
failed tests once, numbered from 1 by group, then test number, then the tester's order, each pointer
line written from the folder's name whatever form the tester used, under a Context that counts the
whole round.

Every file is planted under `tmp_path`; every expected value is a literal written from
`plugin/instructions/plan_orchestration_instructions_core.md` → `### E.2`, never taken from the
output of the code under test.

Deliberately not covered:
- The readiness line grammar, a missing index and text that is not UTF-8: `test_readiness.py` has
  them.
- What the machine-path cleaner rewrites: `test_machine_paths.py` has it.
"""

from datetime import date
from pathlib import Path

import pytest

# The modules, not their names: pytest would collect an imported `TestFinding` or `TestResult` as a
# test.
from devscene_flow_host.host import test_findings as merged
from devscene_flow_host.host import test_results as kept
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.finding_files import read_finding_file
from devscene_flow_host.records.readiness import read_readiness

_ROUNDS = "runs/qa_reviews"
_FOLDER = f"{_ROUNDS}/feat_x_qa_review_2"
_INDEX = f"{_FOLDER}/qa_review_0_t2.md"
_HEADING = "## Phase 2 Readiness — Ordered Fix List"

# The entries' order is not the headings' order, and both tests number from 1.
_TEST_2 = f"""A round of one test.

{_HEADING}

1. [ ] **Finding 2** — Show the empty state. _(layer: ui)_
2. [ ] **Finding 1** — Keep the `<date>` filter. _(layer: data,ui)_
3. [ ] **Finding 3** — Trim the label. _(layer: ui)_

## Must Fix

### 1. The filter is lost
→ [finding_t2_1.md](feat_x_qa_review_2/finding_t2_1.md)

### 2. The list shows nothing

→ [finding_t2_2.md](finding_t2_2.md)

## Nice to Have

### 3. The label is long
→ [finding_t2_3.md](feat_x_qa_review_2/finding_t2_3.md)
"""
_TEST_10 = f"""{_HEADING}

1. [ ] **Finding 1** — Close the panel. _(layer: ui)_
2. [ ] **Finding 2** — Save the draft. _(layer: data)_

## Must Fix

### 2. The draft is lost
→ [finding_t10_2.md](feat_x_qa_review_2/finding_t10_2.md)

## Should Fix

### 1. The panel stays open
→ [finding_t10_1.md](feat_x_qa_review_2/finding_t10_1.md)
"""
_PASSED = f"{_HEADING}\n\nNo findings.\n"
_ONE = f"""{_HEADING}

1. [ ] **Finding 1** — One. _(layer: ui)_

## Must Fix

### 1. First
→ [finding_t2_1.md](feat_x_qa_review_2/finding_t2_1.md)
"""

_MERGED = """## Context

**Branch:** `feat_x`. **Date:** 2026-03-04. Interactive-test round 2: 2 passed, 2 failed, 1 blocked. Blocked: Test 3 — No account in ROOT is free.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Show the empty state. _(layer: ui)_
2. [ ] **Finding 2** — Keep the `<date>` filter. _(layer: data,ui)_
3. [ ] **Finding 3** — Save the draft. _(layer: data)_
4. [ ] **Finding 4** — Close the panel. _(layer: ui)_
5. [ ] **Finding 5** — Trim the label. _(layer: ui)_

## Must Fix

### 1. The list shows nothing
→ [finding_t2_2.md](feat_x_qa_review_2/finding_t2_2.md)

### 2. The filter is lost
→ [finding_t2_1.md](feat_x_qa_review_2/finding_t2_1.md)

### 3. The draft is lost
→ [finding_t10_2.md](feat_x_qa_review_2/finding_t10_2.md)

## Should Fix

### 4. The panel stays open
→ [finding_t10_1.md](feat_x_qa_review_2/finding_t10_1.md)

## Nice to Have

### 5. The label is long
→ [finding_t2_3.md](feat_x_qa_review_2/finding_t2_3.md)
"""  # noqa: E501


def _plant(root: Path, rel: str, text: str = "x\n") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _plant_round(root: Path) -> None:
    _plant(root, _INDEX, _TEST_2)
    _plant(root, f"{_FOLDER}/qa_review_0_t10.md", _TEST_10)
    for name in ("t2_1", "t2_2", "t2_3", "t10_1", "t10_2"):
        _plant(root, f"{_FOLDER}/finding_{name}.md")


def _merge(root: Path, results: dict[int, kept.TestResult], passed: tuple[int, ...] = ()) -> str:
    return merged.merged_index_text(
        root,
        "runs",
        "feat_x",
        kept.RoundResults(2, results, passed, None),
        today=date(2026, 3, 4),
        clean=lambda text: text.replace("/w/copy", "ROOT"),
    )


def test_a_tests_findings_are_read_in_the_order_of_its_entries(tmp_path: Path) -> None:
    _plant_round(tmp_path)
    assert merged.read_test_findings(tmp_path, _INDEX) == (
        merged.TestFinding(
            title="The list shows nothing",
            entry="Show the empty state. _(layer: ui)_",
            group="must",
            file="runs/qa_reviews/feat_x_qa_review_2/finding_t2_2.md",
        ),
        merged.TestFinding(
            title="The filter is lost",
            entry="Keep the `<date>` filter. _(layer: data,ui)_",
            group="must",
            file="runs/qa_reviews/feat_x_qa_review_2/finding_t2_1.md",
        ),
        merged.TestFinding(
            title="The label is long",
            entry="Trim the label. _(layer: ui)_",
            group="nice",
            file="runs/qa_reviews/feat_x_qa_review_2/finding_t2_3.md",
        ),
    )


def test_the_merged_index_lists_each_failed_tests_findings_once(tmp_path: Path) -> None:
    _plant_round(tmp_path)
    # A passed test's index in the same folder, listing a finding, so that reading it would show.
    _plant(tmp_path, f"{_FOLDER}/qa_review_0_t1.md", _ONE)
    text = _merge(
        tmp_path,
        {
            10: kept.TestResult("FAIL", {}),
            3: kept.TestResult("blocked", {}, "No account\nin /w/copy is free."),
            2: kept.TestResult("FAIL", {}),
        },
        passed=(1, 4),
    )
    assert text == _MERGED

    _plant(tmp_path, f"{_FOLDER}/qa_review_0.md", text)
    entries = read_readiness(tmp_path / f"{_FOLDER}/qa_review_0.md")
    assert [entry.id for entry in entries] == ["1", "2", "3", "4", "5"]
    assert entries[1].layers == ("data", "ui")
    pointed = [
        read_finding_file(tmp_path, f"{_FOLDER}/qa_review_0.md", entry.id) for entry in entries
    ]
    assert pointed == [
        "runs/qa_reviews/feat_x_qa_review_2/finding_t2_2.md",
        "runs/qa_reviews/feat_x_qa_review_2/finding_t2_1.md",
        "runs/qa_reviews/feat_x_qa_review_2/finding_t10_2.md",
        "runs/qa_reviews/feat_x_qa_review_2/finding_t10_1.md",
        "runs/qa_reviews/feat_x_qa_review_2/finding_t2_3.md",
    ]


def test_a_group_with_no_finding_and_a_round_with_no_blocked_test_leave_nothing_behind(
    tmp_path: Path,
) -> None:
    _plant(tmp_path, _INDEX, _ONE)
    _plant(tmp_path, f"{_FOLDER}/finding_t2_1.md")
    assert _merge(tmp_path, {2: kept.TestResult("FAIL", {})}) == (
        "## Context\n\n"
        "**Branch:** `feat_x`. **Date:** 2026-03-04. "
        "Interactive-test round 2: 0 passed, 1 failed, 0 blocked.\n\n" + _ONE
    )


def test_a_round_with_no_failed_test_has_no_merged_index(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="^round 2 has no failed test$"):
        _merge(tmp_path, {3: kept.TestResult("blocked", {}, "No account.")})


_POINTER = "(feat_x_qa_review_2/finding_t2_1.md)"


@pytest.mark.parametrize(
    ("text", "cause"),
    [
        (_PASSED, "lists no finding"),
        (
            _ONE.replace("### 1. First", "First"),
            "Finding 1 has no heading in a severity group",
        ),
        (
            _ONE.replace("## Must Fix", "## Notes"),
            "Finding 1 has no heading in a severity group",
        ),
        (
            _ONE + "\n### 2. Second\n→ [finding_t2_1.md](finding_t2_1.md)\n",
            "the heading '### 2.' has no readiness entry",
        ),
        (
            _ONE.replace("\n\n## Must", "\n2. [ ] **Finding 1** — Again. _(layer: ui)_\n\n## Must"),
            "lists Finding 1 twice",
        ),
        (_ONE + "\n### 1. Again\n", "has the heading '### 1.' twice"),
        (
            _ONE.replace("→ [finding_t2_1.md]" + _POINTER, "See the file."),
            "Finding 1 has no pointer line under its heading",
        ),
        (
            _ONE.replace(_POINTER, "(feat_x_qa_review_2/finding_t2_9.md)"),
            "Finding 1 points to 'feat_x_qa_review_2/finding_t2_9.md', "
            "no file in the round's folder",
        ),
        (
            _ONE.replace(_POINTER, "(feat_x_qa_review/finding_t2_1.md)"),
            "Finding 1 points to 'feat_x_qa_review/finding_t2_1.md', no file in the round's folder",
        ),
    ],
)
def test_an_index_that_cannot_be_used_is_refused(tmp_path: Path, text: str, cause: str) -> None:
    _plant(tmp_path, _INDEX, text)
    _plant(tmp_path, f"{_FOLDER}/finding_t2_1.md")
    # The file the last case points to exists, in round 1's folder.
    _plant(tmp_path, f"{_ROUNDS}/feat_x_qa_review/finding_t2_1.md")
    with pytest.raises(RecordError) as error:
        merged.read_test_findings(tmp_path, _INDEX)
    assert str(error.value) == f"{tmp_path / _INDEX}: {cause}"


@pytest.mark.parametrize("name", ["finding t2_1.md", "finding_t2..1.md", "finding_t2_1.txt"])
def test_a_finding_file_the_commit_wrapper_cannot_read_back_is_refused(
    tmp_path: Path, name: str
) -> None:
    _plant(tmp_path, _INDEX, _ONE.replace(_POINTER, f"({name})"))
    _plant(tmp_path, f"{_FOLDER}/{name}")
    with pytest.raises(RecordError) as error:
        merged.read_test_findings(tmp_path, _INDEX)
    assert str(error.value) == (
        f"{tmp_path / _INDEX}: Finding 1 points to '{name}', a file name the commit wrapper cannot "
        "read back"
    )
