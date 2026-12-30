"""The rule this file exists to enforce: `host/review_complete_run.py` → `run_review_complete_row`
runs a user-review round's completion row over the real graph in one call. A passing drive makes one
`run-summary --flip R5` commit and hands off; a failed check parks once, naming `R5` as staying
open, with no section written, and its answer re-runs the check; a refused tick parks and its answer
re-runs the tick alone; an unanswered park runs nothing. A saved `Call` at `write`, `commit` or
`tick` with `R5` open in `HEAD` starts again at `check`, narrating `RERUN_LINE`, and commits one
section whether or not the uncommitted file is still on disk; with `R5` resolved in `HEAD` nothing
is written. A question a session left at `commit`, once answered, starts again at `check` too while
the summary on disk is as `HEAD` has it, and goes on at `commit` with an uncommitted one. A saved
park with no open question and no answered pair at the top level starts again at
`check`, narrating `RECHECK_LINE`. STOP before `check` names the user-review engine's command, and
`check` is exempt from the deadline only in a drive no row ran in before it.

The graph is the real `cli/templates/scripts/flows/user_review_run_complete.graph.json`, read only.
The worktree, a git repository whose `HEAD` holds the planted ledger, and the main checkout are
planted under `tmp_path`. The commit wrapper is `drive_scripts.return_block` followed by a real git
commit of the kind's files, behind a refusal of each artifact kind a planted `refuse` file lists and
an exit `3` that logs its own calls when nothing is left to commit. `run-summary.sh` is a fake that
logs its arguments, adds the round's section only where the file lacks it, and exits `2` while a
planted `fail-summary` file exists. Every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- The phase-table row and the row's resolved check: `tests/test_phases.py` and
  `tests/test_engine_run.py`.
- Whole drives and their interruptions: the drive suites.
- The check, the section's put-back, the commit and the tick themselves:
  `tests/test_run_complete_step.py`.
"""

import asyncio
import json
import os
import shlex
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Interrupt, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_complete_run import run_review_complete_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from drive_scripts import drive_record, return_block
from round_fixtures import commit, git

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_run_complete.graph.json"
)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_SUMMARY_REL: Final = "harness-runs/run_summaries/feat_x.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_LEDGER: Final = """# Flow progress — feat_x   (engine: user_review, round 1)

