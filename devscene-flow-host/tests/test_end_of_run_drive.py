"""The rule this file exists to enforce: a drive of `devscene-run-driver` that hands off `done` runs
the configured end-of-run checks after its own drive-end commits, so a finished run's branch passes
them:
1. a home path in a source file, in the run summary or in the run reports record ends rewritten and
   committed by the newest commit;
2. a check that still fails, or could not be run, answers `stopped: park` with one question naming
   it, and once answered is run again;
3. a drive killed at the fix's commit is resumed with exactly one fix commit;
4. the run copy's own check list and scripts are never used;
5. a drive with nothing to fix makes the commits it makes with no check configured;
6. a run whose one open entry is `E` has it marked skipped, then the check applied.

Each case runs the command over the shipped graphs and `plugin/`, read only, in a run
`observed_run.py` plants under `tmp_path`. The check greps the committable files for `$HOME` and the
fix rewrites it to `~`. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- The step's rounds, its other parks and workflow files: `tests/test_end_of_run_step.py`.
- The real commit wrapper, and the watcher's reading of the answer: the `cli` suite's.
"""

import json
import os
import signal
import subprocess
from pathlib import Path
from typing import Final

import pytest

from observed_run import (
    DEADLINE_SECONDS,
    END_OF_RUN_SUBJECT,
    RUN_REPORTS,
    RUN_REPORTS_SUBJECT,
    WRITES_STATISTICS,
    Answer,
    ObservedRun,
    PlantedCheck,
)
from round_fixtures import git

_SOURCE: Final = "src/app.py"
_SUMMARY: Final = "harness-runs/run_summaries/feat_x.md"
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_PARKS: Final = Answer(3, "stopped: park\n", "")
_RESUMED_DONE: Final = Answer(0, "consumed: 1\nnext: done\n", "")
_NARRATION: Final = "[checks-drive] "

_LIST: Final = "git ls-files -z --cached --others --exclude-standard"
_CHECK: Final = f'if {_LIST} | xargs -0 grep -nF -- "$HOME"; then exit 1; fi\n'
_FIX: Final = (
    f'{_LIST} | xargs -0 grep -lF -- "$HOME" | while read -r f; do\n'
    '  new="$(sed "s|$HOME|~|g" "$f"; printf x)"\n'
    '  printf %s "${new%x}" >"$f"\n'
    "done\n"
)
_HOME_PATHS: Final = PlantedCheck("home-paths", _CHECK, _FIX)


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *checks: PlantedCheck,
    closed: bool = False,
    qa_open: bool = False,
    complete_open: bool = False,
    commits_run_reports: bool = False,
) -> ObservedRun:
    """Planned, with only the closing steps left to drive."""
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"statistics-plan-writer": [WRITES_STATISTICS]},
        planned=True,
        closed=closed,
        qa_open=qa_open,
        complete_open=complete_open,
        commits_run_reports=commits_run_reports,
        checks=checks,
    )
    run.land_fixed_reviews()
    return run


def _land_home_path(run: ObservedRun) -> None:
    run.land({_SOURCE: f'LOG = "{run.home}/app.log"\n'}, "feat: Task 1 — Add the log")


def _assert_head_passes(run: ObservedRun, tmp_path: Path) -> None:
    """The check, run over a fresh clone, so over `HEAD`'s tree alone."""
    fresh = tmp_path / "fresh"
    git(tmp_path, "clone", "-q", str(run.worktree), str(fresh))
    script = tmp_path / "home-paths.sh"
    script.write_text(_CHECK, encoding="utf-8")
    checked = subprocess.run(
        ["bash", str(script)], cwd=fresh, env=os.environ, capture_output=True, text=True
    )
    assert checked.returncode == 0, checked.stdout + checked.stderr


def _question(run: ObservedRun) -> str:
    assert run.questions() == ["question_1.md"], run.log()
    directory = run.worktree / "harness-runs" / "clarifications" / "feat_x"
    return (directory / "question_1.md").read_text(encoding="utf-8")


# --- what the checks cover ----------------------------------------------------------------------


def test_a_home_path_in_a_source_file_ends_rewritten_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _HOME_PATHS)
    _land_home_path(run)
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.committed(_SOURCE) == 'LOG = "~/app.log"\n'
    assert run.subjects()[0] == END_OF_RUN_SUBJECT
    assert run.files_of("HEAD") == [_SOURCE]
    assert f"{_NARRATION}home-paths: running the fix bin/home-paths-fix.sh\n" in run.log()
    _assert_head_passes(run, tmp_path)


def test_a_home_path_in_the_run_summary_ends_rewritten_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _HOME_PATHS, complete_open=True)
    run.mark("summary-names-home")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.subjects()[:2] == [END_OF_RUN_SUBJECT, _SUMMARY_SUBJECT]
    assert f"Log: {run.home}/run.log" in git(run.worktree, "show", f"HEAD~1:{_SUMMARY}")
    assert run.files_of("HEAD") == [_SUMMARY]
    assert "Log: ~/run.log\n" in run.committed(_SUMMARY)
    _assert_head_passes(run, tmp_path)


