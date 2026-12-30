"""The rule this file exists to enforce: no failure of the improvement-observations step parks the
run but a tick that did not land. `write_closing_observations` adds the derived observations to the
branch's file once, in their order, and answers `written` even when they cannot be derived.
`commit_observations` makes one pushed `observations --flip Do` commit and answers `not_committed`,
never a `Failed`, for a refused or wrongly landed one, adding no observation about it, and puts a
file `HEAD` holds back to `HEAD`'s text, a ref lock's refused bytes re-staged by one more wrapper
call with neither `--flip` nor `--push`; an untracked file keeps its text.
`tick_observations` ticks `Do` and always makes the pushed `ledger-flip --entry Do` commit, a
refusal a `Failed`. A push that did not land is logged and changes no outcome.
`OBSERVATIONS_FUNCTIONS` binds exactly the shipped graph's functions.
The session's notes follow the closing entries of a task run, each heading once, and their file is
removed once they are taken over; unreadable notes cost no closing entry. The findings of the
interactive tests closed without a fix come last, once each, and a session's own note of one stands.
For a user-review round, `write_closing_observations` puts the round's label and its derived
entries after the drive's section, once, whatever an earlier block of another label holds, and the
commit and the tick flip `R5o` in place of `Do`. The notes of that round's own file join the drive's
section, each kept beside an earlier one with its heading, and no other notes file is read. A
session's note of its test rounds or of their fixes is left out only when a derived entry reports
the same, and then its hypothesis is still added.

The run copy, a git repository with the machine's `git` configuration shut out, and the main
checkout are planted under `tmp_path`; the main checkout carries the commit wrapper, a bash script
that logs its argv, prints a planted return block and exits with a planted code per call, staging
the observations directory first on exit 3 or 4 as the real wrapper leaves it. Every
expected value is a literal written from the task plan's rules, never taken from the output of the
code under test.

Deliberately not covered:
- How the notes file is read into notes: `tests/test_session_notes.py`.
- The real wrapper's `observations` and `ledger-flip` kinds: its own suite's.
- Which conditions are derived: `tests/test_closing_observations.py` and
  `tests/test_round_closing_observations.py`.
- Which round is active: the round's row runner's suite's.
- The walk over the graph and its exits: the row runner's suite's.
"""

import asyncio
import json
import os
import subprocess
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.observations_step import (
    OBSERVATIONS_FUNCTIONS,
    ObservationsFunctions,
)
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.run_control import BACKOFF_ENV
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git, plant_review

_GRAPH = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/task_improvement_observations.graph.json"
)
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] Ds.     Statistics\n- [ ] Do.     Observations\n"
_DONE_LEDGER: Final = "# Flow progress\n\n- [x] Ds.     Statistics\n- [x] Do.     Observations\n"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_REL: Final = "state/improvement_observations/feat_x.md"
_HEADING: Final = "# Run driver — 2026-11-27T10:00:00Z\n\n"
_LABEL: Final = "# Task run (Phase D)\n"
_CLOSING: Final = (
    "## A unit needed three or more review rounds\n"
    "- **category:** optimization\n"
    "- **evidence:** the UI-test plan: 3 rounds\n"
    "- **cost this run:** 1 unit(s) with three or more rounds\n\n"
    "## A phase or reviewer changed nothing\n"
    "- **category:** optimization\n"
    "- **evidence:** the architecture review\n"
    "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n"
)
_PUSH_ENTRY: Final = (
    "## An improvement-observations commit could not be pushed\n"
    "- **category:** silent-failure\n"
    "- **evidence:** pushed: failed\n"
    "- **cost this run:** the landed commit stays unpushed until the next push\n\n"
)
_COMMITTED_LINE: Final = (
    "D: improvement observations committed: 1234567 chore: Log improvement observations for feat_x"
)
_TICKED_LINE: Final = "D: ledger entry Do ticked: 1234567 chore: Flow progress Do for feat_x"
_NOTHING: Final = (3, "error: nothing to commit\n")
_REFUSED: Final = (1, "error: refused\n")
_LOCKED: Final = (4, "error: a ref lock is held\n")
_COMMITTED_TEXT: Final = "# Improvement observations\n"
_ROUND_LEDGER: Final = (
    "# Flow progress\n\n- [x] R5s. Statistics\n- [ ] R5o. Improvement observations resolved\n"
)
_ROUND_DONE_LEDGER: Final = (
    "# Flow progress\n\n- [x] R5s. Statistics\n- [x] R5o. Improvement observations resolved\n"
)
_ROUND_LABEL: Final = "# User-review fix round 2 — Fix 7\n\n"
_ROUND_ENTRIES: Final = (
    "## A unit needed three or more review rounds\n"
    "- **category:** optimization\n"
    "- **evidence:** the fix plan: 3 rounds\n"
    "- **cost this run:** 1 unit(s) with three or more rounds\n\n"
    "## A phase or reviewer changed nothing\n"
    "- **category:** optimization\n"
    "- **evidence:** the fix plan's business parity review\n"
    "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n"
)
_TASK_RUN_BLOCK: Final = (
    "# Task run (Phase D)\n\n"
    "## A phase or reviewer changed nothing\n"
    "- **category:** optimization\n"
    "- **evidence:** the architecture review\n"
    "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n"
)
_ROUND_TICKED_LINE: Final = (
    "D: ledger entry R5o ticked: 1234567 chore: Flow progress R5o for feat_x"
)
_TEST_ROUNDS_NOTE: Final = (
    "## The interactive tests needed three or more QA rounds\n"
    "- **category:** optimization\n"
    "- **evidence:** 3 failed rounds\n"
    "- **cost this run:** c\n\n"
)
_ROUND_COMMIT_CALL: Final = "--artifact observations --flip R5o --push"
_ROUND_TICK_CALL: Final = "--artifact ledger-flip --entry R5o --push"


