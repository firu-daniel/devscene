"""The rule this file exists to enforce: `is_index` says a checklist entry is the `INDEX` by its
path alone where its box line has one, and by the bare slug, in any letter case, where it has none;
and `index_title` is `<project> Docs Index` on one line, the project being `projectName` or else the
main checkout's directory name.

Every entry is read by `checklist_entries` from literal text, and every expected value is a literal
written from the rules, never taken from the output of the code under test.

Deliberately not covered:
- Which of a checklist's entries is asked about: the caller's.
"""

from pathlib import Path

import pytest

from devscene_flow_host.host.catalog_index import index_title, is_index
from devscene_flow_host.records.docs_checklist import ChecklistEntry, checklist_entries


def _only(box_line: str) -> ChecklistEntry:
    (entry,) = checklist_entries(f"{box_line}\n      title: A Title\n      entry: all\n")
    return entry


@pytest.mark.parametrize(
    "box_line",
    [
        "- [ ] `INDEX` · concept · docs/INDEX.md",
        "- [x] `INDEX` · concept · docs/INDEX.md",
        "- [ ] `index` · concept · ./docs/INDEX.md",
        "- [ ] `overview` · other · docs/INDEX.md",
        "- [ ] `INDEX`",
        "- [ ] `index`",
        "- [ ] Index",
        "- [ ] ` INDEX ` ",
    ],
)
def test_the_index_entry_is_recognised(box_line: str) -> None:
    assert is_index(_only(box_line), "docs") is True


@pytest.mark.parametrize(
    "box_line",
    [
        "- [ ] `index` · feature · docs/features/index.md",
        "- [ ] `INDEX` · concept · docs/README.md",
        "- [ ] `INDEX` · concept · INDEX.md",
        "- [ ] `INDEX` · concept · docs/index.md",
        "- [ ] `state` · concept",
        "- [ ] state docs/concepts/state.md",
        "- [ ] `INDEX` of the documents",
    ],
)
def test_any_other_entry_is_not_the_index(box_line: str) -> None:
    assert is_index(_only(box_line), "docs") is False


def test_a_docs_root_of_the_repository_root_has_its_index_there() -> None:
    assert is_index(_only("- [ ] `INDEX` · concept · INDEX.md"), ".") is True
    assert is_index(_only("- [ ] `INDEX` · concept · ./INDEX.md"), ".") is True
    assert is_index(_only("- [ ] `INDEX` · concept · docs/INDEX.md"), ".") is False


def test_the_title_names_the_configured_project() -> None:
    assert index_title("Notes App", Path("/work/notes")) == "Notes App Docs Index"


def test_the_title_names_the_main_checkout_when_no_project_is_configured() -> None:
    assert index_title(None, Path("/work/notes")) == "notes Docs Index"


def test_the_title_is_one_line() -> None:
    assert index_title("Notes\nApp", Path("/work/notes")) == "Notes App Docs Index"
