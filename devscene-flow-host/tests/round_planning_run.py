"""The rule this module exists to enforce: the suites that compare a user-review round's start and
fix planning on the two routes share one planted round, whose `outcome_of` reads alike wherever it
was planted. An agent launched more often than scripted, or a commit the planted wrapper does not
take, fails its case.

`RoundPlanningRun` is `fix_plan_drive_run.py`'s planted run, with its commit wrapper, the real
graphs, the real `plugin/` and the real screen script. It differs in this:
- Its one planted commit also holds the ignore file for the run's own state, and with `qa` the
  configuration has `phases.qa` on. A headless drive is then told that `qa` is remote-skipped, as
  the watcher tells it.
- `script` gives the agents their answers, which every later `drive_headless` goes on taking in
  order. The screen's reviewer finds every file safe.
- `drive_headless` runs `devscene-run-driver --engine user_review` once in this process. The wrapper
  writes the `STOP` file once a `fix-plan` commit landed, so the drive ends after the planning; the
  file is gone when `drive_headless` returns. The pairs on the drive's `consumed:` line are then
  archived, as the watcher does. Outside `drive_headless` the wrapper writes no such file.
- The headless log is where the watcher puts it, under the main checkout's `state/autonomous_logs`,
  so each route finds the observations the other left.
- `started` is every session in launch order, the screen's included; a stand-in that plays the
  agents adds its own.
- `outcome_of` and `assert_same_outcome` are `task_planning_run.py`'s.
- `writes_round_plan` is the writer's draft `n`, `0` the first one, `gate` a reviewer's answer.

Deliberately not covered:
- The rows after fix planning, and what each route prints or logs on the way.
- What the real commit wrapper refuses: the `cli` suite's.
"""

import json
import re
import shlex
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from fix_plan_drive_run import ARCHITECTURE, PAIRS, PARITY, WRITER, Cut, FixPlanRun
from round_fixtures import FAIL_BODY, PASS_BODY, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IGNORED,
    PARITY_REVIEWER,
    SESSION_RECORDER,
    AgentAnswer,
    Finding,
    Script,
    index_and_findings,
    recorded_sessions,
)
from task_planning_run import assert_same_outcome as assert_same_outcome
from task_planning_run import outcome_of as outcome_of

ROUND_WRITER: Final = f"devscene:{WRITER}"
INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
FINDING: Final = "state/user_reviews/feat_x_fix_plan/finding_1.md"
LESSONS: Final = "state/lessons.md"
ANSWERS: Final = "state/plan_revisions/feat_x/fix_plan_1_answers.md"
_NOTE: Final = "state/plan_revisions/feat_x/fix_plan_1_revision_{n}.md"
_GATE_FOLDERS: Final[Mapping[str, str]] = {
    PARITY_REVIEWER: "state/business_parity_user_review_reviews/feat_x/user_review_1",
    ARCHITECTURE_REVIEWER: "state/architecture_user_review_reviews/feat_x/user_review_1",
}
_CONFIG: Final = "devscene.config.json"
_STOP: Final = "state/STOP"
_CONSUMED: Final = re.compile(r"^consumed:((?: \d+)+)$", re.MULTILINE)
_SHEBANG: Final = "#!/usr/bin/env bash\n"
# Put in front of the planted wrapper, which stays the process the driver started.
_AFTER_THE_COMMIT: Final = (
    'called="${*:3}"; made="$4"; stop_file="$2/' + _STOP + '"\n'
    "ended() {\n"
    '  local status="$1"\n'
    '  if [ "$status" -ne 0 ] && [ "$status" -ne 3 ]; then echo "$called" >>"$refused"; fi\n'
    '  if [ "$status" -eq 0 ] && [ "$made" = fix-plan ] && [ -e "$stops" ]; then\n'
    '    : >"$stop_file"\n'
    "  fi\n"
    "}\n"
    "trap 'ended $?' EXIT\n"
)