def _commit_return(
    *, files: int = 2, flipped: str = "- [x] Do.     Observations", pushed: str = "yes"
) -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Log improvement observations for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        f"ledger_flipped: {flipped}\n"
        f"pushed: {pushed}\n"
    )


def _tick_return(*, files: int = 1, pushed: str = "yes") -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Flow progress Do for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        "ledger_flipped: none\n"
        f"pushed: {pushed}\n"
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
        calls: Sequence[tuple[int, str]] = (),
        *,
        ledger: str | None = _OPEN_LEDGER,
        branch: str = "feat_x",
        tracked: str | None = None,
        entry: str = "Do",
        review_round: int | None = None,
        typed: bool = False,
    ) -> None:
        """`calls` is one `(exit code, stdout)` per wrapper call, in order; `tracked` is the
        observations file's text committed before the drive starts. With `review_round` the file
        ends on no closing label, as a user-review drive's does. `typed` is a run typed in a
        terminal."""
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.lines: list[str] = []
        scripts = self.main / "tools"
        scripts.mkdir(parents=True)
        config = json.dumps({"defaultBranch": "dev", "stateDir": "state", "scriptsDir": "tools"})
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        for n, (code, stdout) in enumerate(calls, start=1):
            (scripts / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
            (scripts / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
        wrapper = scripts / "commit-on-branch.sh"
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
            'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
            'code="$(cat "$here/code_$n.txt")"\n'
            'if [ "$code" = 3 ] || [ "$code" = 4 ]; then\n'
            '  git -C "$2" add -- state/improvement_observations\n'
            "fi\n"
            'cat "$here/stdout_$n.txt"\n'
            'exit "$code"\n',
            encoding="utf-8",
        )
        self.worktree.mkdir()
        git(self.worktree, "init", "-q", "-b", "dev")
        planted = self.worktree / "devscene.config.json"
        planted.write_text(config, encoding="utf-8")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", "feat_x")
        self.ledger = self.worktree / _LEDGER_REL
        if ledger is not None:
            self.ledger.parent.mkdir(parents=True)
            self.ledger.write_text(ledger, encoding="utf-8")
        self.file = self.worktree / _REL
        if tracked is not None:
            self.file.parent.mkdir(parents=True)
            self.file.write_text(tracked, encoding="utf-8")
            commit(self.worktree, [self.file], "chore: Plant")
        self.folder = self.worktree / "state/scratch/session_observations"
        self.notes = self.folder / (
            "feat_x.md" if review_round is None else f"feat_x/user_review_{review_round}.md"
        )
        self.record = tmp_path / "logs" / "observations.json"
        self.observations = Observations()
        self.observations.bind(
            ObservationsTarget(
                repo_root=self.worktree,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=wrapper,
                record=self.record,
                home=str(tmp_path / "home"),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
                closing_label="# Task run (Phase D)" if review_round is None else "",
                users_checkout=typed,
            )
        )
        self.observations.start()
        self.functions = ObservationsFunctions(
            repo_root=self.worktree,
            main_repo=self.main,
            state_dir="state",
            branch=branch,
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
            entry=entry,
            review_round=review_round,
        )

    def plant_round_conditions(self) -> None:
        """Rounds 1 and 2 opened; round 2's fix plan lists Finding 7, its architecture gate holds
        three review numbers and its business parity gate passed with no `FAIL`."""
        for rel in ("state/user_reviews/feat_x_review.md", "state/user_reviews/feat_x_review_2.md"):
            opened = self.worktree / rel
            opened.parent.mkdir(parents=True, exist_ok=True)
            opened.write_text("# Review\n", encoding="utf-8")
            commit(self.worktree, [opened], "chore: Plant review")
        index = self.worktree / "state/user_reviews/feat_x_fix_plan_2.md"
        index.write_text(
            "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Finding 7** — Fix 7\n",
            encoding="utf-8",
        )
        arch = self.worktree / "state/architecture_user_review_reviews/feat_x/user_review_2"
        parity = self.worktree / "state/business_parity_user_review_reviews/feat_x/user_review_2"
        reviews = [
            plant_review(arch, 0, FAIL_BODY),
            plant_review(arch, 1, FAIL_BODY),
            plant_review(arch, 2, PASS_BODY),
            plant_review(parity, 0, PASS_BODY),
        ]
        commit(self.worktree, [index, *reviews], "chore: Plant")

    def plant_failed_test_rounds(self, count: int) -> None:
        """Round 2's ledger committed, then `count` failed test rounds of its own."""
        self.ledger.write_text(
            "# Flow progress — feat_x   (engine: user_review, round 2)\n", encoding="utf-8"
        )
        commit(self.worktree, [self.ledger], "chore: Plant ledger")
        for suffix in ("", "_2", "_3")[:count]:
            index = self.worktree / f"state/qa_reviews/feat_x_qa_review{suffix}/qa_review_0.md"
            index.parent.mkdir(parents=True)
            index.write_text(
                "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
                "1. [x] **Finding 1** — Fix a\n2. [x] **Finding 2** — Fix b\n",
                encoding="utf-8",
            )
            commit(self.worktree, [index], "chore: Plant")

    def plant_test_fixes(self, body: str) -> tuple[str, str]:
        """Three reviews of `body` of test round 1's Finding 1, that finding's commit with no work
        file and Finding 2's with no fix; the two commits' short shas."""
        folder = self.worktree / "state/qa_review_point_reviews/feat_x_qa_review/item_1"
        commit(self.worktree, [plant_review(folder, n, body) for n in range(3)], "chore: Plant")
        index = self.worktree / "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
        shas = []
        for message in (
            "fix: QA finding 1 — Fix a\n\nmark Finding 1 done — i.md",
            "fix: QA finding 2 — Fix b\n\nrecord disposition of Finding 2 — refused",
        ):
            index.write_text(index.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            commit(self.worktree, [index], message)
            shas.append(git(self.worktree, "rev-parse", "--short", "HEAD").strip())
        return shas[0], shas[1]

    def plant_closing_conditions(self) -> None:
        reviews = [
            plant_review(self.worktree / "state/ui_test_plan_reviews/feat_x", n, FAIL_BODY)
            for n in range(3)
        ]
        index = self.worktree / "state/architecture_branch_reviews/feat_x_arch_review.md"
        index.parent.mkdir(parents=True)
        index.write_text("# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n", encoding="utf-8")
        commit(self.worktree, [*reviews, index], "chore: Plant")

    def plant_unfixed_findings(self) -> tuple[str, str]:
        """A failed test round whose Findings 1 and 2 were closed without a fix; the two commits'
        short shas."""
        index = self.worktree / "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
        index.parent.mkdir(parents=True)
        shas = []
        for ticks, message in (
            ("  ", "chore: Plant"),
            ("x ", "fix: QA finding 1 — Fix a\n\nrecord disposition of Finding 1 — refused"),
            ("xx", "fix: QA finding 2 — Fix b\n\nrecord disposition of Finding 2 — refused"),
        ):
            index.write_text(
                "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
                f"1. [{ticks[0]}] **Finding 1** — Fix a\n2. [{ticks[1]}] **Finding 2** — Fix b\n",
                encoding="utf-8",
            )
            commit(self.worktree, [index], message)
            shas.append(git(self.worktree, "rev-parse", "--short", "HEAD").strip())
        return shas[1], shas[2]

    def plant_notes(self, data: bytes) -> None:
        self.notes.parent.mkdir(parents=True, exist_ok=True)
        self.notes.write_bytes(data)

    def run(self, function: str) -> NodeResult:
        call = Call("node", function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.functions.run(call))

    def write(self) -> NodeResult:
        return self.run("write_closing_observations")

    def commit(self) -> NodeResult:
        return self.run("commit_observations")

    def tick(self) -> NodeResult:
        return self.run("tick_observations")

    @property
    def text(self) -> str:
        return self.file.read_text(encoding="utf-8")

    @property
    def wrapper_calls(self) -> list[str]:
        log = self.main / "tools" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def commit_call(self) -> str:
        return f"--repo {self.worktree} --artifact observations --flip Do --push"

    @property
    def restage_call(self) -> str:
        return f"--repo {self.worktree} --artifact observations"

    @property
    def index_matches_head(self) -> bool:
        staged = subprocess.run(
            ["git", "-C", str(self.worktree), "diff", "--cached", "--quiet", "--", _REL],
            check=False,
        )
        return staged.returncode == 0

    @property
    def tick_call(self) -> str:
        return f"--repo {self.worktree} --artifact ledger-flip --entry Do --push"


def test_the_table_binds_exactly_the_graphs_functions(tmp_path: Path) -> None:
    assert dict(OBSERVATIONS_FUNCTIONS) == {
        "write_closing_observations": "written",
        "commit_observations": "committed",
        "tick_observations": "committed",
    }
    assert set(_GRAPH.vocabulary.functions or {}) == set(OBSERVATIONS_FUNCTIONS)
    functions = _Run(tmp_path).functions
    assert all(functions.provides(name) for name in OBSERVATIONS_FUNCTIONS)
    assert not functions.provides("tick_statistics")


def test_an_unknown_function_is_a_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError) as raised:
        _Run(tmp_path).run("tick_statistics")
    assert str(raised.value) == "ObservationsFunctions provides no function 'tick_statistics'"


# --- write_closing_observations -----------------------------------------------------------------


def test_the_closing_entries_are_written_in_order_and_only_once(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant_closing_conditions()
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _CLOSING + _LABEL
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _CLOSING + _LABEL
    assert run.lines == []
    assert run.wrapper_calls == []


def test_a_derivation_that_raises_is_logged_and_still_written(tmp_path: Path) -> None:
    # No path given to git can hold a NUL, so `subprocess` raises a `ValueError`.
    run = _Run(tmp_path, branch="feat\0x")
    assert run.write() == Completed("written")
    assert run.lines == ["D: closing observations not written: embedded null byte"]
    assert run.text == _HEADING + _LABEL


# --- the session's notes ------------------------------------------------------------------------


def _note(problem: str, *, category: str = "convention", evidence: str = "e") -> str:
    return (
        f"## {problem}\n- **category:** {category}\n- **evidence:** {evidence}\n"
        "- **cost this run:** c\n\n"
    )


@pytest.mark.parametrize("typed", [False, True])
def test_the_sessions_notes_follow_the_closing_entries_once(tmp_path: Path, typed: bool) -> None:
    run = _Run(tmp_path, typed=typed)
    run.plant_closing_conditions()
    run.plant_notes(
        b"## first\n- **category:** convention\n- **evidence:** e\n- **cost this run:** c\n"
        b"- **hypothesis:** a stale server\n\n"
        b"## second\n- **category:** idea\n- **evidence:** e\n- **cost this run:** c\n"
    )
    expected = (
        _HEADING
        + _CLOSING
        + _note("first", evidence="e; hypothesis: a stale server")
        + _note("second", category="flow-efficiency")
        + _LABEL
    )
    assert run.write() == Completed("written")
    assert run.text == expected
    assert not run.notes.exists()
    assert run.write() == Completed("written")
    assert run.text == expected
    assert run.lines == []


def test_a_note_the_file_or_the_drive_already_has_is_not_repeated(tmp_path: Path) -> None:
    earlier = "# Run driver — 2026-11-26T10:00:00Z\n\n" + _note("in the file")
    run = _Run(tmp_path, tracked=earlier + _LABEL)
    run.observations.add("convention", "in the drive", "e", "c")
    run.plant_notes(
        (
            _note("in the file", evidence="other")
            + _note("in the drive", evidence="other")
            + _note("new")
        ).encode()
    )
    assert run.write() == Completed("written")
    assert run.text == earlier + _HEADING + _note("in the drive") + _note("new") + _LABEL
    assert not run.notes.exists()


def test_a_machine_path_in_a_note_is_rewritten(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant_notes(_note("p", evidence=f"see {run.worktree}/src/a.py").encode())
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _note("p", evidence="see src/a.py") + _LABEL


def test_a_refused_commit_keeps_the_notes_in_the_record(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED], tracked=_COMMITTED_TEXT)
    run.plant_notes(_note("p").encode())
    assert run.write() == Completed("written")
    assert run.commit() == Completed("not_committed")
    assert run.text == _COMMITTED_TEXT
    assert not run.notes.exists()
    assert json.loads(run.record.read_text(encoding="utf-8")) == {"text": _HEADING + _note("p")}


def test_unreadable_notes_are_logged_and_the_closing_entries_stay(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant_closing_conditions()
    run.plant_notes(b"## p\n- **evidence:** \xff\n")
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _CLOSING + _LABEL
    assert run.lines == [f"D: closing observations not written: {run.notes}: not UTF-8 text"]
    assert run.notes.read_bytes() == b"## p\n- **evidence:** \xff\n"


def _unfixed(number: int, sha: str) -> str:
    return (
        f"## QA finding {number} was closed without a fix ({sha})\n"
        "- **category:** agent-contract\n"
        f"- **evidence:** {sha}: QA finding {number}; the cause recorded on the commit: refused\n"
        "- **cost this run:** one finding closed without a fix\n\n"
    )


def test_a_sessions_note_of_an_unfixed_finding_stands_and_the_other_is_added_once(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)
    first, second = run.plant_unfixed_findings()
    noted = _note(f"QA finding 1 was closed without a fix ({first})", category="tooling-gap")
    run.plant_notes(noted.encode())
    for _ in range(2):
        assert run.write() == Completed("written")
        assert run.text == _HEADING + noted + _unfixed(2, second) + _LABEL
    assert run.lines == []


def test_unreadable_notes_do_not_keep_the_unfixed_findings_out(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    first, second = run.plant_unfixed_findings()
    run.plant_notes(b"\xff\n")
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _unfixed(1, first) + _unfixed(2, second) + _LABEL
    assert run.lines == [f"D: closing observations not written: {run.notes}: not UTF-8 text"]


def test_a_notes_file_that_cannot_be_removed_is_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path)
    run.plant_notes(_note("p").encode())

    def refuse(path: Path, missing_ok: bool = False) -> None:
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(Path, "unlink", refuse)
    kept = "D: the session's notes were taken over but not removed: [Errno 13] Permission denied"
    for _ in range(2):
        assert run.write() == Completed("written")
        assert run.text == _HEADING + _note("p") + _LABEL
    assert run.lines == [kept, kept]


# --- commit_observations ------------------------------------------------------------------------


def test_the_file_the_tick_and_the_push_go_in_one_call(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_commit_return()])
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.lines == [_COMMITTED_LINE]
    assert run.text == _HEADING + _LABEL


def test_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_NOTHING])
    assert run.commit() == Completed("committed")
    assert run.lines == ["D: improvement observations committed: not reported"]


