"""The rule this module exists to enforce: the suites that drive a docs catalog run end to end share
one planted run, driven through `devscene-run-driver --engine docs` over the real graphs, the real
`plugin/` and the real screen script. Its only sessions are the screen's reviewer and the
`docs-writer` and `docs-reviewer` sessions the drive scripts, and its only commits a re-screened
checklist edit, a document's, in a run with a `check` the end-of-run fixes and, in a run with
`summary_script`, the run summary's section: a drive that launches another agent, or one of those
two more often than scripted, or asks for another commit, fails its case. So does a drive with a
commit that ticks a box whose document is not in the same tree. `TICKED_CHECKLIST` has every box
ticked, the `INDEX`'s included, so a run over it has nothing to write.

`DocsCatalogRun` plants, under `tmp_path`: the run copy `copy`, a git repository on `feat_x` holding
a committed configuration with `projectName` at `Acme`, `phases.docs` on, `docs.root` at `docs`,
`phases.parity` as `parity` says and, unless `reference_name` is `None`, `parity.referenceName` at
it, the state directory's committed `docs_catalog/README.md`, as `init` leaves one, the committed
`documents` and, unless `checklist` is `None`, the committed checklist; and the main checkout
`main`, carrying the same configuration, the commit wrapper below, a screen script that hands every
call to the real `prompt-injection-screen.sh`, and `drive_scripts.py`'s push and restore fakes.
- `check` is an end-of-run check, configured and scripted in the main checkout alone; the run copy
  then ignores the run's own state files in `_IGNORED`, as an adopting repository does. With no
  `check` none of this is planted, and the wrapper refuses an `end-of-run-fixes` commit as it does
  any other artifact it does not know.
- `set_docs_phase` commits the configuration with `phases.docs` on or off in the run copy alone.
- `drive` runs `main` once in this process. `killed_drive` runs it as a process of its own, holds
  the reviewer open, and ends the driver with `SIGKILL` once that session has started.
- `drive_until_killed` runs it as a process of its own too, which must die of `SIGKILL`: at `cut`, a
  docs agent's session that writes `leaving` and never answers, or at the commit
  `kill_at_document_commit` or `kill_at_fix_commit` names.
- Every drive, a child process's included, runs with `PD_BACKOFF_SECS` at `0`.
- `Reviewer` scripts every screen session of one drive: `steps` are `fake_claude.py`'s, and each
  path in `raises` is created, empty, before the session says anything. `answers` is a session that
  returns a verdict.
- `docs_writer` and `docs_reviewer` script those agents' sessions of one drive, in order, as
  `fake_planning_agent.py`'s entries; `docs_drive_run.py` → `writes` builds a writer's and `reviews`
  here a reviewer's.
- `clone_afresh` makes `copy` a new clone of the run copy's branch, so only what was committed is
  in it.
- The wrapper commits, for `rescreened-input`, the `--path` files alone, under the subject
  `unit-commit-lib.sh` → `ucl_artifact` gives; for `docs-catalog-document`, the document, the
  checklist and each other `--path` that exists, under `docs: ` and the document's first heading.
  It refuses a document that is no regular file, and answers exit `3` when nothing is staged, as
  the real one does. `document_calls` holds every document call. `refuse_document_commits` makes it
  refuse the calls named, counted from 1 over every drive, once their paths are staged.
  `kill_at_document_commit` makes one of them end the driver instead, before anything is staged or
  right after the commit landed.
- Whatever it commits, a file staged before the call stays staged and out of the commit, as with
  the real one.
- For `end-of-run-fixes` the wrapper commits the `--path` values, at least one, alone, under
  `chore: Apply end-of-run fixes for feat_x`. `kill_at_fix_commit` makes the next such call end the
  driver instead, once, before anything is staged or right after the commit landed.
- `summary_script` plants a fake `run-summary.sh` in the main checkout and lets the wrapper commit
  `run-summary`. Without it the main checkout has no such script, so a drive that ends with every
  box ticked logs that the section was not written and goes on, and the wrapper refuses that commit
  as it does any other artifact it does not know.
- The fake takes `write-docs feat_x` alone and refuses any other call with exit 1. It appends
  `DOCS_SECTION` to `SUMMARY` in its working directory, after `SUMMARY_TITLE` when there is no file,
  unless the file holds the section's heading; then it prints `written: <path>` or
  `unchanged: <path>` and `DOCS_SECTION`. `summary_script_calls` is every call's arguments.
  `fail_summary_script` makes every later call exit 2 and change nothing, and
  `leave_section_unfixed` ends the section every later call writes and prints with a line `UNFIXED`.
- For `run-summary` the wrapper commits `SUMMARY` alone, under `chore: Add run summary for feat_x`.
  `summary_commit_calls`, `refuse_summary_commits` and `kill_at_summary_commit` are to these calls
  what `document_calls`, `refuse_document_commits` and `kill_at_document_commit` are to a
  document's, counted apart from them.
- `left_open_lines` is every line of the drive log that says an entry stays open, `check_lines`
  every line of the end-of-run step, and `summary_lines` every line that says what became of the
  section, all over every drive.
- `started` is every session of every drive, in launch order; a stand-in that plays the agents
  itself adds its own. `scripted_answers` is what the sessions `drive` would launch leave and say,
  per agent and in order, the screen's one answer serving every screen of a drive. It fails on a
  script only a real session can play.
- `outcome_of` is what a run did and left, in values two runs planted at different places share: the
  run copy's path reads `<copy>` and the main checkout's `<main>`. It fails on a refused commit and
  on a commit that ticks a box without its document, as a drive does.

Deliberately not covered:
- The real `run-summary.sh`: what the section says, its refusal of an open entry, and on
  `unchanged:` the section the file holds, where the fake prints `DOCS_SECTION`. The
  `devscene-run-report` suite holds them.
- The real wrapper's other refusals, its cut of a long subject and its push: the `cli` suite's.
"""

