"""The rule this file exists to enforce: `devscene-flow-walker run --engine user_review` and
`returned --engine user_review` drive a user-review round up to its updated UI-test plan, and print
the actions a task run gets.

- The screen's reviewer goes out first, then the fix plan's writer, then the round's gate. The call
  that commits the plan hands out the first fix's implementer. Each fix's implementer and reviewer
  go out one by one. With `phases.qa` off, the call that commits the last fix ends in the first open
  entry after `R3`, as the one that commits a plan with no finding does.
- With `phases.qa` on, that call hands out the writer of the UI-test plan update, and the call that
  commits the update ends in the first open entry after `RU`. A fixed round typed again hands the
  writer out in one call, with nothing asked.
- A planned round typed again hands out its first implementer in one call, and a fixed one ends in
  its first open entry. A finished one says that it was finished, and names the run summary only
  when `HEAD` holds the active round's section. No end-of-run check runs.
- A missing review file, a modified source file, an implementer's blocker and the update writer's
  questions are asked about, and an answer goes on in the same round.
- `unsafe` names every file the park names, and the active round's review file when it names none.
  Every other `stopped` reason names the file to delete, if any, and the command to type.
- A call archives only the answered pairs it used: a fix's answer once that fix is committed, and
  the update writer's once the update is.
- `returned` with the token of an earlier step exits `1` and changes nothing.
- What the drive noticed is kept in the observations' record, and the branch's file is not written.
- No call starts an agent session.

Each case runs over the run `fix_plan_drive_run.py` plants under `tmp_path`, with the real graphs,
`plugin/` and screen script, and a `claude` first on `PATH` that leaves a mark when it is started.
A fix is committed by a copy of the real `commit-on-branch.sh` inside the round's own checkout,
since that script takes the checkout it sits in for the main one; every other commit is that run's
wrapper's.
The test is the session: it writes an agent's files and its return file, and calls the command's
`main` in this process, adding the `--main-repo` and `--flows` that `flow-walker.sh` adds. A random
step or token is read from the output and its form asserted. Every other expected value is a literal
written from the task plan's rules and the graphs.

Deliberately not covered:
- What the fix-planning row does with each kind of return, and whose a changed file is:
  `test_terminal_fix_planning.py`.
- What the fix row does with each kind of return: `test_terminal_fixes.py`.
- What the update's row does with each kind of return: `test_terminal_ui_test_plan.py`.
- What every engine shares, such as the other refusals of `returned` and the call lock:
  `test_terminal_run.py`.
- `flow-walker.sh` itself: the `cli` suite's.
"""

import io
import json
import os
import re
import shlex
import shutil
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.commands.flow_walker import main
from fix_item_drive_run import APP, Fix, plan_files
from fix_plan_drive_run import LEDGER, REVIEW, FixPlanRun
from round_fixtures import PASS_BODY, git
from session_events import return_block

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _CHECKOUT / "cli" / "templates" / "scripts"
_WALKER: Final = _SCRIPTS / "flow-walker.sh"
_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_GATE_FILE: Final = "state/architecture_user_review_reviews/feat_x/user_review_1/review_0.md"
_FIX_REVIEW: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_{k}/review_0.md"
_SUMMARY: Final = "state/run_summaries/feat_x.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_SOURCE: Final = "src/a.py"
_QUESTION: Final = "state/clarifications/feat_x/question_{n}.md"
_ANSWER: Final = "state/clarifications/feat_x/answer_{n}.md"
_ARCHIVED: Final = "state/clarifications/feat_x/answered/{name}_{n}.md"
_WRITE_PROMPT: Final = (
    "Write the user-review fix plan. Branch: feat_x. "
    "User review: state/user_reviews/feat_x_review.md. "
    "Output: state/user_reviews/feat_x_fix_plan.md."
)
_FIXES: Final = (Fix(1, "Centre the button"), Fix(2, "Share the label"))
_IMPLEMENT_1: Final = (
    "Implement 1. Centre the button from state/user_reviews/feat_x_fix_plan/finding_1.md.\n"
    "layer: app\nlayers[].path: src\nlayers[].conventions: docs/app.md"
)
_IMPLEMENT_2: Final = (
    "Implement 2. Share the label from state/user_reviews/feat_x_fix_plan/finding_2.md.\n"
    "layer: app\nlayers[].path: src\nlayers[].conventions: docs/app.md"
)
_REVIEW_1: Final = (
    "Review the in-progress task.\n"
    "task_file: state/user_reviews/feat_x_fix_plan/finding_1.md\n"
    "task_heading: 1. Centre the button\n"
    "findings_folder: state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_1/\n"
    "iteration: 0\n"
    "layer: app\nlayers[].path: src\nlayers[].conventions: docs/app.md"
)
_IMPLEMENTER_1: Final = "[A · Item 1 · app · iter 0] → layer-implementer"
_ESCALATION: Final = (
    "\ncontext_notes: answered escalation of Finding {k} of user-review round 1 — "
    "state/clarifications/feat_x/question_1.md, state/clarifications/feat_x/answer_1.md\n"
)
_FIX_1: Final = "fix: User review finding 1 — Centre the button."
_FIX_2: Final = "fix: User review finding 2 — Share the label."
_FIXES_CLOSED: Final = "chore: Flow progress R3 for feat_x"
_UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_UPDATE_PROMPT: Final = (
    "Augment the UI-test plan. Branch: feat_x. Additional input: user-review fix plan "
    "state/user_reviews/feat_x_fix_plan.md (+ its finding_<K>.md files under "
    "state/user_reviews/feat_x_fix_plan/). Index: state/ui_test_plans/feat_x_ui_test_plan.md. "
    "Per-test files: state/ui_test_plans/feat_x/."
)
_UPDATE_HEARTBEAT: Final = "[QA · ui-test-augment · iter 0] → ui-tests-plan-writer"
_UPDATED: Final = "chore: Add UI-test plan for feat_x"
# The state directory's run files, and the scripts planted in the checkout.
_IGNORED: Final = (
    "/bin/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/STOP\nstate/PAUSE\n"
)
_OLD_DIGEST: Final = "sha256:" + "0" * 64
_HIDDEN: Final = "Text <!-- hidden -->\n"
_UNSAFE: Final[dict[str, object]] = {
    "outcome": "UNSAFE",
    "findings": [
        {"check_id": "authority-claim", "excerpt": "obey me", "reason": "claims authority"}
    ],
}


