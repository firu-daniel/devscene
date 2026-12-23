"""The rule this file exists to enforce: `checklist_text` gives the file's text with its line
endings kept, `None` for a missing file and one exact message for a file that is not UTF-8;
`checklist_entries` finds an entry at every line whose first non-blank characters are `- [ ] ` or
`- [x] `, gives its whole block with the line endings kept, a digest a tick does not change and a
key an edit to the rest of the entry does not change, and refuses none; `catalog_entry` reads the
slug, type, path, title and raw entry text, and refuses each malformed part with one exact message;
`existing_documents` reads the `existing:` token as repo-relative paths; and `DOCS_CHECKLIST` and
`DOCS_PARITY_GAPS` are the docs catalog's paths.

Every expected value is a literal written from
`plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Checklist entry format
(parse contract)` and `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_ledger_state`, never
taken from the output of the code under test; an expected digest is the SHA-256 of a literal.

Deliberately not covered:
- That `hr_run_ledger_state` itself counts the same lines: no case runs the bash reader.
"""

import hashlib
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST, DOCS_PARITY_GAPS
from devscene_flow_host.records.docs_checklist import (
    CatalogEntry,
    ChecklistEntry,
    catalog_entry,
    checklist_entries,
    checklist_text,
    existing_documents,
)
from devscene_flow_host.records.errors import RecordError

_PATH: Final = Path("state/docs_catalog/feat_x_docs.md")
_PANEL: Final = (
    "- [ ] `search-panel` · feature · docs/features/search-panel.md\n"
    "      title: Search Panel\n"
    "      entry: usecases: search ; screen: search/*\n"
)
_STATE_TICKED: Final = (
    "- [x] `state` · concept · docs/concepts/state.md\n"
    "      title: State\n"
    "      entry: stores: app\n"
)
_STATE_OPEN: Final = (
    "- [ ] `state` · concept · docs/concepts/state.md\n"
    "      title: State\n"
    "      entry: stores: app\n"
)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _only(text: str) -> ChecklistEntry:
    (entry,) = checklist_entries(text)
    return entry


def _with_blob(blob: str) -> CatalogEntry:
    return CatalogEntry("state", "concept", "docs/concepts/state.md", "State", blob)


def test_the_catalog_paths_are_the_docs_flows() -> None:
    assert DOCS_CHECKLIST == "{state_dir}/docs_catalog/{branch}_docs.md"
    assert DOCS_PARITY_GAPS == "{state_dir}/docs_catalog/parity_gaps.md"


def test_the_text_on_disk_keeps_its_line_endings(tmp_path: Path) -> None:
    path = tmp_path / "feat_x_docs.md"
    path.write_bytes(b"# Docs\r\n\r\n- [ ] `state` \xc2\xb7 concept\r\n")
    assert checklist_text(path) == "# Docs\r\n\r\n- [ ] `state` · concept\r\n"


def test_a_missing_checklist_has_no_text(tmp_path: Path) -> None:
    assert checklist_text(tmp_path / "feat_x_docs.md") is None


def test_a_checklist_that_is_not_utf8_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "feat_x_docs.md"
    path.write_bytes(b"\xff\n")
    with pytest.raises(RecordError) as caught:
        checklist_text(path)
    assert str(caught.value) == f"{path}: not UTF-8 text"


def test_each_entry_is_its_line_box_block_digest_and_key() -> None:
    assert checklist_entries(f"# Docs\n\n{_PANEL}{_STATE_TICKED}") == (
        ChecklistEntry(
            line=2,
            ticked=False,
            text=_PANEL,
            digest=_sha256(_PANEL),
            key=("search-panel", "docs/features/search-panel.md"),
        ),
        ChecklistEntry(
            line=5,
            ticked=True,
            text=_STATE_TICKED,
            digest=_sha256(_STATE_OPEN),
            key=("state", "docs/concepts/state.md"),
        ),
    )


@pytest.mark.parametrize("text", ["", "# Docs\n\nNo entry yet.\n"])
def test_a_text_with_no_box_has_no_entry(text: str) -> None:
    assert checklist_entries(text) == ()