class RoundPlanningRun(FixPlanRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        parity: bool = False,
        qa: bool = False,
    ) -> None:
        root = tmp_path.resolve()
        super().__init__(root, monkeypatch, parity=parity)
        self.main_repo = self._main
        self.started: list[Session] = []
        self._qa = qa
        self._left: dict[str, list[AgentAnswer]] = {}
        self._launched = root / "argv.jsonl"
        self._launched_read = 0
        self._refused = root / "refused-commits.log"
        self._stops = root / "stop-after-planning"
        self._log = self._main / "state/autonomous_logs/feat_x.log"
        self._log.parent.mkdir(parents=True)
        for checkout in (self.copy, self._main):
            path = checkout / _CONFIG
            config = json.loads(path.read_text(encoding="utf-8"))
            config["phases"]["qa"] = qa
            path.write_text(json.dumps(config), encoding="utf-8")
        self.write(".gitignore", IGNORED)
        git(self.copy, "add", "--", ".gitignore", _CONFIG)
        git(self.copy, "commit", "-q", "--amend", "--no-edit")
        wrapper = self._main / "bin" / "commit-on-branch.sh"
        planted = wrapper.read_text(encoding="utf-8")
        assert planted.startswith(_SHEBANG)
        settings = "".join(
            f"{name}={shlex.quote(str(path))}\n"
            for name, path in (("refused", self._refused), ("stops", self._stops))
        )
        wrapper.write_text(
            _SHEBANG + settings + _AFTER_THE_COMMIT + planted.removeprefix(_SHEBANG),
            encoding="utf-8",
        )

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def assert_no_refused_commit(self) -> None:
        refused = self._refused.read_text(encoding="utf-8") if self._refused.exists() else ""
        assert refused == "", f"the run asked for another commit: {refused}"

    # --- driving --------------------------------------------------------------------------------

    def script(self, script: Script) -> None:
        self._left = {agent: list(answers) for agent, answers in script.items()}

    def drive_headless(self) -> tuple[int, str, str]:
        """The exit status, stdout and stderr."""
        self._stops.touch()
        try:
            drive = self.drive(
                writer=self._entries(ROUND_WRITER),
                architecture=self._entries(ARCHITECTURE_REVIEWER),
                parity=self._entries(PARITY_REVIEWER),
            )
        finally:
            self._stops.unlink()
        (self.copy / _STOP).unlink(missing_ok=True)
        self._take_sessions()
        self._archive(drive.answer[1])
        return drive.answer

    def _entries(self, agent: str) -> list[dict[str, object]]:
        return [each.for_a_session() for each in self._left.get(agent, [])]

    def _take_sessions(self) -> None:
        launched = recorded_sessions(self._launched)[self._launched_read :]
        self._launched_read += len(launched)
        self.started.extend(launched)
        counts = Counter(each.agent for each in launched if each.agent != SCREEN_REVIEWER)
        for agent, count in counts.items():
            left = self._left.get(agent, [])
            assert count <= len(left), f"{count} sessions of {agent}, {len(left)} scripted"
            del left[:count]

    def _archive(self, stdout: str) -> None:
        found = _CONSUMED.search(stdout)
        folder = self.copy / PAIRS
        for number in found[1].split() if found else ():
            (folder / "answered").mkdir(exist_ok=True)
            for name in (f"question_{number}.md", f"answer_{number}.md"):
                (folder / name).rename(folder / "answered" / name)

    def _planted(
        self,
        writer: Sequence[Mapping[str, object]],
        architecture: Sequence[Mapping[str, object]],
        parity: Sequence[Mapping[str, object]],
        cut: Cut | None = None,
    ) -> tuple[list[str], Path]:
        argv, calls_log = super()._planted(writer, architecture, parity, cut)
        if self._qa:
            at = argv.index("--")
            argv[at:at] = ["--remote-skipped", "qa"]
        return argv, calls_log

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        assert set(returns) == {WRITER, ARCHITECTURE, PARITY}
        cli = super()._plant_cli(folder, calls_log, returns, cut)
        # The recorder logs what follows the three words of the command it becomes.
        command = ("/usr/bin/env", "bash", str(cli))
        recorder = (sys.executable, "-c", SESSION_RECORDER, str(self._launched), *command)
        recorded = folder / "recorded-cli"
        recorded.write_text(f'{_SHEBANG}exec {shlex.join(recorder)} "$@"\n', encoding="utf-8")
        recorded.chmod(0o755)
        return recorded


def writes_round_plan(n: int = 0, *, findings: int = 1, lessons: str | None = None) -> AgentAnswer:
    """`lessons` is the whole text the writer leaves in the lessons ledger."""
    planned = [Finding(k, f"Fix {k}") for k in range(1, findings + 1)]
    writes = index_and_findings(INDEX, "User-review fix plan", planned, n, ())
    if n:
        writes[revision_note(n)] = f"- Revision {n}\n"
    if lessons is not None:
        writes[LESSONS] = lessons
    document: dict[str, object] = {
        "outcome": "returned",
        "fix_plan_file": INDEX,
        "fix_plan_dir": f"{INDEX.removesuffix('.md')}/",
        "valid_must_fix": findings,
        "valid_should_fix": 0,
        "valid_nice_to_have": 0,
        "invalid": 0 if findings else 1,
    }
    return AgentAnswer(document, writes)


def revision_note(n: int) -> str:
    return _NOTE.format(n=n)


def gate_file(agent: str, n: int = 0) -> str:
    return f"{_GATE_FOLDERS[agent]}/review_{n}.md"


def gate(agent: str, n: int = 0, *, passed: bool = True, text: str | None = None) -> AgentAnswer:
    """The answer of `agent` in review round `n`; `text` is the whole review file."""
    findings = gate_file(agent, n)
    document: dict[str, object] = {"outcome": "PASS", "findings_file": findings}
    if not passed:
        document |= {"outcome": "FAIL", "must_fix_count": 1}
    body = PASS_BODY if passed else FAIL_BODY
    return AgentAnswer(document, {findings: body if text is None else text})
