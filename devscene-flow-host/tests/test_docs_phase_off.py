"""The rule this file exists to enforce: `DocsPhaseOff` asks while the docs phase is off and has no
unused answer, and acts once on each answer raised at its own flow's `switched_off`: the phase on is
`phase_on`; the phase off marks the entry `[-]`, records `docs=false` and commits, so the completion
check passes, but only for an answer to the docs-phase question: an answer to a failed call's park
asks it; a value that is neither asks again. A refused commit is a `Failed` and the next call
commits without a new answer. `used_answers` names exactly the pairs given as used and those a call
acted on, and no more after an unreadable record or beside another node's pair; one given as used
settles nothing. What the docs step left is put back before the entry is marked.

The run copy and the main checkout are planted under `tmp_path`; the main checkout carries the
commit wrapper, a bash script that logs its argv, prints a planted return block and exits with a
planted code per call. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- The ledger's other bytes: `tests/test_ledger_skips.py`.
- The real wrapper's `ledger-flip` kind: its own suite's.
- What a round puts back: `tests/test_open_docs_step.py`; that the step passes its put-back here:
  `tests/test_docs_survey_step.py`.
"""

import asyncio
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed, Failed, NodeResult

from devscene_flow_host.host.completion_check import CompletionCheck, check_completion
from devscene_flow_host.host.docs_phase_off import DocsPhaseOff
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch

_Returned = tuple[int, str]
_REFUSED: Final[_Returned] = (1, "error: refused\n")
_LOCKED: Final[_Returned] = (4, "error: a ref lock is held\n")
_NO_CHANGE: Final[_Returned] = (3, "error: nothing to commit\n")
_ASKED_TITLE: Final = "The docs phase was found off at switched_off"
_FAILED_TITLE: Final = "A call failed at switched_off (settle_docs_phase_off)"


@dataclass(frozen=True)
class _Engine:
    name: str
    entry: str
    flow: str
    last: str

    def ledger(self, mark: str = " ", docs: str = "docs=true") -> str:
        return (
            "# Flow progress — feat_x\n\n"
            "## Run mode\n"
            f"- phases: parity=false, qa=false, {docs}\n"
            "- remote-skipped: none\n\n"
            "## Entries\n"
            f"- [{mark}] {self.entry}. Docs phase resolved\n"
            f"- [ ] {self.last}. Complete\n"
        )

    @property
    def origin(self) -> str:
        return f"{self.flow} switched_off (script-driven planning)"


_TASK: Final = _Engine("task", "Dd", "task_docs_survey", "D")
_ROUND: Final = _Engine("user_review", "R5d", "user_review_docs_survey", "R5")

_both = pytest.mark.parametrize("engine", [_TASK, _ROUND], ids=["Dd", "R5d"])


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))