def test_a_refused_commit_is_not_committed_and_not_observed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.lines == [
        "D: the improvement observations were not committed: "
        "commit-on-branch.sh --artifact observations exited 1: refused"
    ]
    assert run.text == _HEADING + _LABEL


def test_a_wrapper_that_cannot_be_launched_is_not_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path)
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    assert run.commit() == Completed("not_committed")
    assert run.lines == [
        "D: the improvement observations were not committed: "
        "[Errno 2] No such file or directory: 'bash'",
        f"observations: '{_REL}' not put back: [Errno 2] No such file or directory: 'git'",
    ]


@pytest.mark.parametrize(
    ("returned", "cause"),
    [
        (_commit_return(files=0), "files_committed: 0"),
        (_commit_return(flipped="none"), "ledger_flipped: none, not Do"),
    ],
)
def test_a_commit_that_landed_wrong_is_not_committed_and_not_observed(
    tmp_path: Path, returned: tuple[int, str], cause: str
) -> None:
    run = _Run(tmp_path, [returned])
    assert run.commit() == Completed("not_committed")
    assert run.lines == [
        f"D: the improvement observations were not committed: commit_sha: 1234567 — {cause}"
    ]
    assert run.text == _HEADING + _LABEL


def test_a_lasting_ref_lock_puts_a_tracked_file_back_and_stages_it_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    run = _Run(tmp_path, [_LOCKED, _LOCKED, _LOCKED, _NOTHING], tracked=_COMMITTED_TEXT)
    run.observations.add("convention", "p", "e", "c")
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call] * 3 + [run.restage_call]
    assert run.lines == [
        "D: the improvement observations were not committed: "
        "commit-on-branch.sh --artifact observations exited 4: a ref lock is held"
    ]
    assert run.text == _COMMITTED_TEXT
    assert run.index_matches_head


