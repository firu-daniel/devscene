"""The rule this file exists to enforce: after the gates pass, one drive of `host/engine_run.py` →
`run_engine` writes the branch statistics, commits them with `Ds` ticked and hands off `done`,
and no writer or commit failure keeps it from that hand-off. With `Dd` open, which no row of this
table owns, the drive fails and writes no statistics. A writer that returns `not_written`,
fails its schema on every attempt, or writes no file, and a refused statistics commit, each leave
their cause in the log and `Ds` ticked in a commit of its own, with no question asked. A drive that
died after the statistics commit, or halted between the writer and the commit, resumes with no
second writer session and no second statistics commit, and a ticked `Ds` with no saved walk runs no
row.

The table is `(RUN_GATES_PHASE, STATISTICS_PHASE)` over the real `task_run_gates` and
`task_branch_statistics` graphs and the real `plugin/`, all read only. The worktree is a `git init`
repository under `tmp_path`; the main checkout carries `fake_launcher`'s launcher, a push stub and a
commit wrapper stub that commits for real: the statistics file with the ledger's `--flip` tick, or
the ledger alone, exit `3` when neither changed, and exit `1` for the statistics while a planted
`refuse` file stands. Both stubs log their calls to one `calls.log`. `EngineRequest` takes no
process-table reader; every round here passes at once, and the driver reads the table only to end a
round, so the host's `ps` is never run. The writer is `fake_planning_agent.py`, and its sessions
are counted from that agent's own call log. Every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- A real launcher round: the launcher is the fake; a real round is recorded by hand from a run.
- A real model session: what the writer puts in the file is its own contract's.
- The rows that tick `Dd`, `Do`, `Dc` and `D`: this table does not hold them, so each is planted
  resolved, or for `Dd` ticked by a planted commit.
"""

import asyncio
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

import fake_launcher
import fake_planning_agent
from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import RUN_GATES_PHASE, STATISTICS_PHASE, table_graph_files
from drive_scripts import run_digest
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_TABLE: Final = (RUN_GATES_PHASE, STATISTICS_PHASE)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_FILE: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_G_SUBJECT: Final = "chore: Flow progress G for feat_x"
_STATISTICS_SUBJECT: Final = "chore: Add branch statistics for feat_x"
_DS_SUBJECT: Final = "chore: Flow progress Ds for feat_x"
_PLANTED: Final = "plant the run copy"
_STATISTICS_CALL: Final = "commit --artifact statistics --flip Ds --push"
_TICK_CALL: Final = "commit --artifact ledger-flip --entry Ds --push"

_WRITTEN: Final[Mapping[str, object]] = {
    "outcome": "written",
    "statistics_file": _FILE,
    "story_points_total": 10,
    "issue_cost_total": 0,
    "story_plan_tasks": 1,
    "user_review_issues": 0,
    "success_rate": "n/a",
    "status": "pre-user-review",
}
_WRITES: Final[Mapping[str, str]] = {_FILE: "# Statistics\n"}
_WRITTEN_ENTRY: Final[Mapping[str, object]] = {"return": _WRITTEN, "writes": _WRITES}

_GATES_LINES: Final = [
    "[gates-drive] G: round 1 runs its gates",
    "[gates-drive] [G · gates · round 1] → run-test-suite.sh",
    "[gates-drive] [G · gates · round 1] pass",
    f"[gates-drive] G: ledger entry G ticked: {_SHA} {_G_SUBJECT}",
]
_GATES_RESOLVED: Final = "[run-drive] phase task_run_gates: resolved"
_HEARTBEAT: Final = "[stats-drive] [D · statistics · iter 0] → statistics-plan-writer"
_COMMITTED: Final = f"[stats-drive] D: branch statistics committed: {_SHA} {_STATISTICS_SUBJECT}"
_TICKED: Final = f"[stats-drive] D: ledger entry Ds ticked: {_SHA} {_DS_SUBJECT}"
_HANDS_OFF_DONE: Final = [
    _GATES_RESOLVED,
    "[run-drive] phase task_branch_statistics: resolved",
    "[run-drive] hand-off: next done",
]
_SCHEMA_LINE: Final = (
    "[stats-drive] D: the statistics writer failed: the return fails its schema: (root): "
    "{'outcome': 'written'} is not valid under any of the given schemas"
)