import io
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

import pytest

import fake_claude
import fake_planning_agent
from devscene_flow_host.commands.run_driver import main
from drive_scripts import plant_drive_scripts
from fix_plan_drive_run import Cut
from observed_run import PlantedCheck
from round_fixtures import commit, git
from session_events import init_event, result_event, return_block

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _CHECKOUT / "cli" / "templates" / "scripts"
_PLUGIN_DIR: Final = _CHECKOUT / "plugin"
_BRANCH: Final = "feat_x"
_CONFIG: Final = "devscene.config.json"
_README: Final = "state/docs_catalog/README.md"
_TICKED_BOX: Final = re.compile(r"^- \[x\] `[^`]+` · \S+ · (\S+)$", re.MULTILINE)
_DEADLINE_SECONDS: Final = 60.0
_DRIVER: Final = (sys.executable, "-m", "devscene_flow_host.commands.run_driver")
_POLL_SECONDS: Final = 0.02

FLOWS: Final = _SCRIPTS / "flows"
CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
NEEDS_REVIEW: Final = "state/docs_catalog/needs_review.md"
PARITY_GAPS: Final = "state/docs_catalog/parity_gaps.md"
_REVIEWS: Final = "state/docs_catalog/reviews"
_PROGRESS: Final = "state/.flow_walker_state/docs_progress/feat_x.json"
PAIRS: Final = "state/clarifications/feat_x"
SCREEN_REVIEWER: Final = "devscene:prompt-injection-reviewer"
DOCS_WRITER: Final = "devscene:docs-writer"
DOCS_REVIEWER: Final = "devscene:docs-reviewer"
REFUSED: Final = "refused"
REF_LOCK: Final = "ref-lock"
_KILL_BEFORE: Final = "kill-before"
_KILL_AFTER: Final = "kill-after"
_KILL_FIXES: Final = "end-of-run-fixes"
_CHECKS_PREFIX: Final = "[checks-drive] "
_SECTION_LINE: Final = "[catalog-drive] docs: "
SUMMARY: Final = "state/run_summaries/feat_x.md"
SUMMARY_TITLE: Final = "# Run summary — feat_x\n"
DOCS_HEADING: Final = "## Docs catalog run"
DOCS_SECTION: Final = f"{DOCS_HEADING}\n\n**Outcome:** every document written\n"
_UNFIXED_LINE: Final = "UNFIXED\n"
_IGNORED: Final = (
    "state/.dispatch_counter\nstate/.flow_walker_state\nstate/clarifications/\nstate/scratch/\n"
    "state/STOP\nstate/AUTONOMOUS_STOP\nstate/PAUSE\nstate/PAUSE_ACK\nstate/PAUSE_PROGRESS.md\n"
)
TICKED_CHECKLIST: Final = (
    "- [x] `setup` · concept · docs/concepts/setup.md\n"
    "      title: Setup\n"
    "      entry: usecases: install\n"
    "- [x] `search` · feature · docs/features/search.md\n"
    "      title: Search\n"
    "      entry: usecases: search ; screen: src/search\n"
    "- [x] `index` · concept · docs/INDEX.md\n"
    "      title: Docs Index\n"
    "      entry: every document above\n"
)

