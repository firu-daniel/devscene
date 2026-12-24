"""The rule this file exists to enforce: a `devscene-run-driver --engine docs` drive that ends with
every box ticked commits the run's section of the run summary once, after the last document, and a
section that cannot land never stops the run.

- The section's commit is the drive's last. A launch on a finished checklist adds the section when
  the branch has none, and calls no script when it has one.
- The sections a summary already holds stay a byte-for-byte prefix of it.
- An entry left open, and `phases.docs` off in the run copy, write no section and call no script.
- A script that fails or is missing, and a commit refused twice, are one log line each. The
  end-of-run check still runs and the drive answers `next: done`, asking nothing, writing no ledger
  and starting no docs agent. A documents graph changed since the last launch asks nothing either.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, with its fake
`run-summary.sh` and commit wrapper. Every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- A drive interrupted before its section landed, and an end-of-run fix of the section.
- What the section says, which the `devscene-run-report` suite holds.
- A commit that lands after one refusal, which `tests/test_catalog_summary.py` holds.
"""

import json
import shutil
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    FLOWS,
    REFUSED,
    SUMMARY,
    Commit,
    DocsCatalogRun,
    Drive,
    review_file,
    reviews,
)
from docs_drive_run import writes
from observed_run import PlantedCheck
from round_fixtures import git

_DONE: Final = (0, "consumed:\nnext: done\n", "")
_UNFINISHED: Final = (3, "stopped: unfinished\n", "")

_INDEX_PATH: Final = "docs/INDEX.md"
_INDEX_TEXT: Final = "# Acme Docs Index\n\n- [Search](features/search.md)\n"
_INDEX_COMMIT: Final = Commit(
    "docs: Acme Docs Index", (_INDEX_PATH, CHECKLIST, review_file("index"))
)
_SECTION_COMMIT: Final = Commit("chore: Add run summary for feat_x", (SUMMARY,))
_SCRIPT_CALL: Final = "write-docs feat_x"
_COMMIT_CALL: Final = "--artifact run-summary --push"

_HEADING: Final = "## Docs catalog run"
_SECTION: Final = "## Docs catalog run\n\n**Outcome:** every document written\n"
_NEW_SUMMARY: Final = f"# Run summary — feat_x\n\n{_SECTION}"
# Its last section names the docs catalog run's heading inside a line, which is no section.
_EARLIER: Final = (
    "# Run summary — feat_x\n"
    "\n"
    "## Task run\n"
    "\n"
    "**Outcome:** the task run's outcome\n"
    "\n"
    "## User-review round 1\n"
    "\n"
    "**Outcome:** before any ## Docs catalog run section\n"
)

_CHECK: Final = PlantedCheck("words", "exit 0\n", "exit 0\n")
_RAN_CHECK: Final = "[checks-drive] words: running the check bin/words-check.sh"
_NOT_WRITTEN: Final = "[catalog-drive] docs: the run summary section was not written: "
_NOT_COMMITTED: Final = "[catalog-drive] docs: the run summary section was not committed: "

_GRAPH: Final = "docs_catalog_documents.graph.json"


def _checklist(index: str) -> str:
    """`index` is the `INDEX`'s mark."""
    return (
        "- [x] `search` · feature · docs/features/search.md\n"
        "      title: Search\n"
        "      entry: usecases: search\n"
        f"- [{index}] `index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    )


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    index_open: bool = False,
    summary: str | None = None,
    check: PlantedCheck | None = None,
    summary_script: bool = True,
) -> DocsCatalogRun:
    """`summary` is the run summary `HEAD` holds before the first drive."""
    documents = {"docs/features/search.md": "# Search\n\nWritten before.\n"}
    if not index_open:
        documents[_INDEX_PATH] = _INDEX_TEXT
    if summary is not None:
        documents[SUMMARY] = summary
    return DocsCatalogRun(
        tmp_path,
        monkeypatch,
        checklist=_checklist(" " if index_open else "x"),
        documents=documents,
        check=check,
        summary_script=summary_script,
    )


def _write_the_index(run: DocsCatalogRun) -> Drive:
    return run.drive(
        docs_writer=[writes(_INDEX_PATH, _INDEX_TEXT)], docs_reviewer=[reviews("index")]
    )


def _assert_landed(run: DocsCatalogRun, summary: str) -> None:
    """`summary` is the whole file, landed by the one commit call over every drive."""
    committed = run.committed(SUMMARY)
    assert committed == run.read(SUMMARY) == summary
    assert committed.split("\n").count(_HEADING) == 1
    assert run.summary_script_calls() == [_SCRIPT_CALL]
    assert run.summary_commit_calls() == [_COMMIT_CALL]
    sha = git(run.copy, "log", "-n", "1", "--format=%H", "--", SUMMARY).strip()
    assert run.summary_lines() == [
        f"[catalog-drive] docs: run summary section committed: {sha} "
        "chore: Add run summary for feat_x"
    ]
    _assert_nothing_asked(run)


def _assert_no_section(run: DocsCatalogRun) -> None:
    assert not run.exists(SUMMARY)
    assert run.summary_script_calls() == []
    assert run.summary_commit_calls() == []
    assert run.summary_lines() == []
    _assert_nothing_asked(run)


def _assert_nothing_asked(run: DocsCatalogRun) -> None:
    assert run.questions() == []
    assert not run.exists("state/flow_progress")


def _summary_status(run: DocsCatalogRun) -> str:
    return git(run.copy, "status", "--porcelain", "--untracked-files=all", "--", SUMMARY)


# --- the section lands --------------------------------------------------------------------------


def test_the_drive_that_commits_the_last_document_commits_the_section_after_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, index_open=True)

    drive = _write_the_index(run)

    assert drive.answer == _DONE
    assert drive.commits == (_INDEX_COMMIT, _SECTION_COMMIT)
    _assert_landed(run, _NEW_SUMMARY)