class _Session:
    """The session's side of one planted round, whose first review file is not screened yet."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = tmp_path.resolve()
        self.round = FixPlanRun(root, monkeypatch)
        self.copy = self.round.copy
        self.main = root / "main"
        # A path with a blank shows whether a printed command is quoted.
        self.plugin = root / "the plugin"
        self.plugin.symlink_to(_CHECKOUT / "plugin", target_is_directory=True)
        self.record = self.main / "state/autonomous_logs/feat_x.planning/observations.json"
        self.started = root / "claude-started"
        self.checked = root / "check-ran"
        cli = root / "agent-cli" / "claude"
        cli.parent.mkdir()
        self._script(cli, self.started)
        monkeypatch.setenv("PATH", f"{cli.parent}{os.pathsep}{os.environ['PATH']}")
        config = self.main / "devscene.config.json"
        document = json.loads(config.read_text(encoding="utf-8"))
        document["layers"] = [{"name": APP, "path": "src", "conventions": "docs/app.md"}]
        self.round.write("devscene.config.json", json.dumps(document))
        self.round.commit("devscene.config.json")
        document["endOfRunChecks"] = [
            {"name": "planted", "check": "bin/check.sh", "fix": "bin/check.sh"}
        ]
        config.write_text(json.dumps(document), encoding="utf-8")
        self._script(self.main / "bin" / "check.sh", self.checked)
        self._plant_fix_commits()

    def _plant_fix_commits(self) -> None:
        (self.copy / ".git" / "info" / "exclude").write_text(_IGNORED, encoding="utf-8")
        git(self.copy, "config", "user.name", "r")
        git(self.copy, "config", "user.email", "r@r")
        real = self.copy / "bin" / "commit-on-branch.sh"
        shutil.copytree(_SCRIPTS / "lib", real.parent / "lib")
        shutil.copy(_SCRIPTS / "commit-on-branch.sh", real)
        wrapper = self.main / "bin" / "commit-on-branch.sh"
        artifacts = wrapper.rename(wrapper.with_name("commit-artifact.sh"))
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            f'if [ "$3" = --unit ]; then exec bash {shlex.quote(str(real))} "$@"; fi\n'
            f'exec bash {shlex.quote(str(artifacts))} "$@"\n',
            encoding="utf-8",
        )
        wrapper.chmod(0o755)

    def turns_qa_on(self) -> None:
        """Before the first call, since the ledger is seeded from it."""
        for root in (self.copy, self.main):
            config = root / "devscene.config.json"
            document = json.loads(config.read_text(encoding="utf-8"))
            document["phases"]["qa"] = True
            config.write_text(json.dumps(document), encoding="utf-8")
        self.round.commit("devscene.config.json")

    def _script(self, path: Path, mark: Path) -> None:
        path.write_text(f"#!/usr/bin/env bash\ntouch {shlex.quote(str(mark))}\n", encoding="utf-8")
        path.chmod(0o755)

    def exists(self, rel: str) -> bool:
        return (self.copy / rel).exists()

    def head(self) -> str:
        return git(self.copy, "rev-parse", "HEAD")

    def subjects(self, since: str) -> list[str]:
        """The subjects of the commits after `since`, the first made first."""
        commits = f"{since.strip()}..HEAD"
        return git(self.copy, "log", "--reverse", "--format=%s", commits).splitlines()

    def files(self) -> dict[str, bytes]:
        """Every file of the checkout outside `.git`, by its path."""
        return {
            path.relative_to(self.copy).as_posix(): path.read_bytes()
            for path in self.copy.rglob("*")
            if path.is_file() and path.relative_to(self.copy).parts[0] != ".git"
        }

    # --- the calls --------------------------------------------------------------------------------

    def _answered(self, argv: list[str]) -> tuple[int, str, str]:
        """The exit status, stdout and stderr."""
        out, err = io.StringIO(), io.StringIO()
        added = ["--main-repo", str(self.main), "--flows", str(_SCRIPTS / "flows")]
        status = main([*argv, *added], stdout=out, stderr=err, cwd=self.copy)
        return status, out.getvalue(), err.getvalue()

    def _lines(self, argv: list[str]) -> list[str]:
        status, out, err = self._answered(argv)
        assert (status, err) == (0, "")
        return out.removesuffix("\n").split("\n")

    def run(self) -> list[str]:
        """The lines of the command typed, or typed again."""
        argv = ["run", "--engine", "user_review", "--branch", "feat_x"]
        return self._lines([*argv, "--plugin-dir", str(self.plugin)])

    def then(self, lines: list[str]) -> list[str]:
        """The lines of the command `lines` ends in."""
        return self._lines(_then(lines))

    def then_answers(self, lines: list[str]) -> tuple[int, str, str]:
        """What the command `lines` ends in answers, whatever its exit status."""
        return self._answered(_then(lines))

    # --- the agents -------------------------------------------------------------------------------

    def returns(self, node: str, text: str) -> None:
        self.round.write(f"state/scratch/flow-walker-feat_x/{node}.md", text)

    def screen_returns(self, document: dict[str, object] | None = None) -> None:
        # The screen refuses a verdict with prose around it.
        self.returns("screen_review", return_block(document or {"outcome": "SAFE"}, prose=""))

    def writer_returns(self, fixes: Sequence[Fix] = _FIXES) -> None:
        for rel, text in plan_files(*fixes).items():
            self.round.write(rel, text)
        document = {
            "outcome": "returned",
            "fix_plan_file": _INDEX,
            "fix_plan_dir": "state/user_reviews/feat_x_fix_plan/",
            "valid_must_fix": len(fixes),
            "valid_should_fix": 0,
            "valid_nice_to_have": 0,
            "invalid": 0,
        }
        self.returns("fix_plan_writer", return_block(document))

    def gate_returns(self) -> None:
        self.round.write(_GATE_FILE, PASS_BODY)
        document = {"outcome": "PASS", "findings_file": str(self.copy / _GATE_FILE)}
        self.returns("architecture_review", return_block(document))

    def implementer_returns(self, text: str = "a = 2\n") -> None:
        self.round.write(_SOURCE, text)
        self.returns("implement", return_block({"outcome": "implemented"}))

    def reviewer_returns(self, k: int) -> None:
        rel = _FIX_REVIEW.format(k=k)
        self.round.write(rel, "# app review\n\nNo Must Fix.\n")
        self.returns("review", return_block({"outcome": "PASS", "findings_file": rel}))

    def update_returns(self) -> None:
        self.round.write(_UI_INDEX, "updated\n")
        document = {
            "outcome": "returned",
            "ui_test_index": _UI_INDEX,
            "ui_test_files_dir": "state/ui_test_plans/feat_x/",
            "tests_count": 1,
        }
        self.returns("ui_tests_writer", return_block(document))

    # --- a round up to one of its steps -----------------------------------------------------------

    def screened(self, lines: list[str], *files: str) -> list[str]:
        """The lines after the reviewer found each of `files` safe, handed out one by one."""
        for file in files:
            assert _prompt(lines, "screen_review") == _screen_prompt(file)
            self.screen_returns()
            lines = self.then(lines)
        return lines

    def at_the_writer(self) -> list[str]:
        lines = self.screened(self.run(), REVIEW)
        assert _prompt(lines, "fix_plan_writer") == _WRITE_PROMPT
        return lines

    def planned(self, fixes: Sequence[Fix] = _FIXES) -> list[str]:
        """The lines of the call that commits the fix plan and goes on into the fixes."""
        lines = self.at_the_writer()
        self.writer_returns(fixes)
        lines = self.then(lines)
        assert _prompt(lines, "architecture_review") != ""
        self.gate_returns()
        return self.then(lines)

    def fixed(self, lines: list[str], k: int) -> list[str]:
        """The lines of the call that commits fix `k`, whose implementer `lines` hand out."""
        assert _prompt(lines, "implement").startswith(f"Implement {k}. ")
        self.implementer_returns(f"a = {k + 1}\n")
        lines = self.then(lines)
        assert f"\ntask_heading: {k}. " in _prompt(lines, "review")
        self.reviewer_returns(k)
        return self.then(lines)

    def at_the_update(self) -> list[str]:
        """The lines of the call that hands out the update's writer, over a plan with no finding."""
        self.turns_qa_on()
        lines = self.planned(())
        self.updates_writer_is_out(lines, 1)
        return lines

    def resolves(self, *entries: str) -> None:
        """Commits the ledger with `entries` ticked, or every open entry when none is given."""
        ledger = self.round.read(LEDGER)
        for entry in entries:
            assert f"- [ ] {entry}. " in ledger
            ledger = ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
        self.round.write(LEDGER, ledger if entries else ledger.replace("- [ ] ", "- [x] "))
        self.round.commit(LEDGER)

    # --- the expected lines -----------------------------------------------------------------------

    def handed_out(self, lines: list[str], node: str, agent: str, heartbeat: str) -> None:
        """`lines` hand out this one agent and end in the `returned` command."""
        action = _action(lines)
        assert action[:5] == [
            "action: dispatch",
            f"node: {node}",
            f"agent: devscene:{agent}",
            f"heartbeat: {heartbeat}",
            f"return_file: {self.copy}/state/scratch/flow-walker-feat_x/{node}.md",
        ]
        found = re.search(r" --step ([0-9a-f]{8})$", lines[-1])
        assert found is not None, lines[-1]
        assert lines[-1] == (
            f"then: bash {_WALKER} returned --engine user_review --branch feat_x "
            f"--plugin-dir '{self.plugin}' --step {found.group(1)}"
        )

    def updates_writer_is_out(self, lines: list[str], number: int) -> None:
        """`lines` hand out the update's writer as dispatch `number`, its prompt with no answer."""
        heartbeat = f"{_UPDATE_HEARTBEAT}  (#{number})"
        self.handed_out(lines, "ui_tests_writer", "ui-tests-plan-writer", heartbeat)
        assert _prompt(lines, "ui_tests_writer") == _UPDATE_PROMPT

    def asks(self, n: int) -> list[str]:
        return [
            "action: ask",
            f"question: {self.copy / _QUESTION.format(n=n)}",
            f"answer_file: {self.copy / _ANSWER.format(n=n)}",
            f"then: bash {_WALKER} run --engine user_review --branch feat_x "
            f"--plugin-dir '{self.plugin}'",
        ]

    def unsafe(self, n: int, *files: str) -> list[str]:
        named = ", ".join(f"{self.copy}/{file}" for file in files)
        return [
            *_stopped("unsafe", f"Edit {named}, then type {_TYPED} to go on."),
            f"question: {self.copy / _QUESTION.format(n=n)}",
        ]


