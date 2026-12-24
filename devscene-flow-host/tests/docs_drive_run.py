"""The rule this module exists to enforce: the suites that drive the docs phase end to end share one
planted run, whose commits are real git commits of only the paths `commit-on-branch.sh` →
`--artifact` gives the artifact, with the ledger under `--flip`.

`DocsDriveRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` cut from
a `main` that holds `docs/setup.md` and `docs/usage.md`, and `docs/INDEX.md` with `index`; and the
main checkout `main`, carrying `fake_launcher.py`'s launcher, whose one round passes, a push stub
and the commit wrapper below. The table is the Run gates, docs and statistics rows over the real
graphs and the real `plugin/`, all read only; `ledger` plants the entries that table does not own,
`Do`, `Dc` and `D` among them, resolved. The agents are `fake_planning_agent.py`'s: `writer` is the
`docs-writer`'s script, the survey's sessions and the documents' in one order, and `reviewer` the
`docs-reviewer`'s; `writes` and `reviews` build their entries, and `overloaded` and `no_result` the
two sessions that read as `undelivered`.
- `drive` runs `run_engine` in this process. `drive_killed` runs it as a process of its own, this
  file's `main`, and asserts that it died of `SIGKILL`.
- The wrapper skips a record that does not exist, refuses a document that is no regular file, and
  answers exit `3` when nothing is staged, as the real one does. Both stubs log their calls to one
  `calls.log`.
- `on_commit` gives the nth call of one artifact kind an action: `refuse` stages its paths and exits
  `1`; `stop` writes the run's `STOP` file once the commit landed; `kill` kills the driver with
  `SIGKILL` once the commit landed, before the driver reads an answer.
- `merge_main` merges a new commit of `main` into the branch.
- `section_list` is a list of several runs' sections, each a `survey_section`; `moved` is an earlier
  section's entry once this run took its target over. `since_commands` and `whole_branch_commands`
  are the two command pairs a docs prompt may carry.
- `phase_off_question` is the whole question of a docs row that found its phase off.
- `after`, given to `drive`, is written in the run copy when the drive logs its Run gates row
  resolved, which is before the docs row runs: a signal file planted there halts the docs row.
- `reset_copy` is the stall watchdog's reset, `harness-run-lib.sh` → `hr_run_reset_var`: a tracked
  file goes back to `HEAD`'s, an untracked one stays. `fresh_checkout` leaves the run copy as a new
  checkout of its branch: every untracked and ignored file is gone too, the saved walk and the
  progress record included.

`DocsClosingRun` is `observed_run.py`'s run, driven by the command itself with every row and the
end-of-run checks, its docs entry `Dd` open and its ledger recording `docs=true`; its wrapper takes
the two docs artifact kinds too. `docs` is `phases.docs` in the run copy.

Deliberately not covered:
- The real wrapper's refusals, its cut of a long subject and its push: the `cli` suite's.
"""

import asyncio
import json
import os
import signal
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, Literal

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
from observed_run import WRITES_STATISTICS, ObservedRun, PlantedCheck
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_TABLE: Final = (RUN_GATES_PHASE, DOCS_SURVEY_PHASE, STATISTICS_PHASE)
_BRANCH: Final = "feat_x"
_DEADLINE_SECONDS: Final = 60.0
_COMMAND_FILE: Final = "command.json"
STATE: Final = "harness-runs"
STOP: Final = "harness-runs/STOP"
PAUSE: Final = "harness-runs/PAUSE"
CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
LIST: Final = "harness-runs/docs_catalog/feat_x_doc_targets.md"
STATISTICS: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
LEDGER: Final = "harness-runs/flow_progress/feat_x_progress.md"
ROUND_1: Final = "user_review round 1"
ROUND_2: Final = "user_review round 2"
SURVEY_WALK: Final = "harness-runs/.flow_walker_state/task_docs_survey/feat_x.json"
SHA: Final = "0123456789abcdef0123456789abcdef01234567"

G_SUBJECT: Final = "chore: Flow progress G for feat_x"
LIST_SUBJECT: Final = "chore: Record docs targets for feat_x"
DD_SUBJECT: Final = "chore: Flow progress Dd for feat_x"
STATISTICS_SUBJECT: Final = "chore: Add branch statistics for feat_x"
PLANTED: Final = ["plant the run branch", "plant the base"]
LIST_CALL: Final = "commit --artifact docs-targets --push"
LIST_FLIP_CALL: Final = "commit --artifact docs-targets --flip Dd --push"
TICK_CALL: Final = "commit --artifact ledger-flip --entry Dd --push"
STATISTICS_CALL: Final = "commit --artifact statistics --flip Ds --push"

