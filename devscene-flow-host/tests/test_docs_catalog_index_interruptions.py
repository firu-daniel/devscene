"""The rule this file exists to enforce: a `devscene-run-driver --engine docs` drive that ends
anywhere in the writing, the review or the commit of the checklist's `INDEX` neither loses it nor
commits it twice. The next launch goes on at the step the last one stopped at in the same run copy,
and starts the `INDEX` over in a fresh clone of the branch.

Every case is held to one end: the answer of a finished run, every box ticked on disk and at `HEAD`,
`docs/INDEX.md` in exactly one commit, the other documents as they were, no half-written text in any
commit, nothing uncommitted, no question and no ledger. No commit holds the ticked box without the
document, which `docs_catalog_drive_run.py` checks for every drive.
- STOP and PAUSE let the running session finish, so the next launch takes the step after it. An
  overload or a killed session on every attempt, and a killed driver, have the step made again.
- A tick a killed drive left on disk is committed with the document, and is opened again before an
  edited checklist is committed. After a kill right after the commit landed, the next launch starts
  no docs agent and commits nothing.
- A launch that finds STOP or the kill switch opens a killed drive's tick again before it answers.
  On a detached `HEAD` it gives the same answer and leaves the checklist as it was.
- With a job's deadline too near for a dispatch, the drive ends before that step, and the next job,
  a fresh clone, starts the `INDEX` over.
- A documents graph changed since the last launch asks nothing, whether or not it still has the node
  the walk stopped at.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, with every other
entry ticked and committed. Every expected value is a literal written from the task plan's contract,
never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A failure that is no interruption: `tests/test_docs_catalog_index_drive.py`.
- An interruption of the end-of-run checks that follow `next: done`.
- The kill switch over a checklist with no uncommitted tick, which is read alike for every entry:
  `tests/test_docs_catalog_documents_interruptions.py`.
"""

import json
import re
import shutil
import time
from collections.abc import Callable, Mapping, Sequence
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
from docs_drive_run import no_result, overloaded, writes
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

_INDEX_PATH: Final = "docs/INDEX.md"
_INDEX_TEXT: Final = "# Acme Docs Index\n\n- [Search](features/search.md)\n"
_REVISED_TEXT: Final = "# Acme Docs Index\n\nEvery document, linked.\n"
_OTHER_DOCUMENTS: Final[Mapping[str, str]] = {
    "docs/concepts/setup.md": "# Setup\n\nWritten before.\n",
    "docs/features/search.md": "# Search\n\nWritten before.\n",
}
_HALF: Final = "half-written"
_HALF_INDEX: Final = {_INDEX_PATH: f"# Acme Docs Index\n\n{_HALF}"}

_RESCREENED: Final = Commit("chore: Commit re-screened input edit for feat_x", (CHECKLIST,))
_INDEX_COMMIT: Final = Commit(
    "docs: Acme Docs Index", (_INDEX_PATH, CHECKLIST, review_file("index"))
)
_REVISED_COMMIT: Final = Commit(
    "docs: Acme Docs Index",
    (_INDEX_PATH, CHECKLIST, review_file("index", 0), review_file("index", 1)),
)

# Each step's session, answering as a finished run needs it.
_ANSWERS: Final[Mapping[str, Mapping[str, object]]] = {
    "write": writes(_INDEX_PATH, _INDEX_TEXT),
    "review 0": reviews("index"),
    "revise": writes(_INDEX_PATH, _REVISED_TEXT),
    "review 1": reviews("index", 1),
}
_FROM_THE_START: Final = ("write", "review 0")

_in_every_copy: Final = pytest.mark.parametrize(
    "fresh_clone", [False, True], ids=["same-copy", "fresh-clone"]
)
_at_every_step: Final = pytest.mark.parametrize("step", ["write", "review", "revise"])


