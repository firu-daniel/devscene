"""The rule this file exists to enforce: `host/run_complete_run.py` → `run_run_complete_row` drives
the `task_run_complete` row to its exit and acts on it, with no agent session. A passing check ends
with the run summary and the `D` tick in one commit and the script's section narrated; a failing
check — an open entry or a recorded phase setting that differs from the live one — parks with `D`
open and no summary written; a summary that could not be written or committed is logged and `D` is
still ticked; an answered check park re-runs the check.

The graph is the real `cli/templates/scripts/flows/task_run_complete.graph.json`, read only. The run
copy, a git repository on `feat_x`, and the main checkout are planted under `tmp_path`. The main
checkout's commit wrapper is a fake that makes real git commits of the `run-summary` and
`ledger-flip` paths, ticking the ledger under `--flip`, and refuses each artifact kind a planted
`refuse` file lists; its `run-summary.sh` is a fake that writes the summary and prints its answer,
or exits 2 while a planted `fail-summary` file exists. Each drive binds a new `Observations`, as
the run driver does. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- The check, the write, the commit and the tick themselves: `tests/test_run_complete_step.py`.
- STOP, the kill switch, the budget, a pause and foreign answered pairs:
  `tests/test_statistics_run.py` and `tests/test_clarification_digest_run.py`, through the same
  `run_single_row`.
- Whether the engine runs the row, and where it hands off: the engine's own suites.
"""

import asyncio
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.run_complete_run import run_run_complete_row
from devscene_flow_host.host.run_control import BACKOFF_ENV
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from round_fixtures import commit, git

_GRAPH: Final = (
    Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows/task_run_complete.graph.json"
)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_SUMMARY_REL: Final = "harness-runs/run_summaries/feat_x.md"
_SUMMARY: Final = "# Run summary — feat_x\n\n- Outcome: ready\n"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_LEDGER: Final = """# Flow progress — feat_x   (engine: task)

## Run mode
- phases: parity=false, qa=false, docs={docs}
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Implementation
- [x] G.      Run gates passed
- [{ds}] Ds.     Branch statistics resolved
- [x] Do.     Improvement observations resolved
- [x] Dc.     Clarification digest resolved
- [{d}] D.      Run complete
"""
_OPEN_LEDGER: Final = _LEDGER.format(docs="false", ds="x", d=" ")
_DONE_LEDGER: Final = _LEDGER.format(docs="false", ds="x", d="x")
_DS_OPEN_LEDGER: Final = _LEDGER.format(docs="false", ds=" ", d=" ")
_PHASES_OFF: Final = {"parity": False, "qa": False, "docs": False}
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_TICK_SUBJECT: Final = "chore: Flow progress D for feat_x"
_PARK_OPENING: Final = (
    "# The completion check found the run not complete at check\n\n"
    "Raised by: task_run_complete check (script-driven planning)\n"
)
_Q1: Final = "## Q1 — Re-run the completion check?"

_WRAPPER: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
repo="$2"
kind="$4"
if grep -qx -- "$kind" "$here/refuse" 2>/dev/null; then
  echo "error: refused"; exit 1
fi
g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
flip=""
previous=""
for word in "$@"; do
  if [ "$previous" = --flip ]; then flip="$word"; fi
  previous="$word"
done
ledger="harness-runs/flow_progress/feat_x_progress.md"
flipped=none
if [ -n "$flip" ]; then
  sed "s/^- \[ \] $flip\./- [x] $flip./" "$repo/$ledger" >"$repo/$ledger.fake"
  mv "$repo/$ledger.fake" "$repo/$ledger"
  flipped="$(grep -m 1 "^- \[x\] $flip\." "$repo/$ledger")"
fi
case "$kind" in
  run-summary)
    g add -- harness-runs/run_summaries/feat_x.md "$ledger"
    subject="chore: Add run summary for feat_x"; files=2 ;;
  ledger-flip)
    g add -- "$ledger"
    subject="chore: Flow progress D for feat_x"; files=1 ;;
  *) echo "error: unexpected kind $kind"; exit 2 ;;
