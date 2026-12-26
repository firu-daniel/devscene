"""The rule this file exists to enforce: a `devscene-run-driver --engine user_review` drive that
finishes a round runs the configured end-of-run checks after its own last commits, so the branch it
hands off `done` passes them:
1. `UNFIXED` in a source file, in the round's section of the run summary or in the run reports
   record ends rewritten by the newest commit, which holds that file alone;
2. a drive with nothing to fix makes the commits it makes with no check configured, and a drive that
   parks on the docs phase, found off with `R5d` open, runs no check until the answered run
   finishes;
3. a check that still fails, or whose script is missing, answers `stopped: park` with one question
   naming it, and is run again once answered; a correction left uncommitted is committed once;
4. a drive killed at the fix's commit, and an answered park stopped by STOP, are resumed with no
   question and one fix commit;
5. a modified file parks the launch once `R5` is resolved and no end-of-run record exists;
6. a round with `R4` open has it skipped in one commit, with no `qa-tester` session and no
   dev-server call, and goes on through its Run gates to `done` with the check applied.

Each case runs `review_complete_drive_run.py`'s planted run. The check greps the committable files
for the word `UNFIXED` and the fix rewrites it to `FIXED`. Every expected value is a literal written
from the task plan's rules and `host/end_of_run_parks.py`, never taken from the output of the code
under test.

Deliberately not covered:
- The step's rounds, its other parks and workflow files: `tests/test_end_of_run_step.py`.
- The real commit wrapper, and the watcher's reading of the answer: the `cli` suite's. The case
  archives an answered pair as the watcher does.
- A job that restores the end-of-run record: the fresh checkout is a new clone, with no record.
"""

import json
import shlex
import subprocess
from pathlib import Path
from typing import Final

import pytest

from fix_plan_drive_run import LEDGER, PAIRS
from observed_run import PlantedCheck
from review_complete_drive_run import SUMMARY, CompleteDrive, ReviewCompleteRun
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_CONSUMED_DONE: Final = (0, "consumed: 1\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_PARKED_AGAIN: Final = (3, "stopped: park\nconsumed: 1\n", "")
_STOPPED: Final = (3, "stopped: stop\n", "")

_FIXES: Final = "chore: Apply end-of-run fixes for feat_x"
_LEDGER_ADDED: Final = "chore: Add flow-progress ledger for feat_x"
_SCREENED: Final = "chore: Flow progress R0 for feat_x"
_SUMMARY_ADDED: Final = "chore: Add run summary for feat_x"
_OBSERVED: Final = "chore: Log improvement observations for feat_x"
_REPORTED: Final = "chore: Record run reports for feat_x"

_SOURCE: Final = "src/app.py"
_UNFIXED: Final = 'STATE = "UNFIXED"\n'
_FIXED: Final = 'STATE = "FIXED"\n'
_REPORTS: Final = "state/run_summaries/feat_x_reports.json"
_STOP: Final = "state/STOP"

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
_WORDS_NO_CHECK: Final = PlantedCheck("words", None, _FIX)

_PREFIX: Final = "[checks-drive] "
_RAN_CHECK: Final = f"{_PREFIX}words: running the check bin/words-check.sh"
_RAN_FIX: Final = f"{_PREFIX}words: running the fix bin/words-fix.sh"


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *checks: PlantedCheck, source: str = _UNFIXED
) -> ReviewCompleteRun:
    """A round with only `R5` open and `source` committed at `_SOURCE`."""
    run = ReviewCompleteRun(tmp_path, monkeypatch, checks=checks)
    run.write(_SOURCE, source)
    run.commit(_SOURCE)
    return run


def _at_head(run: ReviewCompleteRun, rel: str) -> str:
    return git(run.copy, "show", f"HEAD:{rel}")


def _fix_commits(run: ReviewCompleteRun) -> int:
    return git(run.copy, "log", "--format=%s").splitlines().count(_FIXES)


