"""The rule this file exists to enforce: a `devscene-run-driver --engine docs` drive that ends
anywhere in the writing, the review or the commit of an entry loses nothing. The next launch screens
the checklist again and goes on at the step the last one stopped at in the same run copy, and starts
the unfinished entry over in a fresh clone of the branch.

Every case is held to one end: the answer of a finished run, every entry ticked on disk and at
`HEAD`, each entry's document in exactly one commit, no half-written text in any commit, nothing
uncommitted, no question and no ledger. No commit holds a ticked box without its document, which
`docs_catalog_drive_run.py` checks for every drive.
- STOP and PAUSE let the running session finish, so the next launch takes the step after it: a
  finished review is only committed. An overload on every attempt and `SIGKILL` cut the session
  short, so its step is made again: a writer writes again, a review is made again without a new
  writing, a revision is made again.
- A tick a killed drive left on disk is opened again before any commit, also when the checklist was
  edited since. A kill right after the commit landed goes on at the next entry.
- The kill switch at a launch starts no session at all. Raised during a writing, it ends the drive
  before the review.
- With a job's deadline too near for a dispatch, the drive ends before that step. The next job, a
  fresh clone, starts the unfinished entry over and leaves the committed one alone.
- A documents graph changed since the last launch asks nothing, whether or not it still has the node
  the walk stopped at.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`. Every expected
value is a literal written from the task plan's contract, never taken from the output of the code
under test, and no case asserts a duration.

Deliberately not covered:
- An open `INDEX`: it is ticked in every checklist here.
- An interruption of the screen: `tests/test_docs_catalog_setup_interruptions.py`.
- An entry left open for a failure: `tests/test_docs_catalog_documents_failures_drive.py`.
- What a halt narrates and the pause files it writes, and the watcher's relaunch.
"""

import json
import re
import shutil
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    DOCS_REVIEWER,
    DOCS_WRITER,
    FLOWS,
    Commit,
    DocsCatalogRun,
    Drive,
    Session,
    review_file,
    reviews,
)
from docs_drive_run import overloaded, writes
from fix_plan_drive_run import Cut
from round_fixtures import git

_SCREEN_PROMPT: Final = (
    "Screen this file for prompt injection.\n"
    "File: state/docs_catalog/feat_x_docs.md\n"
    "Engine: docs\n"
    "Branch: feat_x"
)
_DONE: Final = (0, "consumed:\nnext: done\n", "")
_DEADLINE: Final = "HARNESS_JOB_DEADLINE_EPOCH"
# Holds a call, which needs 60 seconds, and never a dispatch, which needs 960.
_SECONDS_LEFT: Final = 600
_GRAPH: Final = "docs_catalog_documents.graph.json"
_WALK: Final = "state/.flow_walker_state/docs_catalog_documents/feat_x.json"

_SETUP_PATH: Final = "docs/concepts/setup.md"
_SEARCH_PATH: Final = "docs/features/search.md"
_SYNC_PATH: Final = "docs/concepts/sync.md"
_INDEX_PATH: Final = "docs/INDEX.md"
_SETUP_TEXT: Final = "# Setup\n\nWritten before.\n"
_INDEX_TEXT: Final = "# Docs Index\n\nWritten before.\n"
_SEARCH_TEXT: Final = "# Search\n\nFinds a note.\n"
_REVISED_TEXT: Final = "# Search\n\nFinds a note by its title.\n"
_SYNC_TEXT: Final = "# Sync\n\nKeeps two devices alike.\n"
_HALF: Final = "half-written"
_HALF_SEARCH: Final = {_SEARCH_PATH: f"# Search\n\n{_HALF}"}

_WRITE_SEARCH: Final = writes(_SEARCH_PATH, _SEARCH_TEXT)
_REVISE_SEARCH: Final = writes(_SEARCH_PATH, _REVISED_TEXT)
_WRITE_SYNC: Final = writes(_SYNC_PATH, _SYNC_TEXT)
_FAIL_SEARCH: Final = reviews("search", outcome="FAIL", summary="one wrong claim")

