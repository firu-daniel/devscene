"""The rule this file exists to enforce: no failure of the docs survey or of its list's commit parks
the run, only a docs phase found off or a tick that did not land. `check_docs_survey` sends targets
`HEAD` already lists on to their documents, answers `phase_off` when the docs phase is not on, logs
and observes a list at `HEAD` that cannot be read and leaves it as it is, takes up a valid list an
ended drive left on disk, writes the empty survey when no changed path needs one, and otherwise
hands the range to the survey. After other runs' sections
the range starts at the last of them, their open targets are taken over, and those sections are read
from `HEAD` alone, so no edit left on disk loses a target or lists it open twice.
`commit_docs_targets` makes one pushed `docs-targets` commit, with `--flip Dd` and the outcome
`nothing` for an empty survey only, and leaves no refused list staged, nor on disk once unstaged.
The four document functions reach the list, the progress record and the state they are handed.
`settle_docs_phase_off` reads the answers raised under the flow it is told, by default the task
run's, and the ones it used are `used_phase_off_answers`.
`tick_docs_survey` makes the pushed `ledger-flip --entry Dd` commit, a refusal a `Failed`.
`DOCS_SURVEY_FUNCTIONS` binds exactly the shipped graph's functions, each with an outcome its nodes
have.
Given a user-review round's run and entry, the same functions read and write that round's section
after the task run's, and tick `R5d`. With `leave_clean`, what the docs step left modified is back
at `HEAD` before the commit that carries the tick, a failure of that is logged only, and without it
nothing is put back. With `users_checkout` too, only what is shown to be the run's goes back.

The run copy, a git repository with the machine's `git` configuration shut out, and the main
checkout are planted under `tmp_path`; the main checkout carries the commit wrapper, a bash script
that logs its argv, runs a planted action in the run copy, prints a planted return block and exits
with a planted code per call. Every expected value is a literal written from the task plan's rules,
never taken from the output of the code under test.

Deliberately not covered:
- The real wrapper's `docs-targets` and `ledger-flip` kinds: its own suite's.
- Which paths need a survey: `tests/test_docs_survey.py`.
- The range's commands: `tests/test_survey_range.py`.
- The dispatch and the list it writes: `tests/test_docs_survey_dispatch.py`.
- Each answer of the four document functions: `tests/test_docs_next_target.py` and
  `tests/test_docs_document_commits.py`.
- Each answer of `settle_docs_phase_off`: `tests/test_docs_phase_off.py`.
- Which files the put-back covers, and when: `tests/test_open_docs_step.py`.
- Which changes are shown to be the run's: `tests/test_docs_phase_changes.py`.
- The walk over the graph and its exits: the row runner's suite's.
"""

import asyncio
import json
import os
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, FunctionNode, NodeResult, load_graph_file

from devscene_flow_host.host.docs_documents_dispatch import DocsDocumentsState
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.docs_survey_dispatch import DocsSurveyState
from devscene_flow_host.host.docs_survey_step import DOCS_SURVEY_FUNCTIONS, DocsSurveyFunctions
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.push_points import HeldPushLatch
from round_fixtures import commit, git

_GRAPH = load_graph_file(
    Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows/task_docs_survey.graph.json"
)
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] G.     Gates\n- [ ] Dd.     Docs\n"
_DONE_LEDGER: Final = "# Flow progress\n\n- [x] G.     Gates\n- [x] Dd.     Docs\n"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_LIST_REL: Final = "state/docs_catalog/feat_x_doc_targets.md"
_TITLE: Final = "# Documentation targets — feat_x\n"
_TARGETS: Final = (
    f"{_TITLE}\n"
    "## Survey — task\n"
    "- surveyed: 1234567\n"
    "- result: targets\n"
    "- [ ] `a` · new · docs/a.md\n"
    "  - reason: new module\n"
    "  - hints:\n"
)
_TICKED_TARGETS: Final = _TARGETS.replace("- [ ] `a`", "- [x] `a`")
_NOTHING: Final = (
    f"{_TITLE}\n## Survey — task\n- surveyed: 1234567\n- result: none\n- reason: nothing new\n"
)
_OTHER_RUN: Final = (
    f"{_TITLE}\n"
    "## Survey — user_review round 1\n"
    "- surveyed: 1234567\n"
    "- result: none\n"
    "- reason: nothing new\n"
)
_FOLLOWING: Final = _OTHER_RUN + _TARGETS.removeprefix(_TITLE)
_NO_ENTRY: Final = f"{_TITLE}\n## Survey — task\n- surveyed: 1234567\n- result: targets\n"
_BROKEN: Final = f"{_TITLE}\n## Survey — task\n- surveyed: 1234567\n"
_BROKEN_CAUSE: Final = "no '- result:' line under '## Survey — task'"
_FIRST_ROUND: Final = "## Survey — user_review round 1\n"
_BROKEN_EARLIER: Final = f"{_TITLE}\n{_FIRST_ROUND}- surveyed: 1234567\n"
_BROKEN_EARLIER_CAUSE: Final = "no '- result:' line under '## Survey — user_review round 1'"
_OLD: Final = "`old` · new · docs/old.md\n  - reason: an old module\n  - hints: src/old.py\n"
_OLD_OPEN: Final = f"- [ ] {_OLD}"
_OLD_MOVED: Final = f"- [-] {_OLD}  - cause: moved to task\n"
_EARLIER_START: Final = f"{_TITLE}\n{_FIRST_ROUND}- surveyed: 1234567\n- result: targets\n"
_EARLIER_OPEN: Final = _EARLIER_START + _OLD_OPEN
_EARLIER_TICKED: Final = f"{_EARLIER_START}- [x] {_OLD}"
_EARLIER_MOVED: Final = _EARLIER_START + _OLD_MOVED
_OWN_TARGETS: Final = _TARGETS.removeprefix(_TITLE)
_OWN_NOTHING: Final = _NOTHING.removeprefix(_TITLE)
_TAKEN_OVER: Final = _EARLIER_MOVED + _OWN_TARGETS + _OLD_OPEN
_ON: Final[dict[str, object]] = {"phases": {"docs": True}, "docs": {"root": "docs"}}
_COST: Final = "the driver records no documentation targets for the branch"
_PUSH_ENTRY: Final = (
    "## A docs-phase commit could not be pushed\n"
    "- **category:** silent-failure\n"
    "- **evidence:** pushed: failed\n"
    "- **cost this run:** the landed commit stays unpushed until the next push\n\n"
)
_COMMITTED_LINE: Final = (
    "D: docs target list committed: 1234567 chore: Record docs targets for feat_x"
)
_TICKED_LINE: Final = "D: ledger entry Dd ticked: 1234567 chore: Flow progress Dd for feat_x"
_REFUSED_CAUSE: Final = "commit-on-branch.sh --artifact docs-targets exited 1: refused"
_LOCKED_CAUSE: Final = "commit-on-branch.sh --artifact docs-targets exited 4: a ref lock is held"
_GIT: Final = "git -c user.name=r -c user.email=r@r -c core.hooksPath=/dev/null"
_STAGE: Final = f"{_GIT} add -- {_LIST_REL}"
_LAND: Final = f"{_STAGE} && {_GIT} commit -q -m Land -- {_LIST_REL}"
_Returned = tuple[int, str, str]
_REFUSED: Final[_Returned] = (1, "error: refused\n", _STAGE)
_LOCKED: Final[_Returned] = (4, "error: a ref lock is held\n", _STAGE)