# What `landed` gives for the commits that are the same in every drive.
LIST_COMMIT: Final = (LIST_SUBJECT, [LIST])
DD_COMMIT: Final = (DD_SUBJECT, [LEDGER])
STATISTICS_COMMIT: Final = (STATISTICS_SUBJECT, [STATISTICS, LEDGER])

PRODUCT: Final = ("src/a.py",)
BASE_DOCUMENTS: Final[Mapping[str, str]] = {
    "docs/setup.md": "# Setup\n\nThe old flag.\n",
    "docs/usage.md": "# Usage\n\nThe old usage.\n",
}
BASE_INDEX: Final = "# Index\n\n- setup\n- usage\n"

# A target's entry in the list, less its mark.
GUIDE: Final = "`guide` · new · docs/guide.md\n  - reason: a new command\n  - hints: src/a.py\n"
SETUP: Final = "`setup` · update · docs/setup.md\n  - reason: a flag was renamed\n  - hints:\n"
INDEX: Final = (
    "`index` · update · docs/INDEX.md\n  - reason: documents written in this section\n  - hints:\n"
)


def target(slug: str, action: str, path: str, reason: str, hints: str) -> dict[str, object]:
    return {
        "slug": slug,
        "action": action,
        "output_path": path,
        "reason": reason,
        "entry_hints": hints,
    }


GUIDE_TARGET: Final = target("guide", "new", "docs/guide.md", "a new command", "src/a.py")
SETUP_TARGET: Final = target("setup", "update", "docs/setup.md", "a flag was renamed", "")

