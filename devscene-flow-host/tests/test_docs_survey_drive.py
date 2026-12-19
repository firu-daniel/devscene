"""The rule this file exists to enforce: after the gates pass, one drive of `host/engine_run.py` →
`run_engine` surveys the branch for documentation, commits the target list once and either hands off
at `Dd` with it open, when there is something to write, or ticks `Dd` and goes on to the branch
statistics. A branch that changed only listed paths is never surveyed. A survey that is refused on
every attempt and a refused list commit each leave their cause in the log and `Dd` ticked in a
commit of its own, with no question asked. A drive that ended before the list was committed is
resumed to one committed section: with no second survey while the list is on disk, with one when it
is gone. A docs phase that is off starts no survey and never ticks an open `Dd`.

The table is `(RUN_GATES_PHASE, DOCS_SURVEY_PHASE, STATISTICS_PHASE)` over the real graphs and the
real `plugin/`, all read only. The worktree is a `git init` repository under `tmp_path`, its run
branch cut from a local `main`; the main checkout carries `fake_launcher`'s launcher, a push stub
and a commit wrapper stub that commits for real: the target list or the statistics file, with the
ledger's `--flip` tick when asked for, or the ledger alone, and exit `3` when nothing changed. While
a planted `refuse` file stands it stages the target list and exits `1`. Both stubs log their calls
to one `calls.log`. The agents are `fake_planning_agent.py`'s, their sessions counted from its own
call log. Every expected value is a literal written from the task plan's rules, never taken from the
output of the code under test; the surveyed commit id alone is read from git.

Deliberately not covered:
- A real launcher round, a real model session and the real commit wrapper: each has its own suite or
  is recorded by hand from a run.
- Writing the documents once the drive hands off at `Dd`: the engine session's.
- Each answer the check, the dispatch and the commit can give: `tests/test_docs_survey_step.py` and
  `tests/test_docs_survey_dispatch.py`.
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
from devscene_flow_host.host.phases import (
    DOCS_SURVEY_PHASE,
    RUN_GATES_PHASE,
    STATISTICS_PHASE,
    table_graph_files,
)
from drive_scripts import run_digest
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_TABLE: Final = (RUN_GATES_PHASE, DOCS_SURVEY_PHASE, STATISTICS_PHASE)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_LIST: Final = "harness-runs/docs_catalog/feat_x_doc_targets.md"
_STATISTICS: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_SURVEY_WALK: Final = "harness-runs/.flow_walker_state/task_docs_survey/feat_x.json"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"

_G_SUBJECT: Final = "chore: Flow progress G for feat_x"
_LIST_SUBJECT: Final = "chore: Record docs targets for feat_x"
_DD_SUBJECT: Final = "chore: Flow progress Dd for feat_x"
_STATISTICS_SUBJECT: Final = "chore: Add branch statistics for feat_x"
_PLANTED: Final = ["plant the run branch", "plant the base"]
_LIST_CALL: Final = "commit --artifact docs-targets --push"
_LIST_FLIP_CALL: Final = "commit --artifact docs-targets --flip Dd --push"
_TICK_CALL: Final = "commit --artifact ledger-flip --entry Dd --push"
_STATISTICS_CALL: Final = "commit --artifact statistics --flip Ds --push"

_PRODUCT: Final = ("src/a.py",)
_LISTED: Final = ("docs/old.md", "scripts/run.sh", "src/a.test.ts", "uv.lock")


def _target(slug: str, action: str, path: str, reason: str, hints: str) -> dict[str, object]:
    return {
        "slug": slug,
        "action": action,
        "output_path": path,
        "reason": reason,
        "entry_hints": hints,
    }


_TARGETS: Final[Mapping[str, object]] = {
    "outcome": "targets",
    "targets": [
        _target("guide", "new", "docs/guide.md", "a new command", "src/a.py"),
        _target("setup", "update", "docs/setup.md", "a flag was renamed", ""),
    ],
}
_TARGETS_ENTRY: Final[Mapping[str, object]] = {"return": _TARGETS}
_STOPPING_ENTRY: Final[Mapping[str, object]] = {
    "return": _TARGETS,
    "writes": {"harness-runs/STOP": ""},
}
_NONE_ENTRY: Final[Mapping[str, object]] = {
    "return": {"outcome": "targets_none", "reason": "only names changed"}
}
_OUTSIDE_ENTRY: Final[Mapping[str, object]] = {
    "return": {
        "outcome": "targets",
        "targets": [_target("guide", "new", "src/guide.md", "a new command", "")],
    }
}
_STATISTICS_ENTRY: Final[Mapping[str, object]] = {
    "return": {
        "outcome": "written",
        "statistics_file": _STATISTICS,
        "story_points_total": 10,
        "issue_cost_total": 0,
        "story_plan_tasks": 1,
        "user_review_issues": 0,
        "success_rate": "n/a",
        "status": "pre-user-review",
    },
    "writes": {_STATISTICS: "# Statistics\n"},
}

_GATES_LINES: Final = [
    "[gates-drive] G: round 1 runs its gates",
    "[gates-drive] [G · gates · round 1] → run-test-suite.sh",
    "[gates-drive] [G · gates · round 1] pass",
    f"[gates-drive] G: ledger entry G ticked: {_SHA} {_G_SUBJECT}",
]
_GATES_RESOLVED: Final = "[run-drive] phase task_run_gates: resolved"
_DOCS_RESOLVED: Final = "[run-drive] phase task_docs_survey: resolved"
_HEARTBEAT: Final = "[docs-drive] [D · docs survey · iter 0] → docs-writer"
_LIST_COMMITTED: Final = f"[docs-drive] D: docs target list committed: {_SHA} {_LIST_SUBJECT}"
_DD_TICKED: Final = f"[docs-drive] D: ledger entry Dd ticked: {_SHA} {_DD_SUBJECT}"
_HANDS_OFF_DD: Final = "[run-drive] hand-off: next Dd"
_STATISTICS_LINES: Final = [
    _GATES_RESOLVED,
    _DOCS_RESOLVED,
    "[stats-drive] [D · statistics · iter 0] → statistics-plan-writer",
    f"[stats-drive] D: branch statistics committed: {_SHA} {_STATISTICS_SUBJECT}",
    _GATES_RESOLVED,
    _DOCS_RESOLVED,
    "[run-drive] phase task_branch_statistics: resolved",
    "[run-drive] hand-off: next Do",
]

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
    'case "$kind" in\n'
    "  docs-targets)\n"
    f"    subject='{_LIST_SUBJECT}'\n"
    f"    g add -- {_LIST}\n"
    '    if [ -f "$here/refuse" ]; then echo "error: the branch moved"; exit 1; fi\n'
    "    ;;\n"
    "  statistics)\n"
    f"    subject='{_STATISTICS_SUBJECT}'\n"
    f"    g add -- {_STATISTICS}\n"
    "    ;;\n"
    "  ledger-flip)\n"
    '    subject="chore: Flow progress $6 for feat_x"\n'
    f"    g add -- {_LEDGER_REL}\n"
    "    ;;\n"
    '  *) echo "error: unexpected artifact $kind"; exit 1 ;;\n'
    "esac\n"
    "flipped=none\n"
    'if [ "$5" = --flip ]; then\n'
    f'  sed "s/^- \\[ \\] $6\\./- [x] $6./" {_LEDGER_REL} >"$here/ticked.md"\n'
    f'  cat "$here/ticked.md" >{_LEDGER_REL}\n'
    f'  flipped="$(grep "^- \\[x\\] $6\\." {_LEDGER_REL})"\n'
    f"  g add -- {_LEDGER_REL}\n"
    "fi\n"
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


def _config(*, docs: bool) -> str:
    return json.dumps(
        {
            "defaultBranch": "main",
            "stateDir": _STATE,
            "scriptsDir": "scripts",
            "layers": [{"name": "cli", "path": "cli", "conventions": "c.md"}],
            "phases": {"docs": docs},
            "docs": {"root": "docs"},
        }
    )


def _ledger(*, g: str = "x", dd: str, ds: str) -> str:
    flows = ("task_run_gates", "task_docs_survey", "task_branch_statistics")
    return (
        "# Flow progress\n\n## Run mode\n- skipped: none\n"
        f"- graph-hash: {run_digest(_FLOWS, flows)}\n\n"
        "## Phases\n"
        "- [x] C.      Code review\n"
        f"- [{g}] G.      Run gates passed\n"
        f"- [{dd}] Dd.     Docs phase resolved\n"
        f"- [{ds}] Ds.     Branch statistics resolved\n"
        "- [ ] Do.     Improvement observations resolved\n"
        "- [ ] Dc.     Clarification digest resolved\n"
        "- [ ] D.      Run complete\n"
    )


def _targets_list(surveyed: str) -> str:
    return (
        "# Documentation targets — feat_x\n\n"
        "## Survey — task\n"
        f"- surveyed: {surveyed}\n"
        "- result: targets\n"
        "- [ ] `guide` · new · docs/guide.md\n"
        "  - reason: a new command\n"
        "  - hints: src/a.py\n"
        "- [ ] `setup` · update · docs/setup.md\n"
        "  - reason: a flag was renamed\n"
        "  - hints:\n"
    )


def _nothing_list(surveyed: str, reason: str) -> str:
    return (
        "# Documentation targets — feat_x\n\n"
        "## Survey — task\n"
        f"- surveyed: {surveyed}\n"
        "- result: none\n"
        f"- reason: {reason}\n"
    )


class _Run:
    """One planted run whose branch changed the files `changed` and whose gates pass on the
    launcher's one round; `surveys` is the docs-writer's script, one entry per session."""

    def __init__(
        self,
        tmp_path: Path,
        surveys: Sequence[Mapping[str, object]] = (),
        *,
        changed: Sequence[str] = _PRODUCT,
        docs: bool = True,
        dd: str = " ",
    ) -> None:
        self._tmp_path = tmp_path
        self.worktree = tmp_path / "copy"
        self._config = _write(self.worktree / "devscene.config.json", _config(docs=docs))
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [self._config], "plant the base")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        ledger = _write(self.worktree / _LEDGER_REL, _ledger(g=" ", dd=dd, ds=" "))
        paths = [_write(self.worktree / name, "changed\n") for name in changed]
        commit(self.worktree, [ledger, *paths], "plant the run branch")
        self.main = tmp_path / "main"
        fake_launcher.plant_launcher(
            self.main, self.worktree, _STATE, _BRANCH, [fake_launcher.pending("pass")]
        )
        self._scripts = self.main / fake_launcher.SCRIPTS_DIR
        for name, text in (("commit-on-branch.sh", _WRAPPER), ("push-branch.sh", _PUSH)):
            _write(self._scripts / name, text).chmod(0o755)
        (tmp_path / "scratch").mkdir()
        self._agent_log = tmp_path / "agent-calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {
                "calls_log": str(self._agent_log),
                "returns": {
                    "docs-writer": [dict(entry) for entry in surveys],
                    "statistics-plan-writer": [dict(_STATISTICS_ENTRY)],
                },
            },
        )
        self.lines: list[str] = []

    def drive(self) -> tuple[str, str | None]:
        """The outcome's kind and next entry; `self.lines` holds this drive's lines."""
        self.lines = []

        def narrator(prefix: str) -> "_Narrator":
            return _Narrator(self.lines, prefix)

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
        outcome: EngineOutcome = asyncio.run(run_engine(request))
        return outcome.kind, outcome.next_entry

    def refuse_the_list(self) -> None:
        _write(self._scripts / "refuse", "")

    def clear_stop(self) -> None:
        (self.worktree / _STATE / "STOP").unlink()

    def turn_docs_on(self) -> None:
        commit(self.worktree, [_write(self._config, _config(docs=True))], "turn docs on")

    def sessions(self) -> list[object]:
        """The agent of every session the fake CLI was started for, over every drive."""
        return [call["agent"] for call in fake_planning_agent.read_calls(self._agent_log)]

    def calls(self) -> list[str]:
        """Every stub call after the gates' own tick and push."""
        calls = (self._scripts / "calls.log").read_text(encoding="utf-8").splitlines()
        assert calls[:2] == ["commit --artifact ledger-flip --entry G", "push"]
        return calls[2:]

    def subjects(self) -> list[str]:
        """Newest first."""
        return git(self.worktree, "log", "--format=%s").splitlines()

    def commit_id(self, revision: str) -> str:
        return git(self.worktree, "rev-parse", revision).strip()

    def committed_files(self, revision: str) -> list[str]:
        return git(self.worktree, "show", "--format=", "--name-only", revision).splitlines()

    def every_committed_file(self) -> set[str]:
        return set(git(self.worktree, "log", "--format=", "--name-only").split())

    def committed(self, relative: str, revision: str = "HEAD") -> str:
        return git(self.worktree, "show", f"{revision}:{relative}")

    def list_on_disk(self) -> bool:
        return (self.worktree / _LIST).exists()

    def status(self) -> str:
        return git(self.worktree, "status", "--porcelain", "--untracked-files=all")

    def questions(self) -> list[str]:
        directory = self.worktree / _STATE / "clarifications"
        return sorted(path.name for path in directory.rglob("question_*.md"))


