"""The rule this file exists to enforce: once a headless user-review round's `R5s` is resolved, a
whole `devscene-run-driver --engine user_review` drive writes the round's closing observations under
the round's label after every earlier block, left as it was, commits them with `R5o` ticked in one
pushed commit and, with `R5c` and `R5` planted `[x]`, hands off `done`. Only this round's units
produce entries, a repeated drive adds none, a failed write or commit is logged with `R5o` still
ticked, and no committed observation holds a machine path.

- With `R5s` `[x]` and one round-2 condition, one drive makes one `--artifact observations --flip
  R5o --push` call and one commit holding the file and the ledger; the committed file is the
  planted text, then this drive's `# Run driver — ` section, then round 2's label and its entry.
  With `R5s` open the same drive writes the statistics first.
- With no round-2 condition the round adds no block, though the task run's and round 1's
  conditions are in the history and the shared item folder; with one, its evidence names round 2's
  unit alone. A second drive commits no second copy of a round-2 heading.
- A refused observations commit, or an observations directory that cannot be written, is logged,
  `R5o` is ticked in a commit, and the drive hands off `done`.
- A fix-plan title naming the run copy's path reaches no committed version of the file.

Each case runs `review_observations_drive_run.py`'s planted run. Every expected answer, line,
subject and file text is a literal written from the task plan, `host/observations.py`,
`host/observations_step.py`, `host/round_closing_observations.py`,
`host/closing_observations.py` and `unit-commit-lib.sh` → `ucl_artifact`, never taken from the
output of the code under test; a short sha is read back from the planted repository, and a section
heading's time is matched by its format alone.

Deliberately not covered:
- A real launcher: the launcher is `fake_launcher.py`'s, and the round's gates are planted passed.
- A real model session: the statistics writer is `fake_planning_agent.py`'s.
- The round's steps after the observations: `R5c` and `R5` are planted `[x]`.
- Stops, pauses, kills, budgets and lost drives.
- What each condition counts in every case: `tests/test_round_closing_observations.py`.
"""

import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest

from fix_item_drive_run import Fix
from fix_plan_drive_run import LEDGER, Commit
from review_observations_drive_run import (
    DISPOSITION,
    INDEX_ONLY,
    OBSERVATIONS,
    PLANTED_OBSERVATIONS,
    ROUNDS,
    Condition,
    ObservationsDrive,
    ReviewObservationsRun,
)
from review_statistics_drive_run import STATISTICS, written
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_LOG: Final = "chore: Log improvement observations for feat_x"
_R5O_TICK: Final = "chore: Flow progress R5o for feat_x"
_UPDATE: Final = "chore: Update branch statistics for feat_x"
_COMMIT_CALL: Final = "--artifact observations --flip R5o --push"
_TICK_CALL: Final = "--artifact ledger-flip --entry R5o --push"
# `Observations.finish`'s commit at the drive's end, with no flip.
_FINISH_CALL: Final = "--artifact observations --push"
_LABEL: Final = "# User-review fix round 2 — Centre the button."
_LABEL_PREFIX: Final = "# User-review fix round 2"
_SESSIONS: Final = "## Agent sessions of this drive"
_SECTION: Final = re.compile(
    r"# Run driver — [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\n\n"
)
_UPDATED: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_NOT_COMMITTED: Final = (
    "[roundobs-drive] D: the improvement observations were not committed: "
    "commit-on-branch.sh --artifact observations exited 1: this commit is refused"
)
_CANNOT_WRITE: Final = f"[run-drive] observations: cannot write '{OBSERVATIONS}': "


def _entry(problem: str, category: str, evidence: str, cost: str) -> str:
    return (
        f"## {problem}\n"
        f"- **category:** {category}\n"
        f"- **evidence:** {evidence}\n"
        f"- **cost this run:** {cost}\n\n"
    )


def _rounds_entry(_sha: str) -> str:
    return _entry(
        "A unit needed three or more review rounds",
        "optimization",
        "Finding 1 of the fix plan: 3 rounds",
        "1 unit(s) with three or more rounds",
    )


