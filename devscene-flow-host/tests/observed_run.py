"""The rule this module exists to enforce: the suites that drive the improvement observations
and the clarification digest end to end share one planted run, whose commits are real git commits of
only the paths `unit-commit-lib.sh` → `ucl_artifact` gives the artifact, with the ledger under
`--flip`.

`ObservedRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` cut from
`main`; the main checkout `main`, carrying the commit wrapper below and `drive_scripts.py`'s push,
restore and screen fakes; the home directory `home`; and an agent CLI running
`fake_planning_agent.py` over `returns`. The graphs and `plugin/` are this checkout's, read only.
The ledger is planted with `Dc` `[x]`, so the clarification-digest row runs nothing and the
observations' commits stay the newest, unless `digest_open` plants it `[ ]`; and with `D` `[x]`, so
a drive that reaches the end hands off `done`, unless `complete_open` plants it `[ ]`. `closed`
plants `Ds` and `Do` `[x]`, so a drive that gets past the Run gates hands off `done` with no
closing row run. `E` is `[-]`, unless `qa_open` plants it `[ ]`. The ledger's
`## Run mode` carries `- phases:` and `- remote-skipped:` as the configuration plants them, and a
`- graph-hash:` over the setup and phase tables' flows, taken from `host/phases.py`.
- `drive` runs the command's `main` in this process and `child` runs it as a process of its own,
  killed on leaving the `with` block if it still runs. `drive` ends by asserting that no committed
  version of the observations file or of the digest names one of `machine_paths`.
- The wrapper skips a path that does not exist and answers exit `3` when nothing is staged, as the
  real one does. A marker file beside it, set by `mark`, changes one answer: `refuse-<kind>` refuses
  that artifact; `refuse-once-<kind>` refuses its first commit only, removing itself;
  `push-fails` reports `pushed: failed` for the closing step's commit; `kill-driver` kills the
  driver with `SIGKILL` at that commit, once, before anything is staged, and `kill-driver-digest`
  does so at the digest's commit; `lock-<kind>`, on a call of that kind carrying `--push`, stages
  its paths without ticking the ledger, prints `error: a ref lock is held — the given paths are
  left staged` and exits `4`, while a call without `--push` answers as usual;
  `kill-driver-end-of-run` kills the driver as `kill-driver` does, at the `end-of-run-fixes` commit.
- The `end-of-run-fixes` artifact commits its `--path` values, at least one, as
  `chore: Apply end-of-run fixes for feat_x`.
- `plant_gates` plants `fake_launcher.py`'s launcher beside the wrapper, playing the steps given,
  and returns its record of calls. Without it the main checkout has no launcher.
- `checks` configures `endOfRunChecks` in the main checkout alone and plants each check's scripts
  under its `bin/`, a `None` script left out; the run copy then ignores its walk state and its
  clarifications, as an adopting repository does. With no `checks` none of this is planted.
- The `run-summary` artifact commits `harness-runs/run_summaries/feat_x.md` as
  `chore: Add run summary for feat_x`.
- A fake `run-summary.sh` beside the wrapper, called as `write feat_x` from the run copy, writes
  `harness-runs/run_summaries/feat_x.md` and prints `written: <path>`, or `unchanged: <path>` when
  the file already holds a `## Task run` line, then `## Task run` and
  `**Outcome:** ready for review`, exiting `0`; the `summary-fails` marker makes it print
  `run-summary: planted failure` on stderr and exit `2`, and `summary-names-home` adds the line
  `Log: <home>/run.log` to the file it writes.
- `--unit review_plan_file` commits `--plan`, its folder, `--extra` and the `--flip`ped ledger.
- The `run-reports` artifact is refused as an unknown one unless `commits_run_reports` planted the
  `commits-run-reports` marker, so the suites written before the drive committed the run reports
  record keep their commit order; refused, the record stays untracked in the run copy.

Deliberately not covered:
- The real wrapper's stage set and tick: the `cli` suite's.
"""

import contextlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

import fake_launcher
import fake_planning_agent
from devscene_flow_host.commands.run_driver import main
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES
from drive_scripts import (
    FINISHED_STORY_INDEX,
    plant_clean_review_indexes,
    plant_drive_scripts,
    run_digest,
)
from fake_launcher import LauncherStep
from round_fixtures import FAIL_BODY, commit, git, plant_review