_not_as_root = pytest.mark.skipif(
    os.geteuid() == 0, reason="root ignores a directory's permission bits"
)


def _entry(problem: str, cause: str) -> str:
    return (
        f"## {problem}\n"
        "- **category:** silent-failure\n"
        f"- **evidence:** {cause}\n"
        f"- **cost this run:** {_COST}\n\n"
    )


def _not_surveyed_entry(cause: str) -> str:
    return _entry("The docs survey was not made", cause)


def _unreadable_entry(cause: str) -> str:
    return (
        "## The committed docs target list cannot be read\n"
        "- **category:** silent-failure\n"
        f"- **evidence:** {_LIST_REL}: {cause}\n"
        "- **cost this run:** the documents the list still names are not written\n\n"
    )


def _not_committed_entry(cause: str) -> str:
    return _entry("The docs target list was written but not committed", cause)


def _commit_return(
    *, files: int = 1, flipped: str = "none", pushed: str = "yes", action: str = ":"
) -> _Returned:
    return (
        0,
        "commit_sha: 1234567\n"
        "subject: chore: Record docs targets for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        f"ledger_flipped: {flipped}\n"
        f"pushed: {pushed}\n",
        action,
    )


def _tick_return(*, files: int = 1, pushed: str = "yes") -> _Returned:
    return (
        0,
        "commit_sha: 1234567\n"
        "subject: chore: Flow progress Dd for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        "ledger_flipped: none\n"
        f"pushed: {pushed}\n",
        ":",
    )


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Run:
    def __init__(
        self,
        tmp_path: Path,
        calls: Sequence[_Returned] = (),
        *,
        config: dict[str, object] | None = None,
        ledger: str | None = _OPEN_LEDGER,
        run: str = "task",
        entry: str = "Dd",
        flow: str = "task_docs_survey",
        leave_clean: bool = False,
        users_checkout: bool = False,
    ) -> None:
        """`calls` is one `(exit code, stdout, action)` per wrapper call, in order; `config` is
        what the run copy's configuration holds beside its fixed keys."""
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.lines: list[str] = []
        self.state = DocsSurveyState()
        self.documents = DocsDocumentsState()
        scripts = self.main / "tools"
        scripts.mkdir(parents=True)
        fixed = {"defaultBranch": "dev", "stateDir": "state", "scriptsDir": "tools"}
        (self.main / "devscene.config.json").write_text(json.dumps(fixed), encoding="utf-8")
        for n, (code, stdout, action) in enumerate(calls, start=1):
            (scripts / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
            (scripts / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
            (scripts / f"action_{n}.sh").write_text(f"{action}\n", encoding="utf-8")
        wrapper = scripts / "commit-on-branch.sh"
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
            'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
            'bash "$here/action_$n.sh" || exit 9\n'
            'cat "$here/stdout_$n.txt"\n'
            'exit "$(cat "$here/code_$n.txt")"\n',
            encoding="utf-8",
        )
        self.worktree.mkdir()
        git(self.worktree, "init", "-q", "-b", "dev")
        self.config = self.worktree / "devscene.config.json"
        held = {**fixed, **(_ON if config is None else config)}
        self.config.write_text(json.dumps(held), encoding="utf-8")
        commit(self.worktree, [self.config], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", "feat_x")
        self.ledger = self.worktree / _LEDGER_REL
        if ledger is not None:
            self.ledger.parent.mkdir(parents=True)
            self.ledger.write_text(ledger, encoding="utf-8")
        self.list = self.worktree / _LIST_REL
        self.observations = Observations()
        self.observations.bind(
            ObservationsTarget(
                repo_root=self.worktree,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=wrapper,
                record=tmp_path / "logs" / "observations.json",
                home=str(tmp_path / "home"),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
            )
        )
        self.observations.start()
        self.progress = DocsProgressStore(self.worktree, "state", "feat_x")
        self.functions = DocsSurveyFunctions(
            repo_root=self.worktree,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            home=str(tmp_path / "home"),
            state=self.state,
            documents=self.documents,
            progress=self.progress,
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
            run=run,
            entry=entry,
            leave_clean=leave_clean,
            users_checkout=users_checkout,
            used_phase_off_answers=(),
            # A task run's functions take their default flow.
            **({} if flow == "task_docs_survey" else {"flow": flow}),
        )

    def change(self, rel: str) -> None:
        path = self.worktree / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("changed\n", encoding="utf-8")
        commit(self.worktree, [path], "feat: Change")

    def plant(self, text: str, *, committed: bool = False) -> None:
        self.list.parent.mkdir(parents=True, exist_ok=True)
        self.list.write_text(text, encoding="utf-8")
        if committed:
            commit(self.worktree, [self.list], "chore: Plant list")

    def run(self, function: str) -> NodeResult:
        call = Call("node", function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.functions.run(call))

    def check(self) -> NodeResult:
        return self.run("check_docs_survey")

    def commit(self) -> NodeResult:
        return self.run("commit_docs_targets")

    def tick(self) -> NodeResult:
        return self.run("tick_docs_survey")

    @property
    def head(self) -> str:
        return git(self.worktree, "rev-parse", "HEAD").strip()

    @property
    def text(self) -> str:
        return self.list.read_text(encoding="utf-8")

    @property
    def list_status(self) -> str:
        return git(self.worktree, "status", "--porcelain", "--", _LIST_REL)

    @property
    def observed(self) -> str:
        """The entries this drive observed, between the file's heading and its closing label."""
        text = (self.worktree / "state/improvement_observations/feat_x.md").read_text(
            encoding="utf-8"
        )
        return text.removeprefix("# Run driver — 2026-11-27T10:00:00Z\n\n").removesuffix(
            "# Task run (Phase D)\n"
        )

    @property
    def wrapper_calls(self) -> list[str]:
        log = self.main / "tools" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def commit_call(self) -> str:
        return f"--repo {self.worktree} --artifact docs-targets --push"

    @property
    def flip_call(self) -> str:
        return f"--repo {self.worktree} --artifact docs-targets --flip Dd --push"

    @property
    def tick_call(self) -> str:
        return f"--repo {self.worktree} --artifact ledger-flip --entry Dd --push"


def test_the_table_binds_exactly_the_graphs_functions(tmp_path: Path) -> None:
    assert dict(DOCS_SURVEY_FUNCTIONS) == {
        "check_docs_survey": "survey",
        "settle_docs_phase_off": "skipped",
        "commit_docs_targets": "committed",
        "next_docs_target": "write",
        "commit_docs_document": "committed",
        "close_docs_target": "closed",
        "finish_docs_list": "finished",
        "tick_docs_survey": "committed",
    }
    assert set(_GRAPH.vocabulary.functions or {}) == set(DOCS_SURVEY_FUNCTIONS)
    for node in _GRAPH.nodes.values():
        if isinstance(node, FunctionNode):
            assert DOCS_SURVEY_FUNCTIONS[node.function] in node.outcomes
    functions = _Run(tmp_path).functions
    assert all(functions.provides(name) for name in DOCS_SURVEY_FUNCTIONS)
    assert not functions.provides("tick_statistics")


def test_an_unknown_function_is_a_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError) as raised:
        _Run(tmp_path).run("tick_statistics")
    assert str(raised.value) == "DocsSurveyFunctions provides no function 'tick_statistics'"


# --- check_docs_survey --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("config", "cause"),
    [
        ({"phases": {"docs": False}, "docs": {"root": "docs"}}, "phases.docs is off"),
        ({}, "phases.docs is off"),
        ({"phases": {"docs": "yes"}, "docs": {"root": "docs"}}, "phases.docs is not a boolean"),
    ],
)
def test_a_docs_phase_not_on_is_phase_off_and_changes_nothing(
    tmp_path: Path, config: dict[str, object], cause: str
) -> None:
    run = _Run(tmp_path, config=config)
    run.change("src/a.py")
    head = run.head
    assert run.check() == Completed("phase_off")
    assert run.lines == [f"D: no docs survey: {cause}"]
    assert run.observed == ""
    assert run.ledger.read_text(encoding="utf-8") == _OPEN_LEDGER
    assert run.wrapper_calls == []
    assert run.head == head
    assert not run.list.exists()