_STATISTICS_ENTRY: Final[Mapping[str, object]] = {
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

GATES_LINES: Final = [
    "[gates-drive] G: round 1 runs its gates",
    "[gates-drive] [G · gates · round 1] → run-test-suite.sh",
    "[gates-drive] [G · gates · round 1] pass",
    f"[gates-drive] G: ledger entry G ticked: {SHA} {G_SUBJECT}",
]
GATES_RESOLVED: Final = "[run-drive] phase task_run_gates: resolved"
DOCS_RESOLVED: Final = "[run-drive] phase task_docs_survey: resolved"
HEARTBEAT: Final = "[docs-drive] [D · docs survey · iter 0] → docs-writer"
LIST_COMMITTED: Final = f"[docs-drive] D: docs target list committed: {SHA} {LIST_SUBJECT}"
DD_TICKED: Final = f"[docs-drive] D: ledger entry Dd ticked: {SHA} {DD_SUBJECT}"
PHASE_OFF_LINE: Final = "[docs-drive] D: no docs survey: phases.docs is off"
DD_SKIPPED: Final = f"[docs-drive] D: ledger entry Dd skipped: {SHA} {DD_SUBJECT}"
PARKED_LINE: Final = (
    "[docs-drive] PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
)
ALL_RESOLVED: Final = [
    GATES_RESOLVED,
    DOCS_RESOLVED,
    "[run-drive] phase task_branch_statistics: resolved",
    "[run-drive] hand-off: next done",
]
STATISTICS_LINES: Final = [
    GATES_RESOLVED,
    DOCS_RESOLVED,
    "[stats-drive] [D · statistics · iter 0] → statistics-plan-writer",
    f"[stats-drive] D: branch statistics committed: {SHA} {STATISTICS_SUBJECT}",
    *ALL_RESOLVED,
]

# Called as `--repo <worktree> --artifact <kind> [--flip <id> | --entry <id>] [--path <p>]…
# [--push]`.
_WRAPPER: Final = (
    "#!/usr/bin/env bash\n"
    'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
    'printf \'commit %s\\n\' "${*:3}" >>"$here/calls.log"\n'
    'cd "$2" || exit 1\n'
    'kind="$4"\n'
    'nth="$(grep -c -- "^commit --artifact $kind " "$here/calls.log")"\n'
    'action=""\n'
    'if [ -f "$here/on-$kind-$nth" ]; then action="$(cat "$here/on-$kind-$nth")"; fi\n'
    'flip=""; entry=""; pushed=no; paths=(); previous=""\n'
    'for word in "$@"; do\n'
    '  case "$previous" in\n'
    '    --flip) flip="$word" ;;\n'
    '    --entry) entry="$word" ;;\n'
    '    --path) paths+=("$word") ;;\n'
    "  esac\n"
    '  if [ "$word" = --push ]; then pushed=yes; fi\n'
    '  previous="$word"\n'
    "done\n"
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    'case "$kind" in\n'
    f"  docs-targets) subject='{LIST_SUBJECT}'; paths+=({LIST}) ;;\n"
    "  docs-document)\n"
    '    document="${paths[0]}"\n'
    '    if [ ! -f "$document" ]; then\n'
    "      echo \"error: refusing to commit: --path '$document' is not a regular file\"\n"
    "      exit 1\n"
    "    fi\n"
    '    word=new; if g cat-file -e "HEAD:$document" 2>/dev/null; then word=update; fi\n'
    '    subject="docs: $word $(sed -n \'s/^# //p\' "$document" | head -n 1)"\n'
    f"    paths+=({LIST})\n"
    "    ;;\n"
    f"  statistics) subject='{STATISTICS_SUBJECT}'; paths+=({STATISTICS}) ;;\n"
    f'  ledger-flip) subject="chore: Flow progress $entry for feat_x"; paths+=({LEDGER}) ;;\n'
    '  *) echo "error: unexpected artifact $kind"; exit 1 ;;\n'
    "esac\n"
    'for path in "${paths[@]}"; do\n'
    '  if [ -e "$path" ]; then g add -- "$path" || exit 1; fi\n'
    "done\n"
    'if [ "$action" = refuse ]; then echo "error: the branch moved"; exit 1; fi\n'
    "flipped=none\n"
    'if [ -n "$flip" ]; then\n'
    f'  sed "s/^- \\[ \\] $flip\\./- [x] $flip./" {LEDGER} >"$here/ticked.md"\n'
    f'  cat "$here/ticked.md" >{LEDGER}\n'
    f'  flipped="$(grep "^- \\[x\\] $flip\\." {LEDGER})"\n'
    f"  g add -- {LEDGER}\n"
    "fi\n"
    "if g diff --cached --quiet; then\n"
    "  echo 'error: nothing to commit'\n"
    "  exit 3\n"
    "fi\n"
    'files="$(g diff --cached --name-only | grep -c .)"\n'
    'g commit -q -m "$subject" >&2 || exit 1\n'
    f'if [ "$action" = stop ]; then : >{STOP}; fi\n'
    'if [ "$action" = kill ]; then kill -9 "$PPID"; exit 1; fi\n'
    f'printf \'commit_sha: {SHA}\\nsubject: %s\\nfiles_committed: %s\\n\' "$subject" "$files"\n'
    'printf \'plan_flipped: none\\nledger_flipped: %s\\npushed: %s\\n\' "$flipped" "$pushed"\n'
)
_PUSH: Final = (
    "#!/usr/bin/env bash\n"
    'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
    "printf 'push\\n' >>\"$here/calls.log\"\n"
)


# --- the agents' scripts ------------------------------------------------------------------------


def surveys(*targets: Mapping[str, object], stop: bool = False) -> dict[str, object]:
    """`stop`, here and below, has the session leave the run's `STOP` file behind."""
    return {
        "return": {"outcome": "targets", "targets": [dict(each) for each in targets]},
        "writes": _stop_file(stop),
    }


def writes(
    path: str, text: str, *, notes: Sequence[str] = (), stop: bool = False
) -> dict[str, object]:
    document: dict[str, object] = {"outcome": "written", "doc_path": path}
    if notes:
        document["notes"] = list(notes)
    return {"return": document, "writes": {path: text, **_stop_file(stop)}}


def reviews(
    slug: str,
    n: int = 0,
    *,
    outcome: Literal["PASS", "FAIL"] = "PASS",
    summary: str = "accurate",
    missed: Sequence[str] = (),
    stop: bool = False,
) -> dict[str, object]:
    findings = review_file(slug, n)
    document: dict[str, object] = {
        "outcome": outcome,
        "findings_file": findings,
        "summary": summary,
    }
    if missed:
        document["missed_docs"] = list(missed)
    return {
        "return": document,
        "writes": {findings: f"verdict: {outcome}\n{summary}\n", **_stop_file(stop)},
    }


def overloaded(files: Mapping[str, str] | None = None) -> dict[str, object]:
    """`files`, here and below, is what the session left on disk before it ended."""
    return {"overloaded": True, "writes": dict(files or {})}


def no_result(files: Mapping[str, str] | None = None) -> dict[str, object]:
    return {"no_result": True, "writes": dict(files or {})}


def _stop_file(stop: bool) -> dict[str, str]:
    return {STOP: ""} if stop else {}


# --- the expected texts -------------------------------------------------------------------------


def review_file(slug: str, n: int = 0) -> str:
    return f"harness-runs/docs_catalog/reviews/{slug}/review_{n}.md"


def target_list(surveyed: str, *entries: tuple[str, str]) -> str:
    """Each entry is its mark and its text, `GUIDE` or one like it."""
    return (
        "# Documentation targets — feat_x\n\n"
        "## Survey — task\n"
        f"- surveyed: {surveyed}\n"
        "- result: targets\n" + "".join(f"- [{mark}] {text}" for mark, text in entries)
    )


def survey_section(run: str, surveyed: str, *entries: tuple[str, str]) -> str:
    """`run` is `task`, `ROUND_1` or `ROUND_2`; each entry is as in `target_list`."""
    return f"## Survey — {run}\n- surveyed: {surveyed}\n- result: targets\n" + "".join(
        f"- [{mark}] {text}" for mark, text in entries
    )


def nothing_section(surveyed: str, reason: str) -> str:
    return f"## Survey — task\n- surveyed: {surveyed}\n- result: none\n- reason: {reason}\n"


def section_list(*sections: str) -> str:
    return "\n".join(["# Documentation targets — feat_x\n", *sections])


def moved(text: str) -> tuple[str, str]:
    return "-", f"{text}  - cause: moved to task\n"


_EXCLUDED: Final = (
    "':(top,exclude)harness-runs/*feat_x*' ':(top,exclude)harness-runs/docs_catalog/reviews/*'"
)


def since_commands(since: str, end: str) -> tuple[str, str]:
    commits = f"{since}..{end} --not main -- {_EXCLUDED}"
    return (
        f"git log -c --name-only --no-renames --format= {commits}",
        f"git log -c -p --format=%h {commits}",
    )


def whole_branch_commands(end: str) -> tuple[str, str]:
    commits = f"main...{end} -- {_EXCLUDED}"
    return f"git diff --name-only --no-renames {commits}", f"git diff {commits}"


def phase_off_question(flow: str, entry: str, *, live: str, recorded: str = "true") -> str:
    return (
        "# The docs phase was found off at switched_off\n"
        "\n"
        f"Raised by: {flow} switched_off (script-driven planning)\n"
        "\n"
        "The docs phase was found off at `switched_off`, and the run's docs entry is still open:\n"
        "\n"
        "```text\n"
        f"{entry}: the run recorded phases.docs as {recorded};"
        f" devscene.config.json now has {live}\n"
        "```\n"
        "\n"
        "The run goes on by the value of `phases.docs` in the run copy's `devscene.config.json`,"
        " never by the words of your answer. Pick one:\n"
        "\n"
        "- **With the documents:** set `phases.docs` to `true` in that file, commit the change to"
        " the branch, then answer.\n"
        "- **Without them:** leave `phases.docs` at `false`, then answer. The run records the phase"
        " as off, marks the docs entry as skipped and finishes without documents.\n"
        "\n"
        "A value that is neither `true` nor `false` must be set to one of the two, and the change"
        " committed, before you answer; otherwise the run asks again. Commit in the run's working"
        " copy for a local run, or push the commit to the branch for a GitHub job.\n"
        "\n"
        "## Q1 — Is `phases.docs` set to what this run should do?\n"
        "\n"
        "Answering re-runs `switched_off`, which reads the value again: `true` writes the"
        " documents, `false` finishes the run without them."
    )


def ledger(*, g: str = "x", dd: str, ds: str, docs: str = "true") -> str:
    """`docs` is what the run recorded of `phases.docs`."""
    flows = ("task_run_gates", "task_docs_survey", "task_branch_statistics")
    return (
        "# Flow progress\n\n## Run mode\n- skipped: none\n"
        f"- phases: parity=false, qa=false, docs={docs}\n"
        f"- graph-hash: {run_digest(_FLOWS, flows)}\n\n"
        "## Phases\n"
        "- [x] C.      Code review\n"
        f"- [{g}] G.      Run gates passed\n"
        f"- [{dd}] Dd.     Docs phase resolved\n"
        f"- [{ds}] Ds.     Branch statistics resolved\n"
        "- [x] Do.     Improvement observations resolved\n"
        "- [x] Dc.     Clarification digest resolved\n"
        "- [x] D.      Run complete\n"
    )


def document_call(slug: str, path: str) -> str:
    return (
        f"commit --artifact docs-document --path {path} "
        "--path harness-runs/docs_catalog/needs_review.md "
        f"--path harness-runs/docs_catalog/reviews/{slug} --push"
    )


def session_lines(node: str, slug: str, path: str, *, iteration: int = 0) -> list[str]:
    agent = "docs-reviewer" if node == "review" else "docs-writer"
    return [
        f"[docs-drive] [D · docs {node} · iter {iteration}] → {agent}",
        f"[docs-drive] D: docs target {slug}: {path}",
    ]


def committed_line(slug: str, subject: str) -> str:
    return f"[docs-drive] D: docs target {slug} committed: {SHA} {subject}"


def document_lines(slug: str, path: str, subject: str) -> list[str]:
    """A document whose first review passes."""
    return [
        *session_lines("write", slug, path),
        *session_lines("review", slug, path),
        committed_line(slug, subject),
    ]


def totals_line(written: int, skipped: int = 0) -> str:
    return f"[docs-drive] D: docs phase: {written} written, {skipped} skipped, 0 open"


# --- the run ------------------------------------------------------------------------------------


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _config(*, docs: bool) -> str:
    return json.dumps(
        {
            "defaultBranch": "main",
            "stateDir": STATE,
            "scriptsDir": "scripts",
            "layers": [{"name": "cli", "path": "cli", "conventions": "c.md"}],
            "phases": {"docs": docs},
            "docs": {"root": "docs"},
        }
    )


def _run_engine(tmp_path: Path, lines: list[str], after: Sequence[str] = ()) -> EngineOutcome:
    def narrator(prefix: str) -> "_Narrator":
        return _Narrator(lines, prefix, [tmp_path / "copy" / rel for rel in after])

    command = json.loads((tmp_path / _COMMAND_FILE).read_text(encoding="utf-8"))
    request = EngineRequest(
        branch=_BRANCH,
        worktree=tmp_path / "copy",
        main_repo=tmp_path / "main",
        plugin_dir=_PLUGIN_DIR,
        log_path=tmp_path / "logs" / "engine.log",
        formatter="true",
        plugin_dir_added=False,
        command=tuple(command),
        shared_args=(),
        environ={**os.environ, "PD_GATE_POLL_SECS": "0", "HARNESS_JOB_DEADLINE_EPOCH": ""},
        venv=None,
        scratch=tmp_path / "scratch",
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


class DocsDriveRun:
    """`changed` is what the branch changed; `docs` is `phases.docs`; `dd` is `Dd`'s mark; `index`
    puts `docs/INDEX.md` in the docs tree."""

    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
        changed: Sequence[str] = PRODUCT,
        docs: bool = True,
        dd: str = " ",
        index: bool = False,
    ) -> None:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.setenv("PD_BACKOFF_SECS", "0")
        self._tmp_path = tmp_path
        self.worktree = tmp_path / "copy"
        self._config = _write(self.worktree / "devscene.config.json", _config(docs=docs))
        documents = {**BASE_DOCUMENTS, **({"docs/INDEX.md": BASE_INDEX} if index else {})}
        base = [_write(self.worktree / rel, text) for rel, text in documents.items()]
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [self._config, *base], "plant the base")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        planted = _write(self.worktree / LEDGER, ledger(g=" ", dd=dd, ds=" "))
        paths = [_write(self.worktree / name, "changed\n") for name in changed]
        commit(self.worktree, [planted, *paths], "plant the run branch")
        main = tmp_path / "main"
        fake_launcher.plant_launcher(
            main, self.worktree, STATE, _BRANCH, [fake_launcher.pending("pass")]
        )
        self._scripts = main / fake_launcher.SCRIPTS_DIR
        for name, text in (("commit-on-branch.sh", _WRAPPER), ("push-branch.sh", _PUSH)):
            _write(self._scripts / name, text).chmod(0o755)
        (tmp_path / "scratch").mkdir()
        self._agent_log = tmp_path / "agent-calls.jsonl"
        command = fake_planning_agent.plant(
            tmp_path,
            {
                "calls_log": str(self._agent_log),
                "returns": {
                    "docs-writer": [dict(entry) for entry in writer],
                    "docs-reviewer": [dict(entry) for entry in reviewer],
                    "statistics-plan-writer": [dict(_STATISTICS_ENTRY)],
                },
            },
        )
        _write(tmp_path / _COMMAND_FILE, json.dumps(command))
        self.lines: list[str] = []
        self.consumed: tuple[int, ...] = ()
        self.held: tuple[int, ...] = ()

    # --- driving --------------------------------------------------------------------------------

    def drive(self, *, after: Sequence[str] = ()) -> tuple[str, str | None]:
        """The outcome's kind and next entry; `self.lines` holds this drive's lines, `self.consumed`
        and `self.held` its pairs."""
        self.lines = []
        outcome = _run_engine(self._tmp_path, self.lines, after)
        self.consumed, self.held = outcome.consumed, outcome.held
        return outcome.kind, outcome.next_entry

    def drive_killed(self) -> None:
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), str(self._tmp_path)],
            capture_output=True,
            text=True,
            timeout=_DEADLINE_SECONDS,
            check=False,
        )
        assert result.returncode == -signal.SIGKILL, result.stderr

    # --- changing the run -----------------------------------------------------------------------

    def on_commit(self, kind: str, nth: int, action: Literal["refuse", "stop", "kill"]) -> None:
        """`nth` counts the calls of `kind` over every drive, from 1."""
        _write(self._scripts / f"on-{kind}-{nth}", action)

    def clear_stop(self) -> None:
        self.clear(STOP)

    def clear(self, relative: str) -> None:
        (self.worktree / relative).unlink()

    def answer(self, n: int) -> None:
        self.leave({f"{CLARIFICATIONS}/answer_{n}.md": "Done.\n"})

    def reset_copy(self) -> None:
        git(self.worktree, "read-tree", "--reset", "-u", "HEAD")

    def fresh_checkout(self) -> None:
        git(self.worktree, "reset", "-q", "--hard", "HEAD")
        git(self.worktree, "clean", "-q", "-ffdx")

    def leave(self, files: Mapping[str, str]) -> None:
        """Each text at its path in the run copy, uncommitted."""
        for rel, text in files.items():
            _write(self.worktree / rel, text)

    def land(self, files: Mapping[str, str], message: str) -> None:
        self.leave(files)
        commit(self.worktree, [self.worktree / rel for rel in files], message)

    def merge_main(self, files: Mapping[str, str], message: str) -> None:
        """`files` in a new commit of `main`, `message` its subject, and a merge of it."""
        git(self.worktree, "checkout", "-q", "main")
        self.land(files, message)
        git(self.worktree, "checkout", "-q", _BRANCH)
        git(self.worktree, "merge", "-q", "--no-ff", "--no-edit", "main")

    def switch_docs(self, on: bool) -> None:
        commit(
            self.worktree,
            [_write(self._config, _config(docs=on))],
            f"turn docs {'on' if on else 'off'}",
        )

    # --- reading --------------------------------------------------------------------------------

    def sessions(self) -> list[object]:
        """The agent of every session the fake CLI was started for, over every drive."""
        return [call["agent"] for call in fake_planning_agent.read_calls(self._agent_log)]

    def prompts(self) -> list[str]:
        return [str(call["prompt"]) for call in fake_planning_agent.read_calls(self._agent_log)]

    def calls(self) -> list[str]:
        """Every stub call after the gates' own tick and push."""
        calls = (self._scripts / "calls.log").read_text(encoding="utf-8").splitlines()
        assert calls[:2] == ["commit --artifact ledger-flip --entry G", "push"]
        return calls[2:]

    def subjects(self) -> list[str]:
        """Newest first."""
        return git(self.worktree, "log", "--format=%s").splitlines()

    def landed(self) -> list[tuple[str, list[str]]]:
        """The subject and the files of every commit after the gates' tick, oldest first."""
        ids = git(self.worktree, "log", "--reverse", "--format=%H").split()
        after = ids[ids.index(self.commit_of(G_SUBJECT)) + 1 :]
        return [
            (git(self.worktree, "show", "-s", "--format=%s", each).strip(), self.files_of(each))
            for each in after
        ]

    def commit_id(self, revision: str) -> str:
        return git(self.worktree, "rev-parse", revision).strip()

    def commit_of(self, subject: str) -> str:
        """The id of the one commit with `subject`."""
        lines = git(self.worktree, "log", "--format=%H %s").splitlines()
        (found,) = [line[:40] for line in lines if line[41:] == subject]
        return found

    def files_of(self, revision: str) -> list[str]:
        return git(self.worktree, "show", "--format=", "--name-only", revision).splitlines()

    def every_committed_file(self) -> set[str]:
        return set(git(self.worktree, "log", "--format=", "--name-only").split())

    def committed(self, relative: str, revision: str = "HEAD") -> str:
        return git(self.worktree, "show", f"{revision}:{relative}")

    def list_on_disk(self) -> bool:
        return (self.worktree / LIST).exists()

    def status(self) -> str:
        return git(self.worktree, "status", "--porcelain", "--untracked-files=all")

    def uncommitted_docs(self) -> list[str]:
        """The status lines of the docs tree and the docs catalog."""
        return git(
            self.worktree,
            "status",
            "--porcelain",
            "--untracked-files=all",
            "--",
            "docs",
            "harness-runs/docs_catalog",
        ).splitlines()

    def questions(self) -> list[str]:
        directory = self.worktree / STATE / "clarifications"
        return sorted(path.name for path in directory.rglob("question_*.md"))

    def question(self, n: int) -> str:
        return (self.worktree / CLARIFICATIONS / f"question_{n}.md").read_text(encoding="utf-8")