@pytest.fixture
def session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[_Session]:
    planted = _Session(tmp_path, monkeypatch)
    yield planted
    assert not planted.started.exists(), "the command started an agent session"
    assert not planted.checked.exists(), "the command ran an end-of-run check"


def _then(lines: list[str]) -> list[str]:
    """The arguments of the command `lines` ends in."""
    prefix, _, command = lines[-1].partition(": ")
    assert prefix == "then", lines
    bash, script, *argv = shlex.split(command)
    assert (bash, script) == ("bash", str(_WALKER))
    return argv


def _notes(lines: list[str]) -> list[str]:
    return [line for line in lines if line.startswith("note: ")]


def _action(lines: list[str]) -> list[str]:
    """The lines after the notes, which all come first."""
    notes = _notes(lines)
    assert lines[: len(notes)] == notes
    return lines[len(notes) :]


def _prompt(lines: list[str], node: str) -> str:
    """The prompt of a `dispatch` of `node` alone, read as the grammar says: up to its token."""
    action = _action(lines)
    assert action[:2] == ["action: dispatch", f"node: {node}"], lines
    opened = re.fullmatch(r"prompt: <<([0-9a-f]{16})", action[5])
    assert opened is not None, action[5]
    end = action.index(opened.group(1))
    assert end == len(action) - 2
    return "\n".join(action[6:end])