class _Run:
    def __init__(
        self,
        tmp_path: Path,
        engine: _Engine,
        calls: Sequence[_Returned] = (),
        *,
        docs: object = False,
        ledger: str | None = None,
    ) -> None:
        """`calls` is one `(exit code, stdout)` per wrapper call, in order."""
        self.engine = engine
        self.main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        self.lines: list[str] = []
        self.observations = _Observations()
        # The ledger as each put-back finds it.
        self.put_back_over: list[str] = []
        scripts = self.main / "tools"
        scripts.mkdir(parents=True)
        self.copy.mkdir()
        self._write_config(self.main, True)
        for n, (code, stdout) in enumerate(calls, start=1):
            (scripts / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
            (scripts / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
        (scripts / "commit-on-branch.sh").write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
            'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
            'cat "$here/stdout_$n.txt"\n'
            'exit "$(cat "$here/code_$n.txt")"\n',
            encoding="utf-8",
        )
        self.docs(docs)
        self.ledger = self.copy / "state/flow_progress/feat_x_progress.md"
        self.ledger.parent.mkdir(parents=True)
        self.ledger.write_text(engine.ledger() if ledger is None else ledger, encoding="utf-8")
        self.new_drive()

    def new_drive(self, *, used: Sequence[int] = ()) -> None:
        self.off = DocsPhaseOff(
            repo_root=self.copy,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            flow=self.engine.flow,
            entry=self.engine.entry,
            put_back=self._put_back,
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
            used_answers=used,
        )

    async def _put_back(self) -> None:
        self.put_back_over.append(self.text)

    def _write_config(self, root: Path, docs: object) -> None:
        document = {
            "defaultBranch": "dev",
            "stateDir": "state",
            "scriptsDir": "tools",
            "phases": {"docs": docs},
        }
        (root / "devscene.config.json").write_text(json.dumps(document), encoding="utf-8")

    def docs(self, value: object) -> None:
        self._write_config(self.copy, value)

    def answer(self, index: int, origin: str | None = None, *, title: str = _ASKED_TITLE) -> None:
        folder = self.copy / "state/clarifications/feat_x"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"question_{index}.md").write_text(
            f"# {title}\n\nRaised by: {origin or self.engine.origin}\n\n## Q1 — Go on?\n",
            encoding="utf-8",
        )
        (folder / f"answer_{index}.md").write_text("done\n", encoding="utf-8")

    def settle(self) -> NodeResult:
        return asyncio.run(self.off.settle())

    def used(self) -> tuple[int, ...]:
        return self.off.used_answers

    def asks(self, recorded: str, live: str) -> Completed:
        return Completed(
            "phase_off",
            f"{self.engine.entry}: the run recorded phases.docs as {recorded};"
            f" devscene.config.json now has {live}",
        )

    @property
    def text(self) -> str:
        return self.ledger.read_text(encoding="utf-8")

    @property
    def wrapper_calls(self) -> list[str]:
        log = self.main / "tools/calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def flip_call(self) -> str:
        return f"--repo {self.copy} --artifact ledger-flip --entry {self.engine.entry} --push"

    @property
    def skipped_line(self) -> str:
        entry = self.engine.entry
        return f"D: ledger entry {entry} skipped: 1234567 chore: Flow progress {entry} for feat_x"


def _landed(engine: _Engine, *, files: int = 1, pushed: str = "yes") -> _Returned:
    return (
        0,
        "commit_sha: 1234567\n"
        f"subject: chore: Flow progress {engine.entry} for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        "ledger_flipped: none\n"
        f"pushed: {pushed}\n",
    )


# --- asking -------------------------------------------------------------------------------------


@_both
@pytest.mark.parametrize(
    ("docs", "live"),
    [(False, "false"), (True, "true"), ("yes", "a value that is neither true nor false")],
)
def test_with_no_answer_it_asks_and_changes_nothing(
    tmp_path: Path, engine: _Engine, docs: object, live: str
) -> None:
    run = _Run(tmp_path, engine, docs=docs)
    assert run.settle() == run.asks("true", live)
    assert run.used() == ()
    assert run.text == engine.ledger()
    assert run.wrapper_calls == []
    assert run.put_back_over == []


@pytest.mark.parametrize(
    ("line", "recorded"),
    [("docs=false", "false"), ("other=true", "absent")],
)
def test_the_question_says_what_the_run_recorded(tmp_path: Path, line: str, recorded: str) -> None:
    run = _Run(tmp_path, _TASK, ledger=_TASK.ledger(docs=line))
    assert run.settle() == run.asks(recorded, "false")


@_both
def test_a_value_that_is_neither_uses_the_answer_and_asks_again(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine, docs="yes")
    run.answer(1)
    assert run.settle() == run.asks("true", "a value that is neither true nor false")
    assert run.used() == (1,)
    assert run.text == engine.ledger()
    assert run.wrapper_calls == []


@_both
def test_an_answer_raised_elsewhere_is_no_answer(tmp_path: Path, engine: _Engine) -> None:
    run = _Run(tmp_path, engine)
    other = _ROUND if engine is _TASK else _TASK
    run.answer(1, f"{engine.flow} tick (script-driven planning)")
    run.answer(2, other.origin)
    run.answer(3, "switched_off (script-driven planning)")
    run.answer(4, f"{engine.flow} switched_off")
    assert run.settle() == run.asks("true", "false")
    assert run.used() == ()
    assert run.text == engine.ledger()