def _checklist(index: str, *, setup_title: str = "Setup") -> str:
    """`index` is the `INDEX`'s mark."""
    return (
        "- [x] `setup` · concept · docs/concepts/setup.md\n"
        f"      title: {setup_title}\n"
        "      entry: usecases: install\n"
        "- [x] `search` · feature · docs/features/search.md\n"
        "      title: Search\n"
        "      entry: usecases: search\n"
        f"- [{index}] `index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    )


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> DocsCatalogRun:
    return DocsCatalogRun(
        tmp_path, monkeypatch, checklist=_checklist(" "), documents=_OTHER_DOCUMENTS
    )


def _step(session: Session) -> str:
    """What the session was started for: `write`, `revise` or `review <n>`, of the `INDEX`."""
    if session.agent == DOCS_REVIEWER:
        found = re.search(
            r"^findings_path: .*/reviews/index/review_(\d+)\.md$", session.prompt, re.M
        )
        assert found is not None, session.prompt
        return f"review {found[1]}"
    assert session.agent == DOCS_WRITER
    assert "\ndoc_slug: index\n" in session.prompt
    return "revise" if "\nfindings_file: " in session.prompt else "write"


def _steps(drive: Drive) -> list[str]:
    return [_step(session) for session in drive.documents]


def _raising(entry: Mapping[str, object], signal: Path) -> dict[str, object]:
    """The session `entry` scripts, which also leaves the file `signal` behind."""
    written = entry["writes"]
    assert isinstance(written, dict)
    return {**entry, "writes": {**written, str(signal): ""}}


def _assert_not_committed(run: DocsCatalogRun, ended: Drive) -> None:
    assert ended.prompts == (_SCREEN_PROMPT,)
    assert ended.commits == ()
    assert run.committed(CHECKLIST) == _checklist(" ")
    assert run.questions() == []


def _finish(
    run: DocsCatalogRun,
    left: Sequence[str],
    *,
    commits: Sequence[Commit] = (_INDEX_COMMIT,),
    index: str = _INDEX_TEXT,
    checklist: str | None = None,
    flows: Path = FLOWS,
) -> None:
    """Drives once more, which takes the steps `left` and no other, and ends the run."""
    drive = run.drive(
        flows=flows,
        docs_writer=[_ANSWERS[each] for each in left if not each.startswith("review")],
        docs_reviewer=[_ANSWERS[each] for each in left if each.startswith("review")],
    )

    assert drive.answer == _DONE
    assert drive.prompts == (_SCREEN_PROMPT,)
    assert _steps(drive) == list(left)
    assert drive.commits == tuple(commits)

    finished = _checklist("x") if checklist is None else checklist
    assert run.read(CHECKLIST) == finished
    assert run.committed(CHECKLIST) == finished
    for path, text in {**_OTHER_DOCUMENTS, _INDEX_PATH: index}.items():
        assert run.committed(path) == text
        assert len(git(run.copy, "log", "--format=%H", "--", path).split()) == 1, path
    assert git(run.copy, "log", "--format=%s", f"-S{_HALF}") == ""
    assert run.uncommitted_documents() == []
    assert run.left_open_lines() == []
    assert run.questions() == []
    assert not run.exists("state/flow_progress")


def _go_on(
    run: DocsCatalogRun, step: str, *, fresh_clone: bool, in_same_copy: Sequence[str]
) -> None:
    """Ends the run after a drive that ended at `step`. `in_same_copy` is what that drive left."""
    if fresh_clone:
        run.clone_afresh()
        _finish(run, _FROM_THE_START)
    elif step == "revise":
        _finish(run, in_same_copy, commits=[_REVISED_COMMIT], index=_REVISED_TEXT)
    else:
        _finish(run, in_same_copy)


# --- a session that ends the drive --------------------------------------------------------------

_FAIL: Final = reviews("index", outcome="FAIL", summary="one missing link")

# The sessions of the first drive before the one it ends in, and that one's own answer.
_BEFORE: Final[Mapping[str, tuple[list[Mapping[str, object]], list[Mapping[str, object]]]]] = {
    "write": ([], []),
    "review": ([_ANSWERS["write"]], []),
    "revise": ([_ANSWERS["write"]], [_FAIL]),
}
_ANSWER: Final[Mapping[str, Mapping[str, object]]] = {
    "write": _ANSWERS["write"],
    "review": _ANSWERS["review 0"],
    "revise": _ANSWERS["revise"],
}
_STARTED: Final[Mapping[str, list[str]]] = {
    "write": ["write"],
    "review": ["write", "review 0"],
    "revise": ["write", "review 0", "revise"],
}
# What a session cut short leaves on disk.
_LEAVING: Final[Mapping[str, Mapping[str, str]]] = {
    "write": _HALF_INDEX,
    "review": {review_file("index"): f"verdict: {_HALF}"},
    "revise": _HALF_INDEX,
}
_AFTER_A_FINISHED: Final[Mapping[str, list[str]]] = {
    "write": ["review 0"],
    "review": [],
    "revise": ["review 1"],
}
_AFTER_A_CUT: Final[Mapping[str, list[str]]] = {
    "write": ["write", "review 0"],
    "review": ["review 0"],
    "revise": ["revise", "review 1"],
}


def _ended_in(run: DocsCatalogRun, step: str, *sessions: Mapping[str, object]) -> Drive:
    """A drive whose sessions at `step` are `sessions`, after those before it."""
    writer, reviewer = _BEFORE[step]
    if step == "review":
        return run.drive(docs_writer=writer, docs_reviewer=[*reviewer, *sessions])
    return run.drive(docs_writer=[*writer, *sessions], docs_reviewer=reviewer)


def _stopped_in(run: DocsCatalogRun, step: str, name: str = "STOP") -> None:
    """A drive that the signal `name`, raised in the session at `step`, ended after it."""
    signal = run.copy / "state" / name
    ended = _ended_in(run, step, _raising(_ANSWER[step], signal))
    assert ended.answer == (3, f"stopped: {name.lower()}\n", "")
    assert _steps(ended) == _STARTED[step]
    _assert_not_committed(run, ended)
    signal.unlink()


@_in_every_copy
@_at_every_step
@pytest.mark.parametrize("name", ["STOP", "PAUSE"])
def test_a_stop_or_a_pause_goes_on_after_the_session_it_was_raised_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, step: str, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    _stopped_in(run, step, name)

    _go_on(run, step, fresh_clone=fresh_clone, in_same_copy=_AFTER_A_FINISHED[step])


@_in_every_copy
@_at_every_step
@pytest.mark.parametrize("cut_short", [overloaded, no_result], ids=["overloaded", "killed"])
def test_a_session_cut_short_on_every_attempt_is_made_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    cut_short: Callable[[Mapping[str, str]], dict[str, object]],
    step: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch)

    ended = _ended_in(run, step, *[cut_short(_LEAVING[step])] * 3)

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
    ended = run.drive_until_killed(
        docs_writer=[_ANSWERS["write"]], docs_reviewer=[_ANSWERS["review 0"]]
    )
    assert ended.prompts == (_SCREEN_PROMPT,)
    assert _steps(ended) == ["write", "review 0"]
    assert ended.commits == ((_INDEX_COMMIT,) if landed else ())
    assert run.read(CHECKLIST) == _checklist("x")
    assert run.committed(CHECKLIST) == _checklist("x" if landed else " ")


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
    run.write(CHECKLIST, _checklist("x", setup_title="Setting up"))

    _finish(
        run,
        [],
        commits=[_RESCREENED, _INDEX_COMMIT],
        checklist=_checklist("x", setup_title="Setting up"),
    )

    assert run.committed(CHECKLIST, "HEAD~1") == _checklist(" ", setup_title="Setting up")