def _check_lines(drive: CompleteDrive) -> list[str]:
    return [line for line in drive.log if line.startswith(_PREFIX)]


def _assert_head_passes(run: ReviewCompleteRun, tmp_path: Path) -> None:
    """The check, run over a fresh clone, so over `HEAD`'s tree alone."""
    fresh = tmp_path / "fresh"
    git(tmp_path, "clone", "-q", str(run.copy), str(fresh))
    script = tmp_path / "words.sh"
    script.write_text(_CHECK, encoding="utf-8")
    checked = subprocess.run(["bash", str(script)], cwd=fresh, capture_output=True, text=True)
    assert checked.returncode == 0, checked.stdout + checked.stderr


def _assert_fixed_last(
    run: ReviewCompleteRun, drive: CompleteDrive, rel: str, tmp_path: Path
) -> None:
    """The newest commit is the only fix commit and holds `rel` alone, and the branch passes."""
    newest = drive.commits[-1]
    assert (newest.subject, newest.files) == (_FIXES, (rel,))
    assert newest.sha == git(run.copy, "rev-parse", "HEAD").strip()
    assert _fix_commits(run) == 1
    _assert_head_passes(run, tmp_path)


def _assert_round_complete(run: ReviewCompleteRun) -> None:
    marks = run.marks("HEAD")
    assert marks["R5"] == "x"
    assert {entry: mark for entry, mark in marks.items() if mark not in ("x", "-")} == {}


# --- What the checks cover ----------------------------------------------------------------------


def test_a_word_in_a_source_file_ends_rewritten_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS)

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    assert _RAN_FIX in drive.log
    assert _at_head(run, _SOURCE) == _FIXED
    _assert_fixed_last(run, drive, _SOURCE, tmp_path)
    _assert_round_complete(run)
    assert run.questions() == []


def test_a_word_in_the_rounds_section_ends_rewritten_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS, source=_FIXED)
    run.leave_section_unfixed()

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    section = "\n## User-review round 2\n\n**Outcome:** ready for review\n"
    _planted, added, fixed = drive.summaries
    assert added.endswith(f"{section}UNFIXED\n")
    assert fixed.endswith(f"{section}FIXED\n")
    _assert_fixed_last(run, drive, SUMMARY, tmp_path)


def test_a_word_in_the_record_the_drive_end_commits_ends_rewritten_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No row of this drive reports, so the uncommitted record is the drive-end commit's."""
    run = _run(tmp_path, monkeypatch, _WORDS, source=_FIXED)
    record = (
        '{"reports": {"task-plan-writer": {"corpus_staleness": ["stale-rule: %s"], "returns": 1}}}'
    )
    run.write(_REPORTS, record % "UNFIXED")

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    assert drive.subjects()[-2:] == [_REPORTED, _FIXES]
    assert drive.commits[-2].files == (_REPORTS,)
    assert _at_head(run, _REPORTS) == record % "FIXED"
    _assert_fixed_last(run, drive, _REPORTS, tmp_path)


def test_with_nothing_to_fix_the_commits_are_those_of_a_drive_with_no_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name, checks, lines in (("unchecked", (), []), ("checked", (_WORDS,), [_RAN_CHECK])):
        root = tmp_path / name
        root.mkdir()
        run = _run(root, monkeypatch, *checks, source=_FIXED)

        drive = run.complete_drive()

        assert drive.answer == _NEXT_DONE, drive.log
        assert _check_lines(drive) == lines
        assert drive.subjects() == [_SCREENED, _SUMMARY_ADDED, _OBSERVED]


