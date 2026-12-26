"""The rule this module exists to enforce: the suites that drive a user-review round's fix planning
end to end share one planted run, driven through `devscene-run-driver`'s `main` over the real
graphs and the real `plugin/`, whose commits are real git commits of the paths, and under the
subject, `unit-commit-lib.sh` → `ucl_artifact` gives each artifact kind.

`FixPlanRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` holding a
committed configuration and source file and an untracked first user review; and the main checkout
`main`, carrying the commit wrapper below, `drive_scripts.py`'s push and restore fakes, a screen
script that hands every call to the real `prompt-injection-screen.sh`, and `fake_launcher.py`'s
launcher refusing every gate round, so the round's Run gates row parks there: a drive that gets past
the round's earlier rows answers `PARKED_AT_GATES`, with its `consumed:` and `held:` lines when it
has any. That park's question is the row's own, so `questions` and `files` leave it out. A run whose
launcher is scripted otherwise keeps every question.
- `drive` runs one drive and returns its `Drive`. Each of its arguments scripts one agent, as
  `fake_planning_agent.py`'s entries, for that drive alone; an agent with no entry left gives its
  default answer. `prompt-injection-reviewer` is `fake_claude.py`'s and finds every file safe. The
  commit `refusing` names is refused once, with exit 1.
- `killed_drive` runs one drive as a process of its own and ends it with `SIGKILL` where `at` says:
  at a `Cut`, the `call`-th session of an agent, which first writes `leaving` and never answers, so
  it is in no `Drive.sessions`; or at a named commit. A drive that ends otherwise fails the case.
- A commit is named by its artifact kind alone, the first of that kind, or by its kind and the
  call's `--entry`, as `ledger-flip R3`: every drive's setup row calls the wrapper with
  `ledger-flip --entry R0` first. It is killed or refused before anything is staged.
- `lose_walk` removes every saved walk. `publish_for_real` makes each push, a commit's `--push`
  included, reach a bare repository, and `clone_afresh` makes `copy` a new clone of it.
- `Drive.sessions` holds the fix-planning agents alone, never the screening ones. Reviewers sent
  together end in any order, so each run of reviewers is sorted by agent name.
- `Commit.questions` is how many questions were on disk when the commit landed, `0` for a commit
  made during the drive by anything but the wrapper.
- The wrapper skips a path neither on disk nor tracked, ticks the `--flip` entry in the same
  commit, and answers exit `3` when nothing is staged, as the real one does. It takes
  `--hold-workflows` and does nothing with it: `held_push_remote.py`'s wrapper, in front of this
  one, holds the push.

Deliberately not covered:
- The real wrapper's refusals and its push: the `cli` suite's.
"""

import io
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from itertools import groupby
from pathlib import Path
from typing import Final

import pytest

import fake_claude
import fake_launcher
import fake_planning_agent
from devscene_flow_host.commands.run_driver import main
from drive_scripts import plant_drive_scripts
from round_fixtures import commit, git
from session_events import init_event, result_event, return_block

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _CHECKOUT / "cli" / "templates" / "scripts"
_PLUGIN_DIR: Final = _CHECKOUT / "plugin"
_SCREENER: Final = "devscene:prompt-injection-reviewer"

WRITER: Final = "user-review-fix-plan-writer"
ARCHITECTURE: Final = "architecture-reviewer"
PARITY: Final = "business-parity-reviewer"
LEDGER: Final = "state/flow_progress/feat_x_progress.md"
REVIEW: Final = "state/user_reviews/feat_x_review.md"
PAIRS: Final = "state/clarifications/feat_x"
_KILLED_WITHIN_SECONDS: Final = 60.0
PARKED_AT_GATES: Final = (3, "stopped: park\n", "")
_GATES_REFUSAL: Final = "fix_plan_drive_run: no gate round runs here"
# More refusals than any case has drives reaching the round's Run gates.
_GATE_DRIVES: Final = 10