BRANCH: Final = "feat_x"
STATE: Final = "harness-runs"
OBSERVATIONS: Final = "harness-runs/improvement_observations/feat_x.md"
DIGEST: Final = "harness-runs/clarification_digests/feat_x.md"
LEDGER: Final = "harness-runs/flow_progress/feat_x_progress.md"
STATISTICS: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
STORY_INDEX: Final = "harness-runs/story_plans/feat_x_story_plan.md"
RUN_REPORTS: Final = "harness-runs/run_summaries/feat_x_reports.json"
RUN_REPORTS_SUBJECT: Final = "chore: Record run reports for feat_x"
OBSERVATIONS_SUBJECT: Final = "chore: Log improvement observations for feat_x"
STATISTICS_SUBJECT: Final = "chore: Add branch statistics for feat_x"
DO_SUBJECT: Final = "chore: Flow progress Do for feat_x"
DIGEST_SUBJECT: Final = "chore: Record clarification digest for feat_x"
DC_SUBJECT: Final = "chore: Flow progress Dc for feat_x"
END_OF_RUN_SUBJECT: Final = "chore: Apply end-of-run fixes for feat_x"
SESSIONS_HEADING: Final = "## Agent sessions of this drive"
CLOSING_HEADINGS: Final = (
    "## A unit needed three or more review rounds",
    "## A phase or reviewer changed nothing",
    "## A unit's commit changed only its index",
    "## A unit was closed without a fix",
)
DEADLINE_SECONDS: Final = 60.0
_POLL_SECONDS: Final = 0.02
_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_RUN_FLOWS: Final = tuple(phase.flow for phase in SETUP_TABLES["task"] + PHASE_TABLES["task"])
_LEDGER_TEMPLATE: Final = (
    "# Flow progress — feat_x   (engine: task)\n\n"
    "## Run mode\n- skipped: none\n"
    "- phases: parity=true, qa=false, docs=false   (from devscene.config.json, read at this write;"
    " an unset flag is false)\n"
    "- remote-skipped: none   (from the launch prompt's headless-run clause, read at this write;"
    " `none` for a session started from a terminal)\n"
    "- graph-hash: {digest}\n\n"
    "## Planning\n"
    "- [x] P0. Untrusted input screened\n"
    "- [{plan}] P1. Task plan converged\n"
    "- [-] P2. UI-test plan converged\n"
    "- [{plan}] P3. Plans committed & pushed\n\n"
    "## Implementation\n"
    "- [x] A.      Tasks implemented\n"
    "- [-] A1.5g.  Branch parity review resolved\n"
    "- [-] A1.5f.  Parity findings fixed\n"
    "- [x] A2g.    Branch architecture review resolved\n"
    "- [x] A2f.    Architecture findings fixed\n"
    "- [x] Bg.     Branch review generated & committed\n"
    "- [x] Bm.     Review-plan meta-review PASS\n"
    "- [x] C.      Code-review findings fixed\n"
    "- [x] C2g.    Skeptic review resolved\n"
    "- [x] C2m.    Skeptic meta-review PASS\n"
    "- [x] C2f.    Skeptic findings fixed\n"
    "- [{qa}] E.      QA passed\n"
    "- [x] G.      Run gates passed\n"
    "- [-] Dd.     Docs phase resolved\n"
    "- [{closing}] Ds.     Branch statistics resolved\n"
    "- [{closing}] Do.     Improvement observations resolved\n"
    "- [{dc}] Dc.     Clarification digest resolved\n"
    "- [{d}] D.      Run complete\n"
)
# Called as `--repo <worktree> --artifact <kind> [--round <n>] [--entry <id>] [--flip <id>]
# [--path <p>]… [--push]`, or `--repo <worktree> --unit review_plan_file --plan <index>
# [--extra <dir>] [--flip <id>]`.
_WRAPPER: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
cd "$2" || exit 1
kind="$4"
round=""; entry=""; flip=""; plan=""; extra=""; pushed=no; push=no; previous=""
given=()
for word in "$@"; do
  case "$previous" in
    --round) round="$word" ;;
    --entry) entry="$word" ;;
    --flip) flip="$word" ;;
    --plan) plan="$word" ;;
    --extra) extra="$word" ;;
    --path) given+=("$word") ;;
  esac
  if [ "$word" = --push ]; then pushed=yes; push=yes; fi
  previous="$word"
done
if [ -f "$here/refuse-$kind" ]; then echo "error: refused"; exit 1; fi
if [ -f "$here/refuse-once-$kind" ]; then
  rm "$here/refuse-once-$kind"
  echo "error: refused"; exit 1