def test_a_drive_that_parks_on_the_docs_phase_runs_no_check_until_the_answered_run_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS)
    ledger = run.read(LEDGER)
    assert ledger.count("- [-] R5d.") == 1
    run.write(LEDGER, ledger.replace("- [-] R5d.", "- [ ] R5d."))
    run.commit(LEDGER)

    parked = run.complete_drive()

    assert parked.answer == _PARKED, parked.log
    assert run.questions() == ["question_1.md"]
    assert "Raised by: user_review_docs_survey switched_off " in run.question(1)
    assert _check_lines(parked) == []
    assert _at_head(run, _SOURCE) == _UNFIXED

    run.answer(1, "Without them.\n")
    drive = run.complete_drive()

    assert drive.answer == _CONSUMED_DONE, drive.log
    assert run.questions() == ["question_1.md"]
    assert run.marks("HEAD")["R5d"] == "-"
    assert _RAN_FIX in drive.log
    assert _at_head(run, _SOURCE) == _FIXED
    _assert_fixed_last(run, drive, _SOURCE, tmp_path)
    _assert_round_complete(run)


def test_a_round_with_the_interactive_tests_open_skips_them_and_applies_the_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS)
    planted = run.read(LEDGER)
    for old, new in (
        ("- [-] R4.", "- [ ] R4."),
        ("- [x] RG.", "- [ ] RG."),
        ("qa=false", "qa=true"),
    ):
        assert planted.count(old) == 1, old
        planted = planted.replace(old, new)
    assert planted.count("- remote-skipped: none\n") == 1
    run.write(LEDGER, planted)
    config = json.loads(run.read("devscene.config.json"))
    config["phases"]["qa"] = True
    run.write("devscene.config.json", json.dumps(config))
    served = tmp_path / "dev-server-calls.log"
    dev_server = f'#!/usr/bin/env bash\necho "$0 $*" >>{shlex.quote(str(served))}\n'
    run.plant_script("bin/start-dev-server.sh", dev_server)
    run.write("bin/start-dev-server.sh", dev_server)
    run.commit(LEDGER, "devscene.config.json", "bin/start-dev-server.sh")

    ended = run.statistics_drive()

    drive = ended.drive
    assert drive.answer == _NEXT_DONE, ended.log
    skips = [landed for landed in drive.commits if landed.subject == _LEDGER_ADDED]
    assert [landed.files for landed in skips] == [(LEDGER,)]
    assert git(run.copy, "show", f"{skips[0].sha}:{LEDGER}") == planted.replace(
        "- [ ] R4.", "- [-] R4."
    ).replace("- remote-skipped: none\n", "- remote-skipped: qa\n")
    assert drive.launches == (f"{run.copy} review_2_round_1",)
    assert drive.agents() == []
    assert not served.exists()
    assert run.marks("HEAD")["R4"] == "-"
    _assert_round_complete(run)
    assert run.questions() == []
    assert _at_head(run, _SOURCE) == _FIXED
    newest = drive.commits[-1]
    assert (newest.subject, newest.files) == (_FIXES, (_SOURCE,))
    assert _fix_commits(run) == 1
    _assert_head_passes(run, tmp_path)


# --- Parks --------------------------------------------------------------------------------------


def _parked_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ReviewCompleteRun:
    """A finished round parked on question 1, by a check whose fix changes nothing."""
    run = _run(tmp_path, monkeypatch, _WORDS_NOT_FIXED)

    parked = run.complete_drive()

    assert parked.answer == _PARKED, parked.log
    assert run.questions() == ["question_1.md"]
    _assert_still_fails(run, 1)
    _assert_round_complete(run)
    assert _fix_commits(run) == 0
    return run


def _assert_still_fails(run: ReviewCompleteRun, n: int) -> None:
    assert run.question(n).startswith(
        "# End-of-run check words still fails\n\n"
        "Raised by: end-of-run-checks (script-driven planning)\n"
    )


def test_a_park_answered_with_the_correction_committed_checks_again_and_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    run.write(_SOURCE, _FIXED)
    run.commit(_SOURCE)
    run.answer(1, "Corrected.\n")

    drive = run.complete_drive()

    assert drive.answer == _CONSUMED_DONE, drive.log
    assert _check_lines(drive) == [_RAN_CHECK]
    assert _fix_commits(run) == 0
    assert run.questions() == ["question_1.md"]