@_both
def test_an_answer_to_a_failed_call_does_not_skip_the_entry(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine)
    run.answer(1, title=_FAILED_TITLE)
    assert run.settle() == run.asks("true", "false")
    assert run.used() == (1,)
    assert run.text == engine.ledger()
    assert run.wrapper_calls == []
    assert run.put_back_over == []


# --- the phase on again -------------------------------------------------------------------------


@_both
def test_the_phase_on_uses_the_answer_once_a_drive(tmp_path: Path, engine: _Engine) -> None:
    run = _Run(tmp_path, engine, docs=True)
    run.answer(12)
    run.answer(3)
    run.answer(4, f"{engine.flow} tick (script-driven planning)")
    assert run.settle() == Completed("phase_on")
    assert run.used() == (3, 12)
    assert run.text == engine.ledger()

    assert run.settle() == run.asks("true", "true")
    assert run.used() == (3, 12)

    run.answer(13)
    assert run.settle() == Completed("phase_on")
    assert run.used() == (3, 12, 13)
    assert run.wrapper_calls == []


@_both
def test_an_answer_to_a_failed_call_goes_on_with_the_phase_on(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine, docs=True)
    run.answer(1, title=_FAILED_TITLE)
    assert run.settle() == Completed("phase_on")
    assert run.used() == (1,)
    assert run.text == engine.ledger()


def test_a_used_answer_does_not_skip_the_entry_later_in_the_drive(tmp_path: Path) -> None:
    run = _Run(tmp_path, _TASK, docs=True)
    run.answer(1)
    assert run.settle() == Completed("phase_on")
    run.docs(False)
    assert run.settle() == run.asks("true", "false")
    assert run.text == _TASK.ledger()


@_both
@pytest.mark.parametrize(("docs", "live"), [(False, "false"), (True, "true")], ids=["off", "on"])
def test_an_answer_given_as_used_settles_nothing_and_a_new_one_does(
    tmp_path: Path, engine: _Engine, docs: bool, live: str
) -> None:
    run = _Run(tmp_path, engine, [_landed(engine)], docs=docs)
    run.answer(1)
    run.new_drive(used=[1])
    assert run.settle() == run.asks("true", live)
    assert run.used() == (1,)
    assert run.text == engine.ledger()
    assert run.wrapper_calls == []

    run.answer(2)
    assert run.settle() == Completed("phase_on" if docs else "skipped")
    assert run.used() == (1, 2)


# --- the phase off ------------------------------------------------------------------------------


@_both
def test_the_phase_off_skips_the_entry_and_the_run_can_complete(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine, [_landed(engine)])
    run.answer(1)
    assert run.settle() == Completed("skipped")
    assert run.used() == (1,)
    assert run.text == engine.ledger("-", "docs=false")
    assert run.wrapper_calls == [run.flip_call]
    assert run.lines == [run.skipped_line]
    assert run.observations.added == []
    assert run.put_back_over == [engine.ledger()]
    assert check_completion(run.copy, "state", "feat_x", engine=engine.name) == CompletionCheck(
        unresolved=(), disagreements=()
    )


@_both
def test_the_docs_phase_answer_skips_the_entry_beside_a_failed_calls_answer(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine, [_landed(engine)])
    run.answer(1, title=_FAILED_TITLE)
    run.answer(2)
    assert run.settle() == Completed("skipped")
    assert run.used() == (1, 2)
    assert run.text == engine.ledger("-", "docs=false")
    assert run.wrapper_calls == [run.flip_call]


