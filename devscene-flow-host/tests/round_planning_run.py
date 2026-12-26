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
  Either takes the round's `number`.
- With `layers` the configuration has the catch-all layer `general`, which a headless fix needs. The
  implementer is then scripted as the planning's agents are, and a case ends the drive with its
  blocker, since the planted wrapper commits no fix.
- `plant_finished_task` and `plant_finished_round` commit what a finished run leaves, with an older
  graphs' hash in its ledger, and put its saved walks beside it, each at its graph's own end. With
  `typed` it is what a session leaves: a round has no walk after fix planning, and with `qa` the
  tests are ticked and not skipped. Either returns the texts it committed by path.
- With `main_checkout`, `copy` is the main checkout too: one checkout, its scripts committed with
  the configuration.
- `walks` is every saved walk of the branch by its flow.
- `kill_at_commit` makes the `nth` call of the wrapper for one artifact kind, counted from then on,
  end the process that made it with `SIGKILL`, once: before anything is staged, or right after the
  commit landed.
- `drive_until_killed` runs the driver as a process of its own, which must die of `SIGKILL`: at the
  commit `kill_at_commit` named, or at `cut`, the `call`-th session of an agent, the screen's
  reviewer included. That session is in `started`, and no `STOP` file is written.
- `take_over_observations` types `devscene-flow-walker observations` and returns its line.
  `close_observations` is the session's whole step at `R5o`: it does the same, adds one block of
  one entry under `# User-review fix round <n>`, commits the file with `R5o` ticked, and returns
  that line. With `refused` the commit is refused once: the session puts a tracked file back and
  ticks `R5o` alone.

