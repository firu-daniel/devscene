"""The rule this module exists to enforce: the suites that drive a run from a terminal share one
stand-in for the session, which knows of the run only what `devscene-flow-walker` prints.

`drive_session` drives a planted run of the engine given, `docs`, `task` or `user_review`, and
`drive_in_terminal` a `DocsCatalogRun` with the scripts its own `drive` takes. Either calls the
command's `main` in this process with `run`, then with each `then:` command, adding the
`--main-repo` and `--flows` that `flow-walker.sh` adds, until an action has nothing for the session
to do.
- `read_action` reads a call's output by the grammar `commands/terminal_run.py` documents, and fails
  on any other line.
- An agent handed out takes its next answer of `answers`: its files are written, those it deletes
  removed, those it names executable made so, and its reply goes to the `return_file:` in the form
  an `Agent` result has. An agent with no answer left fails the case; the screen's reviewer gives
  its answers in order, and its last one to every later screen.
- The agents of one action are all started before any of them returns: each prompt goes to the run's
  `started`, as a headless session's does, and then each agent answers, in the printed order.
- A question is answered only from `replies`, one per question in order. An `ask` with more
  questions than replies left is returned unanswered. The questions answered in one drive are
  counted from 1, and `before_reply` acts just before that question's answer is written.
- The agents of one drive are counted from 1 as they are handed out. `while_out` acts while an agent
  is out, once it wrote its files and before its return is there. A `SessionCut` ends the session at
  an agent and returns its `dispatch`, the agents printed before it having returned; `hand_back`
  types that action's `then:` command later.
- At `action: wait` the session does what `while_waiting` holds for that wait, then types `then:`.
  The waits of one drive are counted from 1, and a round still running after `_MOST_WAITS` fails the
  case. A `WaitCut` ends the session at a wait and returns its action, whose command `hand_back`
  types.
- Where a user-review round hands over at `R4`, the session has each open finding of the list named
  by `findings:` fixed: it writes the next of `fixes` and a passed layer review of it, commits both
  with the finding's tick through the main checkout's commit wrapper, and types `run` again once no
  finding is open. With no `fixes` left the drive ends there.
- In a task run, an implementer whose prompt names a file of a round of the interactive tests writes
  the next of `fixes` and returns `implemented`. With none left it takes its next answer of
  `answers`, as every other implementer does.
- `drive_session` with `until` ends the session where that node is handed out and returns its
  `dispatch`: no agent of that action starts, so none is in the run's `started`.
- `drive_session_until_killed` and `drive_in_terminal_until_killed` make every call a process of its
  own, one of which must die of `SIGKILL`, at a commit a `kill_at_…` of the run names.
- `work_in_main_checkout` makes the run copy the main checkout too: one checkout, with the scripts
  and the configuration of the main one committed in it.

Deliberately not covered:
- The notice and the tools-used lines an `Agent` result may open with, and its rewriting of control
  tags: `tests/test_agent_reply.py`.
- A session that returns nothing: `tests/test_terminal_run.py`.
"""

import io
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, Protocol, TypeAlias

from devscene_flow_host.commands.flow_walker import main
from devscene_flow_host.records.readiness import read_readiness
from docs_catalog_drive_run import (
    DOCS_REVIEWER,
    DOCS_WRITER,
    FLOWS,
    SAFE,
    SCREEN_REVIEWER,
    DocsCatalogRun,
    Reviewer,
    ScriptedAnswer,
    Session,
    scripted_answers,
)
from round_fixtures import PASS_BODY, git
from session_events import return_block
from task_planning_run import IMPLEMENTER