fi
closing=no
if [ "$kind" = observations ] && [ -n "$flip" ]; then closing=yes; fi
kill_marker=""
if [ "$closing" = yes ]; then kill_marker=kill-driver; fi
if [ "$kind" = clarification-digest ]; then kill_marker=kill-driver-digest; fi
if [ "$kind" = end-of-run-fixes ]; then kill_marker=kill-driver-end-of-run; fi
if [ -n "$kill_marker" ] && [ -f "$here/$kill_marker" ]; then
  rm "$here/$kill_marker"
  kill -9 "$PPID"
  exit 1
fi
if [ "$closing" = yes ] && [ -f "$here/push-fails" ]; then pushed=failed; fi
s=harness-runs
ledger="$s/flow_progress/feat_x_progress.md"
plan=("$s/story_plans/feat_x_story_plan.md" "$s/task_plan_reviews/feat_x"
  "$s/business_parity_reviews/feat_x" "$s/architecture_reviews/feat_x")
case "$kind" in
  ledger) subject="chore: Add flow-progress ledger for feat_x"; paths=("$ledger") ;;
  ledger-flip) subject="chore: Flow progress $entry for feat_x"; paths=("$ledger") ;;
  plan-round) subject="chore: Plan round $round for feat_x"; paths=("${plan[@]}") ;;
  plan-round-partial)
    subject="chore: Plan round $round partial for feat_x"; paths=("${plan[@]}") ;;
  task-plan) subject="chore: Add task plan for feat_x"; paths=("${plan[@]}") ;;
  statistics)
    subject="chore: Add branch statistics for feat_x"
    paths=("$s/branch_statistics/feat_x/statistics.md") ;;
  observations)
    subject="chore: Log improvement observations for feat_x"
    paths=("$s/improvement_observations/feat_x.md") ;;
  clarification-digest)
    subject="chore: Record clarification digest for feat_x"
    paths=("$s/clarification_digests/feat_x.md") ;;
  run-reports)
    if [ ! -f "$here/commits-run-reports" ]; then
      echo "error: unexpected artifact $kind"; exit 1
    fi
    subject="chore: Record run reports for feat_x"
    paths=("$s/run_summaries/feat_x_reports.json") ;;
  run-summary)
    subject="chore: Add run summary for feat_x"
    paths=("$s/run_summaries/feat_x.md") ;;
  end-of-run-fixes)
    if [ "${#given[@]}" -eq 0 ]; then echo "error: no --path"; exit 2; fi
    subject="chore: Apply end-of-run fixes for feat_x"
    paths=("${given[@]}") ;;
  review_plan_file)
    subject="chore: add code review for feat_x"
    paths=("$plan" "${plan%.md}")
    if [ -n "$extra" ]; then paths+=("$extra"); fi ;;
  *) echo "error: unexpected artifact $kind"; exit 1 ;;
esac
g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
if [ "$push" = yes ] && [ -f "$here/lock-$kind" ]; then
  for path in "${paths[@]}"; do
    if [ -e "$path" ]; then g add -- "$path" || exit 1; fi
  done
  echo "error: a ref lock is held — the given paths are left staged"; exit 4
fi
flipped=none
if [ -n "$flip" ]; then
  sed "s/^- \[ \] $flip\./- [x] $flip./" "$ledger" >"$here/ticked.md"
  cat "$here/ticked.md" >"$ledger"
  flipped="$(grep "^- \[x\] $flip\." "$ledger")"
  paths+=("$ledger")
fi
for path in "${paths[@]}"; do
  if [ -e "$path" ]; then g add -- "$path" || exit 1; fi
done
if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi
files="$(g diff --cached --name-only | grep -c .)"
g commit -q -m "$subject" >&2 || exit 1
echo "commit_sha: $(g rev-parse HEAD)"
echo "subject: $subject"
echo "files_committed: $files"
echo "plan_flipped: none"
echo "ledger_flipped: $flipped"
echo "pushed: $pushed"
"""
# Called as `write feat_x`, from the run copy.
_SUMMARY_SCRIPT: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
if [ -f "$here/summary-fails" ]; then echo "run-summary: planted failure" >&2; exit 2; fi
file=harness-runs/run_summaries/feat_x.md
if [ -f "$file" ] && grep -qx '## Task run' "$file"; then
  verb=unchanged
else
  mkdir -p "$(dirname "$file")" || exit 2
  printf '# Run summary — feat_x\n\n## Task run\n\n**Outcome:** ready for review\n' >"$file"
  if [ -f "$here/summary-names-home" ]; then echo "Log: $HOME/run.log" >>"$file"; fi
  verb=written
fi
echo "$verb: $file"
echo "## Task run"
echo "**Outcome:** ready for review"
"""