def test_an_unreadable_configuration_is_phase_off_and_changes_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.config.write_text("{", encoding="utf-8")
    assert run.check() == Completed("phase_off")
    assert run.lines == [f"D: no docs survey: {run.config}: not valid JSON"]
    assert run.observed == ""
    assert run.ledger.read_text(encoding="utf-8") == _OPEN_LEDGER
    assert run.wrapper_calls == []


def test_the_docs_phase_on_with_no_docs_root_is_not_surveyed(tmp_path: Path) -> None:
    run = _Run(tmp_path, config={"phases": {"docs": True}})
    run.plant(_TARGETS, committed=True)
    assert run.check() == Completed("not_surveyed")
    assert run.lines == ["D: the docs survey was not made: docs.root is not set"]
    assert run.observed == _not_surveyed_entry("docs.root is not set")


@pytest.mark.parametrize(("text", "outcome"), [(_TARGETS, "open"), (_NOTHING, "nothing")])
def test_a_committed_list_is_not_surveyed_again(tmp_path: Path, text: str, outcome: str) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(text, committed=True)
    assert run.check() == Completed(outcome)
    assert run.lines == []
    assert run.state == DocsSurveyState()


def test_a_sessions_uncommitted_tick_is_left_untouched(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_TARGETS, committed=True)
    run.plant(_TICKED_TARGETS)
    assert run.check() == Completed("open")
    assert run.text == _TICKED_TARGETS


@pytest.mark.parametrize(
    ("text", "cause"),
    [(_BROKEN, _BROKEN_CAUSE), (_NO_ENTRY, "no entry under '- result: targets'")],
)
def test_a_committed_section_that_does_not_parse_is_unreadable(
    tmp_path: Path, text: str, cause: str
) -> None:
    run = _Run(tmp_path)
    run.plant(text, committed=True)
    run.plant(_TARGETS)
    assert run.check() == Completed("unreadable")
    assert run.lines == [f"D: the committed docs target list does not parse: {run.list}: {cause}"]
    assert run.observed == _unreadable_entry(cause)
    assert run.text == _TARGETS


def test_targets_after_another_runs_section_are_open_and_the_disk_is_untouched(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)
    run.plant(_FOLLOWING, committed=True)
    ticked = _FOLLOWING.replace("- [ ] `a`", "- [x] `a`")
    run.plant(ticked)
    assert run.check() == Completed("open")
    assert run.lines == []
    assert run.text == ticked
    assert run.state == DocsSurveyState()


@pytest.mark.parametrize("text", [_BROKEN_EARLIER, _BROKEN_EARLIER + _OWN_TARGETS])
def test_an_earlier_section_that_does_not_parse_is_unreadable(tmp_path: Path, text: str) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(text, committed=True)
    run.plant(_TARGETS)
    assert run.check() == Completed("unreadable")
    assert run.lines == [
        f"D: the committed docs target list does not parse: {run.list}: {_BROKEN_EARLIER_CAUSE}"
    ]
    assert run.observed == _unreadable_entry(_BROKEN_EARLIER_CAUSE)
    assert run.text == _TARGETS


def test_a_committed_list_that_is_not_utf_8_is_unreadable(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_EARLIER_OPEN, committed=True)
    raw = _EARLIER_OPEN.encode("utf-8") + b"\xff\n"
    run.list.write_bytes(raw)
    commit(run.worktree, [run.list], "plant a list that is not UTF-8")
    assert run.check() == Completed("unreadable")
    assert run.lines == [
        f"D: the committed docs target list does not parse: {run.list}: not UTF-8 text"
    ]
    assert run.observed == _unreadable_entry("not UTF-8 text")
    assert run.list.read_bytes() == raw
    assert run.list_status == ""


def test_an_empty_survey_after_a_section_that_does_not_parse_is_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_BROKEN_EARLIER + _OWN_NOTHING, committed=True)
    assert run.check() == Completed("nothing")
    assert run.lines == []


@pytest.mark.parametrize(
    ("disk", "expected"),
    [
        pytest.param(
            _EARLIER_OPEN + _OWN_TARGETS + _OLD_OPEN, _TAKEN_OVER, id="added-but-not-marked-moved"
        ),
        pytest.param(_EARLIER_MOVED + _OWN_TARGETS, _TAKEN_OVER, id="marked-moved-but-not-added"),
        pytest.param(_EARLIER_TICKED + _OWN_TARGETS, _TAKEN_OVER, id="ticked-in-the-earlier-one"),
        pytest.param(_TARGETS, _TAKEN_OVER, id="the-earlier-section-lost"),
        pytest.param(
            _EARLIER_OPEN + _OWN_NOTHING,
            f"{_EARLIER_MOVED}\n## Survey — task\n- surveyed: 1234567\n- result: targets\n"
            f"{_OLD_OPEN}",
            id="an-empty-survey",
        ),
    ],
)
def test_this_runs_section_on_disk_is_rebuilt_on_the_committed_ones(
    tmp_path: Path, disk: str, expected: str
) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_EARLIER_OPEN, committed=True)
    run.plant(disk)
    assert run.check() == Completed("written")
    assert run.text == expected
    assert run.lines == []
    assert run.state == DocsSurveyState()


def test_a_finished_takeover_on_disk_is_not_written_again(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_EARLIER_OPEN, committed=True)
    run.plant(_TAKEN_OVER)
    before = run.list.stat()
    assert run.check() == Completed("written")
    assert run.text == _TAKEN_OVER
    after = run.list.stat()
    assert (after.st_ino, after.st_mtime_ns) == (before.st_ino, before.st_mtime_ns)