Deliberately not covered:
- The rows after fix planning, and what each route prints or logs on the way.
- What the real commit wrapper refuses: the `cli` suite's.
"""

import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import End, WalkState

from devscene_flow_host.commands.flow_walker import main as flow_walker
from devscene_flow_host.host.ledger_creation import render_ledger
from devscene_flow_host.host.phases import FIX_PLANNING_PHASE, PHASE_TABLES, SETUP_TABLES
from devscene_flow_host.host.store import walk_state_path, walk_store
from docs_catalog_drive_run import FLOWS, SCREEN_REVIEWER, Session
from fix_plan_drive_run import (
    ARCHITECTURE,
    LEDGER,
    PAIRS,
    PARITY,
    REVIEW,
    WRITER,
    Cut,
    FixPlanRun,
)
from round_fixtures import FAIL_BODY, PASS_BODY, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IGNORED,
    IMPLEMENTER,
    OBSERVATIONS,
    PARITY_REVIEWER,
    PROMPT,
    SESSION_RECORDER,
    AgentAnswer,
    Finding,
    Script,
    index_and_findings,
    recorded_sessions,
    writes_plan,
)
from task_planning_run import assert_same_outcome as assert_same_outcome
from task_planning_run import outcome_of as outcome_of

ROUND_WRITER: Final = f"devscene:{WRITER}"
INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
FINDING: Final = "state/user_reviews/feat_x_fix_plan/finding_1.md"
LESSONS: Final = "state/lessons.md"
ANSWERS: Final = "state/plan_revisions/feat_x/fix_plan_1_answers.md"
OLD_DIGEST: Final = "sha256:" + "0" * 64
# An answer a finished run archived, and its record. Git ignores the file.
ARCHIVED_ANSWER: Final = f"{PAIRS}/answered/answer_1.md"
_ARCHIVED_TEXT: Final = "The settings screen.\n"
_NOTE: Final = "state/plan_revisions/feat_x/fix_plan_{number}_revision_{n}.md"
_GATE_FOLDERS: Final[Mapping[str, str]] = {
    PARITY_REVIEWER: "state/business_parity_user_review_reviews/feat_x/user_review_{number}",
    ARCHITECTURE_REVIEWER: "state/architecture_user_review_reviews/feat_x/user_review_{number}",
}
_CONFIG: Final = "devscene.config.json"
_SCRIPTS_DIR: Final = "bin"
_STOP: Final = "state/STOP"
_CONSUMED: Final = re.compile(r"^consumed:((?: \d+)+)$", re.MULTILINE)
_SHEBANG: Final = "#!/usr/bin/env bash\n"
_DRIVER: Final = (sys.executable, "-m", "devscene_flow_host.commands.run_driver")
_KILLED_WITHIN_SECONDS: Final = 60.0
_KILL_BEFORE: Final = "before"
_KILL_AFTER: Final = "after"
# Put in front of the planted wrapper, which stays the process the driver started. The file `kills`
# holds when to kill, the kind, and how many calls of that kind are left up to the one meant.
_AROUND_THE_COMMIT: Final = (
    'called="${*:3}"; made="$4"; stop_file="$2/' + _STOP + '"; killed=""\n'
    'if [ -e "$kills" ]; then\n'
    '  read -r when named left <"$kills"\n'
    '  if [ "$named" = "$made" ] && [ "$left" -gt 1 ]; then\n'
    '    echo "$when $named $((left - 1))" >"$kills"\n'
    '  elif [ "$named" = "$made" ]; then\n'
    '    rm "$kills"; killed="$when"\n'
    "  fi\n"
    "fi\n"
    f'if [ "$killed" = {_KILL_BEFORE} ]; then kill -9 "$PPID"; exit 1; fi\n'
    "ended() {\n"
    '  local status="$1"\n'
    '  if [ "$status" -ne 0 ] && [ "$status" -ne 3 ]; then echo "$called" >>"$refused"; fi\n'
    '  if [ "$status" -eq 0 ] && [ "$made" = fix-plan ] && [ -e "$stops" ]; then\n'
    '    : >"$stop_file"\n'
    "  fi\n"
    f'  if [ "$status" -eq 0 ] && [ "$killed" = {_KILL_AFTER} ]; then kill -9 "$PPID"; fi\n'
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
        layers: bool = False,
        main_checkout: bool = False,
    ) -> None:
        root = tmp_path.resolve()
        super().__init__(root, monkeypatch, parity=parity)
        self.started: list[Session] = []
        self._qa = qa
        self._parity = parity
        self._left: dict[str, list[AgentAnswer]] = {}
        self._launched = root / "argv.jsonl"
        self._launched_read = 0
        self._refused = root / "refused-commits.log"
        self._stops = root / "stop-after-planning"
        self._kills = root / "kill-at-commit"
        # A killed driver leaves its scratch directory behind; here it is under `tmp_path`.
        self._scratch = root / "driver-scratch"
        self._scratch.mkdir()
        for checkout in (self.copy, self._main):
            path = checkout / _CONFIG
            config = json.loads(path.read_text(encoding="utf-8"))
            config["phases"]["qa"] = qa
            if layers:
                config["layers"] = [{"name": "general", "path": ".", "conventions": "general.md"}]
            path.write_text(json.dumps(config), encoding="utf-8")
        wrapper = self._main / _SCRIPTS_DIR / "commit-on-branch.sh"
        planted = wrapper.read_text(encoding="utf-8")
        assert planted.startswith(_SHEBANG)
        settings = "".join(
            f"{name}={shlex.quote(str(path))}\n"
            for name, path in (
                ("refused", self._refused),
                ("stops", self._stops),
                ("kills", self._kills),
            )
        )
        wrapper.write_text(
            _SHEBANG + settings + _AROUND_THE_COMMIT + planted.removeprefix(_SHEBANG),
            encoding="utf-8",
        )
        committed = [".gitignore", _CONFIG]
        if main_checkout:
            shutil.copytree(self._main / _SCRIPTS_DIR, self.copy / _SCRIPTS_DIR)
            self._main = self.copy
            committed.append(_SCRIPTS_DIR)
        self.main_repo = self._main
        self._log = self._main / "state/autonomous_logs/feat_x.log"
        self._log.parent.mkdir(parents=True)
        self.write(".gitignore", IGNORED)
        git(self.copy, "add", "--", *committed)
        git(self.copy, "commit", "-q", "--amend", "--no-edit")

    def exists(self, relative: str) -> bool:
        return (self.copy / relative).exists()

    def assert_no_refused_commit(self) -> None:
        refused = self._refused.read_text(encoding="utf-8") if self._refused.exists() else ""
        assert refused == "", f"the run asked for another commit: {refused}"

    # --- what an earlier run left ---------------------------------------------------------------

    def plant_finished_task(self, *, typed: bool) -> dict[str, str]:
        texts = {**writes_plan().writes, PROMPT: "# Task\n", OBSERVATIONS: "# Task run\n"}
        return self._plant_finished("task", None, texts, (PROMPT,), typed=typed)

    def plant_finished_round(self, *, typed: bool) -> dict[str, str]:
        """Round 1, with two findings."""
        planned = writes_round_plan(findings=2).writes
        texts = {path: text.replace(". [ ] **", ". [x] **") for path, text in planned.items()}
        texts |= gate(ARCHITECTURE_REVIEWER).writes
        texts |= {REVIEW: self.read(REVIEW), OBSERVATIONS: "# User-review fix round 1\n"}
        return self._plant_finished("user_review", 1, texts, (REVIEW,), typed=typed)

    def _plant_finished(
        self,
        engine: str,
        number: int | None,
        texts: Mapping[str, str],
        inputs: Sequence[str],
        *,
        typed: bool,
    ) -> dict[str, str]:
        ledger = render_ledger(
            engine,
            "feat_x",
            phases={"parity": self._parity, "qa": self._qa, "docs": False},
            remote_skipped=("qa",) if self._qa and not typed else (),
            digest=OLD_DIGEST,
            round_number=number,
            screened=[
                *(screened_line(path, texts[path]) for path in inputs),
                screened_line(ARCHIVED_ANSWER, _ARCHIVED_TEXT),
            ],
        )
        planted = {**texts, LEDGER: ledger.replace("- [ ] ", "- [x] ")}
        for relative, text in {**planted, ARCHIVED_ANSWER: _ARCHIVED_TEXT}.items():
            self.write(relative, text)
        self.commit(*planted)
        table = PHASE_TABLES[engine]
        if typed and number is not None:
            table = table[: table.index(FIX_PLANNING_PHASE) + 1]
        for phase in SETUP_TABLES[engine] + table:
            walk_store(self.copy, "state", "feat_x", phase.flow).write(_ended_walk(phase.flow))
        return planted

    def walks(self) -> dict[str, bytes]:
        flows = [
            phase.flow
            for tables in (SETUP_TABLES, PHASE_TABLES)
            for table in tables.values()
            for phase in table
        ]
        paths = {flow: walk_state_path(self.copy, "state", "feat_x", flow) for flow in flows}
        return {flow: path.read_bytes() for flow, path in paths.items() if path.exists()}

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

    def kill_at_commit(self, kind: str, nth: int = 1, *, landed: bool) -> None:
        when = _KILL_AFTER if landed else _KILL_BEFORE
        self._kills.write_text(f"{when} {kind} {nth}\n", encoding="utf-8")

    def drive_until_killed(self, cut: Cut | None = None) -> None:
        argv, _ = self._planted(
            self._entries(ROUND_WRITER),
            self._entries(ARCHITECTURE_REVIEWER),
            self._entries(PARITY_REVIEWER),
            cut,
        )
        ended = subprocess.run(
            [*_DRIVER, *argv],
            env={**os.environ, "TMPDIR": str(self._scratch)},
            capture_output=True,
            text=True,
            timeout=_KILLED_WITHIN_SECONDS,
            check=False,
        )
        assert (ended.returncode, ended.stdout, ended.stderr) == (-signal.SIGKILL, "", "")
        self._take_sessions()

    # --- the session's step at `R5o` -------------------------------------------------------------

    def take_over_observations(self) -> str:
        out, err = io.StringIO(), io.StringIO()
        argv = ["observations", "--branch", "feat_x", "--main-repo", str(self.main_repo)]
        status = flow_walker(argv, stdout=out, stderr=err, cwd=self.copy)
        assert (status, err.getvalue()) == (0, ""), err.getvalue()
        return out.getvalue()

    def close_observations(self, number: int = 1, *, refused: bool = False) -> str:
        answer = self.take_over_observations()
        held = self.read(OBSERVATIONS) if self.exists(OBSERVATIONS) else ""
        block = (
            f"# User-review fix round {number}\n\n## The test server was started twice\n"
            "- **category:** flow-efficiency\n"
            "- **evidence:** two starts\n- **cost this run:** one minute\n\n"
        )
        self.write(OBSERVATIONS, held + block)
        if refused:
            self._refuse_at.write_text("observations", encoding="utf-8")
        status = self._commit_by_wrapper("observations", "--flip", "R5o")
        assert status == (1 if refused else 0)
        if refused:
            if git(self.copy, "ls-files", "--", OBSERVATIONS):
                self.write(OBSERVATIONS, git(self.copy, "show", f"HEAD:{OBSERVATIONS}"))
            assert self._commit_by_wrapper("ledger-flip", "--entry", "R5o", "--flip", "R5o") == 0
        return answer

    def _commit_by_wrapper(self, kind: str, *flags: str) -> int:
        wrapper = self.main_repo / _SCRIPTS_DIR / "commit-on-branch.sh"
        argv = ["bash", str(wrapper), "--repo", str(self.copy), "--artifact", kind, *flags]
        return subprocess.run([*argv, "--push"], capture_output=True, check=False).returncode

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
        implementer = {IMPLEMENTER.partition(":")[2]: self._entries(IMPLEMENTER)}
        cli = super()._plant_cli(folder, calls_log, {**returns, **implementer}, None)
        if cut is not None:
            # In front of the whole CLI: the one planted above answers the screen before any cut.
            ends = f'{self._cut(folder, cut)}exec {shlex.quote(str(cli))} "$@"\n'
            cli = folder / "cut-cli"
            cli.write_text(_SHEBANG + ends, encoding="utf-8")
            cli.chmod(0o755)
        # The recorder logs what follows the three words of the command it becomes.
        command = ("/usr/bin/env", "bash", str(cli))
        recorder = (sys.executable, "-c", SESSION_RECORDER, str(self._launched), *command)
        recorded = folder / "recorded-cli"
        recorded.write_text(f'{_SHEBANG}exec {shlex.join(recorder)} "$@"\n', encoding="utf-8")
        recorded.chmod(0o755)
        return recorded


def _ended_walk(flow: str) -> WalkState:
    graph = json.loads((FLOWS / f"{flow}.graph.json").read_text(encoding="utf-8"))
    (node, binding), *_ = [
        (name, each["binding"])
        for name, each in graph["nodes"].items()
        if each["kind"] == "terminal"
        and graph["vocabulary"]["bindings"][each["binding"]]["primitive"] == "end"
    ]
    return WalkState(
        flow=flow,
        node=node,
        awaiting="done",
        pending=End(binding=binding, node=node, reports=(), passed=()),
        counters={},
        round_numbers={},
        open_round=None,
        prompts={},
        reports={},
        skipped={},
    )


def screened_line(path: str, text: str) -> str:
    return f"  - screened: {path} sha256={hashlib.sha256(text.encode('utf-8')).hexdigest()}"


def round_index(number: int) -> str:
    return INDEX if number == 1 else f"{INDEX.removesuffix('.md')}_{number}.md"


def writes_round_plan(
    n: int = 0, *, findings: int = 1, lessons: str | None = None, number: int = 1
) -> AgentAnswer:
    """`lessons` is the whole text the writer leaves in the lessons ledger."""
    index = round_index(number)
    planned = [Finding(k, f"Fix {k}") for k in range(1, findings + 1)]
    writes = index_and_findings(index, "User-review fix plan", planned, n, ())
    if n:
        writes[revision_note(n, number=number)] = f"- Revision {n}\n"
    if lessons is not None:
        writes[LESSONS] = lessons
    document: dict[str, object] = {
        "outcome": "returned",
        "fix_plan_file": index,
        "fix_plan_dir": f"{index.removesuffix('.md')}/",
        "valid_must_fix": findings,
        "valid_should_fix": 0,
        "valid_nice_to_have": 0,
        "invalid": 0 if findings else 1,
    }
    return AgentAnswer(document, writes)


def revision_note(n: int, *, number: int = 1) -> str:
    return _NOTE.format(number=number, n=n)


def gate_file(agent: str, n: int = 0, *, number: int = 1) -> str:
    return f"{_GATE_FOLDERS[agent].format(number=number)}/review_{n}.md"


def gate(
    agent: str, n: int = 0, *, passed: bool = True, text: str | None = None, number: int = 1
) -> AgentAnswer:
    """The answer of `agent` in review round `n`; `text` is the whole review file."""
    findings = gate_file(agent, n, number=number)
    document: dict[str, object] = {"outcome": "PASS", "findings_file": findings}
    if not passed:
        document |= {"outcome": "FAIL", "must_fix_count": 1}
    body = PASS_BODY if passed else FAIL_BODY
    return AgentAnswer(document, {findings: body if text is None else text})