# Called as `--repo <copy> --artifact <kind> [<flag> <value>]… [--push [--hold-workflows]]`.
_WRAPPER: Final = (
    f". {shlex.quote(str(_SCRIPTS / 'lib' / 'unit-commit-lib.sh'))}\n"
    'refuse() { echo "error: $1"; exit 1; }\n'
    'repo="$2"; kind="$4"; shift 4\n'
    'round=""; iteration=""; entry=""; flip=""; pushed=no; given=()\n'
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$1" in\n'
    "    --push) pushed=yes; shift; continue ;;\n"
    "    --hold-workflows) shift; continue ;;\n"
    '    --round) round="$2" ;;\n'
    '    --iteration) iteration="$2" ;;\n'
    '    --entry) entry="$2" ;;\n'
    '    --flip) flip="$2" ;;\n'
    '    --path) given+=("$2") ;;\n'
    '    *) refuse "unexpected argument $1" ;;\n'
    "  esac\n"
    "  shift 2\n"
    "done\n"
    'named() { [ -f "$1" ] || return 1; case "$(cat "$1")" in "$kind" | "$kind $entry") ;;'
    " *) return 1 ;; esac; }\n"
    'if named "$kill_at"; then rm "$kill_at"; kill -9 "$PPID"; exit 1; fi\n'
    'if named "$refuse_at"; then rm "$refuse_at"; refuse "this commit is refused"; fi\n'
    'cd "$repo" || exit 1\n'
    'ucl_artifact "$kind" state feat_x "$round" "$iteration" "$entry" || refuse "no artifact"\n'
    'paths=(${UCL_PATHS[@]+"${UCL_PATHS[@]}"} ${given[@]+"${given[@]}"})\n'
    "flipped=none\n"
    'if [ -n "$flip" ]; then\n'
    f'  ucl_ledger_entry {LEDGER} "$flip" || refuse "no ledger entry $flip"\n'
    '  case "$UCL_LEDGER_STATE" in\n'
    "    open)\n"
    f'      ucl_ledger_tick {LEDGER} "$UCL_LEDGER_LINENO" || refuse "no tick of $flip"\n'
    '      flipped="- [x] ${UCL_LEDGER_LINE#- \\[ \\] }"\n'
    "      ;;\n"
    '    done) flipped="already-[x]: $UCL_LEDGER_LINE — not flipped by this call" ;;\n'
    '    *) refuse "$flip is skipped" ;;\n'
    "  esac\n"
    f"  paths+=({LEDGER})\n"
    "fi\n"
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    'for path in "${paths[@]}"; do\n'
    '  if [ -e "$path" ] || [ -n "$(g ls-files -- "$path")" ]; then\n'
    '    g add -A -- "$path" || refuse "git add failed"\n'
    "  fi\n"
    "done\n"
    'if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi\n'
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$UCL_SUBJECT" >&2 || refuse "git commit failed"\n'
    'sha="$(g rev-parse HEAD)"\n'
    f'questions="$(find {PAIRS} -name "question_*.md" 2>/dev/null | grep -c .)"\n'
    'printf \'%s %s\\n\' "$sha" "$questions" >>"$commits_log"\n'
    'if [ "$pushed" = yes ] && [ -d "$remote" ]; then\n'
    '  g push -q "$remote" feat_x >&2 || pushed=failed\n'
    "fi\n"
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$sha" "$UCL_SUBJECT"\n'
    "printf 'files_committed: %s\\n' \"$files\"\n"
    'printf \'plan_flipped: none\\nledger_flipped: %s\\npushed: %s\\n\' "$flipped" "$pushed"\n'
)


@dataclass(frozen=True)
class Cut:
    """`call` counts from 1; `leaving` is text by path in the run copy."""

    agent: str
    call: int = 1
    leaving: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Session:
    agent: str
    prompt: str


@dataclass(frozen=True)
class Commit:
    """`files` is in path order."""

    sha: str
    subject: str
    files: tuple[str, ...]
    questions: int


@dataclass(frozen=True)
class Drive:
    """`answer` is the exit status, stdout and stderr; `commits` is oldest first."""

    answer: tuple[int, str, str]
    sessions: tuple[Session, ...]
    commits: tuple[Commit, ...]

    def agents(self) -> list[str]:
        return [session.agent for session in self.sessions]

    def prompts(self, agent: str) -> list[str]:
        return [session.prompt for session in self.sessions if session.agent == agent]


