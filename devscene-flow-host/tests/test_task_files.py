"""The rule this file exists to enforce: in a task run typed in a terminal, every uncommitted file
is the user's unless the open unit's implementer or reviewer changed it, a file both changed is
shared, and the answer survives the end of a call:
- the record at `state/.flow_walker_state/task_files/feat_x.json` holds while it is of the walk's
  flow and its stamp is the saved walk's or no walk is saved; a session that ended while its agent
  was out leaves every file but the user's own to the run;
- a saved walk with no matching record, also one with the same bytes written again, is another
  route: a task or a finding is open only at `implement`, `advance` and `commit`, and only when
  `HEAD`'s index keeps an open entry; a review only from `generate` to its commit, and only while
  `HEAD`'s ledger keeps its entry open; at a review row's `pick`, the finding the record names,
  while it is still the first one open;
- a review's commit names as shared only what it takes, and a review done again keeps the files it
  is told to as the run's, or as shared until the user is asked about them;
- with no task open every file is the user's, and a save names them all;
- a shared file the user was asked about is never undone and goes into the commit; the story index
  is shared where it would be the user's; the task prompt is always the user's; the run's own
  records are not judged;
- the leave-out list holds the user's paths of the last `for_commit`, NUL-separated;
- a fix of a user-review round is open at `limit`, `implement`, `review`, `advance` and `commit`,
  and at `pick` when the record or the open-fix record names it, or that one cannot be read; with
  `fix_round`, every review file of the branch is the user's, and another round's recorded fix is
  not open;
- in the Run gates flow the units are those of `gate_units`, and an undo kept within a test fix
  plan's paths names nothing outside them;
- in the gates of a user-review round, whose scope tells which recorded unit counts, the review
  files and the task prompt are the user's, what the implementer or the reviewer changed is the
  run's, and a unit of the task run, of another round or of the `user_review_fixes` flow is not
  open, though its record still names the user's files.

Every repository is planted under `tmp_path`, with the machine's `git` configuration shut out. The
graphs are the shipped `task_implementation`, `task_branch_review`, `task_architecture_review`,
`task_skeptic_review`, `task_run_gates`, `user_review_fixes` and `user_review_run_gates`, read-only,
and every saved walk is made by the real `Walker`. Every expected value is a literal written from
the task plan's rules.

Deliberately not covered:
- Two calls at once: the caller's call lock keeps them apart.
- The three edits the module's docstring lists as not to be told apart, beyond the cases that show
  whom each counts for.
- Which unit of a gate round is open at which node: `test_gate_units.py`.
"""

import hashlib
import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Walker, load_graph_file

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.gate_units import gate_units, plan_paths, round_gates
from devscene_flow_host.host.loop_rows import (
    ARCHITECTURE_ROW,
    CODE_REVIEW_ROW,
    SKEPTIC_REVIEW_ROW,
    TASK_ROW,
)
from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.task_files import (
    CommitFiles,
    OpenUnit,
    TaskFiles,
    TaskFilesRecord,
    TaskFilesStore,
    UndoFiles,
    loop_units,
    task_files_path,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git, init_repo

_GRAPHS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_GRAPH: Final = _GRAPHS / "task_implementation.graph.json"
_BRANCH_GRAPH: Final = _GRAPHS / "task_branch_review.graph.json"
_ARCH_GRAPH: Final = _GRAPHS / "task_architecture_review.graph.json"
_SKEPTIC_GRAPH: Final = _GRAPHS / "task_skeptic_review.graph.json"
_GATES_GRAPH: Final = _GRAPHS / "task_run_gates.graph.json"
_FIXES_GRAPH: Final = _GRAPHS / "user_review_fixes.graph.json"
_ROUND_GATES_GRAPH: Final = _GRAPHS / "user_review_run_gates.graph.json"
_CODE_INDEX: Final = "state/code_reviews/feat_x_code_review.md"
_CODE_FOLDER: Final = "state/code_reviews/feat_x_code_review/"
_META_FOLDER: Final = "state/review_plan_reviews/feat_x/"
_ARCH_INDEX: Final = "state/architecture_branch_reviews/feat_x_arch_review.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_INDEX: Final = "state/story_plans/feat_x_story_plan.md"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_WALK: Final = "state/.flow_walker_state/task_implementation/feat_x.json"
_RECORD: Final = "state/.flow_walker_state/task_files/feat_x.json"
_LEAVE_OUT: Final = "state/.flow_walker_state/task_files/feat_x.leave-out"
_NOT_JUDGED: Final = (
    "state/improvement_observations/feat_x.md",
    "state/run_summaries/feat_x_reports.json",
    "state/flow_progress/feat_x_progress.md",
)
_NOTHING: Final = UndoFiles((), ())
# The outcomes that lead from `pick` to each node a task is open at.
_TO_NODE: Final = {
    "implement": ("next",),
    "advance": ("next", "implemented"),
    "commit": ("next", "implemented", "last_layer"),
}


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _index_text(first: str, second: str) -> str:
    return (
        "# Story\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{first}] **Task 1** — one _(layer: general)_\n"
        f"2. [{second}] **Task 2** — two _(layer: general)_\n"
    )


def _review_text(first: str, second: str) -> str:
    """The first entry is Finding 2, so its place and its id differ."""
    return (
        "# Review\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{first}] **Finding 2** — one _(layer: general)_\n"
        f"2. [{second}] **Finding 1** — two _(layer: general)_\n"
    )


def _file(text: str, mode: str = "100644") -> str:
    """Git's documented blob id: the hash of `blob <size>`, a NUL and the content."""
    data = text.encode("utf-8")
    return f"{mode} {hashlib.sha1(b'blob %d' % len(data) + bytes(1) + data).hexdigest()}"


class _Run:
    def __init__(self, tmp_path: Path) -> None:
        self.root = tmp_path / "repo"
        init_repo(self.root)
        config = {
            "defaultBranch": "main",
            "stateDir": "state",
            "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
        }
        planted = {
            ".gitignore": "state/.flow_walker_state\n",
            "devscene.config.json": json.dumps(config),
            _INDEX: _index_text(" ", " "),
            _PROMPT: "build it\n",
            "a.txt": "a\n",
            "b.txt": "b\n",
            "c.txt": "c\n",
            "d.txt": "d\n",
        }
        for rel, text in planted.items():
            self.write(rel, text)
        self.commit(*planted)
        self.turn_to(_GRAPH, TASK_ROW)

    def turn_to(self, graph: Path, row: LoopRow) -> None:
        self._open(graph, loop_units(self.root, "state", "feat_x", row))

    def turn_to_gates(self) -> None:
        self._open(_GATES_GRAPH, gate_units(self.root, "state", "feat_x"))

    def turn_to_round_gates(self, number: int) -> None:
        units = gate_units(self.root, "state", "feat_x", round_gates(number))
        self._open(_ROUND_GATES_GRAPH, units)

    def _open(self, graph: Path, units: OpenUnit) -> None:
        self.walker: Walker = open_walker(self.root, "feat_x", load_graph_file(graph))
        self.units = units

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], "chore: Plant")

    def files(self, *, resumes: bool = False, fix_round: int | None = None) -> TaskFiles:
        return TaskFiles(
            self.root,
            "state",
            "feat_x",
            self.walker,
            self.units,
            resumes=resumes,
            fix_round=fix_round,
        )

    def gate_files(self, number: int, *, resumes: bool = False) -> TaskFiles:
        return TaskFiles(
            self.root,
            "state",
            "feat_x",
            self.walker,
            self.units,
            resumes=resumes,
            fix_round=number,
            own_unit=round_gates(number).names,
        )

    def walk_to(self, node: str) -> None:
        self.walker.start("pick")
        for outcome in _TO_NODE[node]:
            self.walker.next(outcome)
        saved = self.walker.store.read()
        assert saved is not None
        assert saved.node == node

    def walk(self, start: str, *outcomes: str, node: str) -> None:
        self.walker.start(start)
        for outcome in outcomes:
            self.walker.next(outcome)
        saved = self.walker.store.read()
        assert saved is not None
        assert saved.node == node

    def review_out(self) -> None:
        """A call that ends with the code review's reviewer out."""
        self.turn_to(_BRANCH_GRAPH, CODE_REVIEW_ROW)
        files = self.files()
        self.walk("generate", node="generate")
        files.hand_out("the code review")
        files.save()

    def finding_out(self) -> None:
        """A call that ends with the implementer of the code review's first finding out."""
        self.turn_to(_BRANCH_GRAPH, CODE_REVIEW_ROW)
        self.write(_CODE_INDEX, _review_text(" ", " "))
        self.commit(_CODE_INDEX)
        files = self.files()
        self.walk("pick", "next", node="implement")
        files.hand_out("Item 1")
        files.save()

    def touch_walk(self) -> None:
        """The same bytes, written later."""
        path = self.root / _WALK
        status = path.stat()
        os.utime(path, ns=(status.st_atime_ns, status.st_mtime_ns + 1))

    def handed_out(self) -> TaskFiles:
        """A call that ends with Task 1's agent out."""
        files = self.files()
        self.walk_to("implement")
        files.hand_out("Task 1")
        files.save()
        return files

    def record(self) -> TaskFilesRecord:
        record = TaskFilesStore(self.root, "state", "feat_x").read()
        assert record is not None
        return record


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