@pytest.mark.parametrize(
    ("raw", "cause"),
    [
        pytest.param(_EARLIER_TICKED.encode(), "it differs from HEAD's", id="an-uncommitted-tick"),
        pytest.param(_TITLE.encode(), "it differs from HEAD's", id="the-section-lost"),
        pytest.param(None, "no such file", id="a-missing-file"),
        pytest.param(
            (_EARLIER_OPEN + _BROKEN.removeprefix(_TITLE)).encode(),
            _BROKEN_CAUSE,
            id="a-broken-section-of-this-run",
        ),
        pytest.param(b"\xff\n", "not UTF-8 text", id="not-utf8"),
    ],
)
def test_a_disk_text_that_differs_from_the_committed_sections_is_put_back_and_surveyed(
    tmp_path: Path, raw: bytes | None, cause: str
) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_EARLIER_OPEN, committed=True)
    if raw is None:
        run.list.unlink()
    else:
        run.list.write_bytes(raw)
    assert run.check() == Completed("survey")
    assert run.lines == [f"D: the uncommitted docs target list is put back: {run.list}: {cause}"]
    assert run.observed == ""
    assert run.text == _EARLIER_OPEN
    assert run.list_status == ""


@_not_as_root
def test_earlier_sections_that_cannot_be_put_back_are_not_surveyed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("docs/a.md")
    run.plant(_EARLIER_OPEN, committed=True)
    run.plant(_EARLIER_TICKED)
    run.list.parent.chmod(0o555)
    try:
        assert run.check() == Completed("not_surveyed")
    finally:
        run.list.parent.chmod(0o755)
    assert len(run.lines) == 3
    assert run.lines[0] == (
        f"D: the uncommitted docs target list is put back: {run.list}: it differs from HEAD's"
    )
    assert run.lines[1].startswith(
        "D: the docs target list was not put back: [Errno 13] Permission denied: "
    )
    assert run.lines[2] == (
        f"D: the docs survey was not made: {run.list}: it still differs from HEAD's"
    )
    assert run.observed == _not_surveyed_entry(f"{_LIST_REL}: it still differs from HEAD's")
    assert run.text == _EARLIER_TICKED
    assert run.state == DocsSurveyState()


@pytest.mark.parametrize("committed", [None, _TITLE])
def test_other_runs_sections_that_are_not_committed_are_put_back(
    tmp_path: Path, committed: str | None
) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    if committed is not None:
        run.plant(committed, committed=True)
    run.plant(_OTHER_RUN)
    assert run.check() == Completed("survey")
    assert run.lines == [
        f"D: the uncommitted docs target list is put back: {run.list}: it has other runs' "
        "sections, which HEAD does not"
    ]
    assert (run.text if run.list.exists() else None) == committed
    assert run.list_status == ""


def test_the_range_starts_at_the_last_of_two_earlier_sections(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    first = run.head
    run.change("src/b.py")
    second = run.head
    listed = (
        f"{_TITLE}\n"
        f"{_FIRST_ROUND}- surveyed: {first}\n- result: none\n- reason: nothing new\n\n"
        "## Survey — user_review round 2\n"
        f"- surveyed: {second}\n- result: none\n- reason: nothing new\n"
    )
    run.plant(listed, committed=True)
    run.change("src/c.py")
    assert run.check() == Completed("survey")
    assert run.state.docs_root == "docs"
    assert run.state.range is not None
    assert run.state.range.surveyed == run.head
    assert run.state.range.names == ("src/c.py",)
    assert run.lines == []
    assert run.text == listed


def test_a_last_survey_not_in_the_history_gives_the_whole_branch(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_OTHER_RUN.replace("1234567", "1" * 40), committed=True)
    run.change("src/b.py")
    assert run.check() == Completed("survey")
    assert run.state.range is not None
    assert run.state.range.names == ("src/a.py", "src/b.py")


@pytest.mark.parametrize(
    ("entry", "earlier", "own", "lines"),
    [
        pytest.param(
            f"- [x] {_OLD}",
            f"- [x] {_OLD}",
            "- result: none\n- reason: no product-code changes\n",
            ["docs phase: no product-code changes — skipped"],
            id="no-open-target",
        ),
        pytest.param(
            _OLD_OPEN,
            _OLD_MOVED,
            f"- result: targets\n{_OLD_OPEN}",
            [
                "docs phase: no product-code changes since the last survey — not surveyed",
                "D: docs targets taken over from an earlier survey: old",
            ],
            id="an-open-target",
        ),
    ],
)
def test_no_product_change_since_the_last_survey_writes_this_runs_section(
    tmp_path: Path, entry: str, earlier: str, own: str, lines: list[str]
) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    start = f"{_TITLE}\n{_FIRST_ROUND}- surveyed: {run.head}\n- result: targets\n"
    run.plant(start + entry, committed=True)
    run.change("docs/b.md")
    assert run.check() == Completed("written")
    assert run.text == f"{start}{earlier}\n## Survey — task\n- surveyed: {run.head}\n{own}"
    assert run.lines == lines
    assert run.observed == ""
    assert run.state == DocsSurveyState()


@pytest.mark.parametrize("text", [_TARGETS, _NOTHING])
def test_a_valid_list_on_disk_is_written_without_a_survey(tmp_path: Path, text: str) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(text)
    assert run.check() == Completed("written")
    assert run.text == text
    assert run.lines == []
    assert run.state == DocsSurveyState()


@pytest.mark.parametrize("raw", [_BROKEN.encode(), b"\xff\n"])
def test_a_list_on_disk_that_does_not_parse_is_put_back_and_surveyed(
    tmp_path: Path, raw: bytes
) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant("")
    run.list.write_bytes(raw)
    git(run.worktree, "add", "--", _LIST_REL)
    assert run.check() == Completed("survey")
    cause = _BROKEN_CAUSE if raw != b"\xff\n" else "not UTF-8 text"
    assert run.lines == [f"D: the uncommitted docs target list is put back: {run.list}: {cause}"]
    assert run.observed == ""
    assert not run.list.exists()
    assert run.list_status == ""


def test_a_broken_section_after_a_committed_title_goes_back_to_the_title(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_TITLE, committed=True)
    run.plant(_BROKEN)
    assert run.check() == Completed("survey")
    assert run.text == _TITLE
    assert run.list_status == ""


@_not_as_root
def test_a_broken_list_that_cannot_be_put_back_is_not_surveyed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("src/a.py")
    run.plant(_BROKEN)
    run.list.parent.chmod(0o555)
    try:
        assert run.check() == Completed("not_surveyed")
    finally:
        run.list.parent.chmod(0o755)
    assert run.lines == [
        f"D: the uncommitted docs target list is put back: {run.list}: {_BROKEN_CAUSE}",
        f"D: the docs target list was not put back: [Errno 13] Permission denied: '{run.list}'",
        f"D: the docs survey was not made: {run.list}: {_BROKEN_CAUSE}",
    ]
    assert run.observed == _not_surveyed_entry(f"{_LIST_REL}: {_BROKEN_CAUSE}")
    assert run.state == DocsSurveyState()


def test_only_listed_paths_changed_writes_the_empty_survey(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("docs/a.md")
    run.change("tools/run.sh")
    assert run.check() == Completed("written")
    assert run.text == (
        "# Documentation targets — feat_x\n\n"
        "## Survey — task\n"
        f"- surveyed: {run.head}\n"
        "- result: none\n"
        "- reason: no product-code changes\n"
    )
    assert run.lines == ["docs phase: no product-code changes — skipped"]
    assert run.observed == ""
    assert run.state == DocsSurveyState()


def test_a_product_change_hands_the_range_and_the_docs_root_to_the_survey(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.change("docs/a.md")
    run.change("src/a.py")
    assert run.check() == Completed("survey")
    assert run.state.docs_root == "docs"
    assert run.state.range is not None
    assert run.state.range.surveyed == run.head
    assert run.state.range.names == ("docs/a.md", "src/a.py")
    assert run.lines == []
    assert not run.list.exists()


def test_a_range_git_refuses_is_not_surveyed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    git(run.worktree, "branch", "-q", "-D", "dev")
    assert run.check() == Completed("not_surveyed")
    assert len(run.lines) == 1
    assert run.lines[0].startswith(
        "D: the docs survey was not made: git rev-parse --verify --quiet 'dev^{commit}' in "
    )
    assert run.observed.count("## The docs survey was not made\n") == 1


def test_an_unanticipated_error_is_not_surveyed_with_a_cause_on_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_args: object, **_options: object) -> None:
        raise ValueError("first\nsecond")

    monkeypatch.setattr("devscene_flow_host.host.docs_survey_step.read_survey_range", refuse)
    run = _Run(tmp_path)
    assert run.check() == Completed("not_surveyed")
    assert run.lines == ["D: the docs survey was not made: first second"]
    assert run.observed == _not_surveyed_entry("first second")


# --- commit_docs_targets ------------------------------------------------------------------------


def test_a_list_with_targets_is_committed_with_the_entry_open(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_commit_return()])
    run.plant(_TARGETS)
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.lines == [_COMMITTED_LINE]
    assert run.observed == ""
    assert run.text == _TARGETS


def test_an_empty_survey_is_committed_with_the_entrys_tick(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_commit_return(files=2, flipped="- [x] Dd.     Docs")])
    run.plant(_NOTHING)
    assert run.commit() == Completed("nothing")
    assert run.wrapper_calls == [run.flip_call]
    assert run.lines == [_COMMITTED_LINE]


