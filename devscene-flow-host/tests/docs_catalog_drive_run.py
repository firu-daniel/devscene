"""The rule this module exists to enforce: the suites that drive a docs catalog run's start end to
end share one planted run, driven through `devscene-run-driver --engine docs` over the real graph,
the real `plugin/` and the real screen script, in which the only session is the screen's reviewer
and the only commit is a re-screened checklist edit: a drive that launches another agent or asks
for another commit fails its case. `OPEN_CHECKLIST` leaves the `INDEX` alone open, so the documents
row has nothing to write.

`DocsCatalogRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` holding
a committed configuration with `phases.docs` on, the state directory's committed
`docs_catalog/README.md`, as `init` leaves one, and, unless `checklist` is `None`, the committed
checklist; and the main checkout `main`, carrying the commit wrapper below, a screen script that
hands every call to the real `prompt-injection-screen.sh`, and `drive_scripts.py`'s push and restore
fakes.
- `drive` runs `main` once in this process. `killed_drive` runs it as a process of its own, holds
  the reviewer open, and ends the driver with `SIGKILL` once that session has started.
- Every drive, `killed_drive`'s child included, runs with `PD_BACKOFF_SECS` at `0`.
- `Reviewer` scripts every session of one drive: `steps` are `fake_claude.py`'s, and each path in
  `raises` is created, empty, before the session says anything. `answers` is a session that returns
  a verdict.
- `clone_afresh` makes `copy` a new clone of the run copy's branch, so only what was committed is
  in it.
- The wrapper commits the `--path` files alone, under the subject `unit-commit-lib.sh` →
  `ucl_artifact` gives `rescreened-input`, and answers exit `3` when nothing is staged, as the real
  one does.

Deliberately not covered:
- The real wrapper's refusals and its push: the `cli` suite's.
"""

import io
import json
import os
import shlex
import signal
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

import fake_claude
from devscene_flow_host.commands.run_driver import main
from drive_scripts import plant_drive_scripts
from round_fixtures import commit, git
from session_events import init_event, result_event, return_block

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _CHECKOUT / "cli" / "templates" / "scripts"
_PLUGIN_DIR: Final = _CHECKOUT / "plugin"
_BRANCH: Final = "feat_x"
_REVIEWER: Final = "devscene:prompt-injection-reviewer"
_README: Final = "state/docs_catalog/README.md"
_DEADLINE_SECONDS: Final = 60.0
_POLL_SECONDS: Final = 0.02

FLOWS: Final = _SCRIPTS / "flows"
CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
PAIRS: Final = "state/clarifications/feat_x"
OPEN_CHECKLIST: Final = (
    "- [x] `setup` · concept · docs/concepts/setup.md\n"
    "      title: Setup\n"
    "      entry: usecases: install\n"
    "- [x] `search` · feature · docs/features/search.md\n"
    "      title: Search\n"
    "      entry: usecases: search ; screen: src/search\n"
    "- [ ] `index` · concept · docs/INDEX.md\n"
    "      title: Docs Index\n"
    "      entry: every document above\n"
)

# Called as `--repo <copy> --artifact <kind> [--path <p>]… [--push]`.
_WRAPPER: Final = (
    'repo="$2"\n'
    'if [ "$4" != rescreened-input ]; then\n'
    '  printf \'%s\\n\' "${*:3}" >>"$refused"\n'
    '  echo "error: unexpected artifact $4"; exit 1\n'
    "fi\n"
    'paths=(); previous=""\n'
    'for word in "$@"; do\n'
    '  if [ "$previous" = --path ]; then paths+=("$word"); fi\n'
    '  previous="$word"\n'
    "done\n"
    "subject='chore: Commit re-screened input edit for feat_x'\n"
    'g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    'g add -- "${paths[@]}" || exit 1\n'
    'if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi\n'
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$subject" >&2 || exit 1\n'
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$(g rev-parse HEAD)" "$subject"\n'
    "printf 'files_committed: %s\\n' \"$files\"\n"
    "printf 'plan_flipped: none\\nledger_flipped: none\\npushed: yes\\n'\n"
)
# Appends the session's argv as one JSON line, then becomes the fake session.
_RECORDER: Final = (
    "import json, os, sys\n"
    "with open(sys.argv[1], 'a', encoding='utf-8') as handle:\n"
    "    handle.write(json.dumps(sys.argv[5:]) + '\\n')\n"
    "os.execv(sys.argv[2], sys.argv[2:])\n"
)