def test_a_park_answered_with_the_correction_left_uncommitted_commits_it_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    run.write(_SOURCE, _FIXED)
    run.answer(1, "Corrected.\n")

    drive = run.complete_drive()

    assert drive.answer == _CONSUMED_DONE, drive.log
    assert run.questions() == ["question_1.md"]
    assert _at_head(run, _SOURCE) == _FIXED
    _assert_fixed_last(run, drive, _SOURCE, tmp_path)


def test_a_park_answered_with_nothing_corrected_parks_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    run.answer(1, "Go on.\n")

    drive = run.complete_drive()

    assert drive.answer == _PARKED_AGAIN, drive.log
    assert run.questions() == ["question_1.md", "question_2.md"]
    _assert_still_fails(run, 2)
    assert _fix_commits(run) == 0


def test_a_missing_check_script_parks_naming_it_and_the_round_finishes_once_restored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS_NO_CHECK)

    parked = run.complete_drive()

    assert parked.answer == _PARKED, parked.log
    assert run.questions() == ["question_1.md"]
    question = run.question(1)
    assert question.startswith("# End-of-run check words could not be run\n")
    assert "bin/words-check.sh" in question
    _assert_round_complete(run)

    run.plant_script("bin/words-check.sh", _CHECK)
    run.answer(1, "Restored.\n")
    drive = run.complete_drive()

    assert drive.answer == _CONSUMED_DONE, drive.log
    assert run.questions() == ["question_1.md"]
    assert _at_head(run, _SOURCE) == _FIXED
    _assert_fixed_last(run, drive, _SOURCE, tmp_path)


# --- Interruptions ------------------------------------------------------------------------------


@pytest.mark.parametrize("fresh", [False, True], ids=["same-copy", "fresh-checkout"])
def test_a_drive_killed_at_the_fix_commit_is_resumed_with_one_fix_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh: bool
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS)
    run.publish_for_real()

    run.killed_drive("end-of-run-fixes")

    assert run.read(_SOURCE) == _FIXED
    assert _at_head(run, _SOURCE) == _UNFIXED
    _assert_round_complete(run)
    if fresh:
        head = git(run.copy, "rev-parse", "HEAD")
        run.clone_afresh()
        assert git(run.copy, "rev-parse", "HEAD") == head
        assert run.read(_SOURCE) == _UNFIXED

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    assert run.questions() == []
    assert (_RAN_FIX in drive.log) is fresh
    assert _at_head(run, _SOURCE) == _FIXED
    _assert_fixed_last(run, drive, _SOURCE, tmp_path)


def test_an_answered_park_stopped_by_stop_and_archived_checks_again_and_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked_run(tmp_path, monkeypatch)
    run.write(_SOURCE, _FIXED)
    run.answer(1, "Corrected.\n")
    run.write(_STOP, "")

    stopped = run.complete_drive()

    assert stopped.answer == _STOPPED, stopped.log
    assert _check_lines(stopped) == []
    run.remove(_STOP)
    for name in ("question_1.md", "answer_1.md"):
        run.write(f"{PAIRS}/answered/{name}", run.read(f"{PAIRS}/{name}"))
        run.remove(f"{PAIRS}/{name}")

    drive = run.complete_drive()

    assert drive.answer == _NEXT_DONE, drive.log
    assert _RAN_CHECK in drive.log
    assert run.questions() == []
    _assert_fixed_last(run, drive, _SOURCE, tmp_path)


# --- Outside the window -------------------------------------------------------------------------


def test_with_no_record_a_modified_file_of_a_finished_round_parks_the_launch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _WORDS, source=_FIXED)
    run.tick("R5")
    run.write(_SOURCE, _UNFIXED)

    drive = run.complete_drive()

    assert drive.answer == _PARKED, drive.log
    assert run.questions() == ["question_1.md"]
    question = run.question(1)
    assert question.startswith("# The working copy has modified files")
    assert "\n```text\nsrc/app.py\n```\n" in question
    assert _check_lines(drive) == []
    assert run.read(_SOURCE) == _UNFIXED