def test_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [(3, "error: nothing to commit\n", ":")])
    run.plant(_TARGETS, committed=True)
    assert run.commit() == Completed("committed")
    assert run.lines == ["D: docs target list committed: not reported"]
    assert run.observed == ""


@pytest.mark.parametrize("text", [None, _TITLE, _OTHER_RUN, _BROKEN])
def test_no_valid_section_on_disk_is_rechecked_with_no_commit(
    tmp_path: Path, text: str | None
) -> None:
    run = _Run(tmp_path)
    if text is not None:
        run.plant(text)
    assert run.commit() == Completed("recheck")
    assert run.wrapper_calls == []
    assert run.lines == []


def test_a_list_that_cannot_be_read_is_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.list.mkdir(parents=True)
    assert run.commit() == Completed("recheck")
    assert run.wrapper_calls == []


def test_a_ref_lock_at_the_commit_is_retried(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_LOCKED, _commit_return()])
    run.plant(_TARGETS)
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls == [run.commit_call] * 2
    assert run.lines == [_COMMITTED_LINE]


@pytest.mark.parametrize(
    ("calls", "cause"), [([_REFUSED], _REFUSED_CAUSE), ([_LOCKED] * 3, _LOCKED_CAUSE)]
)
def test_a_refused_new_list_is_gone_from_disk_and_from_the_index(
    tmp_path: Path, calls: list[_Returned], cause: str
) -> None:
    run = _Run(tmp_path, calls)
    run.plant(_TARGETS)
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call] * len(calls)
    assert run.lines == [f"D: the docs target list was not committed: {cause}"]
    assert run.observed == _not_committed_entry(cause)
    assert not run.list.exists()
    assert run.list_status == ""