@_both
@pytest.mark.parametrize(
    ("returned", "failed"),
    [
        (
            _REFUSED,
            Failed("agent", "commit-on-branch.sh --artifact ledger-flip exited 1: refused"),
        ),
        (
            _LOCKED,
            Failed(
                "infra", "commit-on-branch.sh --artifact ledger-flip exited 4: a ref lock is held"
            ),
        ),
    ],
    ids=["refused", "ref-locked"],
)
def test_a_commit_that_did_not_land_is_made_by_the_next_call(
    tmp_path: Path, engine: _Engine, returned: _Returned, failed: Failed
) -> None:
    run = _Run(tmp_path, engine, [returned, _landed(engine)])
    run.answer(1)
    assert run.settle() == failed
    assert run.used() == (1,)
    assert run.text == engine.ledger("-", "docs=false")
    assert run.lines == []

    assert run.settle() == Completed("skipped")
    assert run.used() == (1,)
    assert run.wrapper_calls == [run.flip_call] * 2
    assert run.lines == [run.skipped_line]


@_both
def test_a_drive_after_the_commit_landed_uses_the_answer_and_asks_nothing(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine, [_landed(engine), _NO_CHANGE])
    run.answer(1)
    assert run.settle() == Completed("skipped")
    run.lines.clear()
    run.new_drive()
    assert run.used() == ()
    assert run.settle() == Completed("skipped")
    assert run.used() == (1,)
    assert run.text == engine.ledger("-", "docs=false")
    assert run.wrapper_calls == [run.flip_call] * 2
    assert run.lines == [f"D: ledger entry {engine.entry} skipped: not reported"]


@_both
def test_an_entry_already_skipped_is_committed_before_the_configuration_is_read(
    tmp_path: Path, engine: _Engine
) -> None:
    skipped = engine.ledger("-", "docs=false")
    run = _Run(tmp_path, engine, [_landed(engine)], ledger=skipped)
    (run.copy / "devscene.config.json").write_text("{", encoding="utf-8")
    assert run.settle() == Completed("skipped")
    assert run.used() == ()
    assert run.put_back_over == [skipped]


def test_a_commit_that_landed_wrong_is_landed_wrong(tmp_path: Path) -> None:
    run = _Run(tmp_path, _TASK, [_landed(_TASK, files=0)])
    run.answer(1)
    assert run.settle() == Completed("landed_wrong", "commit_sha: 1234567 — files_committed: 0")
    assert run.used() == (1,)
    assert run.lines == []


def test_a_push_that_failed_is_logged_and_observed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _TASK, [_landed(_TASK, pushed="failed")])
    run.answer(1)
    assert run.settle() == Completed("skipped")
    assert run.lines == [run.skipped_line, "D: the push did not land: failed"]
    assert run.observations.added == [
        (
            "silent-failure",
            "A docs-phase commit could not be pushed",
            "pushed: failed",
            "the landed commit stays unpushed until the next push",
        )
    ]


# --- a record that cannot be read ---------------------------------------------------------------


@_both
def test_an_unreadable_configuration_is_a_failed_call_that_uses_no_answer(
    tmp_path: Path, engine: _Engine
) -> None:
    run = _Run(tmp_path, engine)
    run.answer(1)
    config = run.copy / "devscene.config.json"
    config.write_text("{", encoding="utf-8")
    assert run.settle() == Failed("agent", f"{config}: not valid JSON")
    assert run.used() == ()
    assert run.text == engine.ledger()
    assert run.wrapper_calls == []

    run.docs(True)
    assert run.settle() == Completed("phase_on")
    assert run.used() == (1,)


def test_a_missing_ledger_is_a_failed_call_that_uses_no_answer(tmp_path: Path) -> None:
    run = _Run(tmp_path, _TASK)
    run.answer(1)
    run.ledger.unlink()
    assert run.settle() == Failed(
        "agent", f"the flow-progress ledger '{run.ledger}' does not exist"
    )
    assert run.used() == ()


def test_a_malformed_recorded_run_mode_uses_no_answer(tmp_path: Path) -> None:
    run = _Run(tmp_path, _TASK, docs="yes", ledger=_TASK.ledger(docs="docs=maybe"))
    run.answer(1)
    assert run.settle() == Failed(
        "agent",
        f"{run.ledger}: the '- phases:' line under '## Run mode' is not "
        "'<name>=<true|false>, …': 'parity=false, qa=false, docs=maybe'",
    )
    assert run.used() == ()