_PLUGIN_DIR: Final = Path(__file__).resolve().parents[2] / "plugin"
_WALKER: Final = FLOWS.parent / "flow-walker.sh"
_COMMAND: Final = (sys.executable, "-m", "devscene_flow_host.commands.flow_walker")
_CALL_SECONDS: Final = 60.0
_MOST_WAITS: Final = 20
_DOCS: Final = "docs"
# The entry at which a user-review round leaves the fixes of its interactive tests to the session.
_FIXES_ENTRY: Final = "R4"
# What the path of each finding of the interactive tests opens with.
_TEST_ROUNDS: Final = "state/qa_reviews/"
# The layer reviews of finding `k`'s fix, `folder` being the name of the folder its list is in.
_TEST_FIX_REVIEWS: Final = "state/qa_review_point_reviews/{folder}/item_{k}/"
_OVERLOADED: Final = "API Error: 529 Overloaded"
_FRAME: Final = "[Subagent hand-back] The text below is the final report of a subagent. It follows:"
_TRAILER: Final = (
    "agentId: a8c5abea7ee0c0d4a (use SendMessage with to: 'a8c5abea7ee0c0d4a' to continue)\n"
    "<usage>subagent_tokens: 105856\n"
    "tool_uses: 13\n"
    "duration_ms: 34643</usage>\n"
)

# A docs agent's entry, or an answer built here.
Scripted: TypeAlias = Mapping[str, object] | ScriptedAnswer


class PlantedRun(Protocol):
    copy: Path
    main_repo: Path
    started: list[Session]

    def write(self, relative: str, text: str) -> None: ...


@dataclass(frozen=True)
class HandedOut:
    node: str
    agent: str
    heartbeat: str
    return_file: Path
    prompt: str


@dataclass(frozen=True)
class Action:
    """`questions` pairs each question's file with its answer's, which an unsafe stop leaves out."""

    kind: str
    notes: tuple[str, ...] = ()
    agents: tuple[HandedOut, ...] = ()
    questions: tuple[tuple[Path, Path | None], ...] = ()
    then: str | None = None
    reason: str | None = None
    go_on: str | None = None
    summary: Path | None = None
    next_entry: str | None = None
    findings: Path | None = None
    waiting_for: str | None = None


# The action a call with these arguments prints, `None` when the call was killed.
_Caller: TypeAlias = Callable[[Sequence[str]], Action | None]


@dataclass(frozen=True)
class SessionCut:
    """The session ends once agent `agent` was handed out or, with `wrote`, once that agent's files
    and its return file are written. Its return is not handed back."""

    agent: int
    wrote: bool


@dataclass(frozen=True)
class WaitCut:
    """The session ends at wait `wait`, while the round runs."""

    wait: int


def overload(writes: Mapping[str, str] | None = None) -> ScriptedAnswer:
    """An agent the API refused as overloaded, after it wrote `writes`."""
    return ScriptedAnswer(dict(writes or {}), _OVERLOADED)


def drive_in_terminal(
    run: DocsCatalogRun,
    reviewer: Reviewer | Sequence[Reviewer] = SAFE,
    *,
    docs_writer: Sequence[Scripted] = (),
    docs_reviewer: Sequence[Scripted] = (),
    replies: Sequence[str] = (),
    while_out: Mapping[int, Callable[[], None]] | None = None,
    cut: SessionCut | None = None,
) -> Action:
    """The action the run ended in, or the one the session was cut at."""
    answers = _answers(reviewer, docs_writer, docs_reviewer)
    return drive_session(run, _DOCS, answers, replies=replies, while_out=while_out, cut=cut)


def drive_session(
    run: PlantedRun,
    engine: str,
    answers: Mapping[str, list[ScriptedAnswer]],
    *,
    replies: Sequence[str] = (),
    before_reply: Mapping[int, Callable[[], None]] | None = None,
    while_out: Mapping[int, Callable[[], None]] | None = None,
    cut: SessionCut | WaitCut | None = None,
    until: str | None = None,
    while_waiting: Mapping[int, Callable[[], None]] | None = None,
    fixes: Sequence[Mapping[str, str]] = (),
) -> Action:
    """The action the run ended in, the one the session was cut at, or the one that hands the node
    `until` out. `answers` holds each agent's by its `agent:` value; an answer given is taken out of
    it. Each of `fixes` is the files written for a finding of an interactive test, in the order the
    findings are met. In a task run a finding over two layers takes two, in a user-review round
    every finding takes one."""
    session = _Session(
        run,
        engine,
        answers,
        replies=list(replies),
        before_reply=before_reply or {},
        while_out=while_out or {},
        cut=cut,
        until=until,
        while_waiting=while_waiting or {},
        fixes=list(fixes),
    )
    action = session.drive(lambda argv: _call(run, argv))
    assert action is not None
    assert cut is None or session.was_cut, "the session ended before its cut"
    return action