# Called as `--repo <worktree> --artifact <kind> [--flip <id> | --entry <id>] [--push]`.
_WRAPPER: Final = (
    "#!/usr/bin/env bash\n"
    'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
    'printf \'commit %s\\n\' "${*:3}" >>"$here/calls.log"\n'
    'cd "$2" || exit 1\n'
    'kind="$4"\n'
    "pushed=no\n"
    'for word in "$@"; do if [ "$word" = --push ]; then pushed=yes; fi; done\n'
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    "flipped=none\n"
    'case "$kind" in\n'
    "  statistics)\n"
    '    if [ -f "$here/refuse" ]; then echo "error: the branch moved"; exit 1; fi\n'
    f"    subject='{_STATISTICS_SUBJECT}'\n"
    f'    sed "s/^- \\[ \\] $6\\./- [x] $6./" {_LEDGER_REL} >"$here/ticked.md"\n'
    f'    cat "$here/ticked.md" >{_LEDGER_REL}\n'
    f'    flipped="$(grep "^- \\[x\\] $6\\." {_LEDGER_REL})"\n'
    f"    g add -- {_FILE} {_LEDGER_REL}\n"
    "    ;;\n"
    "  ledger-flip)\n"
    '    subject="chore: Flow progress $6 for feat_x"\n'
    f"    g add -- {_LEDGER_REL}\n"
    "    ;;\n"
    '  *) echo "error: unexpected artifact $kind"; exit 1 ;;\n'
    "esac\n"
    "if g diff --cached --quiet; then\n"
    "  echo 'error: nothing to commit'\n"
    "  exit 3\n"
    "fi\n"
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$subject" >&2 || exit 1\n'
    f'printf \'commit_sha: {_SHA}\\nsubject: %s\\nfiles_committed: %s\\n\' "$subject" "$files"\n'
    'printf \'plan_flipped: none\\nledger_flipped: %s\\npushed: %s\\n\' "$flipped" "$pushed"\n'
)
_PUSH: Final = (
    "#!/usr/bin/env bash\n"
    'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
    "printf 'push\\n' >>\"$here/calls.log\"\n"
)


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _ledger(*, g: str, dd: str, ds: str) -> str:
    return (
        "# Flow progress\n\n## Run mode\n- skipped: none\n"
        f"- graph-hash: {run_digest(_FLOWS, ('task_run_gates', 'task_branch_statistics'))}\n\n"
        "## Phases\n"
        "- [x] C.      Code review\n"
        f"- [{g}] G.      Run gates passed\n"
        f"- [{dd}] Dd.     Docs phase resolved\n"
        f"- [{ds}] Ds.     Branch statistics resolved\n"
        "- [x] Do.     Improvement observations resolved\n"
        "- [x] Dc.     Clarification digest resolved\n"
        "- [x] D.      Run complete\n"
    )


class _Run:
    """One planted run whose gates pass on the launcher's one round; `returns` is the writer's
    script, one entry per session."""

    def __init__(
        self,
        tmp_path: Path,
        returns: Sequence[Mapping[str, object]] = (),
        *,
        docs: bool = False,
        g: str = " ",
        dd: str = "-",
        ds: str = " ",
    ) -> None:
        self._tmp_path = tmp_path
        self.worktree = tmp_path / "copy"
        config = _write(
            self.worktree / "devscene.config.json",
            json.dumps(
                {
                    "defaultBranch": "main",
                    "stateDir": _STATE,
                    "scriptsDir": "scripts",
                    "layers": [{"name": "cli", "path": "cli", "conventions": "c.md"}],
                    "phases": {"docs": docs},
                }
            ),
        )
        ledger = _write(self.worktree / _LEDGER_REL, _ledger(g=g, dd=dd, ds=ds))
        git(self.worktree, "init", "-q", "-b", _BRANCH)
        commit(self.worktree, [config, ledger], _PLANTED)
        main = tmp_path / "main"
        self._launches = fake_launcher.plant_launcher(
            main, self.worktree, _STATE, _BRANCH, [fake_launcher.pending("pass")]
        )
        self.main = main
        self._scripts = main / fake_launcher.SCRIPTS_DIR
        for name, text in (("commit-on-branch.sh", _WRAPPER), ("push-branch.sh", _PUSH)):
            _write(self._scripts / name, text).chmod(0o755)
        (tmp_path / "scratch").mkdir()
        self._agent_log = tmp_path / "agent-calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {
                "calls_log": str(self._agent_log),
                "returns": {"statistics-plan-writer": [dict(entry) for entry in returns]},
            },
        )
        self.lines: list[str] = []

    def drive(self, *, die_on: str | None = None) -> EngineOutcome:
        """`self.lines` holds this drive's lines; the narrator raises on one opening `die_on`."""
        self.lines = []

        def narrator(prefix: str) -> "_Narrator":
            return _Narrator(self.lines, prefix, die_on)

        request = EngineRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            plugin_dir=_PLUGIN_DIR,
            log_path=self._tmp_path / "logs" / "engine.log",
            formatter="true",
            plugin_dir_added=False,
            command=self._command,
            shared_args=(),
            environ={**os.environ, "PD_GATE_POLL_SECS": "0", "HARNESS_JOB_DEADLINE_EPOCH": ""},
            venv=None,
            scratch=self._tmp_path / "scratch",
            observations=Observations(),
            engine="task",
            table=_TABLE,
            setup=(),
            graphs={
                phase.flow: load_graph_file(_FLOWS / f"{phase.flow}.graph.json") for phase in _TABLE
            },
            graph_files=table_graph_files(_FLOWS, _TABLE),
            narrator=narrator,
        )
        return asyncio.run(run_engine(request))

    def refuse_statistics(self) -> None:
        _write(self._scripts / "refuse", "")

    def sessions(self) -> list[object]:
        """The agent of every session the fake CLI was started for, over every drive."""
        return [call["agent"] for call in fake_planning_agent.read_calls(self._agent_log)]

    def launches(self) -> int:
        return len(self._launches.read_text(encoding="utf-8").splitlines())

    def calls(self) -> list[str]:
        log = self._scripts / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    def subjects(self) -> list[str]:
        """Newest first."""
        return git(self.worktree, "log", "--format=%s").splitlines()

    def committed_files(self, revision: str) -> list[str]:
        return git(self.worktree, "show", "--format=", "--name-only", revision).splitlines()

    def every_committed_file(self) -> set[str]:
        return set(git(self.worktree, "log", "--format=", "--name-only").split())

    def committed_ledger(self) -> str:
        return git(self.worktree, "show", f"HEAD:{_LEDGER_REL}")

    def questions(self) -> list[str]:
        directory = self.worktree / _STATE / "clarifications"
        return sorted(path.name for path in directory.rglob("question_*.md"))