class FixPlanRun:
    def __init__(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, parity: bool = False
    ) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("PD_BACKOFF_SECS", "0")
        monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH", raising=False)
        monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)
        self.copy = tmp_path / "copy"
        self._main = tmp_path / "main"
        self._remote = tmp_path / "remote.git"
        self._clones = tmp_path / "clones"
        self._log = tmp_path / "run.log"
        self._agent = tmp_path / "agent"
        self._agent.mkdir()
        self._drives = 0
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": parity, "qa": False, "docs": False},
            }
        )
        self.copy.mkdir()
        fake_launcher.plant_launcher(
            self._main,
            self.copy,
            "state",
            "feat_x",
            [fake_launcher.refuse(_GATES_REFUSAL)] * _GATE_DRIVES,
        )
        for root in (self.copy, self._main):
            (root / "devscene.config.json").write_text(config, encoding="utf-8")
        records = tmp_path / "records"
        self._commits_log = records / "commits.log"
        self._kill_at = records / "kill-at"
        self._refuse_at = records / "refuse-at"
        bin_dir = self._main / "bin"
        plant_drive_scripts(bin_dir, records, branch="feat_x")
        launcher = fake_launcher.launcher_of(self._main)
        launcher.rename(bin_dir / launcher.name)
        screen = shlex.quote(str(_SCRIPTS / "prompt-injection-screen.sh"))
        _script(bin_dir / "prompt-injection-screen.sh", f'exec bash {screen} "$@"\n')
        _script(
            bin_dir / "commit-on-branch.sh",
            f"commits_log={shlex.quote(str(self._commits_log))}\n"
            f"kill_at={shlex.quote(str(self._kill_at))}\n"
            f"refuse_at={shlex.quote(str(self._refuse_at))}\n"
            f"remote={shlex.quote(str(self._remote))}\n" + _WRAPPER,
        )
        git(self.copy, "init", "-q", "-b", "feat_x")
        self.write("src/a.py", "a = 1\n")
        self.commit("devscene.config.json", "src/a.py")
        self.write(REVIEW, "1. The button is off centre\n")

    # --- the run copy ---------------------------------------------------------------------------

    def write(self, relative: str, text: str) -> None:
        path = self.copy / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, *relatives: str) -> None:
        commit(self.copy, [self.copy / relative for relative in relatives], "fixture")

    def read(self, relative: str) -> str:
        return (self.copy / relative).read_text(encoding="utf-8")

    def question(self, n: int) -> str:
        return self.read(f"{PAIRS}/question_{n}.md")

    def questions(self) -> list[str]:
        return sorted(
            path.name
            for path in (self.copy / PAIRS).glob("question_*.md")
            if not _is_gates_question(path)
        )

    def answer(self, n: int, text: str) -> None:
        self.write(f"{PAIRS}/answer_{n}.md", text)

    def files(self, *folders: str) -> dict[str, bytes]:
        """Every file under `folders` but the Run gates park's question, by its path in the run
        copy."""
        return {
            path.relative_to(self.copy).as_posix(): path.read_bytes()
            for folder in folders
            for path in (self.copy / folder).rglob("*")
            if path.is_file() and not _is_gates_question(path)
        }

    def marks(self, revision: str) -> dict[str, str]:
        """The ledger's entries at `revision`, each with its mark."""
        lines = git(self.copy, "show", f"{revision}:{LEDGER}").splitlines()
        return {line[6:].split(".")[0]: line[3] for line in lines if line.startswith("- [")}

    def remove(self, *relatives: str) -> None:
        for relative in relatives:
            (self.copy / relative).unlink()

    def lose_walk(self) -> None:
        shutil.rmtree(self.copy / "state/.flow_walker_state")

    def publish_for_real(self) -> None:
        git(self.copy, "init", "-q", "--bare", "-b", "feat_x", str(self._remote))
        _script(
            self._main / "bin" / "push-branch.sh",
            f'git -C "$2" push -q {shlex.quote(str(self._remote))} feat_x || exit 1\n'
            'echo "push-branch.sh: pushed feat_x to origin"\n',
        )

    def clone_afresh(self) -> None:
        self._clones.mkdir(exist_ok=True)
        clone = self._clones / str(self._drives)
        git(self._clones, "clone", "-q", str(self._remote), str(clone))
        self.copy = clone

    # --- driving --------------------------------------------------------------------------------

    def drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        parity: Sequence[Mapping[str, object]] = (),
        refusing: str | None = None,
    ) -> Drive:
        if refusing is not None:
            self._refuse_at.write_text(refusing, encoding="utf-8")
        argv, calls_log = self._planted(writer, architecture, parity)
        before = git(self.copy, "rev-parse", "HEAD").strip()
        out, err = io.StringIO(), io.StringIO()
        status = main(argv, stdout=out, stderr=err)
        return Drive(
            (status, out.getvalue(), err.getvalue()), _sessions(calls_log), self._commits(before)
        )

    def killed_drive(
        self,
        at: Cut | str,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        parity: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        if isinstance(at, str):
            self._kill_at.write_text(at, encoding="utf-8")
        cut = at if isinstance(at, Cut) else None
        argv, calls_log = self._planted(writer, architecture, parity, cut)
        before = git(self.copy, "rev-parse", "HEAD").strip()
        ended = subprocess.run(
            [sys.executable, "-m", "devscene_flow_host.commands.run_driver", *argv],
            capture_output=True,
            text=True,
            timeout=_KILLED_WITHIN_SECONDS,
            check=False,
        )
        answer = (ended.returncode, ended.stdout, ended.stderr)
        assert answer == (-signal.SIGKILL, "", "")
        return Drive(answer, _sessions(calls_log), self._commits(before))

    def _planted(
        self,
        writer: Sequence[Mapping[str, object]],
        architecture: Sequence[Mapping[str, object]],
        parity: Sequence[Mapping[str, object]],
        cut: Cut | None = None,
    ) -> tuple[list[str], Path]:
        """The command's arguments, and the log its agents write."""
        # The fake agent keeps its place in a script beside it, so each drive has a folder.
        self._drives += 1
        folder = self._agent / str(self._drives)
        folder.mkdir()
        calls_log = folder / "calls.jsonl"
        returns = {WRITER: list(writer), ARCHITECTURE: list(architecture), PARITY: list(parity)}
        cli = self._plant_cli(folder, calls_log, returns, cut)
        argv = [
            *("--engine", "user_review"),
            *("--branch", "feat_x"),
            *("--worktree", str(self.copy)),
            *("--main-repo", str(self._main)),
            *("--plugin-dir", str(_PLUGIN_DIR)),
            *("--flows", str(_SCRIPTS / "flows")),
            *("--log", str(self._log)),
            *("--formatter", "cat"),
            "--",
            str(cli),
        ]
        return argv, calls_log

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        safe = [
            {"stdout": init_event(("Read", "Grep", "Glob"))},
            # The screen script refuses a reply with prose around its block.
            {"stdout": result_event(return_block({"outcome": "SAFE"}, prose=""))},
        ]
        screener = shlex.join(fake_claude.plant(folder, {"steps": safe}))
        agent = shlex.join(
            fake_planning_agent.plant(
                folder, {"calls_log": str(calls_log), "returns": dict(returns)}
            )
        )
        cli = folder / "agent-cli"
        _script(
            cli,
            f'case " $* " in *" --agent {_SCREENER} "*) exec {screener} "$@" ;; esac\n'
            + ("" if cut is None else self._cut(folder, cut))
            + f'exec {agent} "$@"\n',
        )
        return cli

    def _cut(self, folder: Path, cut: Cut) -> str:
        """Bash that kills the driver, its parent, at the cut's session."""
        leaving = folder / "leaving"
        leaving.mkdir()
        for relative, text in cut.leaving.items():
            path = leaving / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        count = shlex.quote(str(folder / "cut.count"))
        return (
            f'case " $* " in *" --agent devscene:{cut.agent} "*)\n'
            f"  echo call >>{count}\n"
            f'  if [ "$(grep -c . {count})" -eq {cut.call} ]; then\n'
            f"    cp -R {shlex.quote(str(leaving))}/. {shlex.quote(str(self.copy))}/\n"
            '    kill -9 "$PPID"; exit 1\n'
            "  fi ;;\n"
            "esac\n"
        )

    def _commits(self, before: str) -> tuple[Commit, ...]:
        if not self._commits_log.exists():
            return ()
        questions = dict(
            line.split() for line in self._commits_log.read_text(encoding="utf-8").splitlines()
        )
        commits = []
        for sha in git(self.copy, "log", "--reverse", "--format=%H", f"{before}..HEAD").split():
            subject = git(self.copy, "show", "-s", "--format=%s", sha).strip()
            files = git(self.copy, "show", "--format=", "--name-only", "--no-renames", sha)
            commits.append(
                Commit(sha, subject, tuple(sorted(files.splitlines())), int(questions.get(sha, 0)))
            )
        return tuple(commits)


def _is_gates_question(path: Path) -> bool:
    if not (path.name.startswith("question_") and path.suffix == ".md"):
        return False
    text = path.read_text(encoding="utf-8")
    return "\nRaised by: user_review_run_gates " in text and _GATES_REFUSAL in text


def _sessions(calls_log: Path) -> tuple[Session, ...]:
    calls = [
        Session(str(call["agent"]), str(call["prompt"]))
        for call in fake_planning_agent.read_calls(calls_log)
    ]
    ordered: list[Session] = []
    for _, together in groupby(calls, key=lambda session: session.agent == WRITER):
        ordered.extend(sorted(together, key=lambda session: session.agent))
    return tuple(ordered)


def _script(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(0o755)
