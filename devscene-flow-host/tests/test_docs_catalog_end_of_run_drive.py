"""The rule this file exists to enforce: a `devscene-run-driver --engine docs` drive that ends with
every checklist entry committed runs the configured end-of-run check over the tree the run ends
with, and after an answer or an interruption the next launch runs it again and starts no docs agent.

- `UNFIXED` in a source file and in the `INDEX` its writer wrote end rewritten in one commit, the
  run's last. A run with nothing left to write runs the check alone, with none configured it runs
  nothing, and a run that leaves an entry open runs no check.
- A fix that does not help parks with one question. An unanswered launch runs no check; an answered
  one checks again, and finishes only where the correction was made, a changed documents graph
  asking nothing more.
- A driver killed between the fix and its commit, and a launch that finds STOP, are followed by a
  launch that asks nothing and leaves one fix commit, in the same copy and in a fresh clone.
- A killed fix that changed the checklist, in an entry's text or in a box line's path, leaves every
  box ticked and no document written again.
- The checks cover the run's section of the run summary: its commit comes first, and a fix that
  corrects it is the fix commit after it. A killed fix of the section, and an answered park, add no
  second section and make no second `run-summary` commit.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, which fails a drive
that starts a docs agent the case did not script. The check greps the committable files for the word
`UNFIXED`, and the fix rewrites it to `FIXED`. Every expected value is a literal written from the
task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The step's own cases, which `tests/test_end_of_run_step.py` holds: its rounds, its other parks, a
  refused commit and workflow files.
- The real commit wrapper, its push and the watcher's reading of the answer: the `cli` suite's.
- A drive that ends before its section is committed:
  `tests/test_docs_catalog_summary_interruptions.py`.
"""

import json
import shutil
import subprocess
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    DOCS_REVIEWER,
    DOCS_WRITER,
    FLOWS,
    SUMMARY,
    Commit,
    DocsCatalogRun,
    Drive,
    review_file,
    reviews,
)
from docs_drive_run import writes
from observed_run import PlantedCheck
from round_fixtures import commit, git