class _Narrator:
    def __init__(self, lines: list[str], prefix: str, die_on: str | None) -> None:
        self._lines = lines
        self._prefix = prefix
        self._die_on = die_on

    def __call__(self, line: str) -> None:
        self._lines.append(self._prefix + line)
        if self._die_on is not None and line.startswith(self._die_on):
            raise RuntimeError("the drive died")


# --- the promised drives ------------------------------------------------------------------------


def test_with_docs_off_one_drive_passes_the_gates_commits_the_statistics_and_hands_off(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, [_WRITTEN_ENTRY])
    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.launches() == 1
    assert run.calls() == ["commit --artifact ledger-flip --entry G", "push", _STATISTICS_CALL]
    assert run.subjects() == [_STATISTICS_SUBJECT, _G_SUBJECT, _PLANTED]
    assert run.committed_files("HEAD") == [_FILE, _LEDGER_REL]
    assert git(run.worktree, "show", f"HEAD:{_FILE}") == "# Statistics\n"
    assert run.committed_ledger() == _ledger(g="x", dd="-", ds="x")
    assert run.questions() == []
    assert run.lines == [
        *_GATES_LINES,
        _GATES_RESOLVED,
        _HEARTBEAT,
        _COMMITTED,
        *_HANDS_OFF_DONE,
    ]


def test_with_dd_open_the_drive_fails_and_the_next_writes_the_statistics_once_it_is_ticked(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, [_WRITTEN_ENTRY], docs=True, dd=" ")
    with pytest.raises(ValueError) as caught:
        run.drive()
    assert str(caught.value) == "ledger entry 'Dd' is open, and no row of the 'task' engine runs it"
    assert run.sessions() == []
    assert not (run.worktree / _FILE).exists()
    assert run.subjects() == [_G_SUBJECT, _PLANTED]
    assert run.lines == [*_GATES_LINES, _GATES_RESOLVED]

    ticked = _write(run.worktree / _LEDGER_REL, _ledger(g="x", dd="x", ds=" "))
    commit(run.worktree, [ticked], "tick Dd")
    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.launches() == 1
    assert run.subjects() == [_STATISTICS_SUBJECT, "tick Dd", _G_SUBJECT, _PLANTED]
    assert run.committed_files("HEAD") == [_FILE, _LEDGER_REL]
    assert run.committed_ledger() == _ledger(g="x", dd="x", ds="x")
    assert run.lines == [_GATES_RESOLVED, _HEARTBEAT, _COMMITTED, *_HANDS_OFF_DONE]


