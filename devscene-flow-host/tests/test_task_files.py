"""The rule this file exists to enforce: in a task run typed in a terminal, every uncommitted file
is the user's unless the task's implementer changed it, a file both changed is shared, and the
answer survives the end of a call:
- the record at `state/.flow_walker_state/task_files/feat_x.json` holds while its stamp is the saved
  walk's or no walk is saved; a session that ended while its agent was out leaves every file but the
  user's own to the run;
- a saved walk with no matching record, also one with the same bytes written again, is another
  route: a task is open only at `implement`, `advance` and `commit`, and only when `HEAD`'s story
  index keeps an open entry;
- a typed call wrote the saved walk last only while the record's stamp is that walk's;
- with no task open every file is the user's, and a save names them all;
- a shared file the user was asked about is never undone and goes into the commit; the story index
  is shared where it would be the user's; the task prompt is always the user's; the run's own
  records are not judged;
- the leave-out list holds the user's paths of the last `for_commit`, NUL-separated.

Every repository is planted under `tmp_path`, with the machine's `git` configuration shut out. The
graph is the shipped `task_implementation.graph.json`, read-only, and every saved walk is made by
the real `Walker`. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- Two calls at once: the caller's call lock keeps them apart.
- The three edits the module's docstring lists as not to be told apart, beyond the cases that show
  whom each counts for.
"""

import hashlib
import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import Walker, load_graph_file

from devscene_flow_host.host.task_files import (
    CommitFiles,
    TaskFiles,
    TaskFilesRecord,
    TaskFilesStore,
    UndoFiles,
    moved_the_walk_last,
    task_files_path,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git, init_repo

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_implementation.graph.json"
)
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
        self.walker: Walker = open_walker(self.root, "feat_x", load_graph_file(_GRAPH))

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.root, [self.root / rel for rel in rels], "chore: Plant")

    def files(self, *, resumes: bool = False) -> TaskFiles:
        return TaskFiles(self.root, "state", "feat_x", self.walker, resumes=resumes)

    def walk_to(self, node: str) -> None:
        self.walker.start("pick")
        for outcome in _TO_NODE[node]:
            self.walker.next(outcome)
        saved = self.walker.store.read()
        assert saved is not None
        assert saved.node == node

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
    assert run.record() == TaskFilesRecord(None, {"a.txt": _file("mine\n")}, {}, (), None)


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        "[]",
        '{"version": 1}',
        '{"version": true, "unit": null, "users": {}, "runs": {}, "asked": [], "walk": null}',
        '{"version": 2, "unit": null, "users": {}, "runs": {}, "asked": [], "walk": null}',
        '{"version": 1, "unit": 1, "users": {}, "runs": {}, "asked": [], "walk": null}',
        '{"version": 1, "unit": null, "users": [], "runs": {}, "asked": [], "walk": null}',
        '{"version": 1, "unit": null, "users": {"a": 1}, "runs": {}, "asked": [], "walk": null}',
        '{"version": 1, "unit": null, "users": {}, "runs": [], "asked": [], "walk": null}',
        '{"version": 1, "unit": null, "users": {}, "runs": {}, "asked": {}, "walk": null}',
        '{"version": 1, "unit": null, "users": {}, "runs": {}, "asked": [1], "walk": null}',
        '{"version": 1, "unit": null, "users": {}, "runs": {}, "asked": [], "walk": 1}',
    ],
)
def test_a_record_that_does_not_decode_is_none(run: _Run, text: str) -> None:
    store = TaskFilesStore(run.root, "state", "feat_x")
    assert store.read() is None
    run.write(_RECORD, text)
    assert store.read() is None


def test_a_typed_call_moved_the_walk_last_until_another_route_writes_it(run: _Run) -> None:
    def moved_last() -> bool:
        return moved_the_walk_last(run.root, "state", "feat_x", "task_implementation")

    run.files().save()
    assert not moved_last()
    run.walk_to("commit")
    assert not moved_last()
    run.files().save()
    assert moved_last()
    run.touch_walk()
    assert not moved_last()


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
