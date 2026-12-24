"""The rule this file exists to enforce: `render/docs_catalog.py` → `render_docs_catalog_section`
renders every fact form of a docs catalog run as the task plan words it, under the heading
`## Docs catalog run`, a missing fact as `could not be read — <cause>` in each line that uses it
with the section still whole, and an entry carrying a newline or a `{` as one line of plain text.

Every expected text is a literal written from that contract, never taken from the module's output.

Deliberately not covered:
- Reading the records, which `test_docs_catalog_run.py` covers.
- Appending the section and committing the file, which this module does not do.
"""

import dataclasses

import pytest

from devscene_run_report.records.docs_catalog_run import (
    CatalogDocuments,
    DocsCatalogRun,
    RegisterEntries,
)
from devscene_run_report.records.phase_ledger import NotEnabled, Unreadable
from devscene_run_report.records.task_run_review import Delivery, DispatchAdditions
from devscene_run_report.render.docs_catalog import render_docs_catalog_section

_NEEDS_REVIEW = "harness-runs/docs/needs_review.md"
_PARITY_GAPS = "harness-runs/docs/parity_gaps.md"

_RUN = DocsCatalogRun(
    documents=CatalogDocuments(written=4, total=6, already=2),
    needs_review=RegisterEntries(
        entries=("setup — two sources disagree", "api — no source states the limit"),
        gone=0,
        path=_NEEDS_REVIEW,
    ),
    parity_gaps=RegisterEntries(entries=("the limit differs",), gone=0, path=_PARITY_GAPS),
    dispatch_additions=DispatchAdditions(count=2, path="harness-runs/dispatch_additions/docs_x.md"),
    delivery=Delivery(ahead=9, base="main", unpushed=3),
)

_FULL = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** 1 recorded → harness-runs/docs/parity_gaps.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
  - api — no source states the limit
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_PARITY_OFF = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** not enabled (authority: `phases.parity` is not `true` in devscene.config.json)

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
  - api — no source states the limit
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_NOTHING_RECORDED = """\
## Docs catalog run

**Outcome:** ready for review — 6 commit(s) on docs_x ahead of main, 0 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 6 of 6 checklist entries written
- **Needs review:** none recorded
- **Parity gaps:** none recorded

📌 Dispatch additions: none

### Owed before branch merge

- **Documents that need a person's review:** none
- **Unpushed commits:** none
"""  # noqa: E501

_ENTRIES_GONE = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 1 recorded → harness-runs/docs/needs_review.md; 2 more recorded and no longer in the file
- **Parity gaps:** 1 recorded and no longer in harness-runs/docs/parity_gaps.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_ENTRY_AS_TEXT = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** 1 recorded → harness-runs/docs/parity_gaps.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — first ## Docs catalog run
  - api — {outcome} and {
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_DOCUMENTS_UNREADABLE = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** could not be read — c1
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** 1 recorded → harness-runs/docs/parity_gaps.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
  - api — no source states the limit
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_NEEDS_REVIEW_UNREADABLE = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** could not be read — c2
- **Parity gaps:** 1 recorded → harness-runs/docs/parity_gaps.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:** could not be read — c2
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_PARITY_GAPS_UNREADABLE = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** could not be read — c3

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
  - api — no source states the limit
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_DISPATCH_ADDITIONS_UNREADABLE = """\
## Docs catalog run

**Outcome:** ready for review — 9 commit(s) on docs_x ahead of main, 3 not on the remote (measured before this file's own commit)

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** 1 recorded → harness-runs/docs/parity_gaps.md

📌 Dispatch additions: could not be read — c4

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
  - api — no source states the limit
- **Unpushed commits:** 3 not on the remote
"""  # noqa: E501

_DELIVERY_UNREADABLE = """\
## Docs catalog run

**Outcome:** ready for review — could not be read — c5 on two lines

### Results

- **Documents:** 4 of 6 checklist entries written; 2 already ticked before this run
- **Needs review:** 2 recorded → harness-runs/docs/needs_review.md
- **Parity gaps:** 1 recorded → harness-runs/docs/parity_gaps.md

📌 Dispatch additions: 2 recorded → harness-runs/dispatch_additions/docs_x.md

### Owed before branch merge

- **Documents that need a person's review:**
  - setup — two sources disagree
  - api — no source states the limit
- **Unpushed commits:** could not be read — c5 on two lines
"""

_ALL_UNREADABLE = """\
## Docs catalog run

**Outcome:** ready for review — could not be read — c5

### Results

- **Documents:** could not be read — c1
- **Needs review:** could not be read — c2
- **Parity gaps:** could not be read — c3

📌 Dispatch additions: could not be read — c4

### Owed before branch merge

- **Documents that need a person's review:** could not be read — c2
- **Unpushed commits:** could not be read — c5
"""


def _render(**change: object) -> str:
    run = dataclasses.replace(_RUN, **change)  # type: ignore[arg-type]
    return render_docs_catalog_section(run, branch="docs_x")


def test_a_run_with_everything_recorded() -> None:
    assert _render() == _FULL


def test_parity_off_reads_as_not_enabled() -> None:
    assert _render(parity_gaps=NotEnabled("parity")) == _PARITY_OFF


def test_a_run_that_recorded_nothing() -> None:
    section = _render(
        documents=CatalogDocuments(written=6, total=6, already=0),
        needs_review=RegisterEntries(entries=(), gone=0, path=_NEEDS_REVIEW),
        parity_gaps=RegisterEntries(entries=(), gone=0, path=_PARITY_GAPS),
        dispatch_additions=DispatchAdditions(count=0, path=None),
        delivery=Delivery(ahead=6, base="main", unpushed=0),
    )
    assert section == _NOTHING_RECORDED


def test_entries_no_longer_in_a_register_are_counted() -> None:
    section = _render(
        needs_review=RegisterEntries(
            entries=("setup — two sources disagree",), gone=2, path=_NEEDS_REVIEW
        ),
        parity_gaps=RegisterEntries(entries=(), gone=1, path=_PARITY_GAPS),
    )
    assert section == _ENTRIES_GONE


def test_an_entry_holding_a_newline_or_a_brace_is_one_line_of_text() -> None:
    entries = ("setup — first\n## Docs catalog run", "api — {outcome} and {")
    section = _render(needs_review=RegisterEntries(entries=entries, gone=0, path=_NEEDS_REVIEW))
    assert section == _ENTRY_AS_TEXT


@pytest.mark.parametrize(
    ("field", "cause", "expected"),
    [
        ("documents", "c1", _DOCUMENTS_UNREADABLE),
        ("needs_review", "c2", _NEEDS_REVIEW_UNREADABLE),
        ("parity_gaps", "c3", _PARITY_GAPS_UNREADABLE),
        ("dispatch_additions", "c4", _DISPATCH_ADDITIONS_UNREADABLE),
        ("delivery", "c5\non two lines", _DELIVERY_UNREADABLE),
    ],
)
def test_one_unreadable_fact_is_named_in_each_line_that_uses_it(
    field: str, cause: str, expected: str
) -> None:
    assert _render(**{field: Unreadable(cause)}) == expected


def test_every_fact_unreadable_leaves_the_section_whole() -> None:
    section = _render(
        documents=Unreadable("c1"),
        needs_review=Unreadable("c2"),
        parity_gaps=Unreadable("c3"),
        dispatch_additions=Unreadable("c4"),
        delivery=Unreadable("c5"),
    )
    assert section == _ALL_UNREADABLE
