"""The rule this module exists to enforce: the suites that drive a docs catalog run from a terminal
share one stand-in for the session, which knows of the run only what `devscene-flow-walker` prints.

`drive_in_terminal` drives a `DocsCatalogRun` with the scripts its own `drive` takes. It calls the
command's `main` in this process with `run`, then with each `then:` command, adding the
`--main-repo` and `--flows` that `flow-walker.sh` adds, until an action has nothing for the session
to do.
- `read_action` reads a call's output by the grammar `commands/terminal_run.py` documents, and fails
  on any other line.
- An agent handed out takes its next answer of `scripted_answers`: its files are written, and its
  reply goes to the `return_file:` in the form an `Agent` result has. An agent with no answer left
  fails the case; the screen's reviewer gives its one answer to every screen, as in `drive`. The
  prompt goes to the run's `started`, as a headless session's does.
- A question is answered only from `replies`, one per question in order. An `ask` with more
  questions than replies left is returned unanswered.

Deliberately not covered:
- The notice and the tools-used lines an `Agent` result may open with, and its rewriting of control
  tags: `tests/test_agent_reply.py`.
- A session that ends mid-way, and one that returns nothing.
"""

import io
import re
import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.commands.flow_walker import main
from docs_catalog_drive_run import (
    FLOWS,
    SAFE,
    SCREEN_REVIEWER,
    DocsCatalogRun,
    Reviewer,
    Session,
    scripted_answers,
)

_PLUGIN_DIR: Final = Path(__file__).resolve().parents[2] / "plugin"
_WALKER: Final = FLOWS.parent / "flow-walker.sh"
_FRAME: Final = "[Subagent hand-back] The text below is the final report of a subagent. It follows:"
_TRAILER: Final = (
    "agentId: a8c5abea7ee0c0d4a (use SendMessage with to: 'a8c5abea7ee0c0d4a' to continue)\n"
    "<usage>subagent_tokens: 105856\n"
    "tool_uses: 13\n"
    "duration_ms: 34643</usage>\n"
)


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


def drive_in_terminal(
    run: DocsCatalogRun,
    reviewer: Reviewer = SAFE,
    *,
    docs_writer: Sequence[Mapping[str, object]] = (),
    docs_reviewer: Sequence[Mapping[str, object]] = (),
    replies: Sequence[str] = (),
) -> Action:
    """The action the run ended in."""
    answers = scripted_answers(reviewer, docs_writer=docs_writer, docs_reviewer=docs_reviewer)
    left = list(replies)
    argv = ["run", "--engine", "docs", "--branch", "feat_x", "--plugin-dir", str(_PLUGIN_DIR)]
    while True:
        action = _call(run, argv)
        if action.kind == "dispatch":
            for handed in action.agents:
                run.started.append(Session(handed.agent, handed.prompt))
                scripted = answers.get(handed.agent)
                assert scripted, f"no answer is scripted for {handed.agent} at {handed.node}"
                answer = scripted[0] if handed.agent == SCREEN_REVIEWER else scripted.pop(0)
                for relative, text in answer.writes.items():
                    run.write(relative, text)
                handed.return_file.parent.mkdir(parents=True, exist_ok=True)
                handed.return_file.write_bytes(agent_result(answer.reply).encode("utf-8"))
        elif action.kind == "ask" and len(action.questions) <= len(left):
            for _, answer_file in action.questions:
                assert answer_file is not None
                answer_file.write_text(left.pop(0), encoding="utf-8")
        else:
            return action
        argv = _argv_of(action)


def agent_result(reply: str) -> str:
    """The whole `Agent` result a session gets for an agent that said `reply`."""
    indented = "".join(f"  {line}\n" for line in reply.split("\n"))
    return f"{_FRAME}\n{indented}{_TRAILER}"


def _call(run: DocsCatalogRun, argv: Sequence[str]) -> Action:
    out, err = io.StringIO(), io.StringIO()
    added = ("--main-repo", str(run.main_repo), "--flows", str(FLOWS))
    status = main([*argv, *added], stdout=out, stderr=err, cwd=run.copy)
    assert (status, err.getvalue()) == (0, ""), err.getvalue()
    return read_action(out.getvalue())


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
    elif kind == "stopped":
        reason, go_on = lines.one("reason"), lines.one("go_on")
        parks = tuple((Path(each), None) for each in lines.every("question"))
        action = Action(kind, notes, questions=parks, reason=reason, go_on=go_on)
    else:
        assert kind == "done", f"an unknown action: {kind}"
        summary = Path(lines.one("summary")) if lines.next_is("summary") else None
        action = Action(kind, notes, summary=summary)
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