## Run mode
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Fixing
- [x] RG. Run gates passed
- [{r5s}] R5s. Post-user-review statistics resolved
- [x] R5o. Improvement observations resolved
- [x] R5c. Clarification digest resolved
- [{r5}] R5. Round complete
"""
_OPEN_LEDGER: Final = _LEDGER.format(r5s="x", r5=" ")
_DONE_LEDGER: Final = _LEDGER.format(r5s="x", r5="x")
_R5S_OPEN_LEDGER: Final = _LEDGER.format(r5s=" ", r5=" ")
_TASK_SUMMARY: Final = "# Run summary — feat_x\n\n## Task run\n- rows: 3\n"
_ROUND_SUMMARY: Final = f"{_TASK_SUMMARY}\n## User review 1\n- rows: 2\n"
_COMMIT: Final = "commit-on-branch.sh --artifact run-summary --flip R5 --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry R5 --push"
_WRITE_ROUND: Final = "write-round feat_x"
_RERUN: Final = (
    "D: the drive stopped before the round's section was committed; running the step again"
)
_RECHECK: Final = "D: the parked question is no longer open; running the step again"
_STILL_PARKED: Final = "PARKED: feat_x — the park at check is still unanswered; no node ran"
_STOP_LINE: Final = (
    "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
    "/devscene:branch-start-user-review-fix-autonomous to continue."
)

_SUMMARY_SCRIPT: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
printf '%s\n' "$*" >>@LOG@
if [ -f "$here/fail-summary" ]; then
  echo "run-summary: boom" >&2; exit 2
fi
file="harness-runs/run_summaries/$2.md"
if grep -qx '## User review 1' "$file"; then
  printf 'unchanged: %s\n' "$file"
else
  printf '\n## User review 1\n- rows: 2\n' >>"$file"
  printf 'written: %s\n' "$file"
fi
printf '## User review 1\n- rows: 2\n'
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _lines_of(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


class _Row:
    def __init__(
        self, tmp_path: Path, *, ledger: str = _OPEN_LEDGER, summary: str = _TASK_SUMMARY
    ) -> None:
        """`ledger` and `summary` are what `HEAD` and the worktree hold."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.record = tmp_path / "record"
        self.record.mkdir()
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE,
                "scriptsDir": "tools",
                "phases": {"parity": False, "qa": False, "docs": False},
            }
        )
        _write(self.main / "devscene.config.json", config)
        planted = _write(self.worktree / "devscene.config.json", config)
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        _write(self.worktree / _LEDGER_REL, ledger)
        _write(self.worktree / _SUMMARY_REL, summary)
        commit(
            self.worktree,
            [self.worktree / _LEDGER_REL, self.worktree / _SUMMARY_REL],
            "chore: Plant records",
        )
        self._nothing_log = self.record / "nothing.log"
        self._summary_log = self.record / "summary.log"
        wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if grep -qx -- "$4" "$(dirname "$0")/refuse" 2>/dev/null; then\n'
            '  echo "error: refused"; exit 1\n'
            "fi\n"
            f"files=({_LEDGER_REL})\n"
            f'if [ "$4" = run-summary ]; then files+=({_SUMMARY_REL}); fi\n'
            f"if grep -q '^- \\[x\\] R5\\.' \"$2/{_LEDGER_REL}\" &&\n"
            '  [ -z "$(git -C "$2" status --porcelain -- "${files[@]}")" ]; then\n'
            "  printf '%s\\n' \"commit-on-branch.sh ${*:3}\" >>"
            f"{shlex.quote(str(self._nothing_log))}\n"
            '  echo "error: nothing to commit"; exit 3\n'
            "fi\n" + return_block(_LEDGER_REL, self.record) + 'git -C "$2" add -- "${files[@]}"\n'
            'git -C "$2" -c user.name=r -c user.email=r@r -c commit.gpgsign=false '
            'commit -q -m "chore: Fake $4" -- "${files[@]}" >/dev/null\n',
        )
        wrapper.chmod(0o755)
        script = _SUMMARY_SCRIPT.replace("@LOG@", shlex.quote(str(self._summary_log)))
        _write(self.main / "tools" / "run-summary.sh", script).chmod(0o755)
        self.lines: list[str] = []

    def refuse(self, *kinds: str) -> None:
        _write(self.main / "tools" / "refuse", "".join(f"{kind}\n" for kind in kinds))

    def fail_summary(self, failing: bool) -> None:
        flag = self.main / "tools" / "fail-summary"
        if failing:
            _write(flag, "")
        else:
            flag.unlink()

    def commit_ledger(self, text: str) -> None:
        commit(self.worktree, [_write(self.worktree / _LEDGER_REL, text)], "chore: Correct")

    def answer(self, index: int) -> None:
        _write(self.worktree / _CLARIFICATIONS / f"answer_{index}.md", "Fixed.\n")

    def archive(self, index: int) -> None:
        directory = self.worktree / _CLARIFICATIONS
        (directory / "answered").mkdir(exist_ok=True)
        for name in (f"question_{index}.md", f"answer_{index}.md"):
            (directory / name).rename(directory / "answered" / name)

    def drive(self, *, worked: bool = False, deadline: str = "") -> RowOutcome:
        self.lines = []
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={
                **os.environ,
                "HARNESS_JOB_DEADLINE_EPOCH": deadline,
                "HOME": str(self._tmp_path / "home"),
            },
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_review_complete_row(request, worked_in_this_drive=worked))

    def save_call(self, node: str) -> None:
        """Saves the walk at the call of `node`."""
        walker = open_walker(self.worktree, _BRANCH, load_graph_file(_GRAPH))
        walker.start("check")
        saved = walker.next("complete", "check")
        if node == "commit":
            saved = walker.next("written", "write")
        elif node == "tick":
            saved = walker.next("nothing", "write")
        assert isinstance(saved, Call)
        assert saved.node == node

    def save_answered_commit(self) -> None:
        """Saves the walk at a question of `commit`, `question_1`, which is answered."""
        self.save_call("commit")
        walker = open_walker(self.worktree, _BRANCH, load_graph_file(_GRAPH))
        assert isinstance(walker.next("error", "commit"), Interrupt)
        _write(
            self.worktree / _CLARIFICATIONS / "question_1.md",
            "# A call failed at commit (commit_run_summary)\n\n"
            "Raised by: user_review_run_complete commit (script-driven planning)\n",
        )
        self.answer(1)

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def nothing_calls(self) -> list[str]:
        return _lines_of(self._nothing_log)

    def summary_calls(self) -> list[str]:
        return _lines_of(self._summary_log)

    def at_head(self, relative: str) -> str:
        return git(self.worktree, "show", f"HEAD:{relative}")

    def summary(self) -> str:
        return (self.worktree / _SUMMARY_REL).read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))

    def question(self, index: int) -> str:
        path = self.worktree / _CLARIFICATIONS / f"question_{index}.md"
        return path.read_text(encoding="utf-8")


# --- one drive ----------------------------------------------------------------------------------