esac
g commit -q -m "$subject" >/dev/null || { echo "error: commit failed"; exit 2; }
printf 'commit_sha: %s\n' "$(g rev-parse --short HEAD)"
printf 'subject: %s\n' "$subject"
printf 'files_committed: %s\n' "$files"
printf 'plan_flipped: none\n'
printf 'ledger_flipped: %s\n' "$flipped"
printf 'pushed: yes\n'
"""

_SUMMARY_SCRIPT: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
if [ -f "$here/fail-summary" ]; then
  echo "run-summary: boom" >&2; exit 2
fi
mkdir -p harness-runs/run_summaries
printf '# Run summary — feat_x\n\n- Outcome: ready\n' >"harness-runs/run_summaries/$2.md"
printf 'written: harness-runs/run_summaries/%s.md\n## Task run\n- rows: 3\n' "$2"
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv(BACKOFF_ENV, "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _Row:
    def __init__(
        self, tmp_path: Path, *, ledger: str = _OPEN_LEDGER, phases: object = _PHASES_OFF
    ) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.home = tmp_path / "home"
        _write(
            self.main / "devscene.config.json",
            json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"}),
        )
        planted = _write(
            self.worktree / "devscene.config.json",
            json.dumps(
                {
                    "defaultBranch": "main",
                    "stateDir": _STATE,
                    "scriptsDir": "tools",
                    "phases": phases,
                }
            ),
        )
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        _write(self.worktree / _LEDGER_REL, ledger)
        self._wrapper = _write(self.main / "tools" / "commit-on-branch.sh", _WRAPPER)
        self._wrapper.chmod(0o755)
        _write(self.main / "tools" / "run-summary.sh", _SUMMARY_SCRIPT).chmod(0o755)
        self.lines: list[str] = []

    def refuse(self, *kinds: str) -> None:
        _write(self.main / "tools" / "refuse", "".join(f"{kind}\n" for kind in kinds))

    def fail_summary(self) -> None:
        _write(self.main / "tools" / "fail-summary", "")

    def drive(self) -> RowOutcome:
        self.lines = []
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.worktree,
                main_repo=self.main,
                state_dir=_STATE,
                branch=_BRANCH,
                wrapper=self._wrapper,
                record=self._tmp_path / "logs" / "observations.json",
                home=str(self.home),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
            )
        )
        observations.start()
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=observations,
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": "", "HOME": str(self.home)},
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_run_complete_row(request))

    def subjects(self) -> list[str]:
        return git(self.worktree, "log", "--format=%s").splitlines()

    def at_head(self, relative: str) -> str:
        return git(self.worktree, "show", f"HEAD:{relative}")

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def summary_exists(self) -> bool:
        return (self.worktree / _SUMMARY_REL).exists()

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))

    def question(self) -> str:
        return (self.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")


# --- the check ----------------------------------------------------------------------------------


def test_a_passing_check_commits_the_summary_with_d_ticked(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.subjects() == [_SUMMARY_SUBJECT, "chore: Plant"]
    assert row.at_head(_SUMMARY_REL) == _SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
    assert "## Task run" in row.lines
    assert "- rows: 3" in row.lines
    assert row.questions() == []
    assert list((tmp_path / "logs").rglob("*.stream.jsonl")) == []


def test_an_open_ds_parks_with_d_open_and_no_summary(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_DS_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    assert row.ledger() == _DS_OPEN_LEDGER
    assert not row.summary_exists()
    assert row.subjects() == ["chore: Plant"]
    assert row.questions() == ["question_1.md"]
    question = row.question()
    assert question.startswith(_PARK_OPENING)
    assert "\n- Ds — Branch statistics resolved\n" in question
    assert _Q1 in question
    assert "D: the run is not complete: Ds" in row.lines


def test_a_recorded_docs_off_with_live_docs_on_parks_naming_both(tmp_path: Path) -> None:
    row = _Row(tmp_path, phases={"parity": False, "qa": False, "docs": True})
    assert row.drive() == RowOutcome("park", ())
    assert row.ledger() == _OPEN_LEDGER
    assert not row.summary_exists()
    assert row.subjects() == ["chore: Plant"]
    question = row.question()
    assert question.startswith(_PARK_OPENING)
    assert "\n- phases.docs: recorded false, live true — gates Dd\n" in question


# --- best-effort failures and the resume --------------------------------------------------------


def test_a_failed_summary_script_still_ticks_d(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.fail_summary()
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.subjects() == [_TICK_SUBJECT, "chore: Plant"]
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
    assert not row.summary_exists()
    assert (
        "D: the run summary was not written: run-summary.sh write exited 2: run-summary: boom"
    ) in row.lines
    assert row.questions() == []


def test_a_refused_summary_commit_still_ticks_d(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.refuse("run-summary")
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.subjects() == [_TICK_SUBJECT, "chore: Plant"]
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
    assert (
        "D: the run summary was not committed: "
        "commit-on-branch.sh --artifact run-summary exited 1: refused"
    ) in row.lines
    assert row.questions() == []


def test_an_answered_check_park_re_runs_the_check(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_DS_OPEN_LEDGER)
    assert row.drive() == RowOutcome("park", ())
    _write(row.worktree / _LEDGER_REL, _OPEN_LEDGER)
    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.subjects() == [_SUMMARY_SUBJECT, "chore: Plant"]
    assert row.at_head(_SUMMARY_REL) == _SUMMARY
    assert row.at_head(_LEDGER_REL) == _DONE_LEDGER