def _disposition_entry(sha: str) -> str:
    return _entry(
        "A unit was closed without a fix",
        "agent-contract",
        f"User review finding 1 ({sha}): round 2's guard refused",
        "1 unit(s) closed without a fix",
    )


def _index_only_entry(sha: str) -> str:
    return _entry(
        "A unit's commit changed only its index",
        "optimization",
        f"User review finding 1 ({sha}): state/user_reviews/feat_x_fix_plan_2.md",
        "1 commit(s) with no work file",
    )


def _only(drive: ObservationsDrive, subject: str) -> Commit:
    (landed,) = [landed for landed in drive.commits if landed.subject == subject]
    return landed


def _observations_calls(drive: ObservationsDrive) -> list[str]:
    return [call for call in drive.calls if "observations" in call or "R5o" in call]


def _step_lines(drive: ObservationsDrive) -> list[str]:
    return [line for line in drive.log if line.startswith("[roundobs-drive] ")]


def _layout(text: str, label: str) -> tuple[list[str], str]:
    """The `## ` headings of the one drive section after the planted text, which must be the
    text's byte-identical prefix, and the text from the line `label` on, `""` without one."""
    assert text.startswith(PLANTED_OBSERVATIONS), text
    added = text[len(PLANTED_OBSERVATIONS) :]
    section = _SECTION.match(added)
    assert section is not None, added
    rest = added[section.end() :]
    at = rest.find(f"\n{label}\n")
    body, tail = (rest, "") if at < 0 else (rest[: at + 1], rest[at + 1 :])
    assert "\n# " not in f"\n{body}", text
    return [line for line in body.split("\n") if line.startswith("## ")], tail


def _round_block(text: str, label: str) -> list[str]:
    """The lines after `label` up to the next line opening `# `."""
    lines = text.split("\n")
    if label not in lines:
        return []
    block: list[str] = []
    for line in lines[lines.index(label) + 1 :]:
        if line.startswith("# "):
            break
        block.append(line)
    return block


# --- The hand-off and the layout ----------------------------------------------------------------


def test_one_drive_commits_the_rounds_block_with_r5o_and_hands_off_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(DISPOSITION)

    drive = run.observations_drive()

    assert drive.answer == _NEXT_DONE
    assert _observations_calls(drive) == [_COMMIT_CALL, _FINISH_CALL]
    landed = _only(drive, _LOG)
    assert landed.files == (LEDGER, OBSERVATIONS)
    assert run.marks(f"{landed.sha}^")["R5o"] == " "
    assert run.marks(landed.sha)["R5o"] == "x"
    assert drive.ledger["R5o"] == "x"
    assert _R5O_TICK not in drive.subjects()
    assert _step_lines(drive) == [
        f"[roundobs-drive] D: improvement observations committed: {landed.sha} {_LOG}"
    ]
    text = git(run.copy, "show", f"{landed.sha}:{OBSERVATIONS}")
    # The setup row's screening session is this drive's one session.
    assert _layout(text, _LABEL) == ([_SESSIONS], f"{_LABEL}\n\n{_disposition_entry(sha)}")
    assert drive.versions[-1] == text
    assert run.questions() == []


def test_with_r5s_open_one_drive_writes_the_statistics_then_the_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch, r5s_open=True)
    sha = run.plant_condition(DISPOSITION)

    drive = run.observations_drive(writer=[written(_UPDATED)])

    assert drive.answer == _NEXT_DONE
    assert [subject for subject in drive.subjects() if subject in (_UPDATE, _LOG)] == [
        _UPDATE,
        _LOG,
    ]
    update, landed = _only(drive, _UPDATE), _only(drive, _LOG)
    assert update.files == (STATISTICS, LEDGER)
    assert landed.files == (LEDGER, OBSERVATIONS)
    assert run.marks(landed.sha)["R5o"] == "x"
    assert (drive.ledger["R5s"], drive.ledger["R5o"]) == ("x", "x")
    text = git(run.copy, "show", f"{landed.sha}:{OBSERVATIONS}")
    assert _layout(text, _LABEL) == ([_SESSIONS], f"{_LABEL}\n\n{_disposition_entry(sha)}")
    assert run.questions() == []


# --- Only this round, and once ------------------------------------------------------------------