class _Narrator:
    def __init__(self, lines: list[str], prefix: str) -> None:
        self._lines = lines
        self._prefix = prefix

    def __call__(self, line: str) -> None:
        self._lines.append(self._prefix + line)


# --- the drives that end well -------------------------------------------------------------------


@pytest.mark.parametrize(
    "changed",
    [
        pytest.param(_PRODUCT, id="a-product-change"),
        pytest.param((*_LISTED, "README.md"), id="one-path-not-on-the-list"),
    ],
)
def test_targets_are_committed_once_and_the_drive_hands_off_dd_open(
    tmp_path: Path, changed: tuple[str, ...]
) -> None:
    run = _Run(tmp_path, [_TARGETS_ENTRY], changed=changed)
    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [_LIST_CALL]
    assert run.subjects() == [_LIST_SUBJECT, _G_SUBJECT, *_PLANTED]
    assert run.committed_files("HEAD") == [_LIST]
    assert run.committed(_LIST) == _targets_list(run.commit_id("HEAD~1"))
    assert run.committed(_LEDGER_REL) == _ledger(dd=" ", ds=" ")
    assert not (run.worktree / _STATISTICS).exists()
    assert run.questions() == []
    assert run.lines == [
        *_GATES_LINES,
        _GATES_RESOLVED,
        _HEARTBEAT,
        _LIST_COMMITTED,
        _HANDS_OFF_DD,
    ]