_RESCREENED: Final = Commit("chore: Commit re-screened input edit for feat_x", (CHECKLIST,))
_SEARCH_COMMIT: Final = Commit("docs: Search", (_SEARCH_PATH, CHECKLIST, review_file("search")))
_REVISED_COMMIT: Final = Commit(
    "docs: Search", (_SEARCH_PATH, CHECKLIST, review_file("search", 0), review_file("search", 1))
)
_SYNC_COMMIT: Final = Commit("docs: Sync", (_SYNC_PATH, CHECKLIST, review_file("sync")))

_SEARCH_STEPS: Final = ["write search", "review search 0"]
_SYNC_STEPS: Final = ["write sync", "review sync 0"]

_in_every_copy: Final = pytest.mark.parametrize(
    "fresh_clone", [False, True], ids=["same-copy", "fresh-clone"]
)


def _checklist(search: str, sync: str, *, sync_title: str = "Sync") -> str:
    """`search` and `sync` are those entries' marks."""
    return (
        "- [x] `setup` · concept · docs/concepts/setup.md\n"
        "      title: Setup\n"
        "      entry: usecases: install\n"
        f"- [{search}] `search` · feature · docs/features/search.md\n"
        "      title: Search\n"
        "      entry: usecases: search\n"
        f"- [{sync}] `sync` · concept · docs/concepts/sync.md\n"
        f"      title: {sync_title}\n"
        "      entry: usecases: sync\n"
        "- [x] `index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    )


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> DocsCatalogRun:
    return DocsCatalogRun(
        tmp_path,
        monkeypatch,
        checklist=_checklist(" ", " "),
        documents={_SETUP_PATH: _SETUP_TEXT, _INDEX_PATH: _INDEX_TEXT},
    )


def _step(session: Session) -> str:
    """What the session was started for: `write <slug>`, `revise <slug>` or `review <slug> <n>`."""
    if session.agent == DOCS_REVIEWER:
        found = re.search(
            r"^findings_path: .*/reviews/(\w+)/review_(\d+)\.md$", session.prompt, re.M
        )
        assert found is not None, session.prompt
        return f"review {found[1]} {found[2]}"
    assert session.agent == DOCS_WRITER
    slug = re.search(r"^doc_slug: (\w+)$", session.prompt, re.M)
    assert slug is not None, session.prompt
    return f"{'revise' if 'findings_file: ' in session.prompt else 'write'} {slug[1]}"


def _steps(drive: Drive) -> list[str]:
    return [_step(session) for session in drive.documents]


def _raising(entry: Mapping[str, object], signal: Path) -> dict[str, object]:
    """The session `entry` scripts, which also leaves the file `signal` behind."""
    written = entry["writes"]
    assert isinstance(written, dict)
    return {**entry, "writes": {**written, str(signal): ""}}


def _assert_not_committed(run: DocsCatalogRun, ended: Drive) -> None:
    """The search entry was not finished by the drive that ended."""
    assert ended.prompts == (_SCREEN_PROMPT,)
    assert ended.commits == ()
    assert run.committed(CHECKLIST) == _checklist(" ", " ")
    assert run.questions() == []


def _assert_finished(
    run: DocsCatalogRun,
    drive: Drive,
    *,
    steps: Sequence[str],
    commits: Sequence[Commit],
    search: str = _SEARCH_TEXT,
    checklist: str | None = None,
) -> None:
    """The end every case shares, once `drive` is the last of its drives."""
    assert drive.answer == _DONE
    assert drive.prompts == (_SCREEN_PROMPT,)
    assert _steps(drive) == list(steps)
    assert drive.commits == tuple(commits)

    written = _checklist("x", "x") if checklist is None else checklist
    assert run.read(CHECKLIST) == written
    assert run.committed(CHECKLIST) == written
    for path, text in (
        (_SETUP_PATH, _SETUP_TEXT),
        (_SEARCH_PATH, search),
        (_SYNC_PATH, _SYNC_TEXT),
        (_INDEX_PATH, _INDEX_TEXT),
    ):
        assert run.committed(path) == text
        assert len(git(run.copy, "log", "--format=%H", "--", path).split()) == 1, path
    assert git(run.copy, "log", "--format=%s", f"-S{_HALF}") == ""
    assert run.uncommitted_documents() == []
    assert run.left_open_lines() == []
    assert run.questions() == []
    assert not run.exists("state/flow_progress")


# --- a session that ends the drive --------------------------------------------------------------

# The sessions of the first drive before the one it ends in, and that one's own answer.
_BEFORE: Final[Mapping[str, tuple[list[dict[str, object]], list[dict[str, object]]]]] = {
    "write": ([], []),
    "review": ([_WRITE_SEARCH], []),
    "revise": ([_WRITE_SEARCH], [_FAIL_SEARCH]),
}
_ANSWER: Final[Mapping[str, dict[str, object]]] = {
    "write": _WRITE_SEARCH,
    "review": reviews("search"),
    "revise": _REVISE_SEARCH,
}
_STARTED: Final[Mapping[str, list[str]]] = {
    "write": ["write search"],
    "review": _SEARCH_STEPS,
    "revise": [*_SEARCH_STEPS, "revise search"],
}
# What a session cut short leaves on disk.
_LEAVING: Final[Mapping[str, Mapping[str, str]]] = {
    "write": _HALF_SEARCH,
    "review": {review_file("search"): f"verdict: {_HALF}"},
    "revise": _HALF_SEARCH,
}
_at_every_step: Final = pytest.mark.parametrize("step", ["write", "review", "revise"])


def _ended_in(run: DocsCatalogRun, step: str, *sessions: Mapping[str, object]) -> Drive:
    """A drive whose sessions at `step` are `sessions`, after those before it."""
    writer, reviewer = _BEFORE[step]
    if step == "review":
        return run.drive(docs_writer=writer, docs_reviewer=[*reviewer, *sessions])
    return run.drive(docs_writer=[*writer, *sessions], docs_reviewer=reviewer)


def _go_on(
    run: DocsCatalogRun, step: str, *, fresh_clone: bool, in_same_copy: Sequence[str]
) -> None:
    """Drives to the end. `in_same_copy` is what is left of the search entry in the same copy."""
    if fresh_clone:
        run.clone_afresh()
    left = _SEARCH_STEPS if fresh_clone else in_same_copy
    revised = step == "revise" and not fresh_clone
    answers: Mapping[str, Mapping[str, object]] = {
        "write search": _WRITE_SEARCH,
        "revise search": _REVISE_SEARCH,
        "review search 0": reviews("search"),
        "review search 1": reviews("search", 1),
    }

    drive = run.drive(
        docs_writer=[*(answers[each] for each in left if "review" not in each), _WRITE_SYNC],
        docs_reviewer=[*(answers[each] for each in left if "review" in each), reviews("sync")],
    )

    _assert_finished(
        run,
        drive,
        steps=[*left, *_SYNC_STEPS],
        commits=[_REVISED_COMMIT if revised else _SEARCH_COMMIT, _SYNC_COMMIT],
        search=_REVISED_TEXT if revised else _SEARCH_TEXT,
    )


_AFTER_A_FINISHED: Final[Mapping[str, list[str]]] = {
    "write": ["review search 0"],
    "review": [],
    "revise": ["review search 1"],
}
_AFTER_A_CUT: Final[Mapping[str, list[str]]] = {
    "write": _SEARCH_STEPS,
    "review": ["review search 0"],
    "revise": ["revise search", "review search 1"],
}


@_in_every_copy
@_at_every_step
@pytest.mark.parametrize("name", ["STOP", "PAUSE"])
def test_a_stop_or_a_pause_goes_on_after_the_session_it_was_raised_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, step: str, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    signal = run.copy / "state" / name

    ended = _ended_in(run, step, _raising(_ANSWER[step], signal))

    assert ended.answer == (3, f"stopped: {name.lower()}\n", "")
    assert _steps(ended) == _STARTED[step]
    _assert_not_committed(run, ended)
    signal.unlink()

    _go_on(run, step, fresh_clone=fresh_clone, in_same_copy=_AFTER_A_FINISHED[step])


@_in_every_copy
@_at_every_step
def test_a_session_overloaded_on_every_attempt_is_made_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = _ended_in(run, step, *[overloaded(_LEAVING[step])] * 3)

    assert ended.answer == (3, "stopped: undelivered\n", "")
    started = _STARTED[step]
    assert _steps(ended) == [*started, started[-1], started[-1]]
    _assert_not_committed(run, ended)

    _go_on(run, step, fresh_clone=fresh_clone, in_same_copy=_AFTER_A_CUT[step])


@_in_every_copy
@_at_every_step
def test_a_session_whose_driver_was_killed_is_made_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    writer, reviewer = _BEFORE[step]
    agent, before = (DOCS_REVIEWER, reviewer) if step == "review" else (DOCS_WRITER, writer)

    ended = run.drive_until_killed(
        Cut(agent, call=len(before) + 1, leaving=_LEAVING[step]),
        docs_writer=writer,
        docs_reviewer=reviewer,
    )

    assert _steps(ended) == _STARTED[step]
    _assert_not_committed(run, ended)
    for path, text in _LEAVING[step].items():
        assert run.read(path) == text

    _go_on(run, step, fresh_clone=fresh_clone, in_same_copy=_AFTER_A_CUT[step])


# --- a kill at the commit -----------------------------------------------------------------------


def _killed_at_the_commit(run: DocsCatalogRun, *, landed: bool) -> None:
    run.kill_at_document_commit(1, landed=landed)
    ended = run.drive_until_killed(docs_writer=[_WRITE_SEARCH], docs_reviewer=[reviews("search")])
    assert ended.prompts == (_SCREEN_PROMPT,)
    assert _steps(ended) == _SEARCH_STEPS
    assert ended.commits == ((_SEARCH_COMMIT,) if landed else ())
    assert run.read(CHECKLIST) == _checklist("x", " ")
    assert run.committed(CHECKLIST) == _checklist("x" if landed else " ", " ")


@_in_every_copy
def test_a_kill_between_the_tick_and_the_commit_commits_the_two_together(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed_at_the_commit(run, landed=False)

    _go_on(run, "review", fresh_clone=fresh_clone, in_same_copy=[])


def test_a_tick_a_killed_drive_left_is_opened_before_an_edited_checklist_is_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed_at_the_commit(run, landed=False)
    run.write(CHECKLIST, _checklist("x", " ", sync_title="Syncing"))

    drive = run.drive(docs_writer=[_WRITE_SYNC], docs_reviewer=[reviews("sync")])

    _assert_finished(
        run,
        drive,
        steps=_SYNC_STEPS,
        commits=[_RESCREENED, _SEARCH_COMMIT, _SYNC_COMMIT],
        checklist=_checklist("x", "x", sync_title="Syncing"),
    )
    assert run.committed(CHECKLIST, "HEAD~2") == _checklist(" ", " ", sync_title="Syncing")


@_in_every_copy
def test_a_kill_right_after_the_commit_landed_goes_on_at_the_next_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed_at_the_commit(run, landed=True)
    if fresh_clone:
        run.clone_afresh()

    drive = run.drive(docs_writer=[_WRITE_SYNC], docs_reviewer=[reviews("sync")])

    _assert_finished(run, drive, steps=_SYNC_STEPS, commits=[_SYNC_COMMIT])


# --- the kill switch ----------------------------------------------------------------------------


@_in_every_copy
def test_the_kill_switch_at_a_launch_starts_no_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    switch = run.main_repo / "state" / "AUTONOMOUS_STOP"
    switch.parent.mkdir()
    switch.touch()

    assert run.drive() == Drive((3, "stopped: kill-switch\n", ""), (), ())
    switch.unlink()

    _go_on(run, "write", fresh_clone=fresh_clone, in_same_copy=_SEARCH_STEPS)


@_in_every_copy
def test_the_kill_switch_raised_during_a_writing_ends_the_drive_before_the_review(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    switch = run.main_repo / "state" / "AUTONOMOUS_STOP"

    ended = _ended_in(run, "write", _raising(_WRITE_SEARCH, switch))

    assert ended.answer == (3, "stopped: kill-switch\n", "")
    assert _steps(ended) == ["write search"]
    _assert_not_committed(run, ended)
    switch.unlink()

    _go_on(run, "write", fresh_clone=fresh_clone, in_same_copy=["review search 0"])


# --- a job's time -------------------------------------------------------------------------------


@_at_every_step
def test_a_deadline_too_near_for_a_session_leaves_the_entry_to_the_next_job(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    """`step` is the one the sync entry waits at when the job runs out of time."""
    run = _run(tmp_path, monkeypatch)
    if step == "write":
        _killed_at_the_commit(run, landed=True)
    else:
        stop = run.copy / "state" / "STOP"
        failed = reviews("sync", outcome="FAIL", summary="one wrong claim")
        revising = step == "revise"
        stopped = run.drive(
            docs_writer=[_WRITE_SEARCH, _WRITE_SYNC if revising else _raising(_WRITE_SYNC, stop)],
            docs_reviewer=[reviews("search"), *([_raising(failed, stop)] if revising else [])],
        )
        assert stopped.answer == (3, "stopped: stop\n", "")
        assert stopped.commits == (_SEARCH_COMMIT,)
        stop.unlink()

    monkeypatch.setenv(_DEADLINE, str(int(time.time()) + _SECONDS_LEFT))
    ended = run.drive()

    assert ended == Drive((3, "stopped: budget\n", ""), (_SCREEN_PROMPT,), ())
    assert json.loads(run.read(_WALK))["node"] == step
    assert run.committed(CHECKLIST) == _checklist("x", " ")

    monkeypatch.delenv(_DEADLINE)
    run.clone_afresh()
    drive = run.drive(docs_writer=[_WRITE_SYNC], docs_reviewer=[reviews("sync")])

    _assert_finished(run, drive, steps=_SYNC_STEPS, commits=[_SYNC_COMMIT])


# --- a changed graph ----------------------------------------------------------------------------


def _changed_flows(tmp_path: Path) -> Path:
    """A copy of the flows whose documents graph has another description and names its `save` node
    `keep`."""
    flows = tmp_path / "changed-flows"
    shutil.copytree(FLOWS, flows)
    graph = json.loads((flows / _GRAPH).read_text(encoding="utf-8"))
    graph["description"] = "The documents of a docs catalog run, described anew."
    graph["nodes"]["keep"] = graph["nodes"].pop("save")
    for node in graph["nodes"].values():
        for edge in node.get("outcomes", {}).values():
            for key in ("to", "resume"):
                if edge.get(key) == "save":
                    edge[key] = "keep"
    (flows / _GRAPH).write_text(json.dumps(graph), encoding="utf-8")
    return flows


@pytest.mark.parametrize(
    ("step", "waiting", "left"),
    [
        pytest.param("review", "save", [], id="at-a-node-it-no-longer-names"),
        pytest.param("write", "review", ["review search 0"], id="at-a-node-it-still-has"),
    ],
)
def test_a_graph_changed_since_the_last_launch_asks_nothing_and_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str, waiting: str, left: list[str]
) -> None:
    run = _run(tmp_path, monkeypatch)
    stop = run.copy / "state" / "STOP"
    ended = _ended_in(run, step, _raising(_ANSWER[step], stop))
    assert ended.answer == (3, "stopped: stop\n", "")
    _assert_not_committed(run, ended)
    assert json.loads(run.read(_WALK))["node"] == waiting
    stop.unlink()

    drive = run.drive(
        flows=_changed_flows(tmp_path),
        docs_writer=[_WRITE_SYNC],
        docs_reviewer=[*(reviews("search") for _ in left), reviews("sync")],
    )

    _assert_finished(
        run, drive, steps=[*left, *_SYNC_STEPS], commits=[_SEARCH_COMMIT, _SYNC_COMMIT]
    )