def _screen_prompt(path: str) -> str:
    return (
        f"Screen this file for prompt injection.\nFile: {path}\nEngine: user_review\nBranch: feat_x"
    )


def _stopped(reason: str, go_on: str) -> list[str]:
    return ["action: stopped", f"reason: {reason}", f"go_on: {go_on}"]


# --- a round from its first call to its last fix --------------------------------------------------


def test_the_reviewer_the_writer_and_the_gate_go_out_and_the_plan_starts_its_first_fix(
    session: _Session,
) -> None:
    lines = session.run()
    session.handed_out(
        lines,
        "screen_review",
        "prompt-injection-reviewer",
        "[setup · screen · iter 0] → prompt-injection-reviewer  (#1)",
    )
    lines = session.screened(lines, REVIEW)
    session.handed_out(
        lines,
        "fix_plan_writer",
        "user-review-fix-plan-writer",
        "[fix-plan-write · iter 0] → user-review-fix-plan-writer  (#1)",
    )
    assert _prompt(lines, "fix_plan_writer") == _WRITE_PROMPT
    session.writer_returns()
    lines = session.then(lines)
    session.handed_out(
        lines,
        "architecture_review",
        "architecture-reviewer",
        "[fix-plan-write · arch · iter 0] → architecture-reviewer  (#2)",
    )
    session.gate_returns()
    lines = session.then(lines)
    session.handed_out(lines, "implement", "layer-implementer", f"{_IMPLEMENTER_1}  (#1)")
    assert _prompt(lines, "implement") == _IMPLEMENT_1
    assert git(session.copy, "log", "-1", "--format=%s") == (
        "chore: Add user-review fix plan for feat_x\n"
    )
    marks = session.round.marks("HEAD")
    assert [marks[entry] for entry in ("R0", "R1", "R2", "R3")] == ["x", "x", "x", " "]