_DONE: Final = (0, "consumed:\nnext: done\n", "")
_CONSUMED_DONE: Final = (0, "consumed: 1\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_PARKED_AGAIN: Final = (3, "stopped: park\nconsumed: 1\n", "")
_STOPPED: Final = (3, "stopped: stop\n", "")
_UNFINISHED: Final = (3, "stopped: unfinished\n", "")

_FIXES: Final = "chore: Apply end-of-run fixes for feat_x"
_RESCREENED: Final = "chore: Commit re-screened input edit for feat_x"

_SOURCE: Final = "src/app.py"
_UNFIXED: Final = 'STATE = "UNFIXED"\n'
_FIXED: Final = 'STATE = "FIXED"\n'
_SEARCH_PATH: Final = "docs/features/search.md"
_INDEX_PATH: Final = "docs/INDEX.md"
_INDEX_TEXT: Final = "# Acme Docs Index\n\n- [Search](features/search.md)\n"
_STOP: Final = "state/STOP"
_SECTION_COMMIT: Final = Commit("chore: Add run summary for feat_x", (SUMMARY,))
_SUMMARY_TEXT: Final = (
    "# Run summary — feat_x\n\n## Docs catalog run\n\n**Outcome:** every document written\n"
)
_GRAPH: Final = "docs_catalog_documents.graph.json"

_LIST: Final = "git ls-files -z --cached --others --exclude-standard"
_CHECK: Final = f"if {_LIST} | xargs -0 grep -nw -- UNFIXED; then exit 1; fi\n"
_FIX: Final = (
    f"{_LIST} | xargs -0 grep -lw -- UNFIXED | while read -r f; do\n"
    '  new="$(sed "s/UNFIXED/FIXED/g" "$f"; printf x)"\n'
    '  printf %s "${new%x}" >"$f"\n'
    "done\n"
)
_WORDS: Final = PlantedCheck("words", _CHECK, _FIX)
_WORDS_NOT_FIXED: Final = PlantedCheck("words", _CHECK, "exit 0\n")

_RAN_CHECK: Final = "[checks-drive] words: running the check bin/words-check.sh"
_RAN_FIX: Final = "[checks-drive] words: running the fix bin/words-fix.sh"

_in_every_copy: Final = pytest.mark.parametrize(
    "fresh_clone", [False, True], ids=["same-copy", "fresh-clone"]
)


def _checklist(index: str = "x", *, title: str = "Search", path: str = _SEARCH_PATH) -> str:
    """`index` is the `INDEX`'s mark; `title` and `path` are the other entry's."""
    return (
        f"- [x] `search` · feature · {path}\n"
        f"      title: {title}\n"
        "      entry: usecases: search\n"
        f"- [{index}] `index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    )


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    check: PlantedCheck | None = _WORDS,
    *,
    checklist: str | None = None,
    source: str = _UNFIXED,
    summary_script: bool = False,
) -> DocsCatalogRun:
    """Every document the checklist ticks is committed, and `source` at `_SOURCE`."""
    text = _checklist() if checklist is None else checklist
    documents = {_SOURCE: source, _SEARCH_PATH: "# Search\n\nWritten before.\n"}
    if "- [ ] `index`" not in text:
        documents[_INDEX_PATH] = _INDEX_TEXT
    return DocsCatalogRun(
        tmp_path,
        monkeypatch,
        checklist=text,
        documents=documents,
        check=check,
        summary_script=summary_script,
    )


def _fix_commits(run: DocsCatalogRun) -> int:
    return git(run.copy, "log", "--format=%s").splitlines().count(_FIXES)


def _assert_head_passes(run: DocsCatalogRun, tmp_path: Path) -> None:
    """The check, run over a clean checkout of `HEAD`."""
    checkout = tmp_path / "head"
    git(tmp_path, "clone", "-q", str(run.copy), str(checkout))
    script = tmp_path / "words.sh"
    script.write_text(_CHECK, encoding="utf-8")
    checked = subprocess.run(["bash", str(script)], cwd=checkout, capture_output=True, text=True)
    assert checked.returncode == 0, checked.stdout + checked.stderr


def _assert_no_other_record(run: DocsCatalogRun) -> None:
    assert not run.exists("state/flow_progress")
    assert not run.exists("state/improvement_observations")


def _assert_finished(
    run: DocsCatalogRun,
    drive: Drive,
    tmp_path: Path,
    *,
    answer: tuple[int, str, str] = _DONE,
    commits: tuple[Commit, ...],
    checklist: str | None = None,
    questions: tuple[str, ...] = (),
) -> None:
    """`commits` is what `drive`, the run's last, made."""
    finished = _checklist() if checklist is None else checklist
    assert drive.answer == answer, run.check_lines()
    assert drive.commits == commits
    assert run.read(CHECKLIST) == finished
    assert run.committed(CHECKLIST) == finished
    assert run.uncommitted_documents() == []
    assert run.committed(_SOURCE) == run.read(_SOURCE) == _FIXED
    assert run.questions() == list(questions)
    _assert_no_other_record(run)
    _assert_head_passes(run, tmp_path)


# --- after the index ----------------------------------------------------------------------------


def test_a_word_in_a_source_file_and_one_in_the_index_are_rewritten_in_the_runs_last_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, checklist=_checklist(" "))

    drive = run.drive(
        docs_writer=[writes(_INDEX_PATH, "# Acme Docs Index\n\nUNFIXED\n")],
        docs_reviewer=[reviews("index")],
    )

    _assert_finished(
        run,
        drive,
        tmp_path,
        commits=(
            Commit("docs: Acme Docs Index", (_INDEX_PATH, CHECKLIST, review_file("index"))),
            Commit(_FIXES, (_INDEX_PATH, _SOURCE)),
        ),
    )
    assert [session.agent for session in drive.documents] == [DOCS_WRITER, DOCS_REVIEWER]
    assert run.committed(_INDEX_PATH, "HEAD~1") == "# Acme Docs Index\n\nUNFIXED\n"
    assert run.committed(_INDEX_PATH) == "# Acme Docs Index\n\nFIXED\n"