@pytest.mark.parametrize(
    ("changed", "surveys", "reason", "sessions", "survey_lines"),
    [
        pytest.param(
            _PRODUCT,
            [_NONE_ENTRY],
            "only names changed",
            ["docs-writer"],
            [
                _HEARTBEAT,
                "[docs-drive] D: the docs survey found nothing to write: only names changed",
            ],
            id="the-survey-finds-nothing",
        ),
        pytest.param(
            _LISTED,
            [],
            "no product-code changes",
            [],
            ["[docs-drive] docs phase: no product-code changes — skipped"],
            id="only-listed-paths-changed",
        ),
    ],
)
def test_nothing_to_document_ticks_dd_with_the_list_and_goes_on_to_the_statistics(
    tmp_path: Path,
    changed: tuple[str, ...],
    surveys: list[Mapping[str, object]],
    reason: str,
    sessions: list[str],
    survey_lines: list[str],
) -> None:
    run = _Run(tmp_path, surveys, changed=changed)
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == [*sessions, "statistics-plan-writer"]
    assert run.calls() == [_LIST_FLIP_CALL, _STATISTICS_CALL]
    assert run.subjects() == [_STATISTICS_SUBJECT, _LIST_SUBJECT, _G_SUBJECT, *_PLANTED]
    assert run.committed_files("HEAD~1") == [_LIST, _LEDGER_REL]
    assert run.committed(_LIST, "HEAD~1") == _nothing_list(run.commit_id("HEAD~2"), reason)
    assert run.committed(_LEDGER_REL, "HEAD~1") == _ledger(dd="x", ds=" ")
    assert run.committed(_LEDGER_REL) == _ledger(dd="x", ds="x")
    assert run.questions() == []
    assert run.lines == [
        *_GATES_LINES,
        _GATES_RESOLVED,
        *survey_lines,
        _LIST_COMMITTED,
        *_STATISTICS_LINES,
    ]