def test_a_refusal_puts_a_tracked_file_back_with_no_further_call(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED], tracked=_COMMITTED_TEXT)
    run.observations.add("convention", "p", "e", "c")
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.text == _COMMITTED_TEXT


def test_a_lasting_ref_lock_leaves_an_untracked_file_with_no_further_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    run = _Run(tmp_path, [_LOCKED, _LOCKED, _LOCKED])
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call] * 3
    assert run.text == _HEADING + _LABEL


@pytest.mark.parametrize(("value", "entry"), [("refused", ""), ("failed", _PUSH_ENTRY)])
def test_a_push_that_did_not_land_is_logged_and_changes_no_outcome(
    tmp_path: Path, value: str, entry: str
) -> None:
    run = _Run(tmp_path, [_commit_return(pushed=value)])
    assert run.commit() == Completed("committed")
    assert run.lines == [_COMMITTED_LINE, f"D: the push did not land: {value}"]
    assert run.text == _HEADING + entry + _LABEL


# --- tick_observations --------------------------------------------------------------------------


@pytest.mark.parametrize("ledger", [_OPEN_LEDGER, _DONE_LEDGER])
def test_the_tick_is_committed_also_when_the_entry_was_already_ticked(
    tmp_path: Path, ledger: str
) -> None:
    run = _Run(tmp_path, [_tick_return()], ledger=ledger)
    assert run.tick() == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _DONE_LEDGER
    assert run.wrapper_calls == [run.tick_call]
    assert run.lines == [_TICKED_LINE]


