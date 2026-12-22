"""The rule this module exists to enforce: the suites that drive a user-review round's completion
end to end share one planted run, `review_digest_drive_run.py`'s with `R5` open, a run summary of
the earlier rounds committed and a fake `run-summary.sh` beside the commit wrapper.

`ReviewCompleteRun` is `ReviewDigestRun` with `complete_mark=" "` and round 2's `R5c` ticked, left
open with `r5c_open`; `r5s_open` leaves `R5s`, `R5o` and `R5c` open.
- `summary` is committed at `SUMMARY` before the drive, `None` for no summary. `PLANTED_SUMMARY`
  holds a task run's section and round 1's.
- The fake `run-summary.sh` takes `write-round feat_x` alone and refuses any other call with exit 1.
  It appends `ROUND_SECTION` to `SUMMARY` in its working directory, after `SUMMARY_TITLE` when there
  is no summary, unless the file holds `ROUND_HEADING`; then it prints `written: <path>` or
  `unchanged: <path>` and `ROUND_SECTION`. It records every call's arguments.
- `leave_section_unfixed` plants the marker that ends the section every later call writes and prints
  with the line `UNFIXED`.
- `checks` configures `endOfRunChecks` in the main checkout alone and plants each check's scripts
  under its `bin/`, a `None` body left out; `plant_script` plants one later.
- `fail_script` plants the marker that makes every later call exit 2 with one `run-summary: ` line
  and change nothing.
- `complete_drive` runs one drive through `digest_drive` and returns its `CompleteDrive`; with
  `refused` the drive's first `run-summary` commit is refused with exit 1 before anything is staged.
- `CompleteDrive.scripts` is the arguments of each `run-summary.sh` call the drive made;
  `CompleteDrive.summaries` is every committed version of `SUMMARY` on the branch once the drive
  ended, oldest first; `calls`, `log` and `ledger` are `DigestDrive`'s.

What the fake `run-summary.sh` leaves out, held by
`devscene-run-report/tests/test_review_round_command.py`:
- reading the round's number and facts from the branch: the round is always 2, its facts one fixed
  outcome line;
- printing the section the file already holds: on `unchanged:` it prints `ROUND_SECTION`;
- the `write`, `put-back` and `report` verbs, and the launch through the flow host's environment.
"""

import json
import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from fix_plan_drive_run import Commit
from observed_run import PlantedCheck
from review_digest_drive_run import ReviewDigestRun
from round_fixtures import git

SUMMARY: Final = "state/run_summaries/feat_x.md"
SUMMARY_TITLE: Final = "# Run summary — feat_x\n"
ROUND_HEADING: Final = "## User-review round 2"
ROUND_SECTION: Final = f"{ROUND_HEADING}\n\n**Outcome:** ready for review\n"
PLANTED_SUMMARY: Final = (
    f"{SUMMARY_TITLE}\n"
    "## Task run\n"
    "\n"
    "**Outcome:** the task run's outcome\n"
    "\n"
    "## User-review round 1\n"
    "\n"
    "**Outcome:** round 1's outcome\n"
)

_UNFIXED_LINE: Final = "UNFIXED\n"
_SUMMARY_SCRIPT: Final = (
    'printf \'%s\\n\' "$*" >>"$calls"\n'
    'if [ "$*" != "write-round feat_x" ]; then\n'
    '  echo "run-summary: unexpected call $*" >&2; exit 1\n'
    "fi\n"
    'if [ -e "$failing" ]; then echo "run-summary: planted failure" >&2; exit 2; fi\n'
    f"file={SUMMARY}; section={shlex.quote(ROUND_SECTION)}\n"
    f'if [ -e "$unfixed" ]; then section="$section"{shlex.quote(_UNFIXED_LINE)}; fi\n'
    f'if grep -qxF -- {shlex.quote(ROUND_HEADING)} "$file" 2>/dev/null; then\n'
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


@dataclass(frozen=True)
class CompleteDrive:
    """`answer` is the exit status, stdout and stderr; `commits` is oldest first."""

    answer: tuple[int, str, str]
    commits: tuple[Commit, ...]
    calls: tuple[str, ...]
    scripts: tuple[str, ...]
    log: tuple[str, ...]
    ledger: Mapping[str, str]
    summaries: tuple[str, ...]

    def subjects(self) -> list[str]:
        return [landed.subject for landed in self.commits]


class ReviewCompleteRun(ReviewDigestRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        r5c_open: bool = False,
        r5s_open: bool = False,
        summary: str | None = PLANTED_SUMMARY,
        checks: Sequence[PlantedCheck] = (),
    ) -> None:
        super().__init__(tmp_path, monkeypatch, r5s_open=r5s_open, complete_mark=" ")
        self._script_calls = self._records / "summary-calls.log"
        self._failing = self._records / "summary-fails"
        self._unfixed = self._records / "summary-unfixed"
        script = self._main / "bin" / "run-summary.sh"
        script.write_text(
            "#!/usr/bin/env bash\n"
            f"calls={shlex.quote(str(self._script_calls))}\n"
            f"failing={shlex.quote(str(self._failing))}\n"
            f"unfixed={shlex.quote(str(self._unfixed))}\n" + _SUMMARY_SCRIPT,
            encoding="utf-8",
        )
        script.chmod(0o755)
        if checks:
            self._configure(checks)
        if summary is not None:
            self.write(SUMMARY, summary)
            self.commit(SUMMARY)
        if not (r5c_open or r5s_open):
            self.tick("R5c")

    def fail_script(self) -> None:
        self._failing.write_text("", encoding="utf-8")

    def leave_section_unfixed(self) -> None:
        self._unfixed.write_text("", encoding="utf-8")

    def plant_script(self, rel: str, text: str) -> None:
        """A script of the main checkout, which the end-of-run step runs through `bash`."""
        (self._main / rel).write_text(text, encoding="utf-8")

    def complete_drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        refused: bool = False,
    ) -> CompleteDrive:
        if refused:
            self._refuse_at.write_text("run-summary", encoding="utf-8")
        called = len(self._script_lines())
        drive = self.digest_drive(writer=writer)
        return CompleteDrive(
            answer=drive.answer,
            commits=drive.commits,
            calls=drive.calls,
            scripts=tuple(self._script_lines()[called:]),
            log=drive.log,
            ledger=drive.ledger,
            summaries=self.summary_versions(),
        )

    def summary_versions(self) -> tuple[str, ...]:
        revisions = git(self.copy, "log", "--reverse", "--format=%H", "--", SUMMARY).split()
        return tuple(git(self.copy, "show", f"{sha}:{SUMMARY}") for sha in revisions)

    def _configure(self, checks: Sequence[PlantedCheck]) -> None:
        path = self._main / "devscene.config.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        config["endOfRunChecks"] = [check.entry() for check in checks]
        path.write_text(json.dumps(config), encoding="utf-8")
        for check in checks:
            entry = check.entry()
            for rel, text in ((entry["check"], check.check), (entry["fix"], check.fix)):
                if text is not None:
                    self.plant_script(rel, text)

    def _script_lines(self) -> list[str]:
        if not self._script_calls.exists():
            return []
        return self._script_calls.read_text(encoding="utf-8").splitlines()
