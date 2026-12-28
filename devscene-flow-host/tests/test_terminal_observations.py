"""The rule this file exists to enforce: `end_call` commits a typed run's observations only when the
ledger `HEAD` holds has `Do` resolved. With `Do` open there, resolved on disk alone or without a
line, and with no ledger or an unreadable one, the branch's file is not written and the entries stay
in the record. In a user-review round the entry is `R5o`, and a ledger of any round but the active
one keeps the observations too, unless `header_at_work` found that same ledger's round at work
before the drive: `R5` open, or `R5` resolved with an answer to a held push waiting. The round's
block that an earlier call left in an untracked file is the run's, and a line of the user's in that
file still keeps it out of every commit. `end_call` answers the same while a fault is on its way
out, and that fault is what arrives.

The repository, the ledger and a commit wrapper that makes real commits are planted under
`tmp_path`, the machine's `git` configuration shut out. Every expected value is a literal written
from the rule.

Deliberately not covered:
- What `finish` and `suspend` write: `tests/test_observations.py`.
- When the command awaits `end_call`: `tests/test_terminal_task_run.py`.
- The other signs of a finishing round: `tests/test_round_at_work.py`.
"""

import asyncio
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.terminal_observations import end_call, header_at_work
from round_fixtures import PASS_BODY, commit, git, plant_review

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_FILE: Final = "state/improvement_observations/feat_x.md"
_OPEN: Final = "# Flow progress\n\n- [x] Ds.     Statistics\n- [ ] Do.     Observations\n"
_TICKED: Final = _OPEN.replace("- [ ] Do.", "- [x] Do.")
_SKIPPED: Final = _OPEN.replace("- [ ] Do.", "- [-] Do.")
_ENTRY: Final = (
    "# Run driver — 2026-12-01T10:00:00Z\n\n"
    "## Planted\n"
    "- **category:** tooling-gap\n"
    "- **evidence:** seen\n"
    "- **cost this run:** none\n\n"
)
_WRAPPER: Final = """#!/usr/bin/env bash
cd "$2" || exit 1
git add -- state/improvement_observations
if git diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi
git -c user.name=r -c user.email=r@r -c commit.gpgsign=false commit -q -m "${*:3}" >&2
echo "commit_sha: $(git rev-parse HEAD)"
echo "subject: observations"
echo "files_committed: 1"
echo "plan_flipped: none"
echo "ledger_flipped: none"
echo "pushed: yes"
"""


class _Fault(Exception):
    pass


class _Run:
    def __init__(self, tmp_path: Path) -> None:
        self.root = tmp_path / "copy"
        self.root.mkdir()
        self.record = tmp_path / "logs" / "observations.json"
        self.wrapper = tmp_path / "commit-on-branch.sh"
        self.wrapper.write_text(_WRAPPER, encoding="utf-8")
        git(self.root, "init", "-q", "-b", "feat_x")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "planted")

    def ledger(self, data: bytes, *, committed: bool = True) -> None:
        path = self.root / _LEDGER
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if committed:
            commit(self.root, [path], "planted")

    def observed(self) -> Observations:
        """A started drive with one entry."""
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.root,
                main_repo=self.root,
                state_dir="state",
                branch="feat_x",
                wrapper=self.wrapper,
                record=self.record,
                home=None,
                now=datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC),
                log=lambda _line: None,
                users_checkout=True,
            )
        )
        observations.start()
        observations.add("tooling-gap", "Planted", "seen", "none")
        return observations

    def ends(self, *, fault: bool) -> None:
        observations = self.observed()

        async def call() -> None:
            try:
                if fault:
                    raise _Fault("the row failed")
            finally:
                await end_call(
                    observations, repo_root=self.root, state_dir="state", branch="feat_x"
                )

        if not fault:
            asyncio.run(call())
            return
        with pytest.raises(_Fault, match=r"^the row failed$"):
            asyncio.run(call())

    def recorded(self) -> object:
        return json.loads(self.record.read_text(encoding="utf-8"))["text"]

    def commits(self) -> int:
        return len(git(self.root, "log", "--format=%s").splitlines())


