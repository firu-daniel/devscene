"""The rule this file exists to enforce: `host/run_files.py` tells the user's uncommitted files from
the run's by the `RunFiles` it is given alone: its flow's saved walk, its directory's record, its
kinds' paths and its nodes' paths.

Each case plants a git repository under `tmp_path`, and the test itself plays the agents and the
user, over two kinds and two nodes no graph of the harness has. The saved walk is planted as plain
text, since only its digest counts. Every expected value is a literal written from the rules.

Deliberately not covered:
- Deleted files, links, files stored as `HEAD` holds them and a record that does not decode:
  `test_planning_files.py` pins them over the same functions.
- An edit that cannot be told from the run's own: `host/run_files.py` lists them.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.run_files import (
    RunFiles,
    RunFilesRecord,
    RunFilesStore,
    RunStart,
    read_start,
    run_files_path,
    users_files,
    users_files_refusal,
    users_files_under,
    vouch,
)
from round_fixtures import commit, init_repo

_INDEX: Final = "state/drafts/index.md"
_PART: Final = "state/drafts/parts/one.md"
_CHECK: Final = "state/checks/check_0.md"
# Written by the `writer` node and staged by no kind.
_LOG: Final = "state/log.md"
_WALK: Final = "state/.flow_walker_state/some_flow/feat_x.json"
_FILES: Final = RunFiles(
    flow="some_flow",
    directory="some_files",
    commit_paths={"draft": (_INDEX, "state/drafts/parts"), "final": ("state/checks",)},
    node_paths={
        "writer": (_INDEX, "state/drafts/parts", _LOG),
        "checker": ("state/checks",),
    },
)
_OTHER_DIRECTORY: Final = RunFiles(
    flow="some_flow",
    directory="other_files",
    commit_paths=_FILES.commit_paths,
    node_paths=_FILES.node_paths,
)
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Run:
    def __init__(self, root: Path) -> None:
        self.root = root
        init_repo(root)
        self.write("README.md", "read me\n")
        commit(root, [root / "README.md"], "chore: Plant")

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def start(self, files: RunFiles = _FILES) -> RunStart:
        return read_start(files, self.root, "state", "feat_x")

    def users(self, start: RunStart, kind: str, taken: tuple[str, ...] = ()) -> tuple[str, ...]:
        return users_files(_FILES, self.root, "state", "feat_x", start, kind=kind, taken=taken)

    def under(self, start: RunStart, *paths: str, taken: tuple[str, ...] = ()) -> tuple[str, ...]:
        return users_files_under(
            _FILES, self.root, "state", "feat_x", start, paths=paths, taken=taken
        )

    def vouch(
        self, start: RunStart, out: tuple[str, ...] = (), taken: tuple[str, ...] = ()
    ) -> None:
        vouch(_FILES, self.root, "state", "feat_x", start, out=out, taken=taken)

    def record(self) -> RunFilesRecord:
        record = RunFilesStore(_FILES, self.root, "state", "feat_x").read()
        assert record is not None
        return record

    def handed_out(self, *out: str) -> None:
        start = self.start()
        self.write(_WALK, "walk 1")
        self.vouch(start, out)


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path / "copy")


# --- the three situations -----------------------------------------------------------------------


def test_with_neither_a_record_nor_a_walk_every_file_is_the_users(run: _Run) -> None:
    run.write(_INDEX, "mine\n")
    start = run.start()
    assert start == RunStart("unknown", None)
    assert run.users(start, "draft", taken=("writer",)) == (_INDEX,)


def test_a_record_of_the_saved_walk_is_recorded(run: _Run) -> None:
    run.handed_out("writer")
    assert run.start() == RunStart("recorded", run.record())


def test_a_walk_moved_with_no_record_of_it_is_another_routes(run: _Run) -> None:
    run.write(_INDEX, "mine\n")
    run.handed_out()
    run.write(_WALK, "walk 2, a headless run's")
    run.write(_PART, "the headless run's\n")
    start = run.start()
    assert start.situation == "other_route"
    assert run.users(start, "draft") == (_INDEX,)


def test_only_the_walk_of_the_files_own_flow_counts(run: _Run) -> None:
    run.write("state/.flow_walker_state/another_flow/feat_x.json", "walk 1")
    assert run.start() == RunStart("unknown", None)


# --- the judgement ------------------------------------------------------------------------------


def test_a_recorded_digest_is_the_runs_until_the_file_changes(run: _Run) -> None:
    run.handed_out("writer")
    run.write(_INDEX, "abc")
    run.vouch(run.start(), ("checker",), ("writer",))
    assert run.record() == RunFilesRecord(
        files={_INDEX: _ABC_SHA}, users=(), out=("checker",), walk=run.record().walk
    )
    start = run.start()
    assert run.users(start, "draft") == ()
    run.write(_INDEX, "abcd")
    assert run.users(start, "draft") == (_INDEX,)


def test_a_file_is_the_runs_while_the_node_that_writes_it_is_out_or_taken(run: _Run) -> None:
    run.handed_out("writer")
    run.write(_PART, "new\n")
    run.write(_CHECK, "new\n")
    start = run.start()
    assert run.users(start, "draft") == ()
    assert run.users(start, "final") == (_CHECK,)
    assert run.users(start, "final", taken=("checker",)) == ()


def test_a_kind_names_only_the_files_under_its_paths(run: _Run) -> None:
    for rel in (_INDEX, _CHECK, _LOG):
        run.write(rel, "mine\n")
    start = run.start()
    assert run.users(start, "draft") == (_INDEX,)
    assert run.users(start, "final") == (_CHECK,)


def test_a_path_no_kind_holds_is_judged_by_the_same_rule(run: _Run) -> None:
    run.write(_LOG, "new\n")
    assert run.under(run.start(), _LOG) == (_LOG,)
    run.handed_out("writer")
    assert run.under(run.start(), _LOG) == ()
    run.vouch(run.start(), ("checker",), ("writer",))
    assert dict(run.record().files) == {}
    start = run.start()
    assert run.under(start, _LOG) == (_LOG,)
    assert run.under(start, _LOG, taken=("writer",)) == ()
    run.write(_WALK, "walk 2, a headless run's")
    assert run.under(run.start(), _LOG) == ()


def test_only_the_given_paths_are_judged(run: _Run) -> None:
    for rel in (_INDEX, _PART, _LOG):
        run.write(rel, "mine\n")
    assert run.under(run.start(), "state/drafts/parts") == (_PART,)
    assert run.under(run.start()) == ()


# --- the record ---------------------------------------------------------------------------------


def test_a_record_of_one_directory_is_never_read_through_another(run: _Run) -> None:
    run.vouch(run.start(), ("writer",))
    written = run.root / "state/.flow_walker_state/some_files/feat_x.json"
    assert json.loads(written.read_text(encoding="utf-8")) == {
        "version": 1,
        "files": {},
        "users": [],
        "out": ["writer"],
        "walk": None,
    }
    assert run.start().situation == "recorded"
    assert run.start(_OTHER_DIRECTORY) == RunStart("unknown", None)
    assert run_files_path(_OTHER_DIRECTORY, run.root, "state", "feat/x") == (
        run.root / "state" / ".flow_walker_state" / "other_files" / "feat%2Fx.json"
    )


# --- the refusal --------------------------------------------------------------------------------


def _refusal(files: tuple[str, ...] | Exception) -> str | None:
    def ask() -> tuple[str, ...]:
        if isinstance(files, Exception):
            raise files
        return files

    return asyncio.run(
        users_files_refusal(
            ask,
            unchecked_cause="not checked: {cause}",
            take_out_paths=lambda text: text.replace("/machine/copy", "<repo>"),
        )
    )


def test_the_refusal_names_the_users_files() -> None:
    assert _refusal(()) is None
    assert _refusal((_INDEX, _PART)) == (
        "you have uncommitted changes in files this run would commit: "
        "state/drafts/index.md, state/drafts/parts/one.md. "
        "Commit them, then answer. A file that no commit holds yet can be moved away instead."
    )


def test_a_check_that_raises_is_a_refusal_with_the_machine_paths_taken_out() -> None:
    assert _refusal(OSError("no /machine/copy/a.md")) == "not checked: no <repo>/a.md"
    assert _refusal(OSError()) == "not checked: OSError"