def test_a_refused_tick_is_an_agent_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    assert run.tick() == Failed(
        "agent", "commit-on-branch.sh --artifact ledger-flip exited 1: refused"
    )
    assert run.lines == []


def test_a_ref_lock_at_the_tick_is_an_infra_failure_not_retried_here(tmp_path: Path) -> None:
    run = _Run(tmp_path, [(4, "error: a ref lock is held\n")])
    assert run.tick() == Failed(
        "infra", "commit-on-branch.sh --artifact ledger-flip exited 4: a ref lock is held"
    )
    assert run.wrapper_calls == [run.tick_call]


def test_a_missing_ledger_fails_the_tick_before_the_wrapper(tmp_path: Path) -> None:
    run = _Run(tmp_path, ledger=None)
    assert run.tick() == Failed("agent", f"the ledger '{_LEDGER_REL}' does not exist")
    assert run.wrapper_calls == []


def test_a_tick_that_landed_wrong_is_landed_wrong(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return(files=0)])
    assert run.tick() == Completed("landed_wrong", "commit_sha: 1234567 — files_committed: 0")
    assert run.lines == []


def test_a_failed_push_after_the_tick_is_logged_and_observed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return(pushed="failed")])
    assert run.tick() == Completed("committed")
    assert run.lines == [_TICKED_LINE, "D: the push did not land: failed"]
    assert run.text == _HEADING + _PUSH_ENTRY + _LABEL


