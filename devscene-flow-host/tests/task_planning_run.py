"""The rule this module exists to enforce: the suites that drive a task run's start and planning end
to end share one planted run, over the real graphs, the real `plugin/` and the real screen script,
whose commits are real ones of the paths `unit-commit-lib.sh` → `ucl_artifact` gives each artifact.
An agent launched more often than scripted, or a commit of another artifact, fails its case.

`TaskPlanningRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` with
the configuration, an ignore file for the run's own state and the task prompt committed; and the
main checkout `main`, with the same configuration, the commit wrapper below, a screen script that
hands every call to the real one, and `drive_scripts.py`'s push and restore fakes. There is no
ledger yet.
- The wrapper takes subjects, paths and the ledger's tick from the real `unit-commit-lib.sh`. It
  skips a path that does not exist, ticks the entry `--flip` names, leaves a file staged before the
  call out of the commit, and answers exit `3` with nothing staged.
- `drive` runs `devscene-run-driver --engine task` once in this process, `qa` remote-skipped when
  that phase is on, as the watcher passes it. During it alone, the wrapper writes the `STOP` file
  once the `task-plan` commit landed, so the drive ends with the plan committed.
- `script` gives the agents their answers, which every later `drive` goes on taking in order. The
  screen's reviewer answers `SAFE` each time.
- `started` is every session in launch order; a stand-in that plays the agents adds its own.
- `outcome_of` is what a run did and left, in values two runs planted at different places share: the
  run copy's path reads `<copy>` and the main checkout's `<main>`.
  - Agents of one round go out together, so `prompts` holds one group per set, each sorted.
  - The improvement observations are apart from everything else, in `observations`.
  - A pair counts the same before and after it is archived, which the watcher does for a headless
    run.

Deliberately not covered:
- The push after the plan's own commit: a headless drive meets the `STOP` file before it.
- What each route prints or logs on the way.
"""

import io
import json
import os
import shlex
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, TypeAlias

import pytest

import fake_claude
import fake_planning_agent
from devscene_flow_host.commands.run_driver import main
from docs_catalog_drive_run import (
    FLOWS,
    SAFE,
    SCREEN_REVIEWER,
    ScriptedAnswer,
    Session,
    scripted_answers,
)
from drive_scripts import plant_drive_scripts
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from session_events import return_block

PLAN_WRITER: Final = "devscene:task-plan-writer"
PARITY_REVIEWER: Final = "devscene:business-parity-reviewer"
ARCHITECTURE_REVIEWER: Final = "devscene:architecture-reviewer"
PLAN_REVIEWER: Final = "devscene:task-plan-reviewer"
UI_WRITER: Final = "devscene:ui-tests-plan-writer"
UI_REVIEWER: Final = "devscene:ui-tests-plan-reviewer"

PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
LEDGER: Final = "state/flow_progress/feat_x_progress.md"
STORY: Final = "state/story_plans/feat_x_story_plan.md"
TASK: Final = "state/task_plans/feat_x/task_1_plan.md"
REVISION_NOTE: Final = "state/plan_revisions/feat_x/task_plan_revision_{n}.md"
UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
UI_TEST: Final = "state/ui_test_plans/feat_x/ui_test_1.md"
REPORTS: Final = "state/run_summaries/feat_x_reports.json"
OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
PAIRS: Final = "state/clarifications/feat_x"
_REVIEW_FOLDERS: Final[Mapping[str, str]] = {
    PARITY_REVIEWER: "state/business_parity_reviews/feat_x",
    ARCHITECTURE_REVIEWER: "state/architecture_reviews/feat_x",
    PLAN_REVIEWER: "state/task_plan_reviews/feat_x",
    UI_REVIEWER: "state/ui_test_plan_reviews/feat_x",
}
_GATES: Final = (PARITY_REVIEWER, ARCHITECTURE_REVIEWER, PLAN_REVIEWER)

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_BRANCH: Final = "feat_x"
_CONFIG: Final = "devscene.config.json"
_IGNORED: Final = (
    "state/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\nstate/scratch/\n"
    "state/PAUSE*\nstate/STOP\n"
)
# Called as `--repo <copy> --artifact <kind> [<flag> <value>]… [--push]`.
_WRAPPER: Final = (
    '. "$lib"\n'
    'repo="$2"; kind="$4"; asked="${*:3}"; shift 4\n'
    'round=""; entry=""; flip=""; pushed=no; given=()\n'
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$1" in\n'
    '    --round) round="$2"; shift ;;\n'
    '    --entry) entry="$2"; shift ;;\n'
    '    --flip) flip="$2"; shift ;;\n'
    '    --path) given+=("$2"); shift ;;\n'
    "    --push) pushed=yes ;;\n"
    '    *) kind="" ;;\n'
    "  esac\n"
    "  shift\n"
    "done\n"
    'case "$kind" in\n'
    "  ledger | ledger-flip | plan-round | ui-test-plan | task-plan | rescreened-input) ;;\n"
    "  run-reports | observations) ;;\n"
    '  *) printf \'%s\\n\' "$asked" >>"$refused"; echo "error: unexpected call $asked"; exit 1 ;;\n'
    "esac\n"
    'cd "$repo" || exit 1\n'
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    f'ucl_artifact "$kind" state {_BRANCH} "$round" "" "$entry" || exit 2\n'
    "flipped=none\n"
    'if [ -n "$flip" ]; then\n'
    f'  ucl_ledger_entry {LEDGER} "$flip" || exit 1\n'
    f'  ucl_ledger_tick {LEDGER} "$UCL_LEDGER_LINENO" || exit 1\n'
    f'  ucl_ledger_entry {LEDGER} "$flip" || exit 1\n'
    '  flipped="$UCL_LEDGER_LINE"\n'
    f"  UCL_PATHS+=({LEDGER})\n"
    "fi\n"
    "paths=()\n"
    'for path in "${UCL_PATHS[@]}" "${given[@]}"; do\n'
    '  if [ -e "$path" ]; then paths+=("$path"); fi\n'
    "done\n"
    "staged=()\n"
    'if [ "${#paths[@]}" -gt 0 ]; then\n'
    '  g add -- "${paths[@]}" || exit 1\n'
    '  while IFS= read -r path; do staged+=("$path"); done \\\n'
    '    < <(g diff --cached --name-only --no-renames -- "${paths[@]}")\n'
    "fi\n"
    'if [ "${#staged[@]}" -eq 0 ]; then echo "error: nothing to commit"; exit 3; fi\n'
    'g commit -q -m "$UCL_SUBJECT" --only -- "${staged[@]}" >&2 || exit 1\n'
    'if [ "$kind" = task-plan ] && [ -e "$stops" ]; then : >state/STOP; fi\n'
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$(g rev-parse HEAD)" "$UCL_SUBJECT"\n'
    "printf 'files_committed: %s\\nplan_flipped: none\\n' \"${#staged[@]}\"\n"
    'printf \'ledger_flipped: %s\\npushed: %s\\n\' "$flipped" "$pushed"\n'
)
# Appends the session's argv as one JSON line, then becomes the fake session. A round's sessions
# start at the same time, so each line is written under a lock.
_RECORDER: Final = (
    "import fcntl, json, os, sys\n"
    "with open(sys.argv[1], 'a', encoding='utf-8') as handle:\n"
    "    fcntl.flock(handle, fcntl.LOCK_EX)\n"
    "    handle.write(json.dumps(sys.argv[5:]) + '\\n')\n"
    "os.execv(sys.argv[2], sys.argv[2:])\n"
)


@dataclass(frozen=True)
class AgentAnswer:
    """What one agent returns, and each text it writes first, at its path."""

    document: Mapping[str, object]
    writes: Mapping[str, str] = field(default_factory=dict)

    def for_a_session(self) -> dict[str, object]:
        """An entry of `fake_planning_agent.py`, which saves a reviewer's file itself."""
        entry: dict[str, object] = {"return": dict(self.document), "writes": dict(self.writes)}
        findings = self.document.get("findings_file")
        if isinstance(findings, str):
            entry["review_text"] = self.writes[findings]
        return entry


# Each agent's answers, in the order it is started.
Script: TypeAlias = Mapping[str, Sequence[AgentAnswer]]


def writes_plan(n: int = 0, *, stale: Sequence[str] = ()) -> AgentAnswer:
    """The plan writer's draft `n`, `0` the first one."""
    writes = {STORY: f"# Story\n\nDraft {n}.\n", TASK: f"### Task 1\n\nDraft {n}.\n"}
    if n:
        writes[REVISION_NOTE.format(n=n)] = f"- Revision {n}\n"
    document: dict[str, object] = {
        "outcome": "returned",
        "story_file": STORY,
        "task_files_dir": "state/task_plans/feat_x/",
        "tasks_count": 1,
        "story_points_total": 1,
    }
    if stale:
        document["corpus_staleness"] = list(stale)
    return AgentAnswer(document, writes)


def writes_ui_tests(n: int = 0) -> AgentAnswer:
    return AgentAnswer(
        {
            "outcome": "returned",
            "ui_test_index": UI_INDEX,
            "ui_test_files_dir": "state/ui_test_plans/feat_x/",
            "tests_count": 1,
        },
        {UI_INDEX: f"# UI tests\n\nDraft {n}.\n", UI_TEST: f"### Test 1\n\nDraft {n}.\n"},
    )