def test_a_passing_drive_commits_the_section_with_r5_ticked_once(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.commits() == [_COMMIT]
    assert row.summary_calls() == [_WRITE_ROUND]
    assert row.at_head(_SUMMARY_REL) == _ROUND_SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
    assert row.questions() == []
    assert _RERUN not in row.lines
    assert _RECHECK not in row.lines


def test_a_failed_check_parks_naming_r5_and_writes_no_section(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    assert row.questions() == ["question_1.md"]
    question = row.question(1)
    assert question.startswith(
        "# The completion check found the run not complete at check\n\n"
        "Raised by: user_review_run_complete check (script-driven planning)\n"
    )
    assert "\n- R5s — Post-user-review statistics resolved\n" in question
    assert "`R5` stays open" in question
    assert row.summary_calls() == []
    assert row.summary() == _TASK_SUMMARY
    assert row.commits() == []


def test_an_answered_check_with_the_cause_cleared_lands_the_section(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    row.commit_ledger(_OPEN_LEDGER)
    row.answer(1)
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.commits() == [_COMMIT]
    assert row.at_head(_SUMMARY_REL) == _ROUND_SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
    assert _RECHECK not in row.lines


def test_an_answered_check_with_the_cause_standing_parks_again(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    row.answer(1)
    assert row.drive() == RowOutcome("park", (1,))
    assert row.questions() == ["question_1.md", "question_2.md"]
    assert row.summary_calls() == []
    assert row.commits() == []


def test_a_refused_tick_parks_and_its_answer_re_runs_the_tick_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.fail_summary(True)
    row.refuse("ledger-flip")
    assert row.drive() == RowOutcome("park", ())
    assert row.questions() == ["question_1.md"]
    assert row.question(1).startswith(
        "# A call failed at tick (tick_run_complete)\n\n"
        "Raised by: user_review_run_complete tick (script-driven planning)\n"
    )
    assert row.commits() == []

    row.answer(1)
    row.refuse()
    # A drive that ran `write` again would now succeed and commit a section.
    row.fail_summary(False)
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.commits() == [_TICK]
    assert row.summary_calls() == [_WRITE_ROUND]
    assert row.at_head(_SUMMARY_REL) == _TASK_SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER


def test_an_unanswered_park_runs_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    row.commit_ledger(_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    assert row.lines == [_STILL_PARKED]
    assert row.questions() == ["question_1.md"]
    assert row.summary_calls() == []
    assert row.commits() == []


def test_stop_before_check_names_the_user_review_command(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(row.worktree / _STATE / "STOP", "")
    assert row.drive().kind == "stop"
    assert _STOP_LINE in row.lines
    assert row.summary_calls() == []
    assert row.commits() == []
    assert row.at_head(_LEDGER_REL) == _OPEN_LEDGER


def test_a_past_deadline_stops_check_only_in_a_drive_that_has_worked(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert row.drive(worked=True, deadline="1").kind == "budget"
    assert row.questions() == []
    assert row.drive(deadline="1") == RowOutcome("park", ())
    assert row.questions() == ["question_1.md"]


# --- the re-entry rules -------------------------------------------------------------------------


@pytest.mark.parametrize("node", ["write", "commit", "tick"])
@pytest.mark.parametrize("on_disk", [True, False], ids=["section_on_disk", "section_removed"])
def test_a_saved_call_with_r5_open_in_head_runs_the_step_again(
    tmp_path: Path, node: str, on_disk: bool
) -> None:
    row = _Row(tmp_path)
    if on_disk:
        _write(row.worktree / _SUMMARY_REL, _ROUND_SUMMARY)
    row.save_call(node)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.lines[0] == _RERUN
    assert row.lines.count(_RERUN) == 1
    assert row.commits() == [_COMMIT]
    assert row.at_head(_SUMMARY_REL) == _ROUND_SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER


def test_a_saved_call_runs_the_check_again_before_it_writes(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    row.save_call("tick")
    assert row.drive() == RowOutcome("park", ())
    assert row.lines[0] == _RERUN
    assert row.summary_calls() == []
    assert row.commits() == []


def test_a_saved_commit_with_r5_resolved_in_head_writes_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_DONE_LEDGER, summary=_ROUND_SUMMARY)
    row.save_call("commit")
    assert row.drive() == RowOutcome("handed_off", ())
    assert _RERUN not in row.lines
    assert _RECHECK not in row.lines
    assert row.nothing_calls() == [_COMMIT]
    assert row.summary_calls() == []
    assert row.commits() == []


@pytest.mark.parametrize("on_disk", [False, True], ids=["as_in_head", "uncommitted_section"])
def test_an_answered_commit_runs_the_step_again_only_with_the_summary_as_head_has_it(
    tmp_path: Path, on_disk: bool
) -> None:
    row = _Row(tmp_path)
    if on_disk:
        _write(row.worktree / _SUMMARY_REL, _ROUND_SUMMARY)
    row.save_answered_commit()
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.lines.count(_RERUN) == (0 if on_disk else 1)
    assert row.summary_calls() == ([] if on_disk else [_WRITE_ROUND])
    assert row.commits() == [_COMMIT]
    assert row.at_head(_SUMMARY_REL) == _ROUND_SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER


def test_a_check_park_whose_pair_is_archived_runs_the_step_again(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    row.commit_ledger(_OPEN_LEDGER)
    row.answer(1)
    row.archive(1)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.lines[0] == _RECHECK
    assert row.lines.count(_RECHECK) == 1
    assert row.commits() == [_COMMIT]
    assert row.at_head(_SUMMARY_REL) == _ROUND_SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