@pytest.fixture
def run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Run:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    return _Run(tmp_path)


@pytest.mark.parametrize("fault", [False, True], ids=["ended", "fault"])
@pytest.mark.parametrize(
    ("at_head", "on_disk"),
    [
        (_OPEN.encode(), None),
        (_OPEN.encode(), _TICKED.encode()),
        (b"# Flow progress\n", None),
        (None, None),
        (None, _TICKED.encode()),
        (b"- [x] Do. \xff\n", None),
    ],
    ids=["open", "on-disk-only", "no-line", "no-ledger", "uncommitted-ledger", "unreadable"],
)
def test_with_do_not_resolved_at_head_the_observations_stay_in_the_record(
    run: _Run, at_head: bytes | None, on_disk: bytes | None, fault: bool
) -> None:
    if at_head is not None:
        run.ledger(at_head)
    if on_disk is not None:
        run.ledger(on_disk, committed=False)
    commits = run.commits()
    run.ends(fault=fault)
    assert run.recorded() == _ENTRY
    assert not (run.root / _FILE).exists()
    assert run.commits() == commits


@pytest.mark.parametrize("fault", [False, True], ids=["ended", "fault"])
@pytest.mark.parametrize("ledger", [_TICKED, _SKIPPED], ids=["ticked", "skipped"])
def test_with_do_resolved_at_head_the_observations_are_committed(
    run: _Run, ledger: str, fault: bool
) -> None:
    run.ledger(ledger.encode())
    commits = run.commits()
    run.ends(fault=fault)
    assert git(run.root, "show", f"HEAD:{_FILE}") == _ENTRY + "# Task run (Phase D)\n"
    assert run.recorded() == ""
    assert run.commits() == commits + 1


_ROUND: Final = (
    "# Flow progress — feat_x   (engine: user_review, round {n})\n\n"
    "- [{mark}] R5o. Step\n- [ ] R5. Step\n"
)
_FINISHED: Final = _ROUND.format(n=1, mark="x").replace("- [ ] R5.", "- [x] R5.")


def _round_ends(
    run: _Run,
    *,
    ledger: str,
    rounds: int,
    before: str | None = None,
    push_answered: bool = False,
) -> None:
    """A call that finds the ledger `before` in `HEAD`, or none, and leaves `ledger` there."""
    config = '{"defaultBranch": "dev", "stateDir": "state"}\n'
    (run.root / "devscene.config.json").write_text(config, encoding="utf-8")
    reviews = run.root / "state/user_reviews"
    reviews.mkdir(parents=True)
    for name in ("feat_x_review.md", "feat_x_review_2.md")[:rounds]:
        (reviews / name).write_text("fix it\n", encoding="utf-8")
    if before is not None:
        run.ledger(before.encode())
    graph = load_graph_file(_FLOWS / "user_review_run_complete.graph.json")
    at_work_before = header_at_work(run.root, "state", "feat_x", graph, push_answered=push_answered)
    if ledger != before:
        run.ledger(ledger.encode())
    asyncio.run(
        end_call(
            run.observed(),
            repo_root=run.root,
            state_dir="state",
            branch="feat_x",
            engine="user_review",
            at_work_before=at_work_before,
        )
    )


@pytest.mark.parametrize("mark", ["x", "-"], ids=["ticked", "skipped"])
@pytest.mark.parametrize("number", [1, 2])
def test_with_r5o_resolved_in_the_active_rounds_ledger_the_observations_are_committed(
    run: _Run, number: int, mark: str
) -> None:
    _round_ends(run, ledger=_ROUND.format(n=number, mark=mark), rounds=number)
    assert git(run.root, "show", f"HEAD:{_FILE}") == _ENTRY + "# Task run (Phase D)\n"
    assert run.recorded() == ""