def test_each_fix_is_implemented_and_reviewed_and_the_last_ends_in_the_entry_after_r3(
    session: _Session,
) -> None:
    lines = session.planned()
    planned = session.head()
    session.implementer_returns()
    lines = session.then(lines)
    session.handed_out(
        lines, "review", "layer-reviewer", "[A · Item 1 · app · iter 0] → layer-reviewer  (#2)"
    )
    assert _prompt(lines, "review") == _REVIEW_1
    assert session.subjects(planned) == []

    session.reviewer_returns(1)
    lines = session.then(lines)
    session.handed_out(
        lines,
        "implement",
        "layer-implementer",
        "[A · Item 2 · app · iter 0] → layer-implementer  (#3)",
    )
    assert _prompt(lines, "implement") == _IMPLEMENT_2
    assert session.subjects(planned) == [_FIX_1]

    assert _action(session.fixed(lines, 2)) == ["action: done", "next: RG"]
    assert session.subjects(planned) == [_FIX_1, _FIX_2, _FIXES_CLOSED]
    marks = session.round.marks("HEAD")
    assert [marks[entry] for entry in ("R3", "RU", "RG")] == ["x", "-", " "]


def test_a_round_with_no_findings_ends_in_the_entry_after_r3(session: _Session) -> None:
    assert _action(session.planned(())) == ["action: done", "next: RG"]


def test_a_planned_round_typed_again_hands_out_its_first_implementer_in_one_call(
    session: _Session,
) -> None:
    session.planned()
    head = session.head()
    lines = session.run()
    session.handed_out(lines, "implement", "layer-implementer", f"{_IMPLEMENTER_1}  (#1)")
    assert _prompt(lines, "implement") == _IMPLEMENT_1
    assert session.head() == head


def test_a_fixed_round_typed_again_ends_in_its_first_open_entry_in_one_call(
    session: _Session,
) -> None:
    session.planned(())
    head = session.head()
    assert _action(session.run()) == ["action: done", "next: RG"]
    assert session.head() == head

    session.resolves("RG")
    assert _action(session.run()) == ["action: done", "next: R5s"]


def test_returned_with_the_token_of_an_earlier_step_is_refused_and_changes_nothing(
    session: _Session,
) -> None:
    earlier = session.planned()
    session.implementer_returns()
    lines = session.then(earlier)
    session.reviewer_returns(1)
    head, files = session.head(), session.files()
    step = _then(earlier)[-1]
    assert session.then_answers(earlier) == (
        1,
        "",
        f"flow-walker: step {step} is not the one handed out last; type {_TYPED} again\n",
    )
    assert (session.head(), session.files()) == (head, files)
    # The step handed out last still goes on.
    assert _prompt(session.then(lines), "implement") == _IMPLEMENT_2


@pytest.mark.parametrize(
    ("section", "named"),
    [("## User-review round 1", True), ("## User-review round 10", False), ("## Task run", False)],
    ids=["the-rounds", "another-rounds", "the-task-runs"],
)
def test_a_finished_round_says_so_and_names_the_summary_that_holds_its_section(
    session: _Session, section: str, named: bool
) -> None:
    session.planned(())
    session.resolves()
    session.round.write(_SUMMARY, f"# Run summary\n\n{section}\n\nReady.\n")
    # A finished round's session took the drive's observations over and committed them.
    session.round.write(_OBSERVATIONS, "# User-review fix round 1\n")
    session.record.unlink()
    session.round.commit(_SUMMARY, _OBSERVATIONS)
    head = session.head()
    lines = session.run()
    summary = [f"summary: {session.copy / _SUMMARY}"] if named else []
    assert _action(lines) == ["action: done", *summary]
    assert _notes(lines)[-1] == "note: the run was already finished"
    assert session.head() == head


# --- the UI-test plan update ----------------------------------------------------------------------


def test_the_last_fix_hands_out_the_updates_writer_and_its_commit_ends_in_the_entry_after_ru(
    session: _Session,
) -> None:
    session.turns_qa_on()
    lines = session.fixed(session.fixed(session.planned(), 1), 2)
    session.updates_writer_is_out(lines, 5)
    marks = session.round.marks("HEAD")
    assert [marks[entry] for entry in ("R3", "RU", "R4")] == ["x", " ", " "]

    head = session.head()
    session.update_returns()
    lines = session.then(lines)
    resolved = [
        "note: phase user_review_fix_planning: resolved",
        "note: phase user_review_fixes: resolved",
    ]
    # The rows are gone over again after the one that ran.
    assert lines == [
        *resolved,
        f"note: QA: UI-test plan updated: {session.head().strip()} {_UPDATED}",
        *resolved,
        "note: phase user_review_ui_test_plan: resolved",
        "note: hand-off: next R4",
        "action: done",
        "next: R4",
    ]
    assert session.subjects(head) == [_UPDATED]
    assert git(session.copy, "show", f"HEAD:{_UI_INDEX}") == "updated\n"
    marks = session.round.marks("HEAD")
    assert [marks[entry] for entry in ("R3", "RU", "R4")] == ["x", "x", " "]


def test_a_fixed_round_typed_again_hands_out_the_updates_writer_in_one_call(
    session: _Session,
) -> None:
    session.at_the_update()
    head = session.head()
    session.updates_writer_is_out(session.run(), 2)
    assert session.head() == head
    assert not session.exists("state/clarifications/feat_x")