def test_with_no_round_2_condition_the_round_adds_no_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)

    drive = run.observations_drive()

    assert drive.answer == _NEXT_DONE
    assert run.marks("HEAD")["R5o"] == "x"
    assert _layout(drive.versions[-1], _LABEL) == ([_SESSIONS], "")
    assert all(_LABEL_PREFIX not in version for version in drive.versions)


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        pytest.param(ROUNDS, _rounds_entry, id="rounds"),
        pytest.param(DISPOSITION, _disposition_entry, id="disposition"),
        pytest.param(INDEX_ONLY, _index_only_entry, id="index-only"),
    ],
)
def test_one_round_2_condition_is_the_rounds_only_entry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    condition: Condition,
    expected: Callable[[str], str],
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(condition)

    drive = run.observations_drive()

    assert drive.answer == _NEXT_DONE
    head = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    assert _layout(head, _LABEL) == ([_SESSIONS], f"{_LABEL}\n\n{expected(sha)}")


def test_a_second_drive_commits_no_second_copy_of_a_round_2_heading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(DISPOSITION)
    first = run.observations_drive()
    assert first.answer == _NEXT_DONE

    second = run.observations_drive()

    assert second.answer == _NEXT_DONE
    assert [call for call in second.calls if "R5o" in call] == []
    for version in second.versions:
        assert version.count(f"\n{_LABEL}\n") <= 1, version
        headings = [line for line in _round_block(version, _LABEL) if line.startswith("## ")]
        assert len(headings) == len(set(headings)), version
    last = second.versions[-1]
    assert [line for line in _round_block(last, _LABEL) if line.startswith("## ")] == [
        "## A unit was closed without a fix"
    ]
    assert last.count(_disposition_entry(sha)) == 1


# --- Failures go on -----------------------------------------------------------------------------


def test_a_refused_observations_commit_is_logged_and_r5o_is_ticked_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    run.plant_condition(DISPOSITION)

    drive = run.observations_drive(refused=True)

    assert drive.answer == _NEXT_DONE
    assert _observations_calls(drive) == [_COMMIT_CALL, _TICK_CALL, _FINISH_CALL]
    tick = _only(drive, _R5O_TICK)
    assert tick.files == (LEDGER,)
    assert run.marks(f"{tick.sha}^")["R5o"] == " "
    assert run.marks(tick.sha)["R5o"] == "x"
    assert _step_lines(drive) == [
        _NOT_COMMITTED,
        f"[roundobs-drive] D: ledger entry R5o ticked: {tick.sha} {_R5O_TICK}",
    ]
    assert all(_LABEL_PREFIX not in version for version in drive.versions)
    assert run.questions() == []


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes to a read-only directory")
def test_a_directory_that_cannot_be_written_is_logged_and_r5o_is_ticked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    run.plant_condition(DISPOSITION)
    run.lock_observations()

    drive = run.observations_drive()

    assert drive.answer == _NEXT_DONE
    assert any(line.startswith(_CANNOT_WRITE) for line in drive.log), drive.log
    # The file is as `HEAD` holds it, so the flipped ledger is all the commit holds.
    landed = _only(drive, _LOG)
    assert landed.files == (LEDGER,)
    assert run.marks(f"{landed.sha}^")["R5o"] == " "
    assert run.marks(landed.sha)["R5o"] == "x"
    assert drive.versions[-1] == PLANTED_OBSERVATIONS
    assert run.questions() == []


# --- No machine path ----------------------------------------------------------------------------


def test_no_committed_observation_holds_a_machine_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    title = f"Centre the button in {tmp_path / 'copy'}/src/a.py"
    run = ReviewObservationsRun(tmp_path, monkeypatch, Fix(1, title))
    sha = run.plant_condition(DISPOSITION)

    drive = run.observations_drive()

    assert drive.answer == _NEXT_DONE
    label = "# User-review fix round 2 — Centre the button in src/a.py."
    assert _layout(drive.versions[-1], label) == (
        [_SESSIONS],
        f"{label}\n\n{_disposition_entry(sha)}",
    )
    for version in drive.versions:
        assert [path for path in run.machine_paths() if path in version] == [], version