# --- the failures -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("surveys", "refused", "row_lines", "row_calls"),
    [
        pytest.param(
            [_OUTSIDE_ENTRY] * 3,
            False,
            [
                _HEARTBEAT,
                "[docs-drive] D: the docs survey failed: the target path 'src/guide.md' is not "
                "under 'docs/'",
            ]
            * 3,
            [_TICK_CALL],
            id="every-return-refused",
        ),
        pytest.param(
            [_TARGETS_ENTRY],
            True,
            [
                _HEARTBEAT,
                "[docs-drive] D: the docs target list was not committed: "
                "commit-on-branch.sh --artifact docs-targets exited 1: the branch moved",
            ],
            [_LIST_CALL, _TICK_CALL],
            id="list-commit-refused",
        ),
    ],
)
def test_a_failure_is_logged_dd_is_ticked_alone_and_the_statistics_run(
    tmp_path: Path,
    surveys: list[Mapping[str, object]],
    refused: bool,
    row_lines: list[str],
    row_calls: list[str],
) -> None:
    run = _Run(tmp_path, surveys)
    if refused:
        run.refuse_the_list()
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["docs-writer"] * len(surveys) + ["statistics-plan-writer"]
    assert run.calls() == [*row_calls, _STATISTICS_CALL]
    assert run.subjects() == [_STATISTICS_SUBJECT, _DD_SUBJECT, _G_SUBJECT, *_PLANTED]
    assert run.committed_files("HEAD~1") == [_LEDGER_REL]
    assert run.committed(_LEDGER_REL, "HEAD~1") == _ledger(dd="x", ds=" ")
    assert _LIST not in run.every_committed_file()
    assert not run.list_on_disk()
    assert _LIST not in run.status()
    assert run.questions() == []
    assert run.lines == [
        *_GATES_LINES,
        _GATES_RESOLVED,
        *row_lines,
        _DD_TICKED,
        *_STATISTICS_LINES,
    ]


