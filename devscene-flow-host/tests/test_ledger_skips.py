"""The rule this file exists to enforce: `skip_interactive_tests` rewrites the engine's open `E` or
`R4` to `[-]` and makes the ledger's `- remote-skipped:` line name `qa`, adding the line where
`## Run mode` has none and changing the mark alone where there is no such heading;
`skip_docs_phase` rewrites the open docs entry it is given to `[-]` and `docs=true` to `docs=false`
on the last `- phases:` line of `## Run mode`. Each keeps every other byte, CRLF line ends and
comments included, returns whether it changed the file, writes nothing for a resolved or an absent
entry, and raises the ledger readers' `RecordError` for a missing or non-UTF-8 ledger.

Every ledger is planted under `tmp_path`, and every expected ledger is a literal written from the
rule, never taken from the output of the code under test.

Deliberately not covered:
- When the setup row calls the first: `tests/test_setup_functions.py`.
"""

from collections.abc import Callable
from pathlib import Path

import pytest

from devscene_flow_host.host.ledger_skips import skip_docs_phase, skip_interactive_tests
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import read_ledger_entries, read_recorded_run_mode

_COMMENT = "   (from the launch prompt's clause; `none` for a session, not qa)"
_LEDGER = (
    "# Flow progress — feat_x\n\n"
    "- remote-skipped: none\n- phases: docs=true\n\n"
    "## Run mode\n"
    "- phases: parity=false, qa=true, docs=true   (docs=true is a comment here)\n"
    "- remote-skipped: none\n\n"
    "## Implementation\n"
    "- remote-skipped: none\n- phases: docs=true\n"
    "- [ ] P2. UI-test plan converged\n"
    "- [ ] E.      QA passed (index all [x])\n"
    "- [ ] R4. QA passed\n"
    "- [ ] Dd.     Docs phase resolved\n"
    "- [ ] D.      Run complete — E. and Dd. included"
)


def _plant(root: Path, text: str) -> Path:
    path = root / "state" / "flow_progress" / "feat_x_progress.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def _skip_tests(root: Path, engine: str = "task") -> bool:
    return skip_interactive_tests(root, "state", "feat_x", engine)


def _skip_docs(root: Path, entry: str = "Dd") -> bool:
    return skip_docs_phase(root, "state", "feat_x", entry)


def _read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


@pytest.mark.parametrize("line_end", ["\n", "\r\n"], ids=["lf", "crlf"])
@pytest.mark.parametrize(("engine", "entry"), [("task", "E"), ("user_review", "R4")])
def test_an_open_interactive_test_entry_is_skipped_and_recorded(
    tmp_path: Path, engine: str, entry: str, line_end: str
) -> None:
    path = _plant(tmp_path, _LEDGER.replace("\n", line_end))

    assert _skip_tests(tmp_path, engine) is True

    expected = _LEDGER.replace(f"- [ ] {entry}.", f"- [-] {entry}.").replace(
        "- remote-skipped: none\n\n## Implementation", "- remote-skipped: qa\n\n## Implementation"
    )
    assert _read(path) == expected.replace("\n", line_end)
    assert read_recorded_run_mode(tmp_path, "state", "feat_x").remote_skipped == ("qa",)
    marks = {item.id: item.mark for item in read_ledger_entries(tmp_path, "state", "feat_x")}
    assert [name for name, mark in marks.items() if mark == "-"] == [entry]

    assert _skip_tests(tmp_path, engine) is False
    assert _read(path) == expected.replace("\n", line_end)


@pytest.mark.parametrize("line_end", ["\n", "\r\n"], ids=["lf", "crlf"])
@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("- remote-skipped: none", "- remote-skipped: qa"),
        (f"- remote-skipped: none{_COMMENT}", f"- remote-skipped: qa{_COMMENT}"),
        ("- remote-skipped: other", "- remote-skipped: other,qa"),
        (f"- remote-skipped: a, b{_COMMENT}", f"- remote-skipped: a, b,qa{_COMMENT}"),
        ("- remote-skipped: aqa", "- remote-skipped: aqa,qa"),
        ("- remote-skipped: qa", "- remote-skipped: qa"),
        (f"- remote-skipped: other, qa{_COMMENT}", f"- remote-skipped: other, qa{_COMMENT}"),
        ("- remote-skipped:", "- remote-skipped: qa"),
        (f"- remote-skipped:{_COMMENT}", f"- remote-skipped: qa{_COMMENT}"),
        ("- remote-skipped: a\n- remote-skipped: b", "- remote-skipped: a\n- remote-skipped: b,qa"),
        ("- phases: qa=true\n- other: x", "- phases: qa=true\n- remote-skipped: qa\n- other: x"),
        ("- other: x", "- remote-skipped: qa\n- other: x"),
    ],
)
def test_each_form_of_the_remote_skipped_line(
    tmp_path: Path, before: str, after: str, line_end: str
) -> None:
    text = "## Run mode\n{lines}\n\n## Implementation\n- [{mark}] E. QA passed\n"
    path = _plant(tmp_path, text.format(lines=before, mark=" ").replace("\n", line_end))

    assert _skip_tests(tmp_path) is True

    assert _read(path) == text.format(lines=after, mark="-").replace("\n", line_end)
    assert "qa" in read_recorded_run_mode(tmp_path, "state", "feat_x").remote_skipped