def test_with_no_open_entry_the_check_runs_and_no_docs_agent_starts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, source=_FIXED)

    drive = run.drive()

    _assert_finished(run, drive, tmp_path, commits=())
    assert drive.documents == ()
    assert run.check_lines() == [_RAN_CHECK]


def test_with_no_check_configured_a_finished_run_checks_and_commits_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, None)

    drive = run.drive()

    assert drive.answer == _DONE
    assert (drive.documents, drive.commits) == ((), ())
    assert run.check_lines() == []
    assert run.committed(_SOURCE) == run.read(_SOURCE) == _UNFIXED
    assert run.questions() == []
    _assert_no_other_record(run)


def test_while_an_entry_is_left_open_no_check_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, checklist=_checklist(" "))
    blocked = {"return": {"outcome": "blocker", "blocker": "docs/features: permission denied"}}

    drive = run.drive(docs_writer=[blocked])

    assert drive.answer == _UNFINISHED
    assert len(run.left_open_lines()) == 1
    assert drive.commits == ()
    assert run.check_lines() == []
    assert run.read(_SOURCE) == _UNFIXED
    assert run.questions() == []
    _assert_no_other_record(run)


# --- the park -----------------------------------------------------------------------------------

_PARKED_LINES: Final = (_RAN_CHECK, _RAN_FIX, _RAN_CHECK)


def _ran(run: DocsCatalogRun) -> list[str]:
    """The scripts the step ran, over every drive."""
    return [line for line in run.check_lines() if line in (_RAN_CHECK, _RAN_FIX)]


def _parked_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> DocsCatalogRun:
    """A finished checklist parked on question 1, by a check whose fix changes nothing."""
    run = _run(tmp_path, monkeypatch, _WORDS_NOT_FIXED)

    parked = run.drive()

    assert parked.answer == _PARKED, run.check_lines()
    assert (parked.documents, parked.commits) == ((), ())
    assert run.questions() == ["question_1.md"]
    _assert_still_fails(run, 1)
    assert _ran(run) == list(_PARKED_LINES)
    _assert_no_other_record(run)
    return run


def _assert_still_fails(run: DocsCatalogRun, n: int) -> None:
    question = run.read(f"state/clarifications/feat_x/question_{n}.md")
    assert question.startswith(
        "# End-of-run check words still fails\n\n"
        "Raised by: end-of-run-checks (script-driven planning)\n"
    )


def test_a_launch_with_no_answer_runs_no_check_and_stays_parked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)

    drive = run.drive()

    assert drive.answer == _PARKED
    assert (drive.documents, drive.commits) == ((), ())
    assert run.questions() == ["question_1.md"]
    assert _ran(run) == list(_PARKED_LINES)
    _assert_no_other_record(run)


def _correct(run: DocsCatalogRun, *, committed: bool) -> tuple[Commit, ...]:
    """Corrects the source file, answers question 1, and returns the commits left to the drive."""
    run.write(_SOURCE, _FIXED)
    if committed:
        commit(run.copy, [run.copy / _SOURCE], "correct the source file")
    run.answer(1, "Corrected.\n")
    return () if committed else (Commit(_FIXES, (_SOURCE,)),)


@pytest.mark.parametrize("committed", [True, False], ids=["committed", "left-uncommitted"])
def test_a_park_answered_with_the_correction_made_checks_again_and_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, committed: bool
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    commits = _correct(run, committed=committed)

    drive = run.drive()

    _assert_finished(
        run,
        drive,
        tmp_path,
        answer=_CONSUMED_DONE,
        commits=commits,
        questions=("question_1.md",),
    )
    assert drive.documents == ()
    assert _ran(run) == [*_PARKED_LINES, _RAN_CHECK]