class _Narrator:
    def __init__(self, lines: list[str], prefix: str, after: Sequence[Path]) -> None:
        self._lines = lines
        self._prefix = prefix
        self._after = after

    def __call__(self, line: str) -> None:
        self._lines.append(self._prefix + line)
        if self._prefix + line == GATES_RESOLVED:
            for path in self._after:
                path.touch()


_UNKNOWN_KIND: Final = '  *) echo "error: unexpected artifact $kind"; exit 1 ;;\n'
_DOCS_KINDS: Final = (
    f"  docs-targets) subject='{LIST_SUBJECT}'; paths=({LIST}) ;;\n"
    "  docs-document)\n"
    '    subject="docs: new $(sed -n \'s/^# //p\' "${given[0]}" | head -n 1)"\n'
    f'    paths=("${{given[@]}}" {LIST}) ;;\n'
)


class DocsClosingRun(ObservedRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
        docs: bool,
        checks: Sequence[PlantedCheck] = (),
    ) -> None:
        super().__init__(
            tmp_path,
            monkeypatch,
            {
                "docs-writer": writer,
                "docs-reviewer": reviewer,
                "statistics-plan-writer": [WRITES_STATISTICS],
            },
            planned=True,
            complete_open=True,
            checks=checks,
        )
        wrapper = self.main / "bin" / "commit-on-branch.sh"
        text = wrapper.read_text(encoding="utf-8")
        assert text.count(_UNKNOWN_KIND) == 1
        wrapper.write_text(text.replace(_UNKNOWN_KIND, _DOCS_KINDS + _UNKNOWN_KIND), "utf-8")
        self.land_fixed_reviews()
        recorded = self.committed(LEDGER).replace(", docs=false ", ", docs=true ")
        assert ", docs=true " in recorded
        self.land({LEDGER: recorded}, "record docs as on")
        self.reopen("Dd")
        self.switch_docs(docs)

    def switch_docs(self, on: bool) -> None:
        config = json.loads(self.committed("devscene.config.json"))
        config["phases"]["docs"] = on
        config["docs"] = {"root": "docs"}
        self.land(
            {"devscene.config.json": json.dumps(config)}, f"turn docs {'on' if on else 'off'}"
        )

    def question(self) -> str:
        """The run's one question."""
        assert self.questions() == ["question_1.md"], self.log()
        return (self.worktree / CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")


def main(arguments: list[str]) -> int:
    _run_engine(Path(arguments[0]), [])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