@_in_every_copy
def test_a_kill_right_after_the_commit_landed_leaves_nothing_to_do(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fresh_clone: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed_at_the_commit(run, landed=True)
    if fresh_clone:
        run.clone_afresh()

    _finish(run, [], commits=[])


@pytest.mark.parametrize("detached", [False, True], ids=["on-the-branch", "detached-head"])
@pytest.mark.parametrize(("name", "answer"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch")])
def test_a_signal_at_a_launch_opens_a_killed_drives_tick_and_keeps_its_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, answer: str, detached: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed_at_the_commit(run, landed=False)
    if detached:
        git(run.copy, "checkout", "-q", "--detach")
    signal = (run.copy if name == "STOP" else run.main_repo) / "state" / name
    signal.parent.mkdir(exist_ok=True)
    signal.touch()

    assert run.drive() == Drive((3, f"stopped: {answer}\n", ""), (), ())

    assert run.read(CHECKLIST) == _checklist("x" if detached else " ")
    signal.unlink()
    if detached:
        git(run.copy, "checkout", "-q", "feat_x")
    _finish(run, [])


# --- a job's time -------------------------------------------------------------------------------

# The session a drive was stopped in for the next one to wait at each step.
_STOPPED_BEFORE: Final[Mapping[str, Mapping[str, object] | None]] = {
    "write": None,
    "review": _ANSWERS["write"],
    "revise": _FAIL,
}


@_at_every_step
def test_a_deadline_too_near_for_a_session_leaves_the_index_to_the_next_job(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    """`step` is the one the `INDEX` waits at when the job runs out of time."""
    run = _run(tmp_path, monkeypatch)
    last = _STOPPED_BEFORE[step]
    if last is not None:
        stop = run.copy / "state" / "STOP"
        stopped = _ended_in(run, "write" if step == "review" else "review", _raising(last, stop))
        assert stopped.answer == (3, "stopped: stop\n", "")
        _assert_not_committed(run, stopped)
        stop.unlink()

    monkeypatch.setenv(_DEADLINE, str(int(time.time()) + _SECONDS_LEFT))
    ended = run.drive()

    assert ended == Drive((3, "stopped: budget\n", ""), (_SCREEN_PROMPT,), ())
    assert json.loads(run.read(_WALK))["node"] == step
    _assert_not_committed(run, ended)

    monkeypatch.delenv(_DEADLINE)
    run.clone_afresh()
    _finish(run, _FROM_THE_START)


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
    ("step", "waiting"),
    [
        pytest.param("review", "save", id="at-a-node-it-no-longer-names"),
        pytest.param("write", "review", id="at-a-node-it-still-has"),
    ],
)
def test_a_graph_changed_since_the_last_launch_asks_nothing_and_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str, waiting: str
) -> None:
    run = _run(tmp_path, monkeypatch)
    _stopped_in(run, step)
    assert json.loads(run.read(_WALK))["node"] == waiting

    _finish(run, _AFTER_A_FINISHED[step], flows=_changed_flows(tmp_path))