def _change_in_every_way(run: _Run) -> None:
    run.write("a.txt", "changed\n")
    (run.root / "b.txt").unlink()
    run.write("staged.txt", "staged\n")
    git(run.root, "add", "staged.txt")
    run.write("new é.txt", "new\n")
    (run.root / "c.txt").chmod(0o755)


_CHANGED: Final = ("a.txt", "b.txt", "c.txt", "new é.txt", "staged.txt")


# --- the record ---------------------------------------------------------------------------------


def test_the_record_is_the_branchs_own_file(tmp_path: Path) -> None:
    assert task_files_path(tmp_path, "state", "feat/x") == (
        tmp_path / "state" / ".flow_walker_state" / "task_files" / "feat%2Fx.json"
    )
    with pytest.raises(ValueError, match="^a walk's branch is empty$"):
        task_files_path(tmp_path, "state", "")


def test_a_hand_out_records_the_users_changes_by_fingerprint(run: _Run) -> None:
    _change_in_every_way(run)
    run.handed_out()
    record = run.record()
    assert record.unit == "Task 1"
    assert record.users == {
        "a.txt": _file("changed\n"),
        "b.txt": "absent",
        "c.txt": _file("c\n", "100755"),
        "new é.txt": _file("new\n"),
        "staged.txt": _file("staged\n"),
    }
    assert record.runs is None
    assert record.asked == ()
    walk = run.root / _WALK
    digest = hashlib.sha256(walk.read_bytes()).hexdigest()
    assert record.walk == f"{digest}:{walk.stat().st_mtime_ns}"


def test_a_save_with_no_task_open_records_no_unit_and_no_walk(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.files().save()
    assert run.record() == TaskFilesRecord(
        "task_implementation", None, {"a.txt": _file("mine\n")}, {}, (), None
    )


_DOCUMENT: Final[dict[str, object]] = {
    "version": 2,
    "flow": "f",
    "unit": None,
    "users": {},
    "runs": {},
    "asked": [],
    "walk": None,
}
_WRONG_PARTS: Final[tuple[dict[str, object], ...]] = (
    {"version": True},
    {"version": 1},
    {"version": 3},
    {"flow": None},
    {"unit": 1},
    {"users": []},
    {"users": {"a": 1}},
    {"runs": []},
    {"asked": {}},
    {"asked": [1]},
    {"walk": 1},
)


def test_a_record_that_decodes_is_read(run: _Run) -> None:
    run.write(_RECORD, json.dumps(_DOCUMENT))
    assert run.record() == TaskFilesRecord("f", None, {}, {}, (), None)


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        "[]",
        '{"version": 2}',
        '{"version": 1, "unit": null, "users": {}, "runs": {}, "asked": [], "walk": null}',
        *(json.dumps({**_DOCUMENT, **wrong}) for wrong in _WRONG_PARTS),
    ],
)
def test_a_record_that_does_not_decode_is_none(run: _Run, text: str) -> None:
    store = TaskFilesStore(run.root, "state", "feat_x")
    assert store.read() is None
    run.write(_RECORD, text)
    assert store.read() is None