@pytest.mark.parametrize(
    ("before", "ledger", "push_answered"),
    [
        (_ROUND.format(n=1, mark=" "), _ROUND.format(n=1, mark="x"), False),
        (_ROUND.format(n=1, mark="x"), _ROUND.format(n=1, mark="x"), False),
        (_FINISHED, _FINISHED, True),
    ],
    ids=["r5o-lands", "r5-open", "push-answered"],
)
def test_a_round_at_work_before_the_call_commits_its_observations_beside_a_newer_review_file(
    run: _Run, before: str, ledger: str, push_answered: bool
) -> None:
    _round_ends(run, ledger=ledger, rounds=2, before=before, push_answered=push_answered)
    assert git(run.root, "show", f"HEAD:{_FILE}") == _ENTRY + "# Task run (Phase D)\n"
    assert run.recorded() == ""


def test_an_older_rounds_ledger_resolved_before_the_call_keeps_the_observations(run: _Run) -> None:
    _round_ends(run, ledger=_FINISHED, rounds=2, before=_FINISHED)
    assert run.recorded() == _ENTRY
    assert not (run.root / _FILE).exists()


_BLOCK: Final = (
    "# User-review fix round 1\n\n"
    "## A phase or reviewer changed nothing\n"
    "- **category:** optimization\n"
    "- **evidence:** the fix plan's architecture review\n"
    "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n"
)


@pytest.mark.parametrize("users", ["", "A line of mine.\n"], ids=["unedited", "edited"])
def test_an_untracked_file_with_the_rounds_block_is_committed_unless_the_user_changed_it(
    run: _Run, users: str
) -> None:
    config = run.root / "devscene.config.json"
    config.write_text('{"defaultBranch": "dev", "stateDir": "state"}\n', encoding="utf-8")
    commit(run.root, [config], "planted")
    git(run.root, "branch", "dev")
    review = run.root / "state/user_reviews/feat_x_review.md"
    review.parent.mkdir(parents=True)
    review.write_text("fix it\n", encoding="utf-8")
    gate = run.root / "state/architecture_user_review_reviews/feat_x/user_review_1"
    commit(run.root, [review, plant_review(gate, 0, PASS_BODY)], "planted")
    run.ledger(_ROUND.format(n=1, mark="x").encode())
    left = f"{_ENTRY}{_BLOCK}{users}"
    file = run.root / _FILE
    file.parent.mkdir(parents=True)
    file.write_text(left, encoding="utf-8")
    commits = run.commits()

    asyncio.run(
        end_call(
            run.observed(),
            repo_root=run.root,
            state_dir="state",
            branch="feat_x",
            engine="user_review",
        )
    )

    if users:
        assert file.read_text(encoding="utf-8") == left
        assert run.recorded() == _ENTRY
        assert run.commits() == commits
    else:
        assert git(run.root, "show", f"HEAD:{_FILE}") == _ENTRY + "# Task run (Phase D)\n"
        assert run.recorded() == ""
        assert run.commits() == commits + 1


@pytest.mark.parametrize(
    ("ledger", "rounds"),
    [
        (_ROUND.format(n=1, mark=" "), 1),
        (_ROUND.format(n=1, mark="x"), 2),
        (_ROUND.format(n=1, mark="x"), 0),
        (_TICKED, 1),
        ("# Flow progress — feat_x   (engine: task)\n\n- [x] R5o. Step\n", 1),
    ],
    ids=["open", "older-round", "no-review-file", "do-alone", "task-ledger"],
)
def test_without_r5o_resolved_in_the_active_rounds_ledger_the_observations_are_kept(
    run: _Run, ledger: str, rounds: int
) -> None:
    _round_ends(run, ledger=ledger, rounds=rounds)
    assert run.recorded() == _ENTRY
    assert not (run.root / _FILE).exists()