def test_a_launch_on_a_finished_checklist_adds_the_missing_section_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)

    drive = run.drive()

    assert drive.answer == _DONE
    assert drive.documents == ()
    assert drive.commits == (_SECTION_COMMIT,)
    _assert_landed(run, _NEW_SUMMARY)

    again = run.drive()

    assert again.answer == _DONE
    assert (again.documents, again.commits) == ((), ())
    _assert_landed(run, _NEW_SUMMARY)


def test_the_sections_the_summary_already_holds_stay_as_they_were(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, index_open=True, summary=_EARLIER)

    drive = _write_the_index(run)

    assert drive.answer == _DONE
    assert drive.commits == (_INDEX_COMMIT, _SECTION_COMMIT)
    _assert_landed(run, f"{_EARLIER}\n{_SECTION}")


# --- no section is owed -------------------------------------------------------------------------


def test_an_entry_left_open_writes_no_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, index_open=True)
    blocked = {"return": {"outcome": "blocker", "blocker": "docs: permission denied"}}

    drive = run.drive(docs_writer=[blocked])

    assert drive.answer == _UNFINISHED
    assert drive.commits == ()
    _assert_no_section(run)


@pytest.mark.parametrize(
    ("index_open", "answer"),
    [
        pytest.param(False, _DONE, id="finished-checklist"),
        pytest.param(True, _UNFINISHED, id="open-entry"),
    ],
)
def test_with_the_docs_phase_off_no_section_is_written(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    index_open: bool,
    answer: tuple[int, str, str],
) -> None:
    run = _run(tmp_path, monkeypatch, index_open=index_open)
    run.set_docs_phase(on=False)

    drive = run.drive()

    assert drive.answer == answer
    assert (drive.documents, drive.commits) == ((), ())
    _assert_no_section(run)


# --- a section that cannot land -----------------------------------------------------------------


def _assert_went_on(run: DocsCatalogRun, drive: Drive) -> None:
    """The drive committed nothing, ran the check and finished."""
    assert drive.answer == _DONE
    assert (drive.documents, drive.commits) == ((), ())
    assert run.check_lines() == [_RAN_CHECK]
    _assert_nothing_asked(run)


def test_a_script_that_fails_is_one_line_and_the_check_still_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, check=_CHECK)
    run.fail_summary_script()

    drive = run.drive()

    _assert_went_on(run, drive)
    assert run.summary_lines() == [
        f"{_NOT_WRITTEN}run-summary.sh write-docs exited 2: run-summary: planted failure"
    ]
    assert run.summary_script_calls() == [_SCRIPT_CALL]
    assert run.summary_commit_calls() == []
    assert not run.exists(SUMMARY)


def test_a_main_checkout_without_the_script_is_one_line_and_the_check_still_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, check=_CHECK, summary_script=False)

    drive = run.drive()

    _assert_went_on(run, drive)
    (line,) = run.summary_lines()
    # What follows is `bash`'s own wording.
    assert line.startswith(f"{_NOT_WRITTEN}run-summary.sh write-docs exited 127: ")
    assert not run.exists(SUMMARY)


@pytest.mark.parametrize(
    ("before", "left", "status"),
    [
        pytest.param(None, _NEW_SUMMARY, f"?? {SUMMARY}\n", id="no-summary-at-head"),
        pytest.param(_EARLIER, _EARLIER, "", id="earlier-sections-at-head"),
    ],
)
def test_a_section_commit_refused_twice_is_one_line_and_the_check_still_runs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    left: str,
    status: str,
) -> None:
    run = _run(tmp_path, monkeypatch, summary=before, check=_CHECK)
    run.refuse_summary_commits({1: REFUSED, 2: REFUSED})

    drive = run.drive()

    _assert_went_on(run, drive)
    assert run.summary_lines() == [
        f"{_NOT_COMMITTED}commit-on-branch.sh --artifact run-summary exited 1: "
        "the commit was refused"
    ]
    assert run.summary_commit_calls() == [_COMMIT_CALL, _COMMIT_CALL]
    assert run.read(SUMMARY) == left
    assert _summary_status(run) == status


def _changed_flows(tmp_path: Path) -> Path:
    """A copy of the flows whose documents graph has another description and names its
    `write_summary` node `add_section`."""
    flows = tmp_path / "changed-flows"
    shutil.copytree(FLOWS, flows)
    graph = json.loads((flows / _GRAPH).read_text(encoding="utf-8"))
    graph["description"] = "The documents of a docs catalog run, described anew."
    graph["nodes"]["add_section"] = graph["nodes"].pop("write_summary")
    for node in graph["nodes"].values():
        for edge in node.get("outcomes", {}).values():
            for key in ("to", "resume"):
                if edge.get(key) == "write_summary":
                    edge[key] = "add_section"
    (flows / _GRAPH).write_text(json.dumps(graph), encoding="utf-8")
    return flows


def test_a_graph_changed_on_a_finished_checklist_lands_the_section_and_runs_the_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, check=_CHECK)
    run.refuse_summary_commits({1: REFUSED, 2: REFUSED})
    _assert_went_on(run, run.drive())

    drive = run.drive(flows=_changed_flows(tmp_path))

    assert drive.answer == _DONE
    assert drive.documents == ()
    assert drive.commits == (_SECTION_COMMIT,)
    assert run.check_lines() == [_RAN_CHECK, _RAN_CHECK]
    assert run.committed(SUMMARY) == run.read(SUMMARY) == _NEW_SUMMARY
    assert run.summary_commit_calls() == [_COMMIT_CALL] * 3
    _assert_nothing_asked(run)