def drive_in_terminal_until_killed(
    run: DocsCatalogRun,
    *,
    docs_writer: Sequence[Scripted] = (),
    docs_reviewer: Sequence[Scripted] = (),
) -> None:
    drive_session_until_killed(run, _DOCS, _answers(SAFE, docs_writer, docs_reviewer))


def drive_session_until_killed(
    run: PlantedRun,
    engine: str,
    answers: Mapping[str, list[ScriptedAnswer]],
    *,
    while_out: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    session = _Session(run, engine, answers, while_out=while_out or {})
    action = session.drive(lambda argv: _call_in_a_process(run, argv))
    assert action is None, f"no call was killed: {action}"


def hand_back(run: PlantedRun, action: Action) -> tuple[int, str, str]:
    """The exit status, stdout and stderr of the command `action` ends in."""
    return _main(run, _argv_of(action))


def work_in_main_checkout(run: DocsCatalogRun) -> None:
    shutil.copytree(run.main_repo, run.copy, dirs_exist_ok=True)
    git(run.copy, "add", "--all")
    git(run.copy, "commit", "-q", "-m", "plant the main checkout")
    run.main_repo = run.copy


def agent_result(reply: str) -> str:
    """The whole `Agent` result a session gets for an agent that said `reply`."""
    indented = "".join(f"  {line}\n" for line in reply.split("\n"))
    return f"{_FRAME}\n{indented}{_TRAILER}"


@dataclass
class _Session:
    run: PlantedRun
    engine: str
    answers: Mapping[str, list[ScriptedAnswer]]
    replies: list[str] = field(default_factory=list)
    before_reply: Mapping[int, Callable[[], None]] = field(default_factory=dict)
    while_out: Mapping[int, Callable[[], None]] = field(default_factory=dict)
    cut: SessionCut | WaitCut | None = None
    until: str | None = None
    while_waiting: Mapping[int, Callable[[], None]] = field(default_factory=dict)
    fixes: list[Mapping[str, str]] = field(default_factory=list)
    handed_out: int = 0
    answered: int = 0
    waits: int = 0
    was_cut: bool = False

    def drive(self, call: _Caller) -> Action | None:
        """The action the session ended in, `None` when a call was killed."""
        typed = ["run", "--engine", self.engine, "--branch", "feat_x"]
        typed += ["--plugin-dir", str(_PLUGIN_DIR)]
        argv = typed
        while True:
            action = call(argv)
            if action is None:
                return None
            if action.kind == "dispatch":
                if self.until in [each.node for each in action.agents]:
                    return action
                self._plays(action.agents)
                if self.was_cut:
                    return action
            elif action.kind == "ask" and len(action.questions) <= len(self.replies):
                for _, answer_file in action.questions:
                    assert answer_file is not None
                    self.answered += 1
                    if self.answered in self.before_reply:
                        self.before_reply[self.answered]()
                    answer_file.write_text(self.replies.pop(0), encoding="utf-8")
            elif action.kind == "wait":
                self.waits += 1
                self.was_cut = self.cut == WaitCut(self.waits)
                if self.was_cut:
                    return action
                assert self.waits <= _MOST_WAITS, f"no wait ended the round: {action.waiting_for}"
                if self.waits in self.while_waiting:
                    self.while_waiting[self.waits]()
            elif action.next_entry == _FIXES_ENTRY and self._has_fixed(action.findings):
                argv = typed
                continue
            else:
                return action
            argv = _argv_of(action)

    def _has_fixed(self, findings: Path | None) -> bool:
        """Whether no finding of the list is open any more once `fixes` are made and committed."""
        assert findings is not None, "a round is handed over with no list of findings"
        copy, wrapper = self.run.copy, self.run.main_repo / "bin" / "commit-on-branch.sh"
        for entry in read_readiness(findings):
            if not entry.open:
                continue
            if not self.fixes:
                return False
            reviews = _TEST_FIX_REVIEWS.format(folder=findings.parent.name, k=entry.id)
            for relative, text in self.fixes.pop(0).items():
                self.run.write(relative, text)
            self.run.write(f"{reviews}review_0.md", PASS_BODY)
            plan = findings.relative_to(copy).as_posix()
            argv = ["bash", str(wrapper), "--repo", str(copy), "--unit", "review_item"]
            argv += ["--plan", plan, "--id", entry.id, "--findings", reviews]
            ended = subprocess.run(argv, capture_output=True, text=True, check=False)
            assert ended.returncode == 0, ended.stdout + ended.stderr
        return True

    def _plays(self, agents: Sequence[HandedOut]) -> None:
        """Starts every agent, then lets each return, up to the session's cut."""
        self.run.started.extend(Session(each.agent, each.prompt) for each in agents)
        first = self.handed_out + 1
        self.handed_out += len(agents)
        cut = self.cut if isinstance(self.cut, SessionCut) else None
        for number, handed in enumerate(agents, start=first):
            self.was_cut = cut is not None and cut.agent == number
            if cut is None or not self.was_cut or cut.wrote:
                self._returns(handed, number)
            if self.was_cut:
                return

    def _next_answer(self, handed: HandedOut) -> ScriptedAnswer:
        if handed.agent == IMPLEMENTER and _TEST_ROUNDS in handed.prompt and self.fixes:
            return ScriptedAnswer(self.fixes.pop(0), return_block({"outcome": "implemented"}))
        scripted = self.answers.get(handed.agent)
        assert scripted, f"no answer is scripted for {handed.agent} at {handed.node}"
        stays = handed.agent == SCREEN_REVIEWER and len(scripted) == 1
        return scripted[0] if stays else scripted.pop(0)

    def _returns(self, handed: HandedOut, number: int) -> None:
        answer = self._next_answer(handed)
        for relative, text in answer.writes.items():
            self.run.write(relative, text)
        for relative in answer.deletes:
            (self.run.copy / relative).unlink()
        for relative in answer.executables:
            (self.run.copy / relative).chmod(0o755)
        if number in self.while_out:
            self.while_out[number]()
        handed.return_file.parent.mkdir(parents=True, exist_ok=True)
        handed.return_file.write_bytes(agent_result(answer.reply).encode("utf-8"))


def _answers(
    reviewer: Reviewer | Sequence[Reviewer],
    docs_writer: Sequence[Scripted],
    docs_reviewer: Sequence[Scripted],
) -> dict[str, list[ScriptedAnswer]]:
    screens = [reviewer] if isinstance(reviewer, Reviewer) else reviewer
    return {
        SCREEN_REVIEWER: [scripted_answers(each)[SCREEN_REVIEWER][0] for each in screens],
        DOCS_WRITER: [_scripted(each) for each in docs_writer],
        DOCS_REVIEWER: [_scripted(each) for each in docs_reviewer],
    }


def _scripted(entry: Scripted) -> ScriptedAnswer:
    if isinstance(entry, ScriptedAnswer):
        return entry
    return scripted_answers(docs_writer=[entry])[DOCS_WRITER][0]


def _call(run: PlantedRun, argv: Sequence[str]) -> Action:
    status, out, err = _main(run, argv)
    assert (status, err) == (0, ""), err
    return read_action(out)


def _main(run: PlantedRun, argv: Sequence[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    status = main(_with_places(run, argv), stdout=out, stderr=err, cwd=run.copy)
    return status, out.getvalue(), err.getvalue()


def _call_in_a_process(run: PlantedRun, argv: Sequence[str]) -> Action | None:
    # A killed call leaves its scratch directory behind; here it is beside the run copy.
    scratch = run.copy.parent / "terminal-scratch"
    scratch.mkdir(exist_ok=True)
    ended = subprocess.run(
        [*_COMMAND, *_with_places(run, argv)],
        cwd=run.copy,
        env={**os.environ, "TMPDIR": str(scratch)},
        capture_output=True,
        text=True,
        timeout=_CALL_SECONDS,
        check=False,
    )
    if ended.returncode == -signal.SIGKILL:
        assert (ended.stdout, ended.stderr) == ("", "")
        return None
    assert (ended.returncode, ended.stderr) == (0, ""), ended.stderr
    return read_action(ended.stdout)


def _with_places(run: PlantedRun, argv: Sequence[str]) -> list[str]:
    return [*argv, "--main-repo", str(run.main_repo), "--flows", str(FLOWS)]


def _argv_of(action: Action) -> list[str]:
    assert action.then is not None
    bash, script, *argv = shlex.split(action.then)
    assert (bash, script) == ("bash", str(_WALKER))
    return argv


def read_action(text: str) -> Action:
    assert text.endswith("\n"), text
    lines = _Lines(text.removesuffix("\n").split("\n"))
    notes = lines.every("note")
    kind = lines.one("action")
    if kind == "dispatch":
        agents = []
        while lines.next_is("node"):
            agents.append(
                HandedOut(
                    node=lines.one("node"),
                    agent=lines.one("agent"),
                    heartbeat=lines.one("heartbeat"),
                    return_file=Path(lines.one("return_file")),
                    prompt=lines.block("prompt"),
                )
            )
        assert agents, "a dispatch hands out no agent"
        action = Action(kind, notes, agents=tuple(agents), then=lines.one("then"))
    elif kind == "ask":
        questions = []
        while lines.next_is("question"):
            questions.append((Path(lines.one("question")), Path(lines.one("answer_file"))))
        assert questions, "an ask holds no question"
        action = Action(kind, notes, questions=tuple(questions), then=lines.one("then"))
    elif kind == "wait":
        waiting_for = lines.one("waiting_for")
        action = Action(kind, notes, waiting_for=waiting_for, then=lines.one("then"))
    elif kind == "stopped":
        reason, go_on = lines.one("reason"), lines.one("go_on")
        parks = tuple((Path(each), None) for each in lines.every("question"))
        action = Action(kind, notes, questions=parks, reason=reason, go_on=go_on)
    else:
        assert kind == "done", f"an unknown action: {kind}"
        summary = Path(lines.one("summary")) if lines.next_is("summary") else None
        next_entry = lines.one("next") if lines.next_is("next") else None
        findings = None if next_entry is None else Path(lines.one("findings"))
        action = Action(kind, notes, summary=summary, next_entry=next_entry, findings=findings)
    lines.end()
    return action


class _Lines:
    def __init__(self, lines: list[str]) -> None:
        self._lines = lines
        self._at = 0

    def next_is(self, key: str) -> bool:
        return self._at < len(self._lines) and self._lines[self._at].startswith(f"{key}: ")

    def one(self, key: str) -> str:
        assert self.next_is(key), f"no '{key}:' line at {self._lines[self._at :]}"
        self._at += 1
        return self._lines[self._at - 1].removeprefix(f"{key}: ")

    def every(self, key: str) -> tuple[str, ...]:
        found = []
        while self.next_is(key):
            found.append(self.one(key))
        return tuple(found)

    def block(self, key: str) -> str:
        """The lines up to the one that is the token `<key>: <<` names."""
        opened = re.fullmatch(r"<<(\S+)", self.one(key))
        assert opened is not None, f"'{key}:' opens no block"
        end = self._lines.index(opened.group(1), self._at)
        text = "\n".join(self._lines[self._at : end])
        self._at = end + 1
        return text

    def end(self) -> None:
        assert self._at == len(self._lines), f"lines after the action: {self._lines[self._at :]}"