def test_a_refused_list_goes_back_to_its_committed_bytes(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    run.plant(_TITLE, committed=True)
    run.plant(_TARGETS)
    assert run.commit() == Completed("not_committed")
    assert run.text == _TITLE
    assert run.list_status == ""


def test_a_refused_takeover_gives_the_earlier_sections_back(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    run.plant(_EARLIER_OPEN, committed=True)
    assert run.check() == Completed("written")
    assert "- [-] `old`" in run.text
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.text == _EARLIER_OPEN
    assert run.list_status == ""


def test_putting_the_list_back_runs_no_hook_of_the_repository(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    run.plant(_TARGETS)
    ran = tmp_path / "hook-ran"
    hook = run.worktree / ".git/hooks/post-index-change"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(f"#!/bin/sh\n: >'{ran}'\n", encoding="utf-8")
    hook.chmod(0o755)
    assert run.commit() == Completed("not_committed")
    assert not ran.exists()


def test_a_list_that_cannot_be_unstaged_is_one_more_line_and_stays(tmp_path: Path) -> None:
    run = _Run(tmp_path, [(1, "error: refused\n", f"{_STAGE} && : >.git/index.lock")])
    run.plant(_TARGETS)
    assert run.commit() == Completed("not_committed")
    assert len(run.lines) == 2
    assert run.lines[0] == f"D: the docs target list was not committed: {_REFUSED_CAUSE}"
    assert run.lines[1].startswith(
        "D: the docs target list was not put back: git -c core.hooksPath=/dev/null reset --quiet "
        f"-- {_LIST_REL} in {run.worktree} exited 128 ("
    )
    assert run.observed == _not_committed_entry(_REFUSED_CAUSE)
    assert run.text == _TARGETS


@pytest.mark.parametrize(
    ("text", "returned", "cause"),
    [
        (_TARGETS, _commit_return(files=0), "files_committed: 0"),
        (_NOTHING, _commit_return(), "ledger_flipped: none, not Dd"),
    ],
)
def test_a_commit_that_landed_wrong_is_not_committed(
    tmp_path: Path, text: str, returned: _Returned, cause: str
) -> None:
    run = _Run(tmp_path, [returned])
    run.plant(text)
    assert run.commit() == Completed("not_committed")
    cause = f"commit_sha: 1234567 — {cause}"
    assert run.lines == [f"D: the docs target list was not committed: {cause}"]
    assert run.observed == _not_committed_entry(cause)
    assert not run.list.exists()


@pytest.mark.parametrize(
    ("returned", "cause"),
    [
        ((1, "error: refused\n", _LAND), _REFUSED_CAUSE),
        (_commit_return(action=_LAND), "commit_sha: 1234567 — ledger_flipped: none, not Dd"),
    ],
)
def test_a_list_that_landed_after_all_is_rechecked_and_kept(
    tmp_path: Path, returned: _Returned, cause: str
) -> None:
    run = _Run(tmp_path, [returned])
    run.plant(_NOTHING)
    assert run.commit() == Completed("recheck")
    assert run.lines == [f"D: the docs target list was not committed: {cause}"]
    assert run.observed == _not_committed_entry(cause)
    assert run.text == _NOTHING
    assert run.check() == Completed("nothing")


def test_a_wrapper_that_cannot_be_launched_is_not_committed_nor_put_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # With no `PATH` neither `bash` nor the `git` that reads `HEAD` can be launched.
    run = _Run(tmp_path)
    run.plant(_TARGETS)
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    assert run.commit() == Completed("not_committed")
    assert run.lines == [
        "D: the docs target list was not committed: [Errno 2] No such file or directory: 'bash'",
        "D: the docs target list was not put back: [Errno 2] No such file or directory: 'git'",
    ]
    assert run.text == _TARGETS


def test_a_main_checkout_with_no_configuration_is_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_TARGETS)
    (run.main / "devscene.config.json").unlink()
    assert run.commit() == Completed("not_committed")
    assert run.lines == [
        f"D: the docs target list was not committed: no devscene.config.json at {run.main}"
    ]
    assert not run.list.exists()


@pytest.mark.parametrize(("value", "entry"), [("refused", ""), ("failed", _PUSH_ENTRY)])
def test_a_push_that_did_not_land_is_logged_and_changes_no_outcome(
    tmp_path: Path, value: str, entry: str
) -> None:
    run = _Run(tmp_path, [_commit_return(pushed=value)])
    run.plant(_TARGETS)
    assert run.commit() == Completed("committed")
    assert run.lines == [_COMMITTED_LINE, f"D: the push did not land: {value}"]
    assert run.observed == entry


# --- the document functions ---------------------------------------------------------------------


def test_the_document_functions_share_the_state_and_the_progress_they_are_handed(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, [_commit_return()])
    run.plant(_TARGETS, committed=True)
    assert run.run("next_docs_target") == Completed("write")
    assert run.documents.target is not None
    assert run.documents.target.path == "docs/a.md"
    record = run.progress.read()
    assert record is not None
    assert (record.slug, record.step) == ("a", "open")

    assert run.run("commit_docs_document") == Completed("recheck")
    assert run.wrapper_calls == []

    assert run.run("close_docs_target") == Completed("closed")
    assert "- [-] `a` · new · docs/a.md\n" in run.text
    assert run.progress.read() is None
    assert [call.split(" --path ")[0] for call in run.wrapper_calls] == [
        f"--repo {run.worktree} --artifact docs-targets"
    ]


def test_the_finish_function_logs_the_lists_totals(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_TICKED_TARGETS, committed=True)
    assert run.run("finish_docs_list") == Completed("finished")
    assert run.lines == ["D: docs phase: 1 written, 0 skipped, 0 open"]
    assert run.wrapper_calls == []


# --- settle_docs_phase_off ----------------------------------------------------------------------


def _answer_both_flows(run: _Run) -> None:
    """Pair 1 answers a task run's `switched_off`, pair 2 a round's."""
    folder = run.worktree / "state/clarifications/feat_x"
    folder.mkdir(parents=True)
    for n, flow in enumerate(["task_docs_survey", "user_review_docs_survey"], start=1):
        question = (
            "# The docs phase was found off at switched_off\n\n"
            f"Raised by: {flow} switched_off (script-driven planning)\n"
        )
        (folder / f"question_{n}.md").write_text(question, encoding="utf-8")
        (folder / f"answer_{n}.md").write_text("done\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("flow", "used"), [("task_docs_survey", (1,)), ("user_review_docs_survey", (2,))]
)
def test_an_answer_is_read_under_the_flow_told_and_given_as_used(
    tmp_path: Path, flow: str, used: tuple[int, ...]
) -> None:
    run = _Run(tmp_path, flow=flow)
    _answer_both_flows(run)
    assert run.functions.used_phase_off_answers == ()
    assert run.run("settle_docs_phase_off") == Completed("phase_on")
    assert run.functions.used_phase_off_answers == used


# --- tick_docs_survey ---------------------------------------------------------------------------


@pytest.mark.parametrize("ledger", [_OPEN_LEDGER, _DONE_LEDGER])
def test_the_tick_is_committed_also_when_the_entry_was_already_ticked(
    tmp_path: Path, ledger: str
) -> None:
    run = _Run(tmp_path, [_tick_return()], ledger=ledger)
    assert run.tick() == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _DONE_LEDGER
    assert run.wrapper_calls == [run.tick_call]
    assert run.lines == [_TICKED_LINE]


@pytest.mark.parametrize(
    ("returned", "failed"),
    [
        (
            (1, "error: refused\n", ":"),
            Failed("agent", "commit-on-branch.sh --artifact ledger-flip exited 1: refused"),
        ),
        (
            (4, "error: a ref lock is held\n", ":"),
            Failed(
                "infra", "commit-on-branch.sh --artifact ledger-flip exited 4: a ref lock is held"
            ),
        ),
    ],
)
def test_a_refused_tick_is_a_failure_not_retried_here(
    tmp_path: Path, returned: _Returned, failed: Failed
) -> None:
    run = _Run(tmp_path, [returned])
    assert run.tick() == failed
    assert run.wrapper_calls == [run.tick_call]
    assert run.lines == []


def test_a_missing_ledger_fails_the_tick_before_the_wrapper(tmp_path: Path) -> None:
    run = _Run(tmp_path, ledger=None)
    assert run.tick() == Failed("agent", f"the ledger '{_LEDGER_REL}' does not exist")
    assert run.wrapper_calls == []


def test_a_tick_that_landed_wrong_is_landed_wrong(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return(files=0)])
    assert run.tick() == Completed("landed_wrong", "commit_sha: 1234567 — files_committed: 0")
    assert run.lines == []


# --- a user-review round ------------------------------------------------------------------------


_ROUND_LEDGER: Final = "# Flow progress\n\n- [x] RG. Run gates\n- [ ] R5d. Docs phase\n"
_REGISTER_REL: Final = "state/docs_catalog/needs_review.md"
_ROUND_TARGETS: Final = (
    f"\n{_FIRST_ROUND}- surveyed: 1234567\n- result: targets\n"
    "- [ ] `b` · new · docs/b.md\n  - reason: new module\n  - hints:\n"
)
_ROUND_NOTHING: Final = (
    f"\n{_FIRST_ROUND}- surveyed: 1234567\n- result: none\n- reason: nothing new\n"
)
_OLD_MOVED_TO_ROUND: Final = f"- [-] {_OLD}  - cause: moved to user_review round 1\n"
# What the wrapper's call finds modified, written beside the run copy.
_SEE_STATUS: Final = "git status --porcelain --untracked-files=no >../seen.txt"
_PUT_BACK: Final = "D: left uncommitted by the docs step, put back or unstaged: "
_NOT_PUT_BACK: Final = "D: left uncommitted by the docs step, not put back: "


def _round(
    tmp_path: Path,
    calls: Sequence[_Returned] = (),
    *,
    leave_clean: bool = False,
    users_checkout: bool = False,
) -> _Run:
    """A round's run whose ledger, register and document `docs/a.md` are at `HEAD`."""
    run = _Run(
        tmp_path,
        calls,
        ledger=_ROUND_LEDGER,
        run="user_review round 1",
        entry="R5d",
        flow="user_review_docs_survey",
        leave_clean=leave_clean,
        users_checkout=users_checkout,
    )
    register = run.worktree / _REGISTER_REL
    register.parent.mkdir(parents=True)
    register.write_text("register\n", encoding="utf-8")
    commit(run.worktree, [run.ledger, register], "chore: Plant round")
    run.change("docs/a.md")
    return run


def _leave_modified(run: _Run, *rels: str) -> None:
    for rel in rels:
        (run.worktree / rel).write_text("left\n", encoding="utf-8")


def _seen(tmp_path: Path) -> str:
    return (tmp_path / "seen.txt").read_text(encoding="utf-8")


def _round_tick(action: str = ":") -> _Returned:
    code, stdout, _ = _tick_return()
    return code, stdout.replace("Dd", "R5d"), action


def test_a_rounds_range_starts_at_the_task_section(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.change("src/a.py")
    run.plant(_TICKED_TARGETS.replace("1234567", run.head), committed=True)
    run.change("src/b.py")
    assert run.check() == Completed("survey")
    assert run.state.range is not None
    assert run.state.range.names == ("src/b.py",)
    assert run.lines == []


def test_a_rounds_empty_survey_takes_over_the_task_runs_open_target(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.change("src/a.py")
    start = f"{_TITLE}\n## Survey — task\n- surveyed: {run.head}\n- result: targets\n"
    run.plant(start + _OLD_OPEN, committed=True)
    run.change("docs/b.md")
    assert run.check() == Completed("written")
    assert run.text == (
        f"{start}{_OLD_MOVED_TO_ROUND}\n{_FIRST_ROUND}- surveyed: {run.head}\n"
        f"- result: targets\n{_OLD_OPEN}"
    )
    assert run.lines == [
        "docs phase: no product-code changes since the last survey — not surveyed",
        "D: docs targets taken over from an earlier survey: old",
    ]


def test_a_rounds_section_on_disk_is_rebuilt_after_the_task_section(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.change("src/a.py")
    start = f"{_TITLE}\n## Survey — task\n- surveyed: 1234567\n- result: targets\n"
    run.plant(start + _OLD_OPEN, committed=True)
    run.plant(start + _OLD_OPEN + _ROUND_TARGETS)
    assert run.check() == Completed("written")
    assert run.text == start + _OLD_MOVED_TO_ROUND + _ROUND_TARGETS + _OLD_OPEN
    assert run.lines == []


def test_a_rounds_section_on_disk_is_taken_up_where_head_has_no_list(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.change("src/a.py")
    run.plant(_TITLE + _ROUND_TARGETS)
    assert run.check() == Completed("written")
    assert run.lines == []


@pytest.mark.parametrize(
    ("own", "outcome"), [(_ROUND_TARGETS, "open"), (_ROUND_NOTHING, "nothing")]
)
def test_a_rounds_committed_section_is_not_surveyed_again(
    tmp_path: Path, own: str, outcome: str
) -> None:
    run = _round(tmp_path)
    run.change("src/a.py")
    run.plant(_TICKED_TARGETS + own, committed=True)
    assert run.check() == Completed(outcome)
    assert run.lines == []
    assert run.state == DocsSurveyState()


@pytest.mark.parametrize(
    ("text", "cause"),
    [
        pytest.param(_BROKEN, _BROKEN_CAUSE, id="the-task-section"),
        pytest.param(
            f"{_TICKED_TARGETS}\n{_FIRST_ROUND}- surveyed: 1234567\n",
            _BROKEN_EARLIER_CAUSE,
            id="its-own-section",
        ),
    ],
)
def test_a_malformed_section_is_unreadable_for_a_round(
    tmp_path: Path, text: str, cause: str
) -> None:
    run = _round(tmp_path)
    run.change("src/a.py")
    run.plant(text, committed=True)
    assert run.check() == Completed("unreadable")
    assert run.lines == [f"D: the committed docs target list does not parse: {run.list}: {cause}"]
    assert run.observed == _unreadable_entry(cause)
    assert run.text == text
    assert run.list_status == ""


def test_a_rounds_next_target_and_totals_are_its_own_sections(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant(_TICKED_TARGETS + _ROUND_TARGETS, committed=True)
    assert run.run("next_docs_target") == Completed("write")
    assert run.documents.target is not None
    assert run.documents.target.path == "docs/b.md"
    run.lines.clear()
    assert run.run("finish_docs_list") == Completed("finished")
    assert run.lines == ["D: docs phase: 0 written, 0 skipped, 1 open"]


def test_a_rounds_list_that_landed_after_all_is_rechecked(tmp_path: Path) -> None:
    run = _round(tmp_path, [(1, "error: refused\n", _LAND)])
    run.plant(_TICKED_TARGETS, committed=True)
    run.plant(_TICKED_TARGETS + _ROUND_TARGETS)
    assert run.commit() == Completed("recheck")
    assert run.text == _TICKED_TARGETS + _ROUND_TARGETS


def test_a_rounds_empty_survey_ticks_its_own_entry_with_all_but_the_list_put_back(
    tmp_path: Path,
) -> None:
    landed = _commit_return(files=2, flipped="- [x] R5d. Docs phase", action=_SEE_STATUS)
    run = _round(tmp_path, [landed], leave_clean=True)
    run.plant(_TICKED_TARGETS, committed=True)
    run.plant(_TICKED_TARGETS + _ROUND_NOTHING)
    _leave_modified(run, _REGISTER_REL, "docs/a.md")
    assert run.commit() == Completed("nothing")
    assert run.wrapper_calls == [f"--repo {run.worktree} --artifact docs-targets --flip R5d --push"]
    assert _seen(tmp_path) == f" M {_LIST_REL}\n"
    assert run.text == _TICKED_TARGETS + _ROUND_NOTHING
    assert run.lines == [
        f"{_PUT_BACK}docs/a.md",
        f"{_PUT_BACK}{_REGISTER_REL}",
        _COMMITTED_LINE,
    ]


def test_a_commit_of_targets_puts_nothing_back(tmp_path: Path) -> None:
    run = _round(tmp_path, [_commit_return(action=_SEE_STATUS)], leave_clean=True)
    run.plant(_TICKED_TARGETS, committed=True)
    run.plant(_TICKED_TARGETS + _ROUND_TARGETS)
    _leave_modified(run, _REGISTER_REL)
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls == [run.commit_call]
    assert _seen(tmp_path) == f" M {_LIST_REL}\n M {_REGISTER_REL}\n"
    assert run.lines == [_COMMITTED_LINE]


def test_what_a_round_left_modified_is_at_head_before_the_tick(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_tick(_SEE_STATUS)], leave_clean=True)
    run.plant(_TICKED_TARGETS + _ROUND_TARGETS, committed=True)
    _leave_modified(run, _LIST_REL, _REGISTER_REL, "docs/a.md")
    assert run.tick() == Completed("committed")
    assert run.wrapper_calls == [f"--repo {run.worktree} --artifact ledger-flip --entry R5d --push"]
    # Only the tick itself is left for the commit.
    assert _seen(tmp_path) == f" M {_LEDGER_REL}\n"
    assert run.text == _TICKED_TARGETS + _ROUND_TARGETS
    assert run.lines == [
        f"{_PUT_BACK}docs/a.md",
        f"{_PUT_BACK}{_LIST_REL}",
        f"{_PUT_BACK}{_REGISTER_REL}",
        "D: ledger entry R5d ticked: 1234567 chore: Flow progress R5d for feat_x",
    ]


def test_what_a_round_left_modified_is_at_head_before_the_entry_is_skipped(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_tick(_SEE_STATUS)], leave_clean=True)
    _answer_both_flows(run)
    config = json.loads(run.config.read_text(encoding="utf-8"))
    config["phases"] = {"docs": False}
    run.config.write_text(json.dumps(config), encoding="utf-8")
    commit(run.worktree, [run.config], "chore: Switch the docs phase off")
    _leave_modified(run, _REGISTER_REL, "docs/a.md")
    assert run.run("settle_docs_phase_off") == Completed("skipped")
    assert run.wrapper_calls == [f"--repo {run.worktree} --artifact ledger-flip --entry R5d --push"]
    assert _seen(tmp_path) == f" M {_LEDGER_REL}\n"
    assert run.ledger.read_text(encoding="utf-8") == _ROUND_LEDGER.replace("[ ] R5d", "[-] R5d")
    assert run.lines == [
        f"{_PUT_BACK}docs/a.md",
        f"{_PUT_BACK}{_REGISTER_REL}",
        "D: ledger entry R5d skipped: 1234567 chore: Flow progress R5d for feat_x",
    ]


def test_a_path_that_cannot_be_put_back_is_logged_and_the_entry_ticked(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_tick()], leave_clean=True)
    document = run.worktree / "docs/a.md"
    document.unlink()
    document.symlink_to(tmp_path / "outside.md")
    assert run.tick() == Completed("committed")
    assert run.lines == [
        f"{_NOT_PUT_BACK}docs/a.md: {document}: {document} is a symbolic link",
        "D: ledger entry R5d ticked: 1234567 chore: Flow progress R5d for feat_x",
    ]
    assert "- [x] R5d." in run.ledger.read_text(encoding="utf-8")


def test_a_put_back_that_raises_is_logged_and_the_entry_ticked(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_tick()], leave_clean=True)
    run.config.unlink()
    assert run.tick() == Completed("committed")
    assert run.lines == [
        f"{_NOT_PUT_BACK}no devscene.config.json at {run.worktree}",
        "D: ledger entry R5d ticked: 1234567 chore: Flow progress R5d for feat_x",
    ]


_USERS_DOCUMENT: Final = "docs/b.md"
_USERS: Final = {
    "docs/INDEX.md": "# My index\n",
    _USERS_DOCUMENT: "# My b\n",
    _REGISTER_REL: "register\n- mine\n",
    "state/docs_catalog/reviews/b/note.md": "my note\n",
}
_CUT: Final = "docs/c.md"
_HELD: Final = "held\n"
_TWO_OPEN: Final = (
    f"{_ROUND_TARGETS}- [ ] `c` · update · {_CUT}\n  - reason: new flag\n  - hints:\n"
)


def _checkout(
    tmp_path: Path, call: _Returned, *, users_checkout: bool, listed: str = _TICKED_TARGETS
) -> _Run:
    """A round over `listed` at `HEAD`, whose checkout holds the user's four edits, one of them
    executable, and the document `docs/c.md` a cut writer left half done."""
    run = _round(tmp_path, [call], leave_clean=True, users_checkout=users_checkout)
    paths = [run.worktree / rel for rel in (*_USERS, _CUT)]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_HELD, encoding="utf-8")
    commit(run.worktree, paths, "chore: Plant documents")
    run.plant(listed, committed=True)
    for rel, text in _USERS.items():
        (run.worktree / rel).write_text(text, encoding="utf-8")
    (run.worktree / _USERS_DOCUMENT).chmod(0o755)
    (run.worktree / _CUT).write_text("# Half", encoding="utf-8")
    run.progress.write(
        TargetProgress(
            surveyed="1234567",
            slug="c",
            path=_CUT,
            step="open",
            fixes=0,
            rewrites=0,
            digest=None,
            review_path=None,
            summary=None,
            cause=None,
            missed=(),
            reports=(),
            agent_out=True,
        )
    )
    return run


def _on_disk(run: _Run) -> dict[str, str]:
    return {rel: (run.worktree / rel).read_text(encoding="utf-8") for rel in (*_USERS, _CUT)}


def _is_executable(run: _Run) -> bool:
    return bool((run.worktree / _USERS_DOCUMENT).stat().st_mode & 0o100)


def _all_put_back() -> list[str]:
    return [f"{_PUT_BACK}{rel}" for rel in sorted((*_USERS, _CUT))]


@pytest.mark.parametrize("users_checkout", [True, False])
@pytest.mark.parametrize("function", ["tick_docs_survey", "settle_docs_phase_off"])
def test_in_the_users_checkout_only_the_runs_leftover_goes_back_before_the_entry_is_resolved(
    tmp_path: Path, function: str, users_checkout: bool
) -> None:
    run = _checkout(
        tmp_path,
        _round_tick(),
        users_checkout=users_checkout,
        listed=_TICKED_TARGETS + _TWO_OPEN,
    )
    resolved = "ticked"
    if function == "settle_docs_phase_off":
        resolved = "skipped"
        _answer_both_flows(run)
        config = json.loads(run.config.read_text(encoding="utf-8"))
        config["phases"] = {"docs": False}
        run.config.write_text(json.dumps(config), encoding="utf-8")
        commit(run.worktree, [run.config], "chore: Switch the docs phase off")
    outcome = "committed" if resolved == "ticked" else "skipped"
    assert run.run(function) == Completed(outcome)
    assert _on_disk(run) == (
        {**_USERS, _CUT: _HELD} if users_checkout else dict.fromkeys((*_USERS, _CUT), _HELD)
    )
    assert _is_executable(run) is users_checkout
    assert run.lines == [
        *([f"{_PUT_BACK}{_CUT}"] if users_checkout else _all_put_back()),
        f"D: ledger entry R5d {resolved}: 1234567 chore: Flow progress R5d for feat_x",
    ]


@pytest.mark.parametrize("users_checkout", [True, False])
def test_in_the_users_checkout_an_empty_survey_is_committed_with_nothing_put_back(
    tmp_path: Path, users_checkout: bool
) -> None:
    landed = _commit_return(files=2, flipped="- [x] R5d. Docs phase", action=_LAND)
    run = _checkout(tmp_path, landed, users_checkout=users_checkout)
    run.plant(_TICKED_TARGETS + _ROUND_NOTHING)
    assert run.commit() == Completed("nothing")
    assert git(run.worktree, "show", f"HEAD:{_LIST_REL}") == _TICKED_TARGETS + _ROUND_NOTHING
    assert run.list_status == ""
    assert _on_disk(run) == (
        {**_USERS, _CUT: "# Half"} if users_checkout else dict.fromkeys((*_USERS, _CUT), _HELD)
    )
    assert _is_executable(run) is users_checkout
    assert run.lines == [*([] if users_checkout else _all_put_back()), _COMMITTED_LINE]


def test_an_error_while_finding_the_runs_files_is_one_line_and_puts_nothing_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_args: object, **_options: object) -> None:
        raise OSError("cannot\nread")

    monkeypatch.setattr("devscene_flow_host.host.docs_survey_step.runs_docs_changes", refuse)
    run = _checkout(
        tmp_path, _round_tick(), users_checkout=True, listed=_TICKED_TARGETS + _TWO_OPEN
    )
    assert run.tick() == Completed("committed")
    assert _on_disk(run) == {**_USERS, _CUT: "# Half"}
    assert run.lines == [
        f"{_NOT_PUT_BACK}cannot read",
        "D: ledger entry R5d ticked: 1234567 chore: Flow progress R5d for feat_x",
    ]


def test_without_leave_clean_a_modified_register_stays(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_tick(_SEE_STATUS)])
    _leave_modified(run, _REGISTER_REL)
    assert run.tick() == Completed("committed")
    assert _seen(tmp_path) == f" M {_REGISTER_REL}\n M {_LEDGER_REL}\n"
    assert run.lines == ["D: ledger entry R5d ticked: 1234567 chore: Flow progress R5d for feat_x"]