def test_a_park_answered_with_nothing_corrected_parks_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    run.answer(1, "Go on.\n")

    drive = run.drive()

    assert drive.answer == _PARKED_AGAIN
    assert (drive.documents, drive.commits) == ((), ())
    assert run.questions() == ["question_1.md", "question_2.md"]
    _assert_still_fails(run, 2)
    assert _ran(run) == [*_PARKED_LINES, *_PARKED_LINES]
    _assert_no_other_record(run)


def test_a_documents_graph_changed_before_the_answered_launch_asks_no_other_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    commits = _correct(run, committed=False)
    flows = tmp_path / "changed-flows"
    shutil.copytree(FLOWS, flows)
    graph = json.loads((flows / _GRAPH).read_text(encoding="utf-8"))
    graph["description"] = "The documents of a docs catalog run, described anew."
    (flows / _GRAPH).write_text(json.dumps(graph), encoding="utf-8")

    drive = run.drive(flows=flows)

    _assert_finished(
        run,
        drive,
        tmp_path,
        answer=_CONSUMED_DONE,
        commits=commits,
        questions=("question_1.md",),
    )
    assert drive.documents == ()


# --- interruptions ------------------------------------------------------------------------------


def _killed_before_the_fix_commit(run: DocsCatalogRun) -> None:
    """A drive whose fix changed files that no commit holds."""
    head = git(run.copy, "rev-parse", "HEAD")
    run.kill_at_fix_commit()

    ended = run.drive_until_killed()

    assert (ended.documents, ended.commits) == ((), ())
    assert git(run.copy, "rev-parse", "HEAD") == head
    assert _ran(run) == [_RAN_CHECK, _RAN_FIX, _RAN_CHECK, _RAN_CHECK]
    assert run.questions() == []


@_in_every_copy
def test_a_driver_killed_between_the_fix_and_its_commit_is_followed_by_one_fix_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed_before_the_fix_commit(run)
    assert run.read(_SOURCE) == _FIXED
    if fresh_clone:
        run.clone_afresh()
        assert run.read(_SOURCE) == _UNFIXED

    drive = run.drive()

    _assert_finished(run, drive, tmp_path, commits=(Commit(_FIXES, (_SOURCE,)),))
    assert drive.documents == ()
    assert _fix_commits(run) == 1
    assert _ran(run).count(_RAN_FIX) == (2 if fresh_clone else 1)


@_in_every_copy
@pytest.mark.parametrize("killed", [False, True], ids=["no-fix-yet", "after-a-killed-fix"])
def test_a_launch_that_finds_stop_leaves_the_check_to_the_next_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, killed: bool, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    if killed:
        _killed_before_the_fix_commit(run)
    before = _ran(run) if killed else []
    run.write(_STOP, "")

    stopped = run.drive()

    assert stopped == Drive(_STOPPED, (), ())
    assert _ran(run) == before
    (run.copy / _STOP).unlink()
    if fresh_clone:
        run.clone_afresh()

    drive = run.drive()

    _assert_finished(run, drive, tmp_path, commits=(Commit(_FIXES, (_SOURCE,)),))
    assert drive.documents == ()
    assert _fix_commits(run) == 1


# --- a killed fix that changed the checklist ----------------------------------------------------