# --- the resumes --------------------------------------------------------------------------------


def test_a_drive_after_the_list_was_committed_repeats_nothing_and_hands_off_dd(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, [_TARGETS_ENTRY, _TARGETS_ENTRY])
    assert run.drive() == ("handed_off", "Dd")
    landed = run.commit_id("HEAD")

    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [_LIST_CALL]
    assert run.commit_id("HEAD") == landed
    assert run.committed(_LEDGER_REL) == _ledger(dd=" ", ds=" ")
    assert run.lines == [_GATES_RESOLVED, _HANDS_OFF_DD]


def _stopped_before_the_commit(tmp_path: Path) -> _Run:
    run = _Run(tmp_path, [_STOPPING_ENTRY, _TARGETS_ENTRY])
    assert run.drive() == ("stop", None)
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == []
    assert run.list_on_disk()
    assert (run.worktree / _SURVEY_WALK).is_file()
    run.clear_stop()
    return run


@pytest.mark.parametrize("walk_saved", [True, False])
def test_a_list_left_uncommitted_is_committed_with_no_second_survey(
    tmp_path: Path, walk_saved: bool
) -> None:
    run = _stopped_before_the_commit(tmp_path)
    if not walk_saved:
        (run.worktree / _SURVEY_WALK).unlink()

    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [_LIST_CALL]
    assert run.subjects() == [_LIST_SUBJECT, _G_SUBJECT, *_PLANTED]
    assert run.committed(_LIST).splitlines().count("## Survey — task") == 1
    assert run.committed(_LIST) == _targets_list(run.commit_id("HEAD~1"))
    assert run.committed(_LEDGER_REL) == _ledger(dd=" ", ds=" ")
    assert run.lines == [_GATES_RESOLVED, _LIST_COMMITTED, _HANDS_OFF_DD]


def test_a_list_lost_before_its_commit_is_surveyed_again_and_committed_once(
    tmp_path: Path,
) -> None:
    run = _stopped_before_the_commit(tmp_path)
    (run.worktree / _LIST).unlink()

    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == ["docs-writer", "docs-writer"]
    assert run.calls() == [_LIST_CALL]
    assert run.subjects() == [_LIST_SUBJECT, _G_SUBJECT, *_PLANTED]
    assert run.committed(_LIST).splitlines().count("## Survey — task") == 1
    assert run.committed(_LIST) == _targets_list(run.commit_id("HEAD~1"))
    assert run.lines == [_GATES_RESOLVED, _HEARTBEAT, _LIST_COMMITTED, _HANDS_OFF_DD]


# --- the docs phase off -------------------------------------------------------------------------


def test_with_docs_off_and_dd_skipped_the_drive_goes_on_to_the_statistics(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_TARGETS_ENTRY], docs=False, dd="-")
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.calls() == [_STATISTICS_CALL]
    assert run.subjects() == [_STATISTICS_SUBJECT, _G_SUBJECT, *_PLANTED]
    assert not run.list_on_disk()
    assert run.committed(_LEDGER_REL) == _ledger(dd="-", ds="x")
    assert run.lines == [*_GATES_LINES, *_STATISTICS_LINES]


def test_with_docs_off_an_open_dd_stays_open_until_docs_is_on_and_the_next_drive_surveys(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, [_TARGETS_ENTRY], docs=False)
    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == []
    assert run.calls() == []
    assert run.subjects() == [_G_SUBJECT, *_PLANTED]
    assert not run.list_on_disk()
    assert run.committed(_LEDGER_REL) == _ledger(dd=" ", ds=" ")
    assert run.lines == [
        *_GATES_LINES,
        _GATES_RESOLVED,
        "[docs-drive] D: no docs survey: phases.docs is off; the docs entry stays open",
        _HANDS_OFF_DD,
    ]

    run.turn_docs_on()
    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [_LIST_CALL]
    assert run.committed(_LIST) == _targets_list(run.commit_id("HEAD~1"))
    assert run.committed(_LEDGER_REL) == _ledger(dd=" ", ds=" ")
    assert run.lines == [_GATES_RESOLVED, _HEARTBEAT, _LIST_COMMITTED, _HANDS_OFF_DD]