def review_file(agent: str, n: int = 0) -> str:
    return f"{_REVIEW_FOLDERS[agent]}/review_{n}.md"


def passes(agent: str, n: int = 0, *, text: str = PASS_BODY) -> AgentAnswer:
    """`text` is the whole review file."""
    findings = review_file(agent, n)
    return AgentAnswer({"outcome": "PASS", "findings_file": findings}, {findings: text})


def fails(agent: str, n: int = 0) -> AgentAnswer:
    findings = review_file(agent, n)
    document = {"outcome": "FAIL", "findings_file": findings, "must_fix_count": 1}
    return AgentAnswer(document, {findings: FAIL_BODY})


def answers_in_a_terminal(script: Script) -> dict[str, list[ScriptedAnswer]]:
    """`script` as `terminal_docs_run.py` → `drive_session` takes it, the screen's answer added."""
    planned = {
        agent: [ScriptedAnswer(each.writes, return_block(each.document)) for each in answers]
        for agent, answers in script.items()
    }
    return {SCREEN_REVIEWER: scripted_answers(SAFE)[SCREEN_REVIEWER], **planned}


@dataclass(frozen=True)
class LandedCommit:
    """`tree` is every other file of the commit's tree with its mode and blob; `ledger` the text of
    the ledger in it."""

    subject: str
    files: tuple[str, ...]
    tree: tuple[str, ...]
    ledger: str | None


@dataclass(frozen=True)
class Outcome:
    """`commits` is the branch's, oldest first and the planted one included. `files` is the text of
    every other file under the state directory that git does not ignore, by path. `observations` is
    the files of each commit that holds the improvement observations."""

    prompts: tuple[tuple[Session, ...], ...]
    commits: tuple[LandedCommit, ...]
    ledger: str
    files: Mapping[str, str]
    clarifications: Mapping[str, str]
    uncommitted: tuple[str, ...]
    observations: tuple[tuple[str, ...], ...]


class TaskPlanningRun:
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        parity: bool = False,
        qa: bool = False,
    ) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("PD_BACKOFF_SECS", "0")
        monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH", raising=False)
        monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)
        root = tmp_path.resolve()
        self.copy = root / "copy"
        self.main_repo = root / "main"
        self.started: list[Session] = []
        self._qa = qa
        self._log = root / "run.log"
        self._agents = root / "agents"
        self._sessions = self._agents / "argv.jsonl"
        self._refused = root / "refused-commits.log"
        self._stops = root / "stop-after-the-plan"
        self._scripted: Mapping[str, int] = {}
        for directory in (self.copy, self.main_repo, self._agents):
            directory.mkdir()
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": parity, "qa": qa, "docs": False},
            }
        )
        (self.main_repo / _CONFIG).write_text(config, encoding="utf-8")
        bin_dir = self.main_repo / "bin"
        plant_drive_scripts(bin_dir, root / "records", branch=_BRANCH)
        scripts = FLOWS.parent
        screen = shlex.quote(str(scripts / "prompt-injection-screen.sh"))
        _script(bin_dir / "prompt-injection-screen.sh", f'exec bash {screen} "$@"\n')
        places = {
            "lib": scripts / "lib" / "unit-commit-lib.sh",
            "refused": self._refused,
            "stops": self._stops,
        }
        settings = "".join(f"{name}={shlex.quote(str(path))}\n" for name, path in places.items())
        _script(bin_dir / "commit-on-branch.sh", settings + _WRAPPER)
        git(self.copy, "init", "-q", "-b", _BRANCH)
        texts = {_CONFIG: config, ".gitignore": _IGNORED, PROMPT: "# Task\n"}
        for relative, text in texts.items():
            self.write(relative, text)
        commit(self.copy, [self.copy / relative for relative in texts], "fixture")

    # --- the run copy ---------------------------------------------------------------------------

    def write(self, relative: str, text: str) -> None:
        path = self.copy / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self, relative: str) -> str:
        return (self.copy / relative).read_bytes().decode("utf-8")

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def answer(self, n: int, text: str) -> None:
        self.write(f"{PAIRS}/answer_{n}.md", text)

    def assert_no_refused_commit(self) -> None:
        refused = self._refused.read_text(encoding="utf-8") if self._refused.exists() else ""
        assert refused == "", f"the run asked for another commit: {refused}"

    # --- driving --------------------------------------------------------------------------------

    def script(self, script: Script) -> None:
        self._scripted = {agent: len(answers) for agent, answers in script.items()}
        screen = fake_claude.plant(self._agents, {"steps": [dict(step) for step in SAFE.steps]})
        planning = fake_planning_agent.plant(
            self._agents,
            {
                "calls_log": str(self._agents / "calls.jsonl"),
                "returns": {
                    agent.partition(":")[2]: [each.for_a_session() for each in answers]
                    for agent, answers in script.items()
                },
            },
        )
        recorder = (sys.executable, "-c", _RECORDER, str(self._sessions))
        _script(
            self._agents / "agent-cli",
            'case " $* " in\n'
            f'  *" --agent {SCREEN_REVIEWER} "*)\n'
            f'    exec {shlex.join((*recorder, *screen))} "$@" ;;\n'
            "esac\n"
            f'exec {shlex.join((*recorder, *planning))} "$@"\n',
        )

    def drive(self) -> tuple[int, str, str]:
        """The exit status, stdout and stderr."""
        out, err = io.StringIO(), io.StringIO()
        self._stops.touch()
        try:
            status = main(self._argv(), stdout=out, stderr=err)
        finally:
            self._stops.unlink()
        self.assert_no_refused_commit()
        self.started = _sessions(self._sessions)
        launched = Counter(session.agent for session in self.started)
        del launched[SCREEN_REVIEWER]
        for agent, count in launched.items():
            scripted = self._scripted.get(agent, 0)
            assert count <= scripted, f"{count} sessions of {agent}, {scripted} scripted"
        return status, out.getvalue(), err.getvalue()

    def _argv(self) -> list[str]:
        return [
            *("--engine", "task"),
            *("--branch", _BRANCH),
            *("--worktree", str(self.copy)),
            *("--main-repo", str(self.main_repo)),
            *("--plugin-dir", str(_CHECKOUT / "plugin")),
            *("--flows", str(FLOWS)),
            *("--log", str(self._log)),
            *("--formatter", "true"),
            *(("--remote-skipped", "qa") if self._qa else ()),
            "--",
            str(self._agents / "agent-cli"),
        ]