@_in_every_copy
@pytest.mark.parametrize("part", ["entry-text", "box-line"])
def test_a_checklist_changed_by_a_killed_fix_keeps_every_box_ticked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, part: str, fresh_clone: bool
) -> None:
    """In the same copy the setup row commits the change, as it does any edit of the checklist."""
    if part == "entry-text":
        planted, finished = _checklist(title="UNFIXED search"), _checklist(title="FIXED search")
    else:
        planted = _checklist(path="docs/features/UNFIXED.md")
        finished = _checklist(path="docs/features/FIXED.md")
    run = _run(tmp_path, monkeypatch, checklist=planted, source=_FIXED)
    documents = ("docs/features/UNFIXED.md", "docs/features/FIXED.md")
    for path in documents:
        run.write(path, "# Search\n\nWritten before.\n")
    commit(run.copy, [run.copy / path for path in documents], "plant both documents")
    _killed_before_the_fix_commit(run)
    assert run.read(CHECKLIST) == finished
    assert run.committed(CHECKLIST) == planted
    if fresh_clone:
        run.clone_afresh()

    drive = run.drive()

    subject = _FIXES if fresh_clone else _RESCREENED
    _assert_finished(
        run, drive, tmp_path, commits=(Commit(subject, (CHECKLIST,)),), checklist=finished
    )
    assert drive.documents == ()


# --- the section of the run summary --------------------------------------------------------------


def _assert_one_section(run: DocsCatalogRun, text: str) -> None:
    """`text` is the whole summary, whose section one script call and one commit made."""
    committed = run.committed(SUMMARY)
    assert committed == run.read(SUMMARY) == text
    assert committed.split("\n").count("## Docs catalog run") == 1
    assert run.summary_script_calls() == ["write-docs feat_x"]
    assert run.summary_commit_calls() == ["--artifact run-summary --push"]
    assert git(run.copy, "log", "--format=%s").splitlines().count(_SECTION_COMMIT.subject) == 1


def test_a_word_in_the_section_is_corrected_in_the_fix_commit_after_the_sections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, summary_script=True)
    run.leave_section_unfixed()

    drive = run.drive()

    _assert_finished(
        run, drive, tmp_path, commits=(_SECTION_COMMIT, Commit(_FIXES, (_SOURCE, SUMMARY)))
    )
    assert drive.documents == ()
    assert run.committed(SUMMARY, "HEAD~1") == f"{_SUMMARY_TEXT}UNFIXED\n"
    _assert_one_section(run, f"{_SUMMARY_TEXT}FIXED\n")


@_in_every_copy
def test_a_killed_fix_of_the_section_is_followed_by_one_fix_commit_and_no_second_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch, source=_FIXED, summary_script=True)
    run.leave_section_unfixed()
    run.kill_at_fix_commit()

    ended = run.drive_until_killed()

    assert (ended.documents, ended.commits) == ((), (_SECTION_COMMIT,))
    assert run.committed(SUMMARY) == f"{_SUMMARY_TEXT}UNFIXED\n"
    assert run.read(SUMMARY) == f"{_SUMMARY_TEXT}FIXED\n"
    assert run.questions() == []
    _assert_no_other_record(run)
    if fresh_clone:
        run.clone_afresh()

    drive = run.drive()

    _assert_finished(run, drive, tmp_path, commits=(Commit(_FIXES, (SUMMARY,)),))
    assert drive.documents == ()
    assert _fix_commits(run) == 1
    _assert_one_section(run, f"{_SUMMARY_TEXT}FIXED\n")


@pytest.mark.parametrize("committed", [True, False], ids=["committed", "left-uncommitted"])
def test_an_answered_park_leaves_the_section_as_it_was(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, committed: bool
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS_NOT_FIXED, summary_script=True)

    parked = run.drive()

    assert parked.answer == _PARKED, run.check_lines()
    assert (parked.documents, parked.commits) == ((), (_SECTION_COMMIT,))
    assert run.questions() == ["question_1.md"]
    _assert_still_fails(run, 1)
    _assert_one_section(run, _SUMMARY_TEXT)
    _assert_no_other_record(run)
    commits = _correct(run, committed=committed)

    drive = run.drive()

    _assert_finished(
        run,
        drive,
        tmp_path,
        answer=_CONSUMED_DONE,
        commits=commits,
        questions=("question_1.md",),
    )
    assert drive.documents == ()
    _assert_one_section(run, _SUMMARY_TEXT)