# --- the failing writer -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("returns", "refused", "sessions", "step_lines", "step_calls"),
    [
        pytest.param(
            [{"return": {"outcome": "not_written", "cause": "no story index"}}],
            False,
            1,
            [_HEARTBEAT, "[stats-drive] D: no branch statistics: no story index"],
            [_TICK_CALL],
            id="not-written",
        ),
        # The file is on disk, so only the failed return keeps it out of a commit.
        pytest.param(
            [{"return": {"outcome": "written"}, "writes": _WRITES}] * 3,
            False,
            3,
            [_HEARTBEAT, _SCHEMA_LINE] * 3,
            [_TICK_CALL],
            id="schema-failure",
        ),
        pytest.param(
            [{"return": _WRITTEN}],
            False,
            1,
            [
                _HEARTBEAT,
                "[stats-drive] D: the branch statistics were not committed: the writer returned "
                "written and wrote no harness-runs/branch_statistics/feat_x/statistics.md",
            ],
            [_TICK_CALL],
            id="no-file",
        ),
        pytest.param(
            [_WRITTEN_ENTRY],
            True,
            1,
            [
                _HEARTBEAT,
                "[stats-drive] D: the branch statistics were not committed: "
                "commit-on-branch.sh --artifact statistics exited 1: the branch moved",
            ],
            [_STATISTICS_CALL, _TICK_CALL],
            id="commit-refused",
        ),
    ],
)
def test_a_failure_is_logged_and_ds_is_ticked_alone(
    tmp_path: Path,
    returns: list[Mapping[str, object]],
    refused: bool,
    sessions: int,
    step_lines: list[str],
    step_calls: list[str],
) -> None:
    run = _Run(tmp_path, returns)
    if refused:
        run.refuse_statistics()
    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert run.sessions() == ["statistics-plan-writer"] * sessions
    assert run.lines == [
        *_GATES_LINES,
        _GATES_RESOLVED,
        *step_lines,
        _TICKED,
        *_HANDS_OFF_DONE,
    ]
    assert run.calls()[2:] == step_calls
    assert run.subjects() == [_DS_SUBJECT, _G_SUBJECT, _PLANTED]
    assert run.committed_files("HEAD") == [_LEDGER_REL]
    assert run.every_committed_file() == {"devscene.config.json", _LEDGER_REL}
    assert run.committed_ledger() == _ledger(g="x", dd="-", ds="x")
    assert run.questions() == []


# --- the resumes --------------------------------------------------------------------------------


def test_a_drive_that_died_after_the_statistics_commit_resumes_to_done_without_repeating_it(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, [_WRITTEN_ENTRY, _WRITTEN_ENTRY])
    with pytest.raises(RuntimeError, match="^the drive died$"):
        run.drive(die_on="D: branch statistics committed:")
    assert run.lines[-1] == _COMMITTED
    landed = [_STATISTICS_SUBJECT, _G_SUBJECT, _PLANTED]
    assert run.subjects() == landed

    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.subjects() == landed
    assert run.committed_ledger() == _ledger(g="x", dd="-", ds="x")
    assert run.questions() == []
    # The wrapper found nothing to commit, so it reported no sha and no subject.
    assert run.lines == [
        _GATES_RESOLVED,
        "[stats-drive] D: branch statistics committed: not reported",
        *_HANDS_OFF_DONE,
    ]


def test_ds_ticked_with_no_saved_walk_runs_no_row_and_hands_off_done(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_WRITTEN_ENTRY], g="x", ds="x")
    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert run.sessions() == []
    assert run.launches() == 0
    assert run.calls() == []
    assert run.subjects() == [_PLANTED]
    assert run.lines == _HANDS_OFF_DONE


def test_a_drive_stopped_after_the_writer_returned_commits_on_the_next_drive(
    tmp_path: Path,
) -> None:
    stopping = {"return": _WRITTEN, "writes": {**_WRITES, "harness-runs/STOP": ""}}
    run = _Run(tmp_path, [stopping, _WRITTEN_ENTRY])
    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("stop", None)
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.subjects() == [_G_SUBJECT, _PLANTED]
    assert run.committed_ledger() == _ledger(g="x", dd="-", ds=" ")

    (run.worktree / _STATE / "STOP").unlink()
    outcome = run.drive()
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.subjects() == [_STATISTICS_SUBJECT, _G_SUBJECT, _PLANTED]
    assert run.committed_files("HEAD") == [_FILE, _LEDGER_REL]
    assert run.committed_ledger() == _ledger(g="x", dd="-", ds="x")
    assert run.lines == [_GATES_RESOLVED, _COMMITTED, *_HANDS_OFF_DONE]