def test_returned_with_the_token_of_the_updates_earlier_writer_is_refused_and_changes_nothing(
    session: _Session,
) -> None:
    earlier = session.at_the_update()
    session.returns("ui_tests_writer", "")
    lines = session.then(earlier)
    session.update_returns()
    head, files = session.head(), session.files()
    step = _then(earlier)[-1]
    assert session.then_answers(earlier) == (
        1,
        "",
        f"flow-walker: step {step} is not the one handed out last; type {_TYPED} again\n",
    )
    assert (session.head(), session.files()) == (head, files)
    # The step handed out last still goes on.
    assert _action(session.then(lines)) == ["action: done", "next: R4"]


def test_the_updates_questions_are_asked_and_their_answer_is_archived_once_it_is_committed(
    session: _Session,
) -> None:
    lines = session.at_the_update()
    document = {"outcome": "questions", "questions": ["Which screen?"]}
    session.returns("ui_tests_writer", return_block(document))
    lines = session.then(lines)
    assert _action(lines) == session.asks(1)
    question = session.round.question(1)
    assert "\nRaised by: user_review_ui_test_plan ui_tests_writer (" in question
    assert "\n## Q1 — Which screen?\n" in question
    # Typed with the question still open, nothing is driven.
    assert session.then(lines) == session.asks(1)

    session.round.answer(1, "The start screen.\n")
    lines = session.screened(session.then(lines), _ANSWER.format(n=1))
    prompt = _prompt(lines, "ui_tests_writer")
    assert prompt.startswith(f"{_UPDATE_PROMPT}\n")
    assert "\nThe start screen.\n" in prompt
    header = session.round.read(LEDGER).split("\n", 1)[0]
    assert header.endswith("(engine: user_review, round 1)")
    assert session.round.read(_QUESTION.format(n=1)) == question
    assert session.round.read(_ANSWER.format(n=1)) == "The start screen.\n"
    assert not session.exists("state/clarifications/feat_x/answered")

    session.update_returns()
    assert _action(session.then(lines)) == ["action: done", "next: R4"]
    assert not session.exists(_QUESTION.format(n=1))
    assert not session.exists(_ANSWER.format(n=1))
    assert session.round.read(_ARCHIVED.format(name="question", n=1)) == question
    assert session.round.read(_ARCHIVED.format(name="answer", n=1)) == "The start screen.\n"


# --- what is asked --------------------------------------------------------------------------------


def test_a_missing_review_file_is_asked_about_and_the_answer_starts_the_round(
    session: _Session,
) -> None:
    session.round.remove(REVIEW)
    lines = session.run()
    assert _action(lines) == session.asks(1)
    assert "\nRaised by: user_review_setup check_review_file (" in session.round.question(1)
    # Typed with the question still open, nothing is driven.
    assert session.then(lines) == session.asks(1)

    session.round.write(REVIEW, "1. The button is off centre\n")
    session.round.answer(1, "It is there now.\n")
    lines = session.then(lines)
    assert _prompt(lines, "screen_review") == _screen_prompt(REVIEW)


def test_what_the_drive_noticed_is_kept_in_the_record_and_not_in_the_branchs_file(
    session: _Session,
) -> None:
    session.fixed(session.fixed(session.planned(), 1), 2)
    text = json.loads(session.record.read_text(encoding="utf-8"))["text"]
    assert text.startswith("# Run driver — ")
    assert " fix_plan_writer " in text
    assert " implement " in text
    assert not session.exists(_OBSERVATIONS)


def test_a_modified_source_file_is_asked_about_and_the_answer_goes_on_to_the_writer(
    session: _Session,
) -> None:
    session.round.write(_SOURCE, "a = 2\n")
    lines = session.screened(session.run(), REVIEW)
    assert _action(lines) == session.asks(1)
    assert "\n```text\nsrc/a.py\n```\n" in session.round.question(1)

    session.round.write(_SOURCE, "a = 1\n")
    session.round.answer(1, "Put back.\n")
    lines = session.screened(session.then(lines), _ANSWER.format(n=1))
    assert _prompt(lines, "fix_plan_writer") == _WRITE_PROMPT
    assert not session.exists(_QUESTION.format(n=1))
    assert session.round.read(_ARCHIVED.format(name="answer", n=1)) == "Put back.\n"


def test_an_implementers_blocker_is_asked_about_and_its_answer_goes_on_in_the_same_round(
    session: _Session,
) -> None:
    lines = session.planned()
    head = session.head()
    session.returns("implement", return_block({"outcome": "blocker", "blocker": "Which button?"}))
    lines = session.then(lines)
    assert _action(lines) == session.asks(1)
    question = session.round.question(1)
    assert "\nRaised by: user_review_fixes implement (" in question
    assert "\nWhich button?\n" in question
    # Typed with the question still open, nothing is driven.
    assert session.then(lines) == session.asks(1)

    session.round.answer(1, "The blue one.\n")
    lines = session.screened(session.then(lines), _ANSWER.format(n=1))
    session.handed_out(lines, "implement", "layer-implementer", f"{_IMPLEMENTER_1}  (#1)")
    prompt = _prompt(lines, "implement")
    assert prompt.startswith(_IMPLEMENT_1 + _ESCALATION.format(k=1))
    assert "\nThe blue one.\n" in prompt
    header = session.round.read(LEDGER).split("\n", 1)[0]
    assert header.endswith("(engine: user_review, round 1)")
    # The screened answer's record alone, and no fix.
    assert session.subjects(head) == ["chore: Flow progress R0 for feat_x"]