def test_a_home_path_in_the_record_the_drive_end_commits_ends_rewritten_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No row of this drive reports, so the uncommitted record is the drive-end commit's."""
    run = _run(tmp_path, monkeypatch, _HOME_PATHS, commits_run_reports=True)
    entry = {"corpus_staleness": [f"stale-rule: {run.home}/notes.md is gone"], "returns": 1}
    record = run.worktree / RUN_REPORTS
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps({"reports": {"task-plan-writer": entry}}), encoding="utf-8")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.subjects()[:2] == [END_OF_RUN_SUBJECT, RUN_REPORTS_SUBJECT]
    assert run.files_of("HEAD") == [RUN_REPORTS]
    assert json.loads(run.committed(RUN_REPORTS)) == {
        "reports": {
            "task-plan-writer": {
                "corpus_staleness": ["stale-rule: ~/notes.md is gone"],
                "returns": 1,
            }
        }
    }
    _assert_head_passes(run, tmp_path)


def test_with_no_finding_the_commits_are_those_of_a_drive_with_no_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    subjects = []
    for name, checks in (("unchecked", ()), ("checked", (_HOME_PATHS,))):
        root = tmp_path / name
        root.mkdir()
        run = _run(root, monkeypatch, *checks)
        assert run.drive() == _HANDS_OFF_DONE, run.log()
        ran = f"{_NARRATION}home-paths: running the check bin/home-paths-check.sh\n"
        assert run.log(_NARRATION) == (ran if checks else "")
        subjects.append(run.subjects())
    assert subjects[0] == subjects[1]


def test_a_run_with_only_the_interactive_tests_open_skips_them_and_applies_the_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _HOME_PATHS, closed=True, qa_open=True)
    _land_home_path(run)
    assert run.committed_mark("E") == " "
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.committed_mark("E") == "-"
    assert run.sessions() == []
    assert run.committed(_SOURCE) == 'LOG = "~/app.log"\n'
    assert run.subjects()[0] == END_OF_RUN_SUBJECT
    assert run.files_of("HEAD") == [_SOURCE]
    _assert_head_passes(run, tmp_path)


# --- parks --------------------------------------------------------------------------------------


def test_a_check_that_still_fails_parks_and_is_run_again_after_its_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, PlantedCheck("home-paths", _CHECK, "exit 0\n"))
    _land_home_path(run)
    assert run.drive() == _PARKS, run.log()
    question = _question(run)
    assert question.startswith("# End-of-run check home-paths still fails\n")
    assert "\nRaised by: end-of-run-checks (script-driven planning)\n" in question

    run.clarify({"answer_1.md": "Corrected.\n"})
    run.land({_SOURCE: 'LOG = "app.log"\n'}, "fix: Correct the log")
    checks = run.log(_NARRATION).count("running the check")
    assert run.drive() == _RESUMED_DONE, run.log()
    assert run.log(_NARRATION).count("running the check") == checks + 1
    assert run.questions() == ["question_1.md"]
    assert END_OF_RUN_SUBJECT not in run.subjects()


def test_a_check_whose_script_is_missing_parks_and_is_run_again_after_its_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, PlantedCheck("home-paths", None, _FIX))
    _land_home_path(run)
    assert run.drive() == _PARKS, run.log()
    question = _question(run)
    assert question.startswith("# End-of-run check home-paths could not be run\n")
    assert "bin/home-paths-check.sh" in question

    run.clarify({"answer_1.md": "Restored.\n"})
    run.plant_script("bin/home-paths-check.sh", _CHECK)
    assert run.drive() == _RESUMED_DONE, run.log()
    assert run.questions() == ["question_1.md"]
    assert run.subjects()[0] == END_OF_RUN_SUBJECT
    _assert_head_passes(run, tmp_path)


# --- a killed drive, and what may steer the step ------------------------------------------------


def test_a_drive_killed_at_the_fix_commit_resumes_with_one_fix_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _HOME_PATHS)
    _land_home_path(run)
    run.mark("kill-driver-end-of-run")
    with run.child() as process:
        process.communicate(timeout=DEADLINE_SECONDS)
        assert process.returncode == -signal.SIGKILL, run.log()
    # The tree already passes its check here, while the branch still holds the home path.
    assert (run.worktree / _SOURCE).read_text(encoding="utf-8") == 'LOG = "~/app.log"\n'
    assert run.committed(_SOURCE) == f'LOG = "{run.home}/app.log"\n'
    assert END_OF_RUN_SUBJECT not in run.subjects()

    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert run.subjects().count(END_OF_RUN_SUBJECT) == 1
    assert run.committed(_SOURCE) == 'LOG = "~/app.log"\n'
    _assert_head_passes(run, tmp_path)


def test_the_run_copys_own_check_list_and_scripts_change_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _HOME_PATHS)
    _land_home_path(run)
    config = json.loads(run.committed("devscene.config.json"))
    steered = tmp_path / "steered"
    script = f'echo "$0" >>"{steered}"\nexit 0\n'
    config["endOfRunChecks"] = [PlantedCheck("other", None, None).entry()]
    run.land(
        {
            "devscene.config.json": json.dumps(config),
            "bin/home-paths-check.sh": script,
            "bin/home-paths-fix.sh": script,
            "bin/other-check.sh": script,
            "bin/other-fix.sh": script,
        },
        "feat: Task 2 — Change the checks",
    )
    # The planted scripts name `tmp_path`, which is not below `$HOME`, so the check ignores them.
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    assert not steered.exists()
    assert "other" not in run.log(_NARRATION)
    assert run.subjects()[0] == END_OF_RUN_SUBJECT
    assert run.files_of("HEAD") == [_SOURCE]
    assert run.committed(_SOURCE) == 'LOG = "~/app.log"\n'