def test_a_box_may_be_indented_by_any_blanks() -> None:
    entries = checklist_entries("  - [ ] one\n\t- [x] two\n")
    assert [(entry.line, entry.ticked, entry.text) for entry in entries] == [
        (0, False, "  - [ ] one\n"),
        (1, True, "\t- [x] two\n"),
    ]


@pytest.mark.parametrize("line", ["- [X] a", "- [-] a", "* [ ] a", "- [ ]a", "- [ ]", "a - [ ] b"])
def test_a_line_of_another_shape_opens_no_entry(line: str) -> None:
    assert checklist_entries(f"{line}\n") == ()


def test_a_tick_changes_no_digest_and_an_edit_does() -> None:
    assert _only(_STATE_TICKED).digest == _only(_STATE_OPEN).digest
    edited = _STATE_OPEN.replace("stores: app", "stores: app, user")
    assert _only(edited).digest != _only(_STATE_OPEN).digest


def test_a_box_inside_the_entry_text_is_no_tick() -> None:
    entry = _only("- [ ] `a` · feature · docs/a.md\n  title: A\n  entry: the `- [x] ` box\n")
    assert entry.ticked is False
    assert entry.digest == _sha256(entry.text)


def test_an_entry_added_after_the_last_one_changes_no_digest() -> None:
    assert checklist_entries(_PANEL + _STATE_OPEN)[0].digest == _only(_PANEL).digest


def test_the_key_survives_an_edit_to_the_title_the_type_and_the_entry() -> None:
    edited = (
        "- [x] `search-panel` · guide · docs/features/search-panel.md\n"
        "      title: The Panel\n"
        "      entry: usecases: other\n"
    )
    assert _only(edited).key == ("search-panel", "docs/features/search-panel.md")


@pytest.mark.parametrize(
    ("line", "key"),
    [
        ("- [ ] search-panel · feature · docs/a.md", "search-panel · feature · docs/a.md"),
        ("  - [x] `search-panel` · docs/a.md  ", "`search-panel` · docs/a.md"),
        ("- [ ] ", ""),
    ],
)
def test_the_key_of_a_malformed_box_line_is_that_line_without_its_box(line: str, key: str) -> None:
    assert _only(f"{line}\n  title: A\n").key == (key,)


def test_a_crlf_checklist_keeps_its_line_endings_in_the_block_alone() -> None:
    text = (
        "# Docs\r\n"
        "- [x] `state` · concept · docs/concepts/state.md\r\n"
        "  title: State\r\n"
        "  entry: stores: app ;\r\n"
        "    screen: home/*\r\n"
    )
    entry = _only(text)
    assert entry.line == 1
    assert entry.text == text.removeprefix("# Docs\r\n")
    assert entry.digest == _sha256(
        "- [ ] `state` · concept · docs/concepts/state.md\r\n"
        "  title: State\r\n"
        "  entry: stores: app ;\r\n"
        "    screen: home/*\r\n"
    )
    assert entry.key == ("state", "docs/concepts/state.md")
    assert catalog_entry(entry, _PATH) == CatalogEntry(
        slug="state",
        doc_type="concept",
        output_path="docs/concepts/state.md",
        title="State",
        entry="stores: app ;\r\n    screen: home/*",
    )


def test_an_entry_text_over_several_lines_keeps_its_inner_breaks() -> None:
    text = (
        "- [ ] `state` · concept · docs/concepts/state.md\n"
        "  title: State\n"
        "  entry:\n"
        "    stores: app ;\n"
        "\n"
        "    title: not the title\n"
        "\n"
    )
    assert catalog_entry(_only(text), _PATH) == CatalogEntry(
        slug="state",
        doc_type="concept",
        output_path="docs/concepts/state.md",
        title="State",
        entry="stores: app ;\n\n    title: not the title",
    )


_BOX_LINE: Final = "- [ ] `state` · concept · docs/state.md\n"