@dataclass(frozen=True)
class Reviewer:
    steps: Sequence[Mapping[str, object]]
    raises: Sequence[Path] = ()


def answers(verdict: Mapping[str, object], *, raises: Sequence[Path] = ()) -> Reviewer:
    # The screen script refuses a reply with prose around its block.
    reply = result_event(return_block(verdict, prose=""))
    return Reviewer(({"stdout": init_event(("Read", "Grep", "Glob"))}, {"stdout": reply}), raises)


SAFE: Final = answers({"outcome": "SAFE"})


@dataclass(frozen=True)
class Commit:
    subject: str
    files: tuple[str, ...]


@dataclass(frozen=True)
class Drive:
    """`answer` is the exit status, stdout and stderr; `prompts` has one item per session, in launch
    order; `commits` is oldest first."""

    answer: tuple[int, str, str]
    prompts: tuple[str, ...]
    commits: tuple[Commit, ...]


class DocsCatalogRun:
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        checklist: str | None = OPEN_CHECKLIST,
    ) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("PD_BACKOFF_SECS", "0")
        monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH", raising=False)
        monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)
        self.copy = tmp_path / "copy"
        self.main_repo = tmp_path / "main"
        self._clones = tmp_path / "clones"
        self._log = tmp_path / "run.log"
        self._sessions = tmp_path / "sessions"
        self._scratch = tmp_path / "scratch"
        self._refused = tmp_path / "refused-commits.log"
        self._drives = 0
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": False, "qa": False, "docs": True},
            }
        )
        for directory in (self.copy, self.main_repo, self._sessions, self._scratch):
            directory.mkdir()
        for root in (self.copy, self.main_repo):
            (root / "devscene.config.json").write_text(config, encoding="utf-8")
        bin_dir = self.main_repo / "bin"
        plant_drive_scripts(bin_dir, tmp_path / "records", branch=_BRANCH)
        screen = shlex.quote(str(_SCRIPTS / "prompt-injection-screen.sh"))
        _script(bin_dir / "prompt-injection-screen.sh", f'exec bash {screen} "$@"\n')
        refused = f"refused={shlex.quote(str(self._refused))}\n"
        _script(bin_dir / "commit-on-branch.sh", refused + _WRAPPER)
        git(self.copy, "init", "-q", "-b", _BRANCH)
        self.write(_README, "# Docs catalog\n")
        planted = [self.copy / "devscene.config.json", self.copy / _README]
        if checklist is not None:
            self.write(CHECKLIST, checklist)
            planted.append(self.copy / CHECKLIST)
        commit(self.copy, planted, "fixture")

    # --- the run copy ---------------------------------------------------------------------------

    def write(self, relative: str, text: str) -> None:
        path = self.copy / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self, relative: str) -> str:
        return (self.copy / relative).read_bytes().decode("utf-8")

    def committed(self, relative: str) -> str:
        return git(self.copy, "show", f"HEAD:{relative}")

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def answer(self, n: int, text: str) -> None:
        self.write(f"{PAIRS}/answer_{n}.md", text)

    def questions(self) -> list[str]:
        return sorted(path.name for path in (self.copy / PAIRS).rglob("question_*.md"))

    def clone_afresh(self) -> None:
        self._clones.mkdir(exist_ok=True)
        clone = self._clones / str(self._drives)
        git(self._clones, "clone", "-q", "-b", _BRANCH, str(self.copy), str(clone))
        self.copy = clone

    # --- driving --------------------------------------------------------------------------------

    def drive(self, reviewer: Reviewer = SAFE, *, flows: Path = FLOWS) -> Drive:
        argv, sessions = self._planted(reviewer, flows)
        before = self._head()
        out, err = io.StringIO(), io.StringIO()
        status = main(argv, stdout=out, stderr=err)
        return self._drive((status, out.getvalue(), err.getvalue()), sessions, before)

    def killed_drive(self) -> Drive:
        release = self._scratch / f"release-{self._drives}"
        init, reply = SAFE.steps
        argv, sessions = self._planted(Reviewer((init, {"wait_for": str(release)}, reply)), FLOWS)
        before = self._head()
        process = subprocess.Popen(
            [sys.executable, "-m", "devscene_flow_host.commands.run_driver", *argv],
            # A killed driver leaves its scratch directory behind; here it is under `tmp_path`.
            env={**os.environ, "TMPDIR": str(self._scratch)},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + _DEADLINE_SECONDS
            while not _started(sessions) and process.poll() is None:
                assert time.monotonic() < deadline, "the reviewer's session never started"
                time.sleep(_POLL_SECONDS)
        finally:
            process.kill()
            # The reviewer outlives its driver, and ends once it is released.
            release.touch()
            stdout, stderr = process.communicate(timeout=_DEADLINE_SECONDS)
        assert process.returncode == -signal.SIGKILL, stderr
        return self._drive((process.returncode, stdout, stderr), sessions, before)

    def _planted(self, reviewer: Reviewer, flows: Path) -> tuple[list[str], Path]:
        """The command's arguments, and the log its sessions write."""
        self._drives += 1
        folder = self._sessions / str(self._drives)
        folder.mkdir()
        sessions = folder / "argv.jsonl"
        session = fake_claude.plant(folder, {"steps": [dict(step) for step in reviewer.steps]})
        cli = folder / "agent-cli"
        raised = "".join(f": >{shlex.quote(str(path))}\n" for path in reviewer.raises)
        words = (sys.executable, "-c", _RECORDER, str(sessions), *session)
        _script(cli, f'{raised}exec {shlex.join(words)} "$@"\n')
        argv = [
            *("--engine", "docs"),
            *("--branch", _BRANCH),
            *("--worktree", str(self.copy)),
            *("--main-repo", str(self.main_repo)),
            *("--plugin-dir", str(_PLUGIN_DIR)),
            *("--flows", str(flows)),
            *("--log", str(self._log)),
            *("--formatter", "cat"),
            "--",
            str(cli),
        ]
        return argv, sessions

    def _head(self) -> str:
        return git(self.copy, "rev-parse", "HEAD").strip()

    def _drive(self, answer: tuple[int, str, str], sessions: Path, before: str) -> Drive:
        refused = self._refused.read_text(encoding="utf-8") if self._refused.exists() else ""
        assert refused == "", f"the drive asked for another commit: {refused}"
        commits = tuple(
            Commit(
                git(self.copy, "show", "-s", "--format=%s", sha).strip(),
                tuple(git(self.copy, "show", "--format=", "--name-only", sha).splitlines()),
            )
            for sha in git(
                self.copy, "log", "--reverse", "--format=%H", f"{before}..HEAD"
            ).splitlines()
        )
        return Drive(answer, _prompts(sessions), commits)


def _script(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(0o755)


def _started(sessions: Path) -> bool:
    return sessions.exists() and sessions.read_text(encoding="utf-8").endswith("\n")


def _prompts(sessions: Path) -> tuple[str, ...]:
    if not sessions.exists():
        return ()
    prompts = []
    for line in sessions.read_text(encoding="utf-8").splitlines():
        argv = json.loads(line)
        assert argv[argv.index("--agent") + 1] == _REVIEWER
        prompts.append(str(argv[argv.index("-p") + 1]))
    return tuple(prompts)