def outcome_of(run: TaskPlanningRun) -> Outcome:
    run.assert_no_refused_commit()
    commits: list[LandedCommit] = []
    observations: list[tuple[str, ...]] = []
    for sha in git(run.copy, "log", "--reverse", "--format=%H").splitlines():
        files = tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines())
        if OBSERVATIONS in files:
            observations.append(files)
            continue
        entries = [line.split("\t", 1) for line in git(run.copy, "ls-tree", "-r", sha).splitlines()]
        holds_ledger = any(path == LEDGER for _, path in entries)
        commits.append(
            LandedCommit(
                git(run.copy, "show", "-s", "--format=%s", sha).strip(),
                files,
                tuple(
                    f"{blob} {path}" for blob, path in entries if path not in (LEDGER, OBSERVATIONS)
                ),
                git(run.copy, "show", f"{sha}:{LEDGER}") if holds_ledger else None,
            )
        )
    listed = git(run.copy, "ls-files", "--cached", "--others", "--exclude-standard", "--", "state")
    kept = sorted({*listed.splitlines()} - {LEDGER, OBSERVATIONS})
    pairs = sorted(path for path in (run.copy / PAIRS).rglob("*.md"))
    status = git(run.copy, "status", "--porcelain", "--untracked-files=all")
    return Outcome(
        prompts=tuple(
            tuple(sorted(group, key=lambda each: (each.agent, each.prompt)))
            for group in _sets(
                [Session(each.agent, _placeless(run, each.prompt)) for each in run.started]
            )
        ),
        commits=tuple(commits),
        ledger=run.read(LEDGER),
        files={path: _placeless(run, run.read(path)) for path in kept},
        clarifications={
            path.name: _placeless(run, path.read_text(encoding="utf-8")) for path in pairs
        },
        uncommitted=tuple(status.splitlines()),
        observations=tuple(observations),
    )


def _sets(started: Sequence[Session]) -> list[list[Session]]:
    """A round's gates as one group, a gate started again in the next one, any other alone."""
    groups: list[list[Session]] = []
    for each in started:
        last = groups[-1] if groups else []
        out = [session.agent for session in last]
        joins = each.agent in _GATES and each.agent not in out and set(out) <= set(_GATES)
        if last and joins:
            last.append(each)
        else:
            groups.append([each])
    return groups


def _placeless(run: TaskPlanningRun, text: str) -> str:
    return text.replace(str(run.copy), "<copy>").replace(str(run.main_repo), "<main>")


def _script(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(0o755)


def _sessions(log: Path) -> list[Session]:
    if not log.exists():
        return []
    started = []
    for line in log.read_text(encoding="utf-8").splitlines():
        argv = json.loads(line)
        started.append(Session(argv[argv.index("--agent") + 1], argv[argv.index("-p") + 1]))
    return started