# --- a user-review round ------------------------------------------------------------------------


def _round(
    tmp_path: Path,
    calls: Sequence[tuple[int, str]] = (),
    *,
    tracked: str | None = None,
    branch: str = "feat_x",
    typed: bool = False,
) -> _Run:
    return _Run(
        tmp_path,
        calls,
        ledger=_ROUND_LEDGER,
        branch=branch,
        tracked=tracked,
        entry="R5o",
        review_round=2,
        typed=typed,
    )


def _round_commit_return(*, pushed: str = "yes") -> tuple[int, str]:
    return _commit_return(flipped="- [x] R5o. Improvement observations resolved", pushed=pushed)


def _round_tick_return() -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Flow progress R5o for feat_x\n"
        "files_committed: 1\n"
        "plan_flipped: none\n"
        "ledger_flipped: none\n"
        "pushed: yes\n"
    )


def test_a_rounds_entries_are_written_last_under_its_label_and_only_once(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _ROUND_LABEL + _ROUND_ENTRIES
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _ROUND_LABEL + _ROUND_ENTRIES
    assert run.lines == []
    assert run.wrapper_calls == []


def test_an_earlier_task_run_block_with_the_same_heading_does_not_stop_a_round(
    tmp_path: Path,
) -> None:
    run = _round(tmp_path, tracked=_TASK_RUN_BLOCK)
    run.plant_round_conditions()
    assert run.write() == Completed("written")
    assert run.text == _TASK_RUN_BLOCK + _ROUND_LABEL + _ROUND_ENTRIES
    assert run.lines == []


@pytest.mark.parametrize("typed", [False, True])
@pytest.mark.parametrize("block", ["", _ROUND_LABEL])
def test_a_rounds_notes_join_the_drives_section_once(
    tmp_path: Path, block: str, typed: bool
) -> None:
    earlier = "# Run driver — 2026-11-26T10:00:00Z\n\n" + _note("first")
    run = _round(tmp_path, tracked=earlier + block, typed=typed)
    run.plant_round_conditions()
    run.plant_notes(
        b"## first\n- **category:** convention\n- **evidence:** e\n- **cost this run:** c\n"
        b"- **hypothesis:** a stale server\n\n"
        b"## second\n- **category:** idea\n- **evidence:** e\n- **cost this run:** c\n"
    )
    own = (
        _HEADING
        + _note("first", evidence="e; hypothesis: a stale server")
        + _note("second", category="flow-efficiency")
    )
    derived = _ROUND_LABEL + _ROUND_ENTRIES
    expected = earlier + (derived + own if block else own + derived)
    assert run.write() == Completed("written")
    assert run.text == expected
    assert not run.notes.exists()
    assert run.write() == Completed("written")
    assert run.text == expected
    assert run.lines == []


def test_an_older_sessions_note_of_three_test_rounds_is_left_out(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    run.plant_failed_test_rounds(3)
    run.plant_notes((_TEST_ROUNDS_NOTE + _note("other")).encode())
    entries = _ROUND_ENTRIES.replace(
        "the fix plan: 3 rounds\n- **cost this run:** 1 unit(s)",
        "the fix plan: 3 rounds; the round's interactive tests: 3 rounds\n"
        "- **cost this run:** 2 unit(s)",
    )
    for _ in range(2):
        assert run.write() == Completed("written")
        assert run.text == _HEADING + _note("other") + _ROUND_LABEL + entries
    assert not run.notes.exists()
    assert run.lines == []


def test_an_older_sessions_note_is_kept_at_two_test_rounds(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    run.plant_failed_test_rounds(2)
    run.plant_notes(_TEST_ROUNDS_NOTE.encode())
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _TEST_ROUNDS_NOTE + _ROUND_LABEL + _ROUND_ENTRIES


_SLOW_FIX: Final = "A fix of the interactive tests needed three or more layer reviews"
_PASSED_REVIEW: Final = "The layer review of the interactive tests' fixes changed nothing"
_INDEX_ONLY: Final = "Commits of the interactive tests' fixes held no work file"


@pytest.mark.parametrize(
    ("body", "reported", "kept", "replaced"),
    [
        (
            FAIL_BODY,
            _SLOW_FIX,
            _PASSED_REVIEW,
            (
                "the fix plan: 3 rounds\n- **cost this run:** 1 unit(s)",
                "the fix plan: 3 rounds; Finding 1 of round 1 of the interactive tests: 3 rounds\n"
                "- **cost this run:** 2 unit(s)",
            ),
        ),
        (
            PASS_BODY,
            _PASSED_REVIEW,
            _SLOW_FIX,
            (
                "business parity review\n- **cost this run:** 1 phase(s)",
                "business parity review; the layer review of the interactive tests' fixes\n"
                "- **cost this run:** 2 phase(s)",
            ),
        ),
    ],
)
def test_of_a_note_the_entries_report_only_the_hypothesis_is_added(
    tmp_path: Path, body: str, reported: str, kept: str, replaced: tuple[str, str]
) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    run.plant_failed_test_rounds(2)
    done, disposed = run.plant_test_fixes(body)
    other_finding = _note(f"QA finding 1 was closed without a fix ({disposed})")
    other_commit = _note(f"QA finding 2 was closed without a fix ({done})")
    hypothesis = "- **hypothesis:** a stale server\n\n"
    run.plant_notes(
        (
            _note(reported).removesuffix("\n")
            + hypothesis
            + _note(kept)
            + _note(_INDEX_ONLY)
            + _note(f"QA finding 2 was closed without a fix ({disposed})")
            + other_finding
            + other_commit
        ).encode()
    )
    expected = (
        _HEADING
        + _note(reported, evidence="reported in the closing entries; hypothesis: a stale server")
        + _note(kept)
        + other_finding
        + other_commit
        + _ROUND_LABEL
        + _ROUND_ENTRIES.replace(*replaced)
        + "## A unit's commit changed only its index\n"
        "- **category:** optimization\n"
        f"- **evidence:** QA finding 1 ({done}): i.md\n"
        "- **cost this run:** 1 commit(s) with no work file\n\n"
        "## A unit was closed without a fix\n"
        "- **category:** agent-contract\n"
        f"- **evidence:** QA finding 2 ({disposed}): refused\n"
        "- **cost this run:** 1 unit(s) closed without a fix\n\n"
    )
    for _ in range(2):
        assert run.write() == Completed("written")
        assert run.text == expected
    assert not run.notes.exists()
    assert run.lines == []


def test_a_note_is_kept_when_the_entry_names_only_the_rounds_other_fixes(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    run.plant_failed_test_rounds(2)
    work = run.worktree / "a.py"
    work.write_text("x\n", encoding="utf-8")
    message = "fix: User review finding 7 — Fix 7\n\nmark Finding 7 done — i.md"
    commit(run.worktree, [work], message)
    run.plant_notes(_note(_INDEX_ONLY).encode())
    assert run.write() == Completed("written")
    assert run.text.startswith(_HEADING + _note(_INDEX_ONLY) + _ROUND_LABEL + _ROUND_ENTRIES)
    assert "## A unit's commit changed only its index\n" in run.text


def test_an_older_sessions_notes_are_kept_when_nothing_was_derived(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    run.plant_failed_test_rounds(3)
    _, disposed = run.plant_test_fixes(FAIL_BODY)
    index = run.worktree / "state/user_reviews/feat_x_fix_plan_2.md"
    index.write_text("# Index\n", encoding="utf-8")
    commit(run.worktree, [index], "chore: Plant")
    notes = (
        _TEST_ROUNDS_NOTE
        + _note(_SLOW_FIX)
        + _note(_INDEX_ONLY)
        + _note(f"QA finding 2 was closed without a fix ({disposed})")
    )
    run.plant_notes(notes.encode())
    assert run.write() == Completed("written")
    assert run.text == _HEADING + notes


def test_a_round_reads_neither_the_task_runs_notes_nor_another_rounds(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    others = [run.folder / "feat_x.md", run.folder / "feat_x/user_review_1.md"]
    others[1].parent.mkdir(parents=True)
    for other in others:
        other.write_text(_note("p"), encoding="utf-8")
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _ROUND_LABEL + _ROUND_ENTRIES
    assert [other.read_text(encoding="utf-8") for other in others] == [_note("p")] * 2


def test_a_rounds_refused_commit_keeps_the_notes_and_finish_lands_them(tmp_path: Path) -> None:
    run = _round(tmp_path, [_REFUSED, _round_commit_return()], tracked=_COMMITTED_TEXT)
    run.plant_round_conditions()
    run.plant_notes(_note("p").encode())
    assert run.write() == Completed("written")
    assert run.commit() == Completed("not_committed")
    assert run.text == _COMMITTED_TEXT
    assert not run.notes.exists()
    assert json.loads(run.record.read_text(encoding="utf-8")) == {"text": _HEADING + _note("p")}
    asyncio.run(run.observations.finish())
    assert run.text == _COMMITTED_TEXT + "\n" + _HEADING + _note("p")
    assert run.wrapper_calls == [
        f"--repo {run.worktree} {_ROUND_COMMIT_CALL}",
        f"--repo {run.worktree} --artifact observations --push",
    ]
    assert not run.record.exists()


def test_a_rounds_unreadable_notes_are_logged_and_the_derived_entries_stay(tmp_path: Path) -> None:
    run = _round(tmp_path)
    run.plant_round_conditions()
    run.plant_notes(b"## p\n- **evidence:** \xff\n")
    assert run.write() == Completed("written")
    assert run.text == _HEADING + _ROUND_LABEL + _ROUND_ENTRIES
    assert run.lines == [f"D: closing observations not written: {run.notes}: not UTF-8 text"]
    assert run.notes.read_bytes() == b"## p\n- **evidence:** \xff\n"


def test_a_round_derivation_that_raises_is_logged_and_still_written(tmp_path: Path) -> None:
    # No path given to git can hold a NUL, so `subprocess` raises a `ValueError`.
    run = _round(tmp_path, branch="feat\0x")
    assert run.write() == Completed("written")
    assert run.lines == ["D: closing observations not written: embedded null byte"]
    assert run.text == _HEADING


def test_a_rounds_commit_flips_r5o_in_one_pushed_call(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_commit_return()])
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls == [f"--repo {run.worktree} {_ROUND_COMMIT_CALL}"]
    assert run.lines == [_COMMITTED_LINE]


def test_a_rounds_commit_that_flipped_do_landed_wrong(tmp_path: Path) -> None:
    run = _round(tmp_path, [_commit_return()])
    assert run.commit() == Completed("not_committed")
    assert run.lines == [
        "D: the improvement observations were not committed: commit_sha: 1234567 — "
        "ledger_flipped: - [x] Do.     Observations, not R5o"
    ]


def test_a_rounds_refused_commit_puts_the_file_back_to_head(tmp_path: Path) -> None:
    run = _round(tmp_path, [_REFUSED], tracked=_COMMITTED_TEXT)
    run.observations.add("convention", "p", "e", "c")
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls == [f"--repo {run.worktree} {_ROUND_COMMIT_CALL}"]
    assert run.lines == [
        "D: the improvement observations were not committed: "
        "commit-on-branch.sh --artifact observations exited 1: refused"
    ]
    assert run.text == _COMMITTED_TEXT


def test_a_rounds_failed_push_is_observed(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_commit_return(pushed="failed")])
    assert run.commit() == Completed("committed")
    assert run.lines == [_COMMITTED_LINE, "D: the push did not land: failed"]
    assert run.text == _HEADING + _PUSH_ENTRY


def test_a_rounds_tick_ticks_r5o(tmp_path: Path) -> None:
    run = _round(tmp_path, [_round_tick_return()])
    assert run.tick() == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _ROUND_DONE_LEDGER
    assert run.wrapper_calls == [f"--repo {run.worktree} {_ROUND_TICK_CALL}"]
    assert run.lines == [_ROUND_TICKED_LINE]