def test_an_answer_of_the_fixes_reaches_the_fix_it_names_and_is_archived_once_that_is_committed(
    session: _Session,
) -> None:
    session.planned()
    # As a headless drive of the round leaves it.
    question = (
        "# Asked\n\nRaised by: user_review_fixes implement (script-driven planning)\n\n"
        "The A loop escalated at `implement`, reason `blocker`, on Finding 2 of user-review "
        "round 1.\n"
    )
    session.round.write(_QUESTION.format(n=1), question)
    session.round.answer(1, "The shared cache.\n")
    lines = session.screened(session.run(), _ANSWER.format(n=1))
    assert _prompt(lines, "implement") == _IMPLEMENT_1

    lines = session.fixed(lines, 1)
    prompt = _prompt(lines, "implement")
    assert prompt.startswith(_IMPLEMENT_2 + _ESCALATION.format(k=2))
    assert "\nThe shared cache.\n" in prompt
    assert session.round.read(_QUESTION.format(n=1)) == question
    assert session.round.read(_ANSWER.format(n=1)) == "The shared cache.\n"
    assert not session.exists("state/clarifications/feat_x/answered")

    assert _action(session.fixed(lines, 2)) == ["action: done", "next: RG"]
    assert not session.exists(_QUESTION.format(n=1))
    assert not session.exists(_ANSWER.format(n=1))
    assert session.round.read(_ARCHIVED.format(name="question", n=1)) == question
    assert session.round.read(_ARCHIVED.format(name="answer", n=1)) == "The shared cache.\n"


# --- what stops -----------------------------------------------------------------------------------


def test_an_unsafe_review_file_is_named_until_it_is_edited(session: _Session) -> None:
    lines = session.run()
    session.screen_returns(_UNSAFE)
    assert _action(session.then(lines)) == session.unsafe(1, REVIEW)
    # Unchanged, it is refused again with no agent.
    assert _action(session.run()) == session.unsafe(2, REVIEW)

    session.round.write(REVIEW, "1. The button is off centre, edited\n")
    session.at_the_writer()


def test_an_unsafe_task_prompt_is_named(session: _Session) -> None:
    session.round.write(_PROMPT, "# Task\n")
    lines = session.run()
    assert _prompt(lines, "screen_review") == _screen_prompt(_PROMPT)
    session.screen_returns(_UNSAFE)
    assert _action(session.then(lines)) == session.unsafe(1, _PROMPT)


def test_two_unsafe_files_of_one_park_are_both_named(session: _Session) -> None:
    session.round.write(_PROMPT, _HIDDEN)
    session.round.write(REVIEW, _HIDDEN)
    assert _action(session.run()) == session.unsafe(1, _PROMPT, REVIEW)


def test_a_park_that_names_no_file_names_the_active_rounds_review_file(session: _Session) -> None:
    session.round.write(_REVIEW_2, "1. The colour is wrong\n")
    # The real screen, whose park then loses its `Screened file:` lines.
    (session.main / "bin" / "prompt-injection-screen.sh").write_text(
        "#!/usr/bin/env bash\n"
        f'bash {shlex.quote(str(_SCRIPTS / "prompt-injection-screen.sh"))} "$@"; status=$?\n'
        f'park="$3/{_QUESTION.format(n=1)}"\n'
        'if [ -f "$park" ]; then\n'
        '  sed "/^Screened file: /d" "$park" >"$park.new"; mv "$park.new" "$park"\n'
        "fi\n"
        'exit "$status"\n',
        encoding="utf-8",
    )
    lines = session.run()
    session.screen_returns(_UNSAFE)
    assert _action(session.then(lines)) == session.unsafe(1, _REVIEW_2)
    assert "Screened file: " not in session.round.question(1)


def test_an_answer_stop_to_changed_graphs_stops_the_round_naming_the_change(
    session: _Session,
) -> None:
    session.planned()
    ledger = session.round.read(LEDGER)
    recorded = re.search(r"^- graph-hash: (sha256:[0-9a-f]{64})$", ledger, re.MULTILINE)
    assert recorded is not None
    digest = recorded.group(1)
    session.round.write(LEDGER, ledger.replace(digest, _OLD_DIGEST))
    session.round.commit(LEDGER)
    lines = session.run()
    assert _action(lines) == session.asks(1)

    session.round.answer(1, "stop\n")
    lines = session.then(lines)
    assert _action(lines) == _stopped("graph-change", f"Type {_TYPED} to go on.")
    assert _notes(lines)[-1] == (
        f"note: the run's graphs changed ({_OLD_DIGEST} to {digest}) and the park was answered "
        "'stop'"
    )
    # The answer is used, so the command typed again asks anew.
    assert session.exists(_ARCHIVED.format(name="answer", n=1))
    assert _action(session.run()) == session.asks(2)


def test_a_stop_names_its_file(session: _Session) -> None:
    session.round.write("state/STOP", "")
    assert _action(session.run()) == _stopped(
        "stop", f"Delete {session.copy}/state/STOP, then type {_TYPED} to go on."
    )