def test_with_no_run_mode_heading_the_mark_alone_changes(tmp_path: Path) -> None:
    path = _plant(tmp_path, "- remote-skipped: none\n- [ ] E. QA passed\n")

    assert _skip_tests(tmp_path) is True
    assert _read(path) == "- remote-skipped: none\n- [-] E. QA passed\n"


@pytest.mark.parametrize("line_end", ["\n", "\r\n"], ids=["lf", "crlf"])
@pytest.mark.parametrize("entry", ["Dd", "R5d"])
def test_an_open_docs_entry_is_skipped_and_the_phase_recorded_off(
    tmp_path: Path, entry: str, line_end: str
) -> None:
    text = _LEDGER.replace("- [ ] Dd.", f"- [ ] {entry}.")
    path = _plant(tmp_path, text.replace("\n", line_end))

    assert _skip_docs(tmp_path, entry) is True

    expected = text.replace(f"- [ ] {entry}.", f"- [-] {entry}.").replace(
        "qa=true, docs=true   (docs=true", "qa=true, docs=false   (docs=true"
    )
    assert _read(path) == expected.replace("\n", line_end)
    assert read_recorded_run_mode(tmp_path, "state", "feat_x").phases["docs"] is False

    assert _skip_docs(tmp_path, entry) is False
    assert _read(path) == expected.replace("\n", line_end)


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("- phases: docs=true,qa=true", "- phases: docs=false,qa=true"),
        ("- phases: docs=true\n- phases: docs=true", "- phases: docs=true\n- phases: docs=false"),
        ("- phases: docs=false", "- phases: docs=false"),
        ("- phases: mydocs=true", "- phases: mydocs=true"),
        ("- other: docs=true", "- other: docs=true"),
    ],
)
def test_each_form_of_the_phases_line(tmp_path: Path, before: str, after: str) -> None:
    text = "## Run mode\n{lines}\n\n## Implementation\n- [{mark}] Dd. Docs\n"
    path = _plant(tmp_path, text.format(lines=before, mark=" "))

    assert _skip_docs(tmp_path) is True
    assert _read(path) == text.format(lines=after, mark="-")


@pytest.mark.parametrize("skip", [_skip_tests, _skip_docs])
@pytest.mark.parametrize(
    "entries",
    [
        "- [x] E. QA\n- [x] Dd. Docs\n",
        "- [-] E. QA\n- [-] Dd. Docs\n",
        "- [ ] E. QA\n- [ ] Dd. Docs\n- [x] E. QA\n- [x] Dd. Docs\n",
        "- [ ] D. Run complete\n- [ ] R4. QA\n  - [ ] E. QA\n  - [ ] Dd. Docs\n",
    ],
    ids=["done", "skipped", "last-line-resolved", "absent"],
)
def test_a_resolved_or_an_absent_entry_writes_nothing(
    tmp_path: Path, skip: Callable[[Path], bool], entries: str
) -> None:
    text = f"## Run mode\n- phases: docs=true\n- remote-skipped: none\n\n## Planning\n{entries}"
    path = _plant(tmp_path, text)
    planted = path.stat()

    assert skip(tmp_path) is False
    assert _read(path) == text
    assert (path.stat().st_ino, path.stat().st_mtime_ns) == (planted.st_ino, planted.st_mtime_ns)


@pytest.mark.parametrize("skip", [_skip_tests, _skip_docs])
def test_a_missing_or_non_utf_8_ledger_is_a_record_error(
    tmp_path: Path, skip: Callable[[Path], bool]
) -> None:
    path = tmp_path / "state" / "flow_progress" / "feat_x_progress.md"
    with pytest.raises(RecordError) as missing:
        skip(tmp_path)
    assert str(missing.value) == f"the flow-progress ledger '{path}' does not exist"

    path.parent.mkdir(parents=True)
    path.write_bytes(b"- [ ] E. \xff\n")
    with pytest.raises(RecordError) as undecodable:
        skip(tmp_path)
    assert str(undecodable.value) == f"{path}: not UTF-8 text"