WRITES_STATISTICS: Final[Mapping[str, object]] = {
    "return": {
        "outcome": "written",
        "statistics_file": STATISTICS,
        "story_points_total": 10,
        "issue_cost_total": 0,
        "story_plan_tasks": 1,
        "user_review_issues": 0,
        "success_rate": "n/a",
        "status": "pre-user-review",
    },
    "writes": {STATISTICS: "# Statistics\n"},
}


def writes_plan(
    *,
    denials: int = 0,
    stale: Sequence[str] = (),
    writes: Mapping[str, str] | None = None,
    captures: Mapping[str, str] | None = None,
) -> dict[str, object]:
    """The plan writer's entry: it writes a finished story index, so no unit is left to run."""
    document: dict[str, object] = {
        "outcome": "returned",
        "story_file": STORY_INDEX,
        "task_files_dir": "harness-runs/task_plans/feat_x/",
        "tasks_count": 1,
        "story_points_total": 1,
    }
    if stale:
        document["corpus_staleness"] = list(stale)
    return {
        "return": document,
        "denials": denials,
        "writes": {STORY_INDEX: FINISHED_STORY_INDEX, **(writes or {})},
        "captures": dict(captures or {}),
    }


def refused_block(evidence: str, total: int) -> str:
    return (
        "## Agent sessions had refused tool calls\n"
        "- **category:** tooling-gap\n"
        f"- **evidence:** {evidence}\n"
        f"- **cost this run:** {total} refused tool call(s)\n"
    )


def headings(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("## ")]


@dataclass(frozen=True)
class Answer:
    status: int
    stdout: str
    stderr: str


@dataclass(frozen=True)
class PlantedCheck:
    """One `endOfRunChecks` entry over `bin/<name>-check.sh` and `bin/<name>-fix.sh`, each holding
    the bash given; `None` plants no script there."""

    name: str
    check: str | None
    fix: str | None

    def entry(self) -> dict[str, str]:
        return {
            "name": self.name,
            "check": f"bin/{self.name}-check.sh",
            "fix": f"bin/{self.name}-fix.sh",
        }