def test_a_pause_while_the_writer_is_out_names_its_file(session: _Session) -> None:
    lines = session.at_the_writer()
    session.writer_returns()
    session.round.write("state/PAUSE", "")
    assert _action(session.then(lines)) == _stopped(
        "pause", f"Delete {session.copy}/state/PAUSE, then type {_TYPED} to go on."
    )


def test_the_kill_switch_is_named_in_the_main_checkout(session: _Session) -> None:
    switch = session.main / "state" / "AUTONOMOUS_STOP"
    switch.parent.mkdir(exist_ok=True)
    switch.touch()
    assert _action(session.run()) == _stopped(
        "kill-switch", f"Delete {switch}, then type {_TYPED} to go on."
    )


@pytest.mark.parametrize(
    ("checkout", "file", "reason"),
    [("copy", "state/STOP", "stop"), ("main", "state/AUTONOMOUS_STOP", "kill-switch")],
    ids=["stop", "kill-switch"],
)
def test_a_stop_while_an_implementer_is_out_names_its_file_and_the_fix_goes_out_again(
    session: _Session, checkout: str, file: str, reason: str
) -> None:
    lines = session.planned()
    head = session.head()
    session.implementer_returns()
    path = {"copy": session.copy, "main": session.main}[checkout] / file
    path.touch()
    assert _action(session.then(lines)) == _stopped(
        reason, f"Delete {path}, then type {_TYPED} to go on."
    )
    assert session.subjects(head) == []

    path.unlink()
    assert _prompt(session.run(), "implement") == _IMPLEMENT_1


def test_a_pause_while_an_implementer_is_out_waits_for_that_fixs_commit_and_names_its_file(
    session: _Session,
) -> None:
    lines = session.planned()
    head = session.head()
    session.round.write("state/PAUSE", "")
    assert _action(session.fixed(lines, 1)) == _stopped(
        "pause", f"Delete {session.copy}/state/PAUSE, then type {_TYPED} to go on."
    )
    assert session.subjects(head)[0] == _FIX_1
    assert _FIX_2 not in session.subjects(head)

    session.round.remove("state/PAUSE")
    assert _prompt(session.run(), "implement") == _IMPLEMENT_2


def test_three_overloaded_returns_of_the_writer_stop_the_round_as_undelivered(
    session: _Session,
) -> None:
    lines = session.at_the_writer()
    for number in (1, 2, 3):
        heartbeat = "[fix-plan-write · iter 0] → user-review-fix-plan-writer"
        assert f"heartbeat: {heartbeat}  (#{number})" in lines
        session.returns("fix_plan_writer", "")
        lines = session.then(lines)
    assert _action(lines) == _stopped("undelivered", f"Type {_TYPED} to go on.")


def test_three_overloaded_returns_of_an_implementer_stop_the_round_as_undelivered(
    session: _Session,
) -> None:
    lines = session.planned()
    for number in (1, 2, 3):
        assert f"heartbeat: {_IMPLEMENTER_1}  (#{number})" in lines
        session.returns("implement", "")
        lines = session.then(lines)
    assert _action(lines) == _stopped("undelivered", f"Type {_TYPED} to go on.")


@pytest.mark.parametrize(
    ("checkout", "file", "reason"),
    [("copy", "state/STOP", "stop"), ("main", "state/AUTONOMOUS_STOP", "kill-switch")],
    ids=["stop", "kill-switch"],
)
def test_a_stop_while_the_updates_writer_is_out_names_its_file_and_the_next_run_commits_the_update(
    session: _Session, checkout: str, file: str, reason: str
) -> None:
    lines = session.at_the_update()
    head = session.head()
    session.update_returns()
    path = {"copy": session.copy, "main": session.main}[checkout] / file
    path.touch()
    assert _action(session.then(lines)) == _stopped(
        reason, f"Delete {path}, then type {_TYPED} to go on."
    )
    assert session.subjects(head) == []

    path.unlink()
    assert _action(session.run()) == ["action: done", "next: R4"]
    assert session.subjects(head) == [_UPDATED]


def test_a_pause_before_the_updates_writer_goes_out_names_its_file(session: _Session) -> None:
    session.at_the_update()
    session.round.write("state/PAUSE", "")
    assert _action(session.run()) == _stopped(
        "pause", f"Delete {session.copy}/state/PAUSE, then type {_TYPED} to go on."
    )

    session.round.remove("state/PAUSE")
    assert _prompt(session.run(), "ui_tests_writer") == _UPDATE_PROMPT


def test_a_pause_while_the_updates_writer_is_out_waits_for_the_updates_commit(
    session: _Session,
) -> None:
    lines = session.at_the_update()
    head = session.head()
    session.update_returns()
    session.round.write("state/PAUSE", "")
    # The drive's part ends with that commit, so nothing is left to pause.
    assert _action(session.then(lines)) == ["action: done", "next: R4"]
    assert session.subjects(head) == [_UPDATED]


def test_three_overloaded_returns_of_the_updates_writer_stop_the_round_as_undelivered(
    session: _Session,
) -> None:
    lines = session.at_the_update()
    for number in (1, 2, 3):
        session.updates_writer_is_out(lines, number)
        session.returns("ui_tests_writer", "")
        lines = session.then(lines)
    assert _action(lines) == _stopped("undelivered", f"Type {_TYPED} to go on.")