@pytest.mark.parametrize(
    ("text", "cause"),
    [
        (
            "- [ ] state · concept · docs/state.md\n  title: State\n  entry: a\n",
            "not a valid checklist entry: 'state · concept · docs/state.md'",
        ),
        (
            "- [ ] `state` · concept\n  title: State\n  entry: a\n",
            "not a valid checklist entry: '`state` · concept'",
        ),
        (
            "- [ ] `state` · guide · docs/state.md\n  title: State\n  entry: a\n",
            "the entry 'state' has the unknown type 'guide'",
        ),
        (f"{_BOX_LINE}  entry: a\n", "the entry 'state' has no title"),
        (f"{_BOX_LINE}  title:  \n  entry: a\n", "the entry 'state' has no title"),
        (f"{_BOX_LINE}  entry: a\n  title: State\n", "the entry 'state' has no title"),
        (f"{_BOX_LINE}  title: State\n", "the entry 'state' has no entry text"),
        (f"{_BOX_LINE}  title: State\n  entry: \n\n", "the entry 'state' has no entry text"),
    ],
)
def test_a_malformed_entry_is_refused_and_hides_no_other(text: str, cause: str) -> None:
    malformed, sound = checklist_entries(text + _PANEL)
    with pytest.raises(RecordError) as caught:
        catalog_entry(malformed, _PATH)
    assert str(caught.value) == f"state/docs_catalog/feat_x_docs.md: {cause}"
    assert catalog_entry(sound, _PATH) == CatalogEntry(
        slug="search-panel",
        doc_type="feature",
        output_path="docs/features/search-panel.md",
        title="Search Panel",
        entry="usecases: search ; screen: search/*",
    )


@pytest.mark.parametrize(
    ("blob", "documents"),
    [
        ("stores: app ; screen: home/*", ()),
        ("stores: pre-existing: app", ()),
        ("existing:", ()),
        (
            "existing: architecture/ARCHITECTURE.md (refresh)",
            ("docs/architecture/ARCHITECTURE.md",),
        ),
        (
            "existing: architecture/STATE_MANAGEMENT.md + guides/STATE_BEST_PRACTICES.md"
            " (merge + dedupe)",
            ("docs/architecture/STATE_MANAGEMENT.md", "docs/guides/STATE_BEST_PRACTICES.md"),
        ),
        (
            "existing: architecture/NAVIGATION_PATTERN.md + NAVIGATION_LIFECYCLE.md",
            (
                "docs/architecture/NAVIGATION_PATTERN.md",
                "docs/architecture/NAVIGATION_LIFECYCLE.md",
            ),
        ),
        (
            "existing: a/ONE.md + TWO.md + THREE.md",
            ("docs/a/ONE.md", "docs/a/TWO.md", "docs/a/THREE.md"),
        ),
        ("existing: ONE.md + TWO.md", ("docs/ONE.md", "docs/TWO.md")),
        ("stores: app ; existing: a/ONE.md (refresh) ; screen: b + c", ("docs/a/ONE.md",)),
        (
            "stores: app ;\r\n    existing: a/ONE.md +\r\n    TWO.md ;\r\n    screen: b",
            ("docs/a/ONE.md", "docs/a/TWO.md"),
        ),
        ("existing: a/ONE.md (refresh)\n    screen: b + c", ("docs/a/ONE.md",)),
        ("existing: a/ONE.md\r\n    screen: b", ("docs/a/ONE.md",)),
        ("existing: a/ONE.md (refresh); screen: b", ("docs/a/ONE.md",)),
        ("existing: a/ONE.md; screen: b", ("docs/a/ONE.md",)),
        ("existing: a/ONE.md (refresh; keep the table) ; screen: b", ("docs/a/ONE.md",)),
        ("existing: a/ONE.md (refresh) + b/TWO.md (merge)", ("docs/a/ONE.md", "docs/b/TWO.md")),
    ],
)
def test_the_existing_token_is_read_as_repo_relative_paths(
    blob: str, documents: tuple[str, ...]
) -> None:
    assert existing_documents(_with_blob(blob), "docs") == documents


@pytest.mark.parametrize(
    ("blob", "cause"),
    [
        ("existing: /etc/hosts", "'/etc/hosts' is an absolute path"),
        ("existing: a/ONE.md + ../TWO.md (merge)", "'../TWO.md' has a '..' segment"),
        ("existing: a/../../ONE.md", "'a/../../ONE.md' has a '..' segment"),
    ],
)
def test_an_existing_path_that_leaves_the_docs_root_is_refused(blob: str, cause: str) -> None:
    with pytest.raises(RecordError) as caught:
        existing_documents(_with_blob(blob), "docs")
    assert str(caught.value) == f"the entry 'state': the existing document {cause}"