class ObservedRun:
    """`planned` leaves only the closing steps to drive; `closed` leaves the statistics and
    observations rows nothing to run; `qa_open` leaves `E` for the setup row to skip; `digest_open`
    leaves the clarification-digest row to run; `complete_open` leaves the
    run-complete row to run; `commits_run_reports` lets the wrapper commit the run reports
    record; `checks` are the end-of-run checks the main checkout configures."""

    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        *,
        planned: bool = False,
        closed: bool = False,
        qa_open: bool = False,
        digest_open: bool = False,
        complete_open: bool = False,
        commits_run_reports: bool = False,
        checks: Sequence[PlantedCheck] = (),
    ) -> None:
        self._tmp_path = tmp_path
        self.worktree = tmp_path / "copy"
        self.main = tmp_path / "main"
        self.home = tmp_path / "home"
        self.log_path = tmp_path / "logs" / "run.log"
        scratch = tmp_path / "scratch"
        for directory in (self.worktree, self.home, self.log_path.parent, scratch):
            directory.mkdir()
        # A killed driver leaves its scratch directory behind; here it is under `tmp_path`.
        self._child_environ = {"TMPDIR": str(scratch)}
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("PD_BACKOFF_SECS", "0")
        monkeypatch.setenv("HOME", str(self.home))
        monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH", raising=False)

        document: dict[str, object] = {
            "defaultBranch": "main",
            "stateDir": STATE,
            "scriptsDir": "bin",
            "layers": [{"name": "general", "path": ".", "conventions": "c.md"}],
            "phases": {"parity": True, "qa": False, "docs": False},
        }
        config = json.dumps(document)
        planted = {"devscene.config.json": config}
        if checks:
            document["endOfRunChecks"] = [check.entry() for check in checks]
            planted[".gitignore"] = f"{STATE}/.flow_walker_state\n{STATE}/clarifications/\n"
        self._scripts = self.main / "bin"
        _write(self.main / "devscene.config.json", json.dumps(document))
        for check in checks:
            entry = check.entry()
            for rel, text in ((entry["check"], check.check), (entry["fix"], check.fix)):
                if text is not None:
                    self.plant_script(rel, text)
        _write(self._scripts / "commit-on-branch.sh", _WRAPPER).chmod(0o755)
        _write(self._scripts / "run-summary.sh", _SUMMARY_SCRIPT).chmod(0o755)
        self.record_dir = tmp_path / "scripts"
        plant_drive_scripts(self._scripts, self.record_dir, branch=BRANCH)
        if commits_run_reports:
            self.mark("commits-run-reports")

        git(self.worktree, "init", "-q", "-b", "main")
        self.land(planted, "chore: Plant the configuration")
        git(self.worktree, "checkout", "-q", "-b", BRANCH)
        ledger = _LEDGER_TEMPLATE.format(
            digest=run_digest(_FLOWS, _RUN_FLOWS),
            plan="x" if planned else " ",
            closing="x" if closed else " ",
            qa=" " if qa_open else "-",
            dc=" " if digest_open else "x",
            d=" " if complete_open else "x",
        )
        seed = {LEDGER: ledger, f"{STATE}/task_prompts/feat_x_task_prompt.md": "# Task prompt\n"}
        if planned:
            seed[STORY_INDEX] = FINISHED_STORY_INDEX
        self.land(seed, "chore: Plant the run")

        agent = tmp_path / "agent"
        agent.mkdir()
        self._agent_log = agent / "calls.jsonl"
        command = fake_planning_agent.plant(
            agent,
            {
                "calls_log": str(self._agent_log),
                "returns": {name: list(entries) for name, entries in returns.items()},
            },
        )
        # `exec`, so the fake's parent is the driver.
        self._cli = _write(
            agent / "agent-cli", f'#!/usr/bin/env bash\nexec {shlex.join(command)} "$@"\n'
        )
        self._cli.chmod(0o755)

    # --- planting -------------------------------------------------------------------------------

    def land(self, files: Mapping[str, str], message: str) -> None:
        paths = [_write(self.worktree / rel, text) for rel, text in files.items()]
        commit(self.worktree, paths, message)

    def clarify(self, files: Mapping[str, str]) -> None:
        """Each text at its path under the branch's clarification directory, uncommitted."""
        for rel, text in files.items():
            _write(self.worktree / STATE / "clarifications" / BRANCH / rel, text)

    def land_clean_reviews(self) -> None:
        paths = [self.worktree / rel for rel in plant_clean_review_indexes(self.worktree, BRANCH)]
        commit(self.worktree, paths, "chore: add code review for feat_x")

    def land_fixed_reviews(self) -> None:
        """Each review listed one finding, and its fix changed a source file."""
        for directory, stem, words in (
            ("architecture_branch_reviews", "arch_review", "Architecture review finding"),
            ("code_reviews", "code_review", "Code review finding"),
            ("skeptic_reviews", "skeptic_review", "Skeptic review finding"),
        ):
            self.land(
                {f"{STATE}/{directory}/feat_x_{stem}.md": _findings("1")},
                "chore: add code review for feat_x",
            )
            self.land({f"src/{stem}.py": "x\n"}, f"fix: {words} 1 — Fix it")

    def land_counted_conditions(self) -> None:
        """One committed cause for each of `CLOSING_HEADINGS`."""
        self.land_clean_reviews()
        self.land(
            {f"{STATE}/code_reviews/feat_x_code_review.md": _findings("1", "2")},
            "chore: add code review for feat_x",
        )
        self.land(
            {f"{STATE}/notes_1.md": "x\n"},
            "fix: Code review finding 1 — Fix it\n\nmark Finding 1 done — i.md",
        )
        self.land(
            {f"{STATE}/notes_2.md": "x\n"},
            "fix: Code review finding 2 — Fix it\n\nrecord disposition of Finding 2 — refused",
        )
        folder = self.worktree / STATE / "review_plan_reviews" / BRANCH
        rounds = [plant_review(folder, n, FAIL_BODY) for n in range(3)]
        commit(self.worktree, rounds, "chore: add code review for feat_x")

    def plant_script(self, rel: str, text: str) -> None:
        """A script of the main checkout, which the end-of-run step runs through `bash`."""
        _write(self.main / rel, text)

    def plant_gates(self, *steps: LauncherStep) -> Path:
        config = self.main / "devscene.config.json"
        planted = config.read_text(encoding="utf-8")
        record = fake_launcher.plant_launcher(self.main, self.worktree, STATE, BRANCH, steps)
        # `plant_launcher` writes its own configuration and scripts directory.
        config.write_text(planted, encoding="utf-8")
        launcher = fake_launcher.launcher_of(self.main)
        launcher.rename(self._scripts / launcher.name)
        return record

    def mark(self, name: str) -> None:
        _write(self._scripts / name, "")

    def reopen(self, *entries: str) -> None:
        """Lands the ledger with each named entry `[ ]`."""
        ledger = self.committed(LEDGER)
        for entry in entries:
            pattern = rf"^- \[.\] {re.escape(entry)}\."
            ledger = re.sub(pattern, f"- [ ] {entry}.", ledger, flags=re.M)
        self.land({LEDGER: ledger}, "chore: Reopen ledger entries")

    # --- driving --------------------------------------------------------------------------------

    def _argv(self) -> list[str]:
        flags = {
            "--engine": "task",
            "--branch": BRANCH,
            "--worktree": str(self.worktree),
            "--main-repo": str(self.main),
            "--plugin-dir": str(_PLUGIN_DIR),
            "--flows": str(_FLOWS),
            "--log": str(self.log_path),
            "--formatter": "true",
        }
        return [*(word for pair in flags.items() for word in pair), "--", str(self._cli)]

    def drive(self) -> Answer:
        out, err = io.StringIO(), io.StringIO()
        status = main(self._argv(), stdout=out, stderr=err)
        self.assert_no_machine_path()
        return Answer(status, out.getvalue(), err.getvalue())

    @contextlib.contextmanager
    def child(self) -> Iterator[subprocess.Popen[str]]:
        process = subprocess.Popen(
            [sys.executable, "-m", "devscene_flow_host.commands.run_driver", *self._argv()],
            env={**os.environ, **self._child_environ},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            yield process
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def wait_for_file(self, process: subprocess.Popen[str], ready: Callable[[str], bool]) -> None:
        """Returns once `ready` holds for the observations file's text while `process` runs."""
        path = self.worktree / OBSERVATIONS
        deadline = time.monotonic() + DEADLINE_SECONDS
        text = ""
        while time.monotonic() < deadline and process.poll() is None:
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            if ready(text):
                assert process.poll() is None, "the drive ended before the file was read"
                return
            time.sleep(_POLL_SECONDS)
        raise AssertionError(f"the file never reached the awaited state:\n{text}\n{self.log()}")

    # --- reading --------------------------------------------------------------------------------

    def sessions(self) -> list[object]:
        return [call["agent"] for call in fake_planning_agent.read_calls(self._agent_log)]

    def log(self, prefix: str = "") -> str:
        if not self.log_path.exists():
            return ""
        lines = self.log_path.read_text(encoding="utf-8").splitlines(keepends=True)
        return "".join(line for line in lines if line.startswith(prefix))

    def on_disk(self) -> str:
        return (self.worktree / OBSERVATIONS).read_text(encoding="utf-8")

    def committed(self, rel: str = OBSERVATIONS) -> str:
        return git(self.worktree, "show", f"HEAD:{rel}")

    def committed_mark(self, entry: str) -> str:
        """The mark of one ledger entry at `HEAD`."""
        lines = self.committed(LEDGER).splitlines()
        return next(line[3] for line in lines if line[5:].startswith(f" {entry}."))

    def subjects(self) -> list[str]:
        """Newest first."""
        return git(self.worktree, "log", "--format=%s").splitlines()

    def files_of(self, revision: str) -> list[str]:
        return git(self.worktree, "show", "--format=", "--name-only", revision).splitlines()

    def questions(self) -> list[str]:
        directory = self.worktree / STATE / "clarifications"
        return sorted(path.name for path in directory.rglob("question_*.md"))

    def machine_paths(self) -> set[str]:
        roots = (self.worktree, self.main, self.home, self._tmp_path, Path(tempfile.gettempdir()))
        return {str(path) for root in roots for path in (root, root.resolve())}

    def assert_no_machine_path(self) -> None:
        for rel in (OBSERVATIONS, DIGEST):
            for revision in git(self.worktree, "log", "--format=%H", "--", rel).split():
                text = git(self.worktree, "show", f"{revision}:{rel}")
                assert [path for path in self.machine_paths() if path in text] == [], text


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _findings(*ids: str) -> str:
    entries = "".join(f"{n}. [x] **Finding {k}** — Fix it\n" for n, k in enumerate(ids, start=1))
    return f"# Review\n\n## Phase 2 Readiness — Ordered Fix List\n\n{entries}"