# Called as `--repo <copy> --artifact <kind> [--path <p>]… [--push]`. `$fixes` is the kind only a
# run with a check commits and `$summary` the one only a run with `summary_script` does, each empty
# in a run without.
_WRAPPER: Final = (
    'repo="$2"; refusal=""\n'
    'given=(); previous=""\n'
    'for word in "$@"; do\n'
    '  if [ "$previous" = --path ]; then given+=("$word"); fi\n'
    '  previous="$word"\n'
    "done\n"
    'case "$4" in\n'
    "  rescreened-input)\n"
    "    subject='chore: Commit re-screened input edit for feat_x'\n"
    '    paths=("${given[@]}")\n'
    "    ;;\n"
    "  docs-catalog-document)\n"
    '    printf \'%s\\n\' "${*:3}" >>"$calls"\n'
    '    planned="$refusals/$(grep -c . "$calls")"\n'
    '    if [ -f "$planned" ]; then refusal="$(cat "$planned")"; fi\n'
    '    document="${given[0]}"\n'
    '    if [ ! -f "$repo/$document" ]; then\n'
    "      echo \"error: refusing to commit: --path '$document' is not a regular file\"\n"
    "      exit 1\n"
    "    fi\n"
    '    subject="docs: $(sed -n \'s/^# //p\' "$repo/$document" | head -n 1)"\n'
    f'    paths=("$document" {CHECKLIST})\n'
    '    for path in "${given[@]:1}"; do\n'
    '      if [ -e "$repo/$path" ]; then paths+=("$path"); fi\n'
    "    done\n"
    "    ;;\n"
    '  "$fixes")\n'
    '    if [ "${#given[@]}" -eq 0 ]; then echo "error: no --path"; exit 2; fi\n'
    "    subject='chore: Apply end-of-run fixes for feat_x'\n"
    '    paths=("${given[@]}")\n'
    f'    if [ -f "$refusals/{_KILL_FIXES}" ]; then\n'
    f'      refusal="$(cat "$refusals/{_KILL_FIXES}")"; rm "$refusals/{_KILL_FIXES}"\n'
    "    fi\n"
    "    ;;\n"
    '  "$summary")\n'
    '    printf \'%s\\n\' "${*:3}" >>"$summary_calls"\n'
    '    planned="$refusals/run-summary-$(grep -c . "$summary_calls")"\n'
    '    if [ -f "$planned" ]; then refusal="$(cat "$planned")"; fi\n'
    "    subject='chore: Add run summary for feat_x'\n"
    f"    paths=({SUMMARY})\n"
    "    ;;\n"
    "  *)\n"
    '    printf \'%s\\n\' "${*:3}" >>"$refused"\n'
    '    echo "error: unexpected artifact $4"; exit 1\n'
    "    ;;\n"
    "esac\n"
    'g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    f'if [ "$refusal" = {_KILL_BEFORE} ]; then kill -9 "$PPID"; exit 1; fi\n'
    'g add -- "${paths[@]}" || exit 1\n'
    'case "$refusal" in\n'
    f'  {REFUSED}) echo "error: the commit was refused"; exit 1 ;;\n'
    f'  {REF_LOCK}) echo "error: the ref is locked"; exit 4 ;;\n'
    "esac\n"
    "staged=()\n"
    'while IFS= read -r path; do staged+=("$path"); done \\\n'
    '  < <(g diff --cached --name-only --no-renames -- "${paths[@]}")\n'
    'files="${#staged[@]}"\n'
    'if [ "$files" -eq 0 ]; then echo "error: nothing to commit"; exit 3; fi\n'
    'g commit -q -m "$subject" --only -- "${staged[@]}" >&2 || exit 1\n'
    f'if [ "$refusal" = {_KILL_AFTER} ]; then kill -9 "$PPID"; exit 1; fi\n'
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$(g rev-parse HEAD)" "$subject"\n'
    "printf 'files_committed: %s\\n' \"$files\"\n"
    "printf 'plan_flipped: none\\nledger_flipped: none\\npushed: yes\\n'\n"
)
_SUMMARY_SCRIPT: Final = (
    'printf \'%s\\n\' "$*" >>"$calls"\n'
    'if [ "$*" != "write-docs feat_x" ]; then\n'
    '  echo "run-summary: unexpected call $*" >&2; exit 1\n'
    "fi\n"
    'if [ -e "$failing" ]; then echo "run-summary: planted failure" >&2; exit 2; fi\n'
    f"file={SUMMARY}; section={shlex.quote(DOCS_SECTION)}\n"
    f'if [ -e "$unfixed" ]; then section="$section"{shlex.quote(_UNFIXED_LINE)}; fi\n'
    f'if grep -qxF -- {shlex.quote(DOCS_HEADING)} "$file" 2>/dev/null; then\n'
    "  printf 'unchanged: %s\\n' \"$file\"\n"
    "else\n"
    '  if [ ! -e "$file" ]; then\n'
    '    mkdir -p "$(dirname "$file")"\n'
    f"    printf '%s' {shlex.quote(SUMMARY_TITLE)} >\"$file\"\n"
    "  fi\n"
    '  printf \'\\n%s\' "$section" >>"$file"\n'
    "  printf 'written: %s\\n' \"$file\"\n"
    "fi\n"
    "printf '%s' \"$section\"\n"
)
# Appends the session's argv as one JSON line, then becomes the fake session.
_RECORDER: Final = (
    "import json, os, sys\n"
    "with open(sys.argv[1], 'a', encoding='utf-8') as handle:\n"
    "    handle.write(json.dumps(sys.argv[5:]) + '\\n')\n"
    "os.execv(sys.argv[2], sys.argv[2:])\n"
)
# Copies the cut's files into the run copy, then ends its parent, the driver.
_CUT: Final = (
    "import os, shutil, signal\n"
    "shutil.copytree({leaving!r}, {copy!r}, dirs_exist_ok=True)\n"
    "os.kill(os.getppid(), signal.SIGKILL)\n"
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


def review_file(slug: str, n: int = 0) -> str:
    return f"state/docs_catalog/reviews/{slug}/review_{n}.md"


def reviews(
    slug: str,
    n: int = 0,
    *,
    outcome: Literal["PASS", "FAIL"] = "PASS",
    summary: str = "accurate",
) -> dict[str, object]:
    findings = review_file(slug, n)
    return {
        "return": {"outcome": outcome, "findings_file": findings, "summary": summary},
        "writes": {findings: f"verdict: {outcome}\n{summary}\n"},
    }


@dataclass(frozen=True)
class Commit:
    subject: str
    files: tuple[str, ...]


@dataclass(frozen=True)
class Session:
    agent: str
    prompt: str


@dataclass(frozen=True)
class Drive:
    """`answer` is the exit status, stdout and stderr; `prompts` has one item per screen session and
    `documents` one per session of the two docs agents, each in launch order; `commits` is oldest
    first."""

    answer: tuple[int, str, str]
    prompts: tuple[str, ...]
    commits: tuple[Commit, ...]
    documents: tuple[Session, ...] = ()


@dataclass(frozen=True)
class ScriptedAnswer:
    """What one session writes, each text at its path, the files it deletes, those it makes
    executable, and the reply it ends with."""

    writes: Mapping[str, str]
    reply: str
    deletes: Sequence[str] = ()
    executables: Sequence[str] = ()


def scripted_answers(
    reviewer: Reviewer = SAFE,
    *,
    docs_writer: Sequence[Mapping[str, object]] = (),
    docs_reviewer: Sequence[Mapping[str, object]] = (),
) -> dict[str, list[ScriptedAnswer]]:
    return {
        SCREEN_REVIEWER: [ScriptedAnswer({}, _screen_reply(reviewer))],
        DOCS_WRITER: [_docs_answer(entry) for entry in docs_writer],
        DOCS_REVIEWER: [_docs_answer(entry) for entry in docs_reviewer],
    }


def _screen_reply(reviewer: Reviewer) -> str:
    assert not reviewer.raises, "only a real session raises files"
    events = [json.loads(str(step["stdout"])) for step in reviewer.steps]
    (reply,) = [event["result"] for event in events if event["type"] == "result"]
    return str(reply)


def _docs_answer(entry: Mapping[str, object]) -> ScriptedAnswer:
    assert entry.keys() <= {"return", "writes"}, f"only a real session plays {sorted(entry)}"
    document, written = entry["return"], entry.get("writes", {})
    assert isinstance(document, Mapping) and isinstance(written, Mapping)
    return ScriptedAnswer(dict(written), return_block(document))


@dataclass(frozen=True)
class LandedCommit:
    """`tree` is every file of the commit's tree with its mode and blob."""

    subject: str
    files: tuple[str, ...]
    tree: tuple[str, ...]


@dataclass(frozen=True)
class Outcome:
    """`commits` is the branch's, oldest first and the planted one included. `documents`,
    `registers` and `reviews` are the texts on disk by path, and `uncommitted` the status lines of
    the docs tree and the docs catalog. A text is `None` where there is no file."""

    prompts: tuple[Session, ...]
    commits: tuple[LandedCommit, ...]
    checklist: str
    documents: Mapping[str, str]
    registers: Mapping[str, str | None]
    reviews: Mapping[str, str]
    summary: str | None
    progress: str | None
    uncommitted: tuple[str, ...]


@dataclass(frozen=True)
class _Launch:
    """`argv` is the command's arguments, `sessions` the log its sessions write, and `scripted` how
    many sessions each docs agent has a script for."""

    argv: list[str]
    sessions: Path
    scripted: Mapping[str, int]


class DocsCatalogRun:
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        checklist: str | None = TICKED_CHECKLIST,
        documents: Mapping[str, str] | None = None,
        parity: bool = False,
        reference_name: str | None = None,
        check: PlantedCheck | None = None,
        summary_script: bool = False,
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
        self._calls = tmp_path / "document-calls.log"
        self._refusals = tmp_path / "refusals"
        self._summary_commits = tmp_path / "summary-commit-calls.log"
        self._script_calls = tmp_path / "summary-script-calls.log"
        self._script_fails = tmp_path / "summary-script-fails"
        self._section_unfixed = tmp_path / "summary-section-unfixed"
        self._drives = 0
        self.started: list[Session] = []
        self._parity = parity
        self._reference_name = reference_name
        planted_dirs = (self.copy, self.main_repo, self._sessions, self._scratch, self._refusals)
        for directory in planted_dirs:
            directory.mkdir()
        for root, configured in ((self.copy, None), (self.main_repo, check)):
            config = self._config(docs=True, check=configured)
            (root / _CONFIG).write_text(config, encoding="utf-8")
        bin_dir = self.main_repo / "bin"
        plant_drive_scripts(bin_dir, tmp_path / "records", branch=_BRANCH)
        screen = shlex.quote(str(_SCRIPTS / "prompt-injection-screen.sh"))
        _script(bin_dir / "prompt-injection-screen.sh", f'exec bash {screen} "$@"\n')
        refused = f"refused={shlex.quote(str(self._refused))}\n"
        calls = f"calls={shlex.quote(str(self._calls))}\n"
        refusals = f"refusals={shlex.quote(str(self._refusals))}\n"
        fixes = f"fixes={'' if check is None else 'end-of-run-fixes'}\n"
        summary = (
            f"summary={'run-summary' if summary_script else ''}\n"
            f"summary_calls={shlex.quote(str(self._summary_commits))}\n"
        )
        settings = refused + calls + refusals + fixes + summary
        _script(bin_dir / "commit-on-branch.sh", settings + _WRAPPER)
        if summary_script:
            _script(
                bin_dir / "run-summary.sh",
                f"calls={shlex.quote(str(self._script_calls))}\n"
                f"failing={shlex.quote(str(self._script_fails))}\n"
                f"unfixed={shlex.quote(str(self._section_unfixed))}\n" + _SUMMARY_SCRIPT,
            )
        git(self.copy, "init", "-q", "-b", _BRANCH)
        texts = {_README: "# Docs catalog\n", **(documents or {})}
        if checklist is not None:
            texts[CHECKLIST] = checklist
        if check is not None:
            texts[".gitignore"] = _IGNORED
            entry = check.entry()
            for script, body in ((entry["check"], check.check), (entry["fix"], check.fix)):
                if body is not None:
                    _script(self.main_repo / script, body)
        for relative, text in texts.items():
            self.write(relative, text)
        planted = [self.copy / relative for relative in (_CONFIG, *texts)]
        commit(self.copy, planted, "fixture")

    # --- the run copy ---------------------------------------------------------------------------

    def write(self, relative: str, text: str) -> None:
        path = self.copy / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self, relative: str) -> str:
        return (self.copy / relative).read_bytes().decode("utf-8")

    def committed(self, relative: str, revision: str = "HEAD") -> str:
        return git(self.copy, "show", f"{revision}:{relative}")

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def set_docs_phase(self, *, on: bool) -> None:
        self.write(_CONFIG, self._config(docs=on))
        commit(self.copy, [self.copy / _CONFIG], f"turn docs {'on' if on else 'off'}")

    def _config(self, *, docs: bool, check: PlantedCheck | None = None) -> str:
        document: dict[str, object] = {
            "projectName": "Acme",
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": "bin",
            "phases": {"parity": self._parity, "qa": False, "docs": docs},
            "docs": {"root": "docs"},
        }
        if self._reference_name is not None:
            document["parity"] = {"referenceName": self._reference_name}
        if check is not None:
            document["endOfRunChecks"] = [check.entry()]
        return json.dumps(document)

    def answer(self, n: int, text: str) -> None:
        self.write(f"{PAIRS}/answer_{n}.md", text)

    def questions(self) -> list[str]:
        return sorted(path.name for path in (self.copy / PAIRS).rglob("question_*.md"))

    def document_calls(self) -> list[str]:
        """What follows `--repo <copy>` in every document commit call, over every drive."""
        return _lines(self._calls)

    def refuse_document_commits(self, refusals: Mapping[int, str]) -> None:
        """Each call's number to `REFUSED` or `REF_LOCK`."""
        for call, kind in refusals.items():
            (self._refusals / str(call)).write_text(kind, encoding="utf-8")

    def kill_at_document_commit(self, call: int, *, landed: bool) -> None:
        kind = _KILL_AFTER if landed else _KILL_BEFORE
        (self._refusals / str(call)).write_text(kind, encoding="utf-8")

    def kill_at_fix_commit(self, *, landed: bool = False) -> None:
        kind = _KILL_AFTER if landed else _KILL_BEFORE
        (self._refusals / _KILL_FIXES).write_text(kind, encoding="utf-8")

    def summary_script_calls(self) -> list[str]:
        return _lines(self._script_calls)

    def fail_summary_script(self) -> None:
        self._script_fails.touch()

    def leave_section_unfixed(self) -> None:
        self._section_unfixed.touch()

    def summary_commit_calls(self) -> list[str]:
        """What follows `--repo <copy>` in every `run-summary` commit call, over every drive."""
        return _lines(self._summary_commits)

    def refuse_summary_commits(self, refusals: Mapping[int, str]) -> None:
        """Each call's number to `REFUSED` or `REF_LOCK`."""
        for call, kind in refusals.items():
            (self._refusals / f"run-summary-{call}").write_text(kind, encoding="utf-8")

    def kill_at_summary_commit(self, call: int, *, landed: bool) -> None:
        self.refuse_summary_commits({call: _KILL_AFTER if landed else _KILL_BEFORE})

    def summary_lines(self) -> list[str]:
        lines = self._log.read_text(encoding="utf-8").splitlines()
        return [line for line in lines if line.startswith(_SECTION_LINE) and "run summary" in line]

    def left_open_lines(self) -> list[str]:
        lines = self._log.read_text(encoding="utf-8").splitlines()
        return [line for line in lines if " stays open: " in line or " stay open: " in line]

    def check_lines(self) -> list[str]:
        lines = self._log.read_text(encoding="utf-8").splitlines()
        return [line for line in lines if line.startswith(_CHECKS_PREFIX)]

    def uncommitted_documents(self) -> list[str]:
        """The status lines of the docs tree and the docs catalog."""
        paths = ("docs", "state/docs_catalog")
        status = git(self.copy, "status", "--porcelain", "--untracked-files=all", "--", *paths)
        return status.splitlines()

    def clone_afresh(self) -> None:
        self._clones.mkdir(exist_ok=True)
        clone = self._clones / str(self._drives)
        git(self._clones, "clone", "-q", "-b", _BRANCH, str(self.copy), str(clone))
        self.copy = clone

    # --- driving --------------------------------------------------------------------------------

    def drive(
        self,
        reviewer: Reviewer = SAFE,
        *,
        flows: Path = FLOWS,
        docs_writer: Sequence[Mapping[str, object]] = (),
        docs_reviewer: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        launch = self._planted(reviewer, flows, docs_writer, docs_reviewer)
        before = self._head()
        out, err = io.StringIO(), io.StringIO()
        status = main(launch.argv, stdout=out, stderr=err)
        return self._drive((status, out.getvalue(), err.getvalue()), launch, before)

    def killed_drive(self) -> Drive:
        release = self._scratch / f"release-{self._drives}"
        init, reply = SAFE.steps
        launch = self._planted(Reviewer((init, {"wait_for": str(release)}, reply)), FLOWS)
        before = self._head()
        process = subprocess.Popen(
            [*_DRIVER, *launch.argv],
            env=self._child_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + _DEADLINE_SECONDS
            while not _started(launch.sessions) and process.poll() is None:
                assert time.monotonic() < deadline, "the reviewer's session never started"
                time.sleep(_POLL_SECONDS)
        finally:
            process.kill()
            # The reviewer outlives its driver, and ends once it is released.
            release.touch()
            stdout, stderr = process.communicate(timeout=_DEADLINE_SECONDS)
        assert process.returncode == -signal.SIGKILL, stderr
        return self._drive((process.returncode, stdout, stderr), launch, before)

    def drive_until_killed(
        self,
        cut: Cut | None = None,
        *,
        docs_writer: Sequence[Mapping[str, object]] = (),
        docs_reviewer: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        """The cut session needs no script. Without `cut` a commit ends the drive."""
        launch = self._planted(SAFE, FLOWS, docs_writer, docs_reviewer, cut)
        before = self._head()
        ended = subprocess.run(
            [*_DRIVER, *launch.argv],
            env=self._child_env(),
            capture_output=True,
            text=True,
            timeout=_DEADLINE_SECONDS,
            check=False,
        )
        answer = (ended.returncode, ended.stdout, ended.stderr)
        assert answer == (-signal.SIGKILL, "", "")
        return self._drive(answer, launch, before)

    def _child_env(self) -> dict[str, str]:
        # A killed driver leaves its scratch directory behind; here it is under `tmp_path`.
        return {**os.environ, "TMPDIR": str(self._scratch)}

    def _planted(
        self,
        reviewer: Reviewer,
        flows: Path,
        docs_writer: Sequence[Mapping[str, object]] = (),
        docs_reviewer: Sequence[Mapping[str, object]] = (),
        cut: Cut | None = None,
    ) -> _Launch:
        self._drives += 1
        folder = self._sessions / str(self._drives)
        folder.mkdir()
        sessions = folder / "argv.jsonl"
        screen = fake_claude.plant(folder, {"steps": [dict(step) for step in reviewer.steps]})
        docs = fake_planning_agent.plant(
            folder,
            {
                "calls_log": str(folder / "docs-calls.jsonl"),
                "returns": {
                    "docs-writer": [dict(entry) for entry in docs_writer],
                    "docs-reviewer": [dict(entry) for entry in docs_reviewer],
                },
            },
        )
        cli = folder / "agent-cli"
        raised = "".join(f": >{shlex.quote(str(path))}\n" for path in reviewer.raises)
        recorder = (sys.executable, "-c", _RECORDER, str(sessions))
        _script(
            cli,
            'case " $* " in\n'
            f'  *" --agent {DOCS_WRITER} "* | *" --agent {DOCS_REVIEWER} "*)\n'
            f"{self._cut(folder, cut, recorder)}"
            f'    exec {shlex.join((*recorder, *docs))} "$@" ;;\n'
            "esac\n"
            f'{raised}exec {shlex.join((*recorder, *screen))} "$@"\n',
        )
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
        scripted = {DOCS_WRITER: len(docs_writer), DOCS_REVIEWER: len(docs_reviewer)}
        if cut is not None:
            scripted[cut.agent] = max(scripted[cut.agent], cut.call)
        return _Launch(argv, sessions, scripted)

    def _cut(self, folder: Path, cut: Cut | None, recorder: Sequence[str]) -> str:
        """Bash that turns the cut's session into the one that ends the driver."""
        if cut is None:
            return ""
        leaving = folder / "leaving"
        leaving.mkdir()
        for relative, text in cut.leaving.items():
            path = leaving / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        count = shlex.quote(str(folder / "cut.count"))
        # Three words, as a planted fake's command has: the recorder logs what follows them.
        ends = (sys.executable, "-c", _CUT.format(leaving=str(leaving), copy=str(self.copy)))
        return (
            f'    case " $* " in *" --agent {cut.agent} "*)\n'
            f"      echo call >>{count}\n"
            f'      if [ "$(grep -c . {count})" -eq {cut.call} ]; then\n'
            f'        exec {shlex.join((*recorder, *ends))} "$@"\n'
            "      fi ;;\n"
            "    esac\n"
        )

    def assert_no_refused_commit(self) -> None:
        refused = "\n".join(_lines(self._refused))
        assert refused == "", f"the drive asked for another commit: {refused}"

    def _head(self) -> str:
        return git(self.copy, "rev-parse", "HEAD").strip()

    def _drive(self, answer: tuple[int, str, str], launch: _Launch, before: str) -> Drive:
        self.assert_no_refused_commit()
        started = _sessions(launch.sessions)
        self.started.extend(started)
        documents = tuple(session for session in started if session.agent != SCREEN_REVIEWER)
        for agent, count in Counter(session.agent for session in documents).items():
            scripted = launch.scripted.get(agent, 0)
            assert count <= scripted, f"{count} sessions of {agent}, {scripted} scripted"
        shas = git(self.copy, "log", "--reverse", "--format=%H", f"{before}..HEAD").splitlines()
        for sha in shas:
            assert_ticks_have_documents(self.copy, sha)
        commits = tuple(
            Commit(
                git(self.copy, "show", "-s", "--format=%s", sha).strip(),
                tuple(git(self.copy, "show", "--format=", "--name-only", sha).splitlines()),
            )
            for sha in shas
        )
        prompts = tuple(session.prompt for session in started if session.agent == SCREEN_REVIEWER)
        return Drive(answer, prompts, commits, documents)


def outcome_of(run: DocsCatalogRun) -> Outcome:
    run.assert_no_refused_commit()
    shas = git(run.copy, "log", "--reverse", "--format=%H").splitlines()
    for sha in shas[1:]:
        assert_ticks_have_documents(run.copy, sha)

    def text(relative: str) -> str | None:
        return _placeless(run, run.read(relative)) if run.exists(relative) else None

    def texts(folder: str) -> dict[str, str]:
        paths = sorted(path for path in (run.copy / folder).rglob("*") if path.is_file())
        names = [path.relative_to(run.copy).as_posix() for path in paths]
        return {name: _placeless(run, run.read(name)) for name in names}

    return Outcome(
        prompts=tuple(Session(each.agent, _placeless(run, each.prompt)) for each in run.started),
        commits=tuple(
            LandedCommit(
                git(run.copy, "show", "-s", "--format=%s", sha).strip(),
                tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines()),
                tuple(git(run.copy, "ls-tree", "-r", sha).splitlines()),
            )
            for sha in shas
        ),
        checklist=_placeless(run, run.read(CHECKLIST)),
        documents=texts("docs"),
        registers={path: text(path) for path in (NEEDS_REVIEW, PARITY_GAPS)},
        reviews=texts(_REVIEWS),
        summary=text(SUMMARY),
        progress=text(_PROGRESS),
        uncommitted=tuple(run.uncommitted_documents()),
    )


def _placeless(run: DocsCatalogRun, text: str) -> str:
    for root, token in ((run.copy, "<copy>"), (run.main_repo, "<main>")):
        # A path under a symbolic link is spelled both ways.
        for spelled in (str(root.resolve()), str(root)):
            text = text.replace(spelled, token)
    return text


def assert_ticks_have_documents(repo: Path, sha: str) -> None:
    """Each box ticked in the commit and not in its parent has its document in the commit's tree."""
    ticked = _ticked_documents(repo, sha) - _ticked_documents(repo, f"{sha}~1")
    missing = sorted(ticked - _tree(repo, sha))
    assert missing == [], f"a commit ticks a box without its document: {missing}"


def _ticked_documents(repo: Path, revision: str) -> set[str]:
    if CHECKLIST not in _tree(repo, revision):
        return set()
    return set(_TICKED_BOX.findall(git(repo, "show", f"{revision}:{CHECKLIST}")))


def _tree(repo: Path, revision: str) -> set[str]:
    return set(git(repo, "ls-tree", "-r", "--name-only", revision).splitlines())


def _script(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(0o755)


def _lines(log: Path) -> list[str]:
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _started(sessions: Path) -> bool:
    return sessions.exists() and sessions.read_text(encoding="utf-8").endswith("\n")


def _sessions(log: Path) -> tuple[Session, ...]:
    if not log.exists():
        return ()
    started = []
    for line in log.read_text(encoding="utf-8").splitlines():
        argv = json.loads(line)
        started.append(Session(argv[argv.index("--agent") + 1], argv[argv.index("-p") + 1]))
    return tuple(started)