def test_only_the_modules_two_files_are_written(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    files = run.handed_out()
    files.returned()
    files.for_commit(_INDEX)
    files.leave_out_file()
    files.save()
    assert git(run.root, "status", "--porcelain") == " M a.txt\n"
    folder = run.root / "state/.flow_walker_state/task_files"
    assert {path.name for path in folder.iterdir()} == {"feat_x.json", "feat_x.leave-out"}


# --- a task handed out and returned --------------------------------------------------------------


def test_what_the_agent_changed_in_any_way_is_the_runs(run: _Run) -> None:
    run.write("d.txt", "mine\n")
    run.handed_out()
    _change_in_every_way(run)
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == UndoFiles(_CHANGED, ())
    assert files.for_commit(_INDEX) == CommitFiles(_CHANGED, (), False)
    files.save()
    again = run.files()
    assert again.unit == "Task 1"
    assert again.to_undo() == UndoFiles(_CHANGED, ())


def test_the_users_files_changed_in_any_way_stay_theirs(run: _Run) -> None:
    _change_in_every_way(run)
    run.handed_out()
    run.write("d.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == UndoFiles(("d.txt",), ())
    assert files.for_commit(_INDEX) == CommitFiles(("d.txt",), (), False)


def test_a_file_of_the_users_the_agent_changed_too_is_shared(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.handed_out()
    run.write("a.txt", "mine and the agent's\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == UndoFiles((), ("a.txt",))
    assert files.for_commit(_INDEX) == CommitFiles((), ("a.txt",), False)


def test_a_file_edited_after_the_return_is_shared_or_the_users(run: _Run) -> None:
    run.handed_out()
    run.write("a.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    run.write("a.txt", "agent and mine\n")
    run.write("b.txt", "mine\n")
    assert files.to_undo() == UndoFiles((), ("a.txt",))
    assert files.for_commit(_INDEX) == CommitFiles((), ("a.txt",), False)


def test_a_second_hand_out_of_the_same_task_keeps_the_first_users(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.handed_out()
    run.write("b.txt", "first attempt\n")
    files = run.files(resumes=True)
    files.returned()
    files.ask(("c.txt",))
    files.hand_out("Task 1")
    files.save()
    record = run.record()
    assert record.users == {"a.txt": _file("mine\n")}
    assert record.runs is None
    assert record.asked == ("c.txt",)


def test_a_hand_out_of_another_task_takes_the_users_afresh(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    files = run.handed_out()
    files.returned()
    files.ask(("a.txt",))
    run.write("b.txt", "mine too\n")
    files.hand_out("Task 2")
    files.save()
    record = run.record()
    assert record.unit == "Task 2"
    assert record.users == {"a.txt": _file("mine\n"), "b.txt": _file("mine too\n")}
    assert record.asked == ()


def test_the_runs_own_records_are_not_judged(run: _Run) -> None:
    run.handed_out()
    for rel in _NOT_JUDGED:
        run.write(rel, "the run's\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == _NOTHING
    assert files.for_commit(_INDEX) == CommitFiles((), (), False)
    assert files.leave_out_file() is None
    files.closed()
    files.save()
    assert run.record().users == {}


def test_the_task_prompt_is_the_users_whoever_changed_it(run: _Run) -> None:
    run.handed_out()
    run.write(_PROMPT, "build more\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == _NOTHING
    assert files.for_commit(_INDEX) == CommitFiles((), (), False)
    assert files.leave_out_file() == _LEAVE_OUT
    assert (run.root / _LEAVE_OUT).read_bytes() == _PROMPT.encode() + b"\0"


def test_a_file_that_differs_by_its_line_endings_alone_is_nobodys_change(run: _Run) -> None:
    run.write(".gitattributes", "*.bat text eol=crlf\n")
    (run.root / "run.bat").write_bytes(b"one\r\n")
    run.commit(".gitattributes", "run.bat")
    run.files().save()
    assert run.record().users == {}
    run.handed_out()
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == _NOTHING


# --- asking, committing, leaving out -------------------------------------------------------------


@pytest.mark.parametrize("before", ["mine\n", None])
def test_an_asked_file_is_not_undone_and_is_committed(run: _Run, before: str | None) -> None:
    """Shared either way: changed before the hand-out, or edited after the return."""
    if before is not None:
        run.write("a.txt", before)
    run.handed_out()
    run.write("a.txt", "agent\n")
    run.write("b.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    run.write("a.txt", "both\n")
    assert files.for_commit(_INDEX) == CommitFiles(("b.txt",), ("a.txt",), False)
    files.ask(("a.txt",))
    files.save()
    assert run.record().runs == {"a.txt": _file("both\n"), "b.txt": _file("agent\n")}
    again = run.files()
    assert again.to_undo() == UndoFiles(("b.txt",), ())
    assert again.for_commit(_INDEX) == CommitFiles(("a.txt", "b.txt"), (), False)
    run.write("a.txt", "at the answer\n")
    assert again.to_undo() == UndoFiles(("b.txt",), ())
    assert again.for_commit(_INDEX) == CommitFiles(("a.txt", "b.txt"), (), False)


def test_an_edit_in_a_file_not_asked_about_is_still_shared(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.handed_out()
    run.write("a.txt", "both\n")
    run.write("b.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    run.write("b.txt", "agent and mine\n")
    files.ask(("a.txt",))
    assert files.for_commit(_INDEX) == CommitFiles(("a.txt",), ("b.txt",), False)


def test_an_asked_file_the_user_committed_is_reported(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.handed_out()
    run.write("a.txt", "both\n")
    files = run.files(resumes=True)
    files.returned()
    files.ask(("a.txt",))
    assert files.for_commit(_INDEX).asked_is_committed is False
    run.commit("a.txt")
    assert files.for_commit(_INDEX) == CommitFiles((), (), True)


def test_the_users_story_index_is_shared_until_asked_about(run: _Run) -> None:
    run.write(_INDEX, _index_text(" ", " ") + "\nmine\n")
    run.write("a.txt", "mine\n")
    run.handed_out()
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == _NOTHING
    assert files.for_commit(_INDEX) == CommitFiles((), (_INDEX,), False)
    files.ask((_INDEX,))
    assert files.to_undo() == _NOTHING
    assert files.for_commit(_INDEX) == CommitFiles((_INDEX,), (), False)
    assert files.leave_out_file() == _LEAVE_OUT
    assert (run.root / _LEAVE_OUT).read_bytes() == b"a.txt\0"


def test_the_leave_out_list_is_the_users_paths_nul_separated(run: _Run) -> None:
    run.write("new\nline.txt", "mine\n")
    run.write("é one.txt", "mine\n")
    run.write("b.txt", "mine\n")
    run.handed_out()
    run.write("a.txt", "agent\n")
    run.write("b.txt", "both\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.leave_out_file() is None
    files.for_commit(_INDEX)
    assert files.leave_out_file() == _LEAVE_OUT
    assert (run.root / _LEAVE_OUT).read_bytes() == "new\nline.txt\0é one.txt\0".encode()


# --- recorded -----------------------------------------------------------------------------------


def test_a_session_that_ended_with_its_agent_out_leaves_the_rest_to_the_run(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write("b.txt", "mine\n")
    run.handed_out()
    run.write("b.txt", "both\n")
    run.write("c.txt", "agent\n")
    files = run.files()
    assert files.unit == "Task 1"
    assert files.to_undo() == UndoFiles(("c.txt",), ("b.txt",))


def test_a_returned_task_leaves_a_later_new_edit_to_the_user(run: _Run) -> None:
    run.handed_out()
    run.write("a.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    files.save()
    run.write("b.txt", "mine\n")
    assert run.files().to_undo() == UndoFiles(("a.txt",), ())


def test_the_record_holds_when_no_walk_is_saved(run: _Run) -> None:
    run.handed_out()
    run.write("a.txt", "agent\n")
    (run.root / _WALK).unlink()
    files = run.files()
    assert files.unit == "Task 1"
    assert files.to_undo() == UndoFiles(("a.txt",), ())


def test_with_neither_record_nor_walk_every_change_is_the_users(run: _Run) -> None:
    _change_in_every_way(run)
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING
    assert files.for_commit(_INDEX) == CommitFiles((), (), False)


def test_a_closed_task_leaves_every_change_to_the_user(run: _Run) -> None:
    run.handed_out()
    run.write("a.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    files.closed()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


# --- another route ------------------------------------------------------------------------------


@pytest.mark.parametrize("node", ["implement", "advance", "commit"])
def test_another_route_inside_a_task_leaves_all_but_the_recorded_files_to_it(
    run: _Run, node: str
) -> None:
    run.write("a.txt", "mine\n")
    run.write("b.txt", "mine\n")
    run.files().save()
    run.walk_to(node)
    run.write("b.txt", "both\n")
    run.write("c.txt", "agent\n")
    files = run.files()
    assert files.unit == "Task 1"
    assert files.to_undo() == UndoFiles(("c.txt",), ("b.txt",))


def test_another_route_with_no_record_leaves_every_change_to_it(run: _Run) -> None:
    run.walk_to("implement")
    _change_in_every_way(run)
    assert run.files().to_undo() == UndoFiles(_CHANGED, ())


@pytest.mark.parametrize(
    "outcomes",
    [
        (),
        ("next", "implemented", "last_layer", "committed"),
        ("done",),
        ("done", "committed"),
        ("done", "committed", "pushed"),
    ],
    ids=["pick", "push", "close", "close_push", "loop_end"],
)
def test_another_route_outside_a_task_has_none_open(run: _Run, outcomes: tuple[str, ...]) -> None:
    run.handed_out()
    run.walker.start("pick")
    for outcome in outcomes:
        run.walker.next(outcome)
    run.write("a.txt", "mine\n")
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


def test_a_walk_that_cannot_be_read_has_no_task_open(run: _Run) -> None:
    run.handed_out()
    run.write(_WALK, "not json\n")
    run.write("a.txt", "mine\n")
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


def test_the_same_walk_written_again_is_another_route(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    files = run.handed_out()
    files.returned()
    files.save()
    run.write("b.txt", "written later\n")
    assert run.files().to_undo() == _NOTHING
    run.touch_walk()
    assert run.files().to_undo() == UndoFiles(("b.txt",), ())


def test_the_open_task_is_the_first_one_open_at_head(run: _Run) -> None:
    run.write(_INDEX, _index_text("x", " "))
    run.commit(_INDEX)
    run.write(_INDEX, _index_text("x", "x"))
    run.walk_to("commit")
    assert run.files().unit == "Task 2"


def test_with_every_task_ticked_at_head_none_is_open(run: _Run) -> None:
    run.write(_INDEX, _index_text("x", "x"))
    run.commit(_INDEX)
    run.walk_to("commit")
    run.write("a.txt", "mine\n")
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


def test_a_committed_index_without_its_section_is_a_record_error(run: _Run) -> None:
    run.write(_INDEX, "# Story\n")
    run.commit(_INDEX)
    run.walk_to("implement")
    with pytest.raises(RecordError):
        run.files()


def test_a_save_keeps_another_routes_task_open(run: _Run) -> None:
    run.files().save()
    assert run.record().unit is None
    run.walk_to("implement")
    run.write("a.txt", "agent\n")
    run.files().save()
    run.write("b.txt", "mine\n")
    files = run.files()
    assert files.unit == "Task 1"
    assert files.to_undo() == UndoFiles(("a.txt",), ())


# --- a call killed between the pick and the saved hand-out ---------------------------------------


def test_a_first_save_names_the_users_files_for_a_killed_hand_out(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write("untracked.txt", "mine\n")
    run.files().save()
    run.walk_to("implement")
    files = run.files()
    assert files.unit == "Task 1"
    assert files.to_undo() == _NOTHING
    files.for_commit(_INDEX)
    assert files.leave_out_file() == _LEAVE_OUT
    assert (run.root / _LEAVE_OUT).read_bytes() == b"a.txt\0untracked.txt\0"


def test_a_save_after_a_closed_task_names_what_the_user_added_since(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.handed_out()
    run.write("b.txt", "agent\n")
    files = run.files(resumes=True)
    files.returned()
    run.write(_INDEX, _index_text("x", " "))
    run.commit("b.txt", _INDEX)
    files.closed()
    run.write("c.txt", "added since\n")
    run.write("untracked.txt", "added since\n")
    files.save()
    run.walk_to("implement")
    killed = run.files()
    assert killed.unit == "Task 2"
    assert killed.to_undo() == _NOTHING
    killed.closed()
    run.write("d.txt", "added last\n")
    killed.hand_out("Task 2")
    killed.save()
    assert run.record().users == {
        "a.txt": _file("mine\n"),
        "c.txt": _file("added since\n"),
        "d.txt": _file("added last\n"),
        "untracked.txt": _file("added since\n"),
    }


# --- a review handed out, returned and committed -------------------------------------------------

_FINDING: Final = _CODE_FOLDER + "finding_1.md"
_NOTE: Final = _CODE_FOLDER + "note.md"
_META: Final = _META_FOLDER + "review_0.md"
_META_NOTE: Final = _META_FOLDER + "note.md"
_REVIEWS_FILES: Final = (_CODE_INDEX, _CODE_FOLDER, _META_FOLDER)


def test_a_reviews_files_are_told_from_the_users_in_each_of_its_places(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write(_NOTE, "mine\n")
    run.write(_META_NOTE, "mine\n")
    run.review_out()
    record = run.record()
    assert record.flow == "task_branch_review"
    assert record.unit == "the code review"
    assert record.users == {
        "a.txt": _file("mine\n"),
        _NOTE: _file("mine\n"),
        _META_NOTE: _file("mine\n"),
    }
    assert record.runs is None

    run.write(_CODE_INDEX, _review_text(" ", " "))
    run.write(_FINDING, "found\n")
    run.write(_META, "checked\n")
    run.write(_META_NOTE, "both\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.unit == "the code review"
    assert files.to_undo() == UndoFiles((_CODE_INDEX, _FINDING, _META), (_META_NOTE,))
    assert files.users_under(_REVIEWS_FILES) == (_NOTE,)
    assert files.for_commit(_CODE_INDEX, _REVIEWS_FILES) == CommitFiles(
        (_CODE_INDEX, _FINDING, _META), (_META_NOTE,), False
    )
    assert files.leave_out_file() == _LEAVE_OUT
    assert (run.root / _LEAVE_OUT).read_bytes() == f"a.txt\0{_NOTE}\0".encode()

    files.ask((_META_NOTE,))
    assert files.to_undo() == UndoFiles((_CODE_INDEX, _FINDING, _META), ())
    assert files.for_commit(_CODE_INDEX, _REVIEWS_FILES) == CommitFiles(
        (_CODE_INDEX, _FINDING, _META_NOTE, _META), (), False
    )
    files.closed()
    files.save()
    assert run.record().unit is None


def test_the_users_edits_after_a_reviews_return_are_shared_or_theirs(run: _Run) -> None:
    run.review_out()
    run.write(_CODE_INDEX, _review_text(" ", " "))
    run.write(_FINDING, "found\n")
    files = run.files(resumes=True)
    files.returned()
    run.write(_CODE_INDEX, _review_text(" ", " ") + "\nmine\n")
    run.write(_FINDING, "found and mine\n")
    run.write(_NOTE, "mine\n")
    assert files.to_undo() == UndoFiles((), (_CODE_INDEX, _FINDING))
    assert files.for_commit(_CODE_INDEX, _REVIEWS_FILES) == CommitFiles(
        (), (_CODE_INDEX, _FINDING), False
    )


def test_a_reviews_commit_names_no_shared_file_outside_what_it_takes(run: _Run) -> None:
    sibling = "state/code_reviews/feat_x_code_review_2.md"
    run.write("a.txt", "mine\n")
    run.write(sibling, "mine\n")
    run.review_out()
    run.write("a.txt", "both\n")
    run.write(sibling, "both\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.for_commit(_CODE_INDEX, _REVIEWS_FILES) == CommitFiles((), (), False)
    assert files.for_commit(_CODE_INDEX) == CommitFiles((), ("a.txt", sibling), False)


def test_the_users_files_under_a_path_hold_the_asked_ones(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write(_CODE_INDEX, "mine\n")
    run.write("state/code_reviews/feat_x_code_review_2.md", "mine\n")
    run.write(_FINDING, "mine\n")
    run.write(_NOTE, "mine\n")
    assert run.files().users_under((_CODE_INDEX, _CODE_FOLDER)) == (_CODE_INDEX, _FINDING, _NOTE)
    run.review_out()
    run.write(_FINDING, "both\n")
    run.write(_META, "the reviewer's\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.users_under(_REVIEWS_FILES) == (_CODE_INDEX, _NOTE)
    files.ask((_FINDING,))
    assert files.users_under(_REVIEWS_FILES) == (_CODE_INDEX, _FINDING, _NOTE)
    assert files.users_under(()) == ()


def test_a_review_done_again_keeps_the_given_files_as_the_runs(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.review_out()
    run.write("a.txt", "both\n")
    run.write(_META, "checked\n")
    files = run.files()
    files.ask(("a.txt",))
    run.write("b.txt", "mine\n")
    files.restarted((_META,))
    assert files.unit == "the code review"
    assert files.to_undo() == UndoFiles((_META,), ())
    files.save()
    record = run.record()
    assert record.unit == "the code review"
    assert record.users == {"a.txt": _file("both\n"), "b.txt": _file("mine\n")}
    assert record.runs == {_META: _file("checked\n")}
    assert record.asked == ()

    files.hand_out("the code review")
    run.write(_CODE_INDEX, _review_text(" ", " "))
    files.returned()
    assert files.for_commit(_CODE_INDEX, _REVIEWS_FILES) == CommitFiles(
        (_CODE_INDEX, _META), (), False
    )


def test_a_finding_is_judged_as_a_task_is(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write("b.txt", "mine\n")
    run.finding_out()
    run.write("b.txt", "both\n")
    run.write("c.txt", "agent\n")
    files = run.files()
    assert files.unit == "Item 1"
    assert files.to_undo() == UndoFiles(("c.txt",), ("b.txt",))
    assert files.for_commit(_CODE_INDEX) == CommitFiles(("c.txt",), ("b.txt",), False)


def test_an_architecture_review_is_told_from_the_users_files(run: _Run) -> None:
    finding = "state/architecture_branch_reviews/feat_x_arch_review/finding_1.md"
    run.write("a.txt", "mine\n")
    run.turn_to(_ARCH_GRAPH, ARCHITECTURE_ROW)
    files = run.files()
    run.walk("generate", node="generate")
    files.hand_out("the architecture review")
    files.save()
    run.write(_ARCH_INDEX, _review_text(" ", " "))
    run.write(finding, "found\n")
    again = run.files()
    assert again.unit == "the architecture review"
    assert again.to_undo() == UndoFiles((_ARCH_INDEX, finding), ())


# --- another flow's record, and another route in a review ----------------------------------------


def test_another_flows_open_finding_is_not_this_flows(run: _Run) -> None:
    run.turn_to(_ARCH_GRAPH, ARCHITECTURE_ROW)
    run.write(_ARCH_INDEX, _review_text(" ", " "))
    run.commit(_ARCH_INDEX)
    files = run.files()
    run.walk("pick", "next", node="implement")
    files.hand_out("Item 1")
    files.save()
    run.write("a.txt", "changed\n")
    assert run.files().to_undo() == UndoFiles(("a.txt",), ())

    run.turn_to(_BRANCH_GRAPH, CODE_REVIEW_ROW)
    other = run.files()
    assert other.unit is None
    assert other.to_undo() == _NOTHING
    assert other.users_under(("a.txt",)) == ("a.txt",)


_REVIEW_NODES: Final = {
    "generate": ("generate",),
    "answer": ("answer",),
    "revise": ("generate", "returned", "FAIL"),
    "meta": ("generate", "returned"),
    "commit_review": ("generate", "returned", "PASS"),
    "commit_questions": ("generate", "questions"),
}


@pytest.mark.parametrize("node", list(_REVIEW_NODES))
@pytest.mark.parametrize(
    ("ledger", "is_open"),
    [
        (None, True),
        ("- [ ] Bg. Review\n", True),
        ("- [x] Bg. Review\n", False),
        ("- [-] Bg. Review\n", False),
    ],
    ids=["no_ledger", "open", "done", "skipped"],
)
def test_another_route_inside_a_review_leaves_all_but_the_recorded_files_to_it(
    run: _Run, node: str, ledger: str | None, is_open: bool
) -> None:
    if ledger is not None:
        run.write(_LEDGER, ledger)
        run.commit(_LEDGER)
        # The one on disk says the opposite, and only `HEAD`'s is read.
        run.write(_LEDGER, "- [x] Bg. Review\n" if is_open else "- [ ] Bg. Review\n")
    run.write("a.txt", "mine\n")
    # A record of the row before this one still names the user's files.
    run.files().save()
    run.turn_to(_BRANCH_GRAPH, CODE_REVIEW_ROW)
    run.walk(*_REVIEW_NODES[node], node=node)
    run.write(_CODE_INDEX, _review_text(" ", " "))
    files = run.files()
    assert files.unit == ("the code review" if is_open else None)
    assert files.to_undo() == (UndoFiles((_CODE_INDEX,), ()) if is_open else _NOTHING)


@pytest.mark.parametrize("node", ["implement", "advance", "commit"])
def test_another_route_inside_a_finding_opens_the_first_one_open_at_head(
    run: _Run, node: str
) -> None:
    run.turn_to(_BRANCH_GRAPH, CODE_REVIEW_ROW)
    run.write(_CODE_INDEX, _review_text("x", " "))
    run.commit(_CODE_INDEX)
    run.walk("pick", *_TO_NODE[node], node=node)
    run.write("a.txt", "agent\n")
    files = run.files()
    assert files.unit == "Item 2"
    assert files.to_undo() == UndoFiles(("a.txt",), ())


@pytest.mark.parametrize(
    ("path", "node"),
    [
        (("generate", "questions", "committed"), "questions_push"),
        (("meta_flip",), "meta_flip"),
        (("meta_flip", "committed"), "review_push"),
        (("pick",), "pick"),
        (("pick", "next", "implemented", "last_layer", "committed"), "push"),
        (("pick", "done"), "close"),
        (("pick", "done", "committed"), "close_push"),
        (("pick", "done", "committed", "pushed"), "loop_end"),
    ],
    ids=lambda value: value if isinstance(value, str) else "",
)
def test_another_route_at_any_other_node_of_a_review_has_none_open(
    run: _Run, path: tuple[str, ...], node: str
) -> None:
    run.turn_to(_BRANCH_GRAPH, CODE_REVIEW_ROW)
    run.write(_CODE_INDEX, _review_text(" ", " "))
    run.commit(_CODE_INDEX)
    run.walk(*path, node=node)
    run.write("a.txt", "mine\n")
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


def test_a_call_killed_at_a_reviews_pick_keeps_the_interrupted_finding(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.finding_out()
    run.write("b.txt", "agent\n")
    run.walk("pick", node="pick")
    files = run.files()
    assert files.unit == "Item 1"
    assert files.to_undo() == UndoFiles(("b.txt",), ())


def test_a_finding_committed_since_is_not_open_at_pick(run: _Run) -> None:
    run.finding_out()
    run.write(_CODE_INDEX, _review_text("x", " "))
    run.commit(_CODE_INDEX)
    run.walk("pick", node="pick")
    run.write("a.txt", "mine\n")
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


def test_another_flows_unit_of_the_same_name_is_not_open_at_pick(run: _Run) -> None:
    run.finding_out()
    store = TaskFilesStore(run.root, "state", "feat_x")
    store.write(replace(run.record(), flow="task_architecture_review"))
    run.walk("pick", node="pick")
    run.write("a.txt", "mine\n")
    files = run.files()
    assert files.unit is None
    assert files.to_undo() == _NOTHING


# --- a gate round --------------------------------------------------------------------------------

_PLAN: Final = "state/test_fix_plans/feat_x_task_round_1.md"
_PLAN_FINDING: Final = "state/test_fix_plans/feat_x_task_round_1/finding_1.md"
_PLAN_REVIEW: Final = "state/test_fix_plan_reviews/feat_x_task_round_1/review_0.md"
_PLAN_UNIT: Final = "the test fix plan of gate round 1"


def test_the_skeptic_reviews_record_leaves_no_unit_open_in_the_gates(run: _Run) -> None:
    run.turn_to(_SKEPTIC_GRAPH, SKEPTIC_REVIEW_ROW)
    files = run.files()
    files.hand_out("the skeptic review")
    files.save()
    run.write("a.txt", "changed\n")
    assert run.files().unit == "the skeptic review"

    run.turn_to_gates()
    gates = run.files()
    assert gates.unit is None
    assert gates.to_undo() == _NOTHING
    assert gates.users_under(("a.txt",)) == ("a.txt",)


def test_a_gates_walk_no_record_matches_opens_the_unit_its_node_names(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.files().save()
    run.turn_to_gates()
    run.walk("resolve", "run", "failed", node="write")
    run.write(_PLAN, _review_text(" ", " "))
    plan = run.files()
    assert plan.unit == _PLAN_UNIT
    assert plan.to_undo() == UndoFiles((_PLAN,), ())

    run.commit(_PLAN)
    run.walk("resolve", "fix", "next", node="implement")
    run.write("b.txt", "agent\n")
    fix = run.files()
    assert fix.unit == "Finding 2 of gate round 1"
    assert fix.to_undo() == UndoFiles(("b.txt",), ())


def test_an_undo_within_the_plans_paths_leaves_a_source_file_alone(run: _Run) -> None:
    beside = "state/test_fix_plans/feat_x_task_round_1.md.bak"
    run.write("a.txt", "mine\n")
    run.write(_PLAN_FINDING, "mine\n")
    run.turn_to_gates()
    files = run.files()
    run.walk("resolve", "run", "failed", node="write")
    files.hand_out(_PLAN_UNIT)
    files.save()
    run.write("a.txt", "mine, changed while the writer was out\n")
    run.write("b.txt", "mine, changed while the writer was out\n")
    run.write(beside, "mine\n")
    run.write(_PLAN, _review_text(" ", " "))
    run.write(_PLAN_FINDING, "both\n")
    run.write(_PLAN_REVIEW, "reviewed\n")
    killed = run.files()
    assert killed.unit == _PLAN_UNIT
    assert killed.to_undo(within=plan_paths("state", "feat_x", 1)) == UndoFiles(
        (_PLAN_REVIEW, _PLAN), (_PLAN_FINDING,)
    )
    assert killed.to_undo() == UndoFiles(
        ("b.txt", _PLAN_REVIEW, _PLAN, beside), ("a.txt", _PLAN_FINDING)
    )
    assert killed.to_undo(within=()) == _NOTHING


# --- a fix of a user-review round ----------------------------------------------------------------

_FIX_PLAN: Final = "state/user_reviews/feat_x_fix_plan.md"
_FIX_PLAN_2: Final = "state/user_reviews/feat_x_fix_plan_2.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_REVIEW_3: Final = "state/user_reviews/feat_x_review_3.md"
_OPEN_FIX: Final = "state/.flow_walker_state/open_fix/feat_x.json"
_OLD_FIX: Final = "Finding 2 of user-review round 1"
_FIX: Final = "Finding 2 of user-review round 2"
_NEXT_FIX: Final = "Finding 1 of user-review round 2"
# The outcomes that lead from `pick` to each node a fix is open at.
_TO_FIX_NODE: Final = {
    "limit": ("next",),
    "implement": ("next", "within"),
    "review": ("next", "within", "implemented"),
    "advance": ("next", "within", "implemented", "PASS"),
    "commit": ("next", "within", "implemented", "PASS", "last_layer"),
}


def _round(run: _Run, number: int, plan: str) -> None:
    """Turns to round `number`, whose committed fix plan has two open findings."""
    run.write(plan, _review_text(" ", " "))
    run.commit(plan)
    run.turn_to(_FIXES_GRAPH, fix_item_row(number))


def _fix_out(run: _Run, unit: str, number: int) -> None:
    """A call that ends with the implementer of `unit` out."""
    files = run.files(fix_round=number)
    run.walk("pick", *_TO_FIX_NODE["implement"], node="implement")
    files.hand_out(unit)
    files.save()


def _land_the_first_fix(run: _Run) -> None:
    run.write(_FIX_PLAN_2, _review_text("x", " "))
    run.commit(_FIX_PLAN_2)


@pytest.mark.parametrize("node", list(_TO_FIX_NODE))
def test_another_route_inside_a_fix_opens_the_first_one_open_at_head(run: _Run, node: str) -> None:
    _round(run, 2, _FIX_PLAN_2)
    run.write("a.txt", "mine\n")
    run.write("b.txt", "mine\n")
    run.files(fix_round=2).save()
    run.walk("pick", *_TO_FIX_NODE[node], node=node)
    run.write("b.txt", "both\n")
    run.write("c.txt", "agent\n")
    files = run.files(fix_round=2)
    assert files.unit == _FIX
    assert files.to_undo() == UndoFiles(("c.txt",), ("b.txt",))


@pytest.mark.parametrize("node", ["pick", *_TO_FIX_NODE])
def test_a_recorded_fix_holds_at_each_of_its_nodes(run: _Run, node: str) -> None:
    _round(run, 2, _FIX_PLAN_2)
    run.write("a.txt", "mine\n")
    files = run.files(fix_round=2)
    run.walk("pick", *_TO_FIX_NODE.get(node, ()), node=node)
    files.hand_out(_FIX)
    run.write("b.txt", "agent\n")
    files.returned()
    files.save()
    assert run.record().unit == _FIX
    run.write("c.txt", "mine, after the return\n")
    again = run.files(fix_round=2)
    assert again.unit == _FIX
    assert again.to_undo() == UndoFiles(("b.txt",), ())
    assert again.for_commit(_FIX_PLAN_2) == CommitFiles(("b.txt",), (), False)


def test_a_call_killed_at_a_fixs_pick_keeps_the_interrupted_fix(run: _Run) -> None:
    _round(run, 2, _FIX_PLAN_2)
    run.write("a.txt", "mine\n")
    _fix_out(run, _FIX, 2)
    run.write("b.txt", "agent\n")
    run.walk("pick", node="pick")
    files = run.files(fix_round=2)
    assert files.unit == _FIX
    assert files.to_undo() == UndoFiles(("b.txt",), ())


@pytest.mark.parametrize("started", [None, _FIX, _NEXT_FIX])
def test_after_the_recorded_fix_landed_only_a_started_one_is_open_at_pick(
    run: _Run, started: str | None
) -> None:
    _round(run, 2, _FIX_PLAN_2)
    _fix_out(run, _FIX, 2)
    _land_the_first_fix(run)
    if started is not None:
        OpenFixStore(run.root, "state", "feat_x").write(started)
    run.walk("pick", node="pick")
    run.write("a.txt", "changed\n")
    files = run.files(fix_round=2)
    is_open = started == _NEXT_FIX
    assert files.unit == (_NEXT_FIX if is_open else None)
    assert files.to_undo() == (UndoFiles(("a.txt",), ()) if is_open else _NOTHING)


@pytest.mark.parametrize(
    ("open_fix", "landed", "unit"),
    [
        (None, False, None),
        (f'{{"version": 1, "unit": "{_FIX}"}}', False, _FIX),
        (f'{{"version": 1, "unit": "{_FIX}"}}', True, None),
        (f'{{"version": 1, "unit": "{_OLD_FIX}"}}', False, None),
        ("not json", False, _FIX),
        ("not json", True, _NEXT_FIX),
    ],
    ids=["absent", "present", "landed", "older_round", "unreadable", "unreadable_after_one"],
)
def test_at_pick_with_no_record_the_open_fix_record_names_the_fix(
    run: _Run, open_fix: str | None, landed: bool, unit: str | None
) -> None:
    _round(run, 2, _FIX_PLAN_2)
    if landed:
        _land_the_first_fix(run)
    if open_fix is not None:
        run.write(_OPEN_FIX, open_fix)
    run.walk("pick", node="pick")
    run.write("a.txt", "changed\n")
    files = run.files(fix_round=2)
    assert files.unit == unit
    assert files.to_undo() == (_NOTHING if unit is None else UndoFiles(("a.txt",), ()))


def test_with_every_fix_landed_none_is_open_at_pick(run: _Run) -> None:
    _round(run, 2, _FIX_PLAN_2)
    run.write(_FIX_PLAN_2, _review_text("x", "x"))
    run.commit(_FIX_PLAN_2)
    run.write(_OPEN_FIX, "not json")
    run.walk("pick", node="pick")
    assert run.files(fix_round=2).unit is None


@pytest.mark.parametrize("resumes", [True, False], ids=["returned", "session_ended"])
def test_a_rounds_inputs_edited_while_an_implementer_is_out_are_the_users(
    run: _Run, resumes: bool
) -> None:
    run.write(_REVIEW, "- a finding\n")
    run.write(_REVIEW_2, "- another finding\n")
    run.commit(_REVIEW, _REVIEW_2)
    _round(run, 2, _FIX_PLAN_2)
    run.write(_REVIEW_2, "- mine before\n")
    _fix_out(run, _FIX, 2)
    run.write(_PROMPT, "build more\n")
    (run.root / _REVIEW).unlink()
    run.write(_REVIEW_2, "- mine before and after\n")
    run.write(_REVIEW_3, "- a new round\n")
    run.write("a.txt", "agent\n")
    files = run.files(resumes=resumes, fix_round=2)
    if resumes:
        files.returned()
    assert files.unit == _FIX
    assert files.to_undo() == UndoFiles(("a.txt",), ())
    assert files.for_commit(_FIX_PLAN_2) == CommitFiles(("a.txt",), (), False)
    assert files.leave_out_file() == _LEAVE_OUT
    left_out = f"{_PROMPT}\0{_REVIEW}\0{_REVIEW_2}\0{_REVIEW_3}\0"
    assert (run.root / _LEAVE_OUT).read_bytes() == left_out.encode()


def test_without_a_fix_round_a_review_file_is_judged_as_any_other(run: _Run) -> None:
    run.handed_out()
    run.write(_REVIEW, "- a finding\n")
    files = run.files(resumes=True)
    files.returned()
    assert files.to_undo() == UndoFiles((_REVIEW,), ())


@pytest.mark.parametrize("walk_is_saved", [True, False])
def test_an_older_rounds_fix_is_not_open_in_a_later_one(run: _Run, walk_is_saved: bool) -> None:
    _round(run, 1, _FIX_PLAN)
    run.write("a.txt", "mine\n")
    _fix_out(run, _OLD_FIX, 1)
    run.write("b.txt", "round 1's agent\n")
    assert run.files(fix_round=1).to_undo() == UndoFiles(("b.txt",), ())

    _round(run, 2, _FIX_PLAN_2)
    if not walk_is_saved:
        (run.root / "state/.flow_walker_state/user_review_fixes/feat_x.json").unlink()
    files = run.files(fix_round=2)
    assert files.unit is None
    assert files.to_undo() == _NOTHING
    assert files.for_commit(_FIX_PLAN_2) == CommitFiles((), (), False)
    assert files.leave_out_file() == _LEAVE_OUT
    assert (run.root / _LEAVE_OUT).read_bytes() == b"a.txt\0b.txt\0"


def test_round_twelves_fix_is_not_round_twos(run: _Run) -> None:
    _round(run, 2, _FIX_PLAN_2)
    _fix_out(run, "Finding 2 of user-review round 12", 2)
    assert run.files(fix_round=2).unit is None


def test_an_older_rounds_record_still_names_the_users_files(run: _Run) -> None:
    _round(run, 1, _FIX_PLAN)
    run.write("a.txt", "mine\n")
    _fix_out(run, _OLD_FIX, 1)

    _round(run, 2, _FIX_PLAN_2)
    run.walk("pick", *_TO_FIX_NODE["review"], node="review")
    run.write("b.txt", "round 2's agent\n")
    files = run.files(fix_round=2)
    assert files.unit == _FIX
    assert files.to_undo() == UndoFiles(("b.txt",), ())


@pytest.mark.parametrize("text", ["both\n", "agent\n"], ids=["edited", "edit_taken_out"])
def test_a_shared_file_of_a_fix_done_again_stays_shared_past_the_next_return(
    run: _Run, text: str
) -> None:
    _round(run, 2, _FIX_PLAN_2)
    _fix_out(run, _FIX, 2)
    run.write("review.md", "agent\n")
    files = run.files(resumes=True, fix_round=2)
    files.returned()
    run.write("review.md", "both\n")
    files.restarted((), ("review.md",))
    files.hand_out(_FIX)
    run.write("review.md", text)
    files.returned()
    assert files.for_commit(_FIX_PLAN_2) == CommitFiles((), ("review.md",), False)
    files.ask(("review.md",))
    assert files.for_commit(_FIX_PLAN_2) == CommitFiles(("review.md",), (), False)


# --- the gates of a user-review round ------------------------------------------------------------

_ROUND_PLAN: Final = "state/test_fix_plans/feat_x_review_2_round_1.md"
_ROUND_PLAN_UNIT: Final = "the test fix plan of gate round 1 of user-review round 2"
_ROUND_FIX: Final = "Finding 2 of gate round 1 of user-review round 2"
_ROUND_REVIEW: Final = "state/test_fix_point_reviews/feat_x_review_2_round_1/item_1/review_0.md"
# The outcomes that lead from `resolve` to each node an agent of a fix is out at.
_TO_ROUND_FIX: Final = {
    "implement": ("fix", "next", "within"),
    "review": ("fix", "next", "within", "implemented"),
}


def _round_gates(run: _Run) -> None:
    """Turns to the gates of round 2, whose committed test fix plan has two open findings."""
    run.write(_REVIEW, "- a finding\n")
    run.write(_REVIEW_2, "- another finding\n")
    run.write(_ROUND_PLAN, _review_text(" ", " "))
    run.commit(_REVIEW, _REVIEW_2, _ROUND_PLAN)
    run.turn_to_round_gates(2)


@pytest.mark.parametrize("resumes", [True, False], ids=["returned", "session_ended"])
@pytest.mark.parametrize("node", list(_TO_ROUND_FIX))
def test_in_a_rounds_gates_its_inputs_are_the_users_and_the_agents_files_the_runs(
    run: _Run, node: str, resumes: bool
) -> None:
    _round_gates(run)
    run.write("a.txt", "mine\n")
    files = run.gate_files(2)
    run.walk("resolve", *_TO_ROUND_FIX[node], node=node)
    files.hand_out(_ROUND_FIX)
    files.save()
    run.write(_PROMPT, "build more\n")
    run.write(_REVIEW_2, "- mine\n")
    run.write(_REVIEW_3, "- a new round\n")
    run.write("b.txt", "agent\n")
    run.write(_ROUND_REVIEW, "reviewed\n")
    files = run.gate_files(2, resumes=resumes)
    if resumes:
        files.returned()
    assert files.unit == _ROUND_FIX
    assert files.to_undo() == UndoFiles(("b.txt", _ROUND_REVIEW), ())
    assert files.for_commit(_ROUND_PLAN) == CommitFiles(("b.txt", _ROUND_REVIEW), (), False)
    assert files.leave_out_file() == _LEAVE_OUT
    left_out = f"a.txt\0{_PROMPT}\0{_REVIEW_2}\0{_REVIEW_3}\0"
    assert (run.root / _LEAVE_OUT).read_bytes() == left_out.encode()


def test_a_call_killed_at_the_start_of_a_rounds_gates_keeps_the_interrupted_plan(
    run: _Run,
) -> None:
    run.turn_to_round_gates(2)
    files = run.gate_files(2)
    run.walk("resolve", "run", "failed", node="write")
    files.hand_out(_ROUND_PLAN_UNIT)
    files.save()
    run.write(_ROUND_PLAN, _review_text(" ", " "))
    run.walk("resolve", node="resolve")
    killed = run.gate_files(2)
    assert killed.unit == _ROUND_PLAN_UNIT
    assert killed.to_undo() == UndoFiles((_ROUND_PLAN,), ())


@pytest.mark.parametrize("walk", ["held", "gone", "restarted"])
@pytest.mark.parametrize(
    "unit",
    [
        "Finding 2 of gate round 1",
        "Finding 2 of gate round 1 of user-review round 1",
        "the test fix plan of gate round 1 of user-review round 1",
        "Finding 2 of user-review round 2",
    ],
)
def test_a_unit_not_the_rounds_is_not_open_in_its_gates(run: _Run, unit: str, walk: str) -> None:
    _round_gates(run)
    files = run.gate_files(2)
    run.walk("resolve", *_TO_ROUND_FIX["implement"], node="implement")
    files.hand_out(unit)
    files.save()
    run.write("b.txt", "another unit's agent\n")
    if walk == "gone":
        (run.root / "state/.flow_walker_state/user_review_run_gates/feat_x.json").unlink()
    if walk == "restarted":
        run.walk("resolve", node="resolve")
    files = run.gate_files(2)
    assert files.unit is None
    assert files.to_undo() == _NOTHING
    assert files.users_under(("b.txt",)) == ("b.txt",)


@pytest.mark.parametrize(
    ("graph", "unit"),
    [
        (_GATES_GRAPH, "Finding 2 of gate round 1"),
        (_ROUND_GATES_GRAPH, "Finding 2 of gate round 1 of user-review round 1"),
        (_FIXES_GRAPH, "Finding 2 of user-review round 2"),
    ],
    ids=["task_run", "older_round", "review_fixes"],
)
def test_a_record_of_a_unit_not_the_rounds_still_names_the_users_files(
    run: _Run, graph: Path, unit: str
) -> None:
    run.write("a.txt", "mine\n")
    run.turn_to(graph, TASK_ROW)
    files = run.files()
    files.hand_out(unit)
    files.save()

    _round_gates(run)
    run.walk("resolve", *_TO_ROUND_FIX["review"], node="review")
    run.write("b.txt", "round 2's agent\n")
    files = run.gate_files(2)
    assert files.unit == _ROUND_FIX
    assert files.to_undo() == UndoFiles(("b.txt",), ())
