"""The rule this file exists to enforce: branch `b`'s docs progress is kept in its own file,
`<stateDir>/.flow_walker_state/docs_progress/<quote(b, safe="")>.json`, with a `version`; every
field reads back as written; a missing file and one that does not decode are both `None`; `write`
and `clear` wait for `RefusalStore`'s lock; and nothing is written outside `docs_progress/` but that
lock's own file. A record describes a target only when the survey, the slug and the path all match,
and a document's digest is the SHA-256 of its bytes, `None` for a path that is no regular file. A
document fits a record past `open` when it is there and, at `failed`, was not taken back to `HEAD`,
at any other step has the record's digest.

Every file, and the git repository `document_fits` reads, is planted under `tmp_path`; every
expected value is a literal written from the rules.

Deliberately not covered: an `OSError` other than a missing file, which propagates.
"""

import json
import os
import threading
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    OPEN_STEP,
    PASSED_STEP,
    REFUSED_STEP,
    UNREVIEWED_STEP,
    WRITTEN_STEP,
    DocsProgressStore,
    TargetProgress,
    describes,
    docs_progress_path,
    document_digest,
    document_fits,
)
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.records.docs_targets import DocsTarget
from round_fixtures import commit, init_repo

_WALK: Final = "state/.flow_walker_state"
_FILE: Final = f"{_WALK}/docs_progress/feat%2Fx.json"
_LOCK_FILE: Final = f"{_WALK}/round_refusals/feat%2Fx.json.lock"
_HELD_SECONDS: Final = 0.5
_BOUNDED_WAIT_SECONDS: Final = 30.0

_FULL: Final = TargetProgress(
    surveyed="abc123",
    slug="walk-store",
    path="docs/walk-store.md",
    step="failed",
    fixes=2,
    rewrites=1,
    digest="d1",
    review_path="state/docs_reviews/walk-store/review_2.md",
    summary="two claims have no source — 'α'",
    cause="the session ended early",
    missed=("run-driver", "ledger"),
    reports=("first report", "second \ud83d report"),
    gaps=("no export", "no import — 'β'"),
    agent_out=True,
)
_BARE: Final = TargetProgress(
    surveyed="abc123",
    slug="walk-store",
    path="docs/walk-store.md",
    step="open",
    fixes=0,
    rewrites=0,
    digest=None,
    review_path=None,
    summary=None,
    cause=None,
    missed=(),
    reports=(),
)
_DOCUMENT: Final[dict[str, object]] = {
    "version": 3,
    "surveyed": "abc123",
    "slug": "walk-store",
    "path": "docs/walk-store.md",
    "step": "open",
    "fixes": 0,
    "rewrites": 0,
    "digest": None,
    "review_path": None,
    "summary": None,
    "cause": None,
    "missed": [],
    "reports": [],
    "gaps": [],
    "agent_out": False,
}


def _store(tmp_path: Path, branch: str = "feat/x") -> DocsProgressStore:
    return DocsProgressStore(tmp_path, "state", branch)


def _plant(tmp_path: Path, text: str) -> None:
    path = tmp_path / _FILE
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")


def _files(tmp_path: Path) -> set[str]:
    return {path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*") if path.is_file()}


def test_a_slash_is_encoded_under_the_docs_progress_directory(tmp_path: Path) -> None:
    assert docs_progress_path(tmp_path, "state", "feat/x") == tmp_path / _FILE


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        docs_progress_path(tmp_path, "state", "")
    assert str(raised.value) == "a walk's branch is empty"


def test_the_steps_are_the_stated_words() -> None:
    steps = (OPEN_STEP, WRITTEN_STEP, FAILED_STEP, PASSED_STEP, REFUSED_STEP, UNREVIEWED_STEP)
    assert steps == ("open", "written", "failed", "passed", "refused", "unreviewed")


@pytest.mark.parametrize("progress", [_FULL, _BARE], ids=["full", "bare"])
def test_every_field_reads_back(tmp_path: Path, progress: TargetProgress) -> None:
    _store(tmp_path).write(progress)
    assert _store(tmp_path).read() == progress


@pytest.mark.parametrize("step", ["open", "written", "failed", "passed", "refused", "unreviewed"])
def test_every_step_reads_back(tmp_path: Path, step: str) -> None:
    _store(tmp_path).write(replace(_BARE, step=step))
    assert _store(tmp_path).read() == replace(_BARE, step=step)


def test_the_written_document_has_the_stated_shape(tmp_path: Path) -> None:
    _store(tmp_path).write(_BARE)
    assert json.loads((tmp_path / _FILE).read_text(encoding="utf-8")) == _DOCUMENT


def test_a_write_replaces_the_whole_record(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(_FULL)
    store.write(_BARE)
    assert store.read() == _BARE


def test_a_missing_file_is_none(tmp_path: Path) -> None:
    assert _store(tmp_path).read() is None


def test_the_planted_document_decodes(tmp_path: Path) -> None:
    _plant(tmp_path, json.dumps(_DOCUMENT))
    assert _store(tmp_path).read() == _BARE


def test_a_truncated_file_is_none(tmp_path: Path) -> None:
    _plant(tmp_path, json.dumps(_DOCUMENT)[:-1])
    assert _store(tmp_path).read() is None


def test_a_file_that_is_not_utf_8_is_none(tmp_path: Path) -> None:
    _plant(tmp_path, "")
    (tmp_path / _FILE).write_bytes(b"\xff\xfe")
    assert _store(tmp_path).read() is None


def test_a_document_that_is_not_an_object_is_none(tmp_path: Path) -> None:
    _plant(tmp_path, "[]")
    assert _store(tmp_path).read() is None


@pytest.mark.parametrize("key", list(_DOCUMENT))
def test_a_document_without_one_of_its_keys_is_none(tmp_path: Path, key: str) -> None:
    _plant(tmp_path, json.dumps({k: v for k, v in _DOCUMENT.items() if k != key}))
    assert _store(tmp_path).read() is None


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("version", 2),
        ("version", 4),
        ("version", "3"),
        ("version", True),
        ("extra", 0),
        ("surveyed", None),
        ("slug", 1),
        ("path", None),
        ("step", "done"),
        ("step", None),
        ("fixes", "0"),
        ("fixes", True),
        ("fixes", -1),
        ("rewrites", "0"),
        ("rewrites", True),
        ("rewrites", -1),
        ("digest", 1),
        ("review_path", []),
        ("summary", 1),
        ("cause", {}),
        ("missed", "run-driver"),
        ("missed", [1]),
        ("reports", None),
        ("reports", ["a", None]),
        ("gaps", "no export"),
        ("gaps", [1]),
        ("agent_out", 0),
        ("agent_out", "true"),
        ("agent_out", None),
    ],
)
def test_a_wrong_version_or_type_is_none(tmp_path: Path, key: str, value: object) -> None:
    _plant(tmp_path, json.dumps({**_DOCUMENT, key: value}))
    assert _store(tmp_path).read() is None


@pytest.mark.parametrize(("version", "absent"), [(1, {"gaps", "agent_out"}), (2, {"agent_out"})])
def test_a_file_of_an_earlier_version_is_none(
    tmp_path: Path, version: int, absent: set[str]
) -> None:
    earlier = {key: value for key, value in _DOCUMENT.items() if key not in absent}
    _plant(tmp_path, json.dumps({**earlier, "version": version}))
    assert _store(tmp_path).read() is None


def test_another_branchs_record_is_never_read_or_cleared(tmp_path: Path) -> None:
    _store(tmp_path, "feat/y").write(_FULL)
    assert _store(tmp_path).read() is None
    _store(tmp_path).clear()
    assert _store(tmp_path, "feat/y").read() == _FULL


def test_clear_removes_the_record_and_a_second_clear_is_harmless(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(_FULL)
    store.clear()
    assert not (tmp_path / _FILE).exists()
    store.clear()
    assert store.read() is None


@pytest.mark.parametrize(
    ("change", "after"),
    [
        (lambda store: store.write(_FULL), _FULL),
        (lambda store: store.clear(), None),
    ],
    ids=["write", "clear"],
)
def test_a_change_waits_for_the_refusal_lock(
    tmp_path: Path,
    change: Callable[[DocsProgressStore], None],
    after: TargetProgress | None,
) -> None:
    store = _store(tmp_path)
    store.write(_BARE)
    changed = threading.Event()

    def run() -> None:
        change(store)
        changed.set()

    thread = threading.Thread(target=run, daemon=True)
    with RefusalStore(tmp_path, "state", "feat/x").lock():
        thread.start()
        assert not changed.wait(_HELD_SECONDS)
        assert store.read() == _BARE
    assert changed.wait(_BOUNDED_WAIT_SECONDS)
    assert store.read() == after


def test_nothing_is_written_outside_the_directory_but_the_lock(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(_FULL)
    store.write(_BARE)
    store.read()
    assert _files(tmp_path) == {_FILE, _LOCK_FILE}
    store.clear()
    assert _files(tmp_path) == {_LOCK_FILE}


def _target(slug: str = "walk-store", path: str = "docs/walk-store.md") -> DocsTarget:
    return DocsTarget(
        mark=" ", slug=slug, action="new", path=path, reason="why", hints="", cause=""
    )


def test_a_record_describes_only_its_own_target_of_its_own_survey() -> None:
    assert describes(_FULL, surveyed="abc123", target=_target())
    assert not describes(_FULL, surveyed="def456", target=_target())
    assert not describes(_FULL, surveyed="abc123", target=_target(slug="ledger"))
    assert not describes(_FULL, surveyed="abc123", target=_target(path="docs/other.md"))


def test_the_digest_is_the_sha_256_of_the_bytes(tmp_path: Path) -> None:
    document = tmp_path / "a.md"
    document.write_bytes(b"abc")
    assert document_digest(document) == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_a_path_that_is_not_a_regular_file_has_no_digest(tmp_path: Path) -> None:
    assert document_digest(tmp_path / "absent.md") is None
    assert document_digest(tmp_path) is None


@pytest.mark.parametrize("step", ["written", "failed", "passed", "refused", "unreviewed"])
@pytest.mark.parametrize(
    ("on_disk", "fitting"),
    [
        pytest.param(
            b"abc", {"written", "failed", "passed", "refused", "unreviewed"}, id="unchanged"
        ),
        pytest.param(b"half a revision", {"failed"}, id="changed"),
        pytest.param(None, set(), id="missing"),
        pytest.param(b"committed", set(), id="taken-back"),
    ],
)
def test_a_document_fits_its_record_by_step(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    step: str,
    on_disk: bytes | None,
    fitting: set[str],
) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    document = tmp_path / "docs" / "walk-store.md"
    document.parent.mkdir()
    document.write_bytes(b"committed")
    init_repo(tmp_path)
    commit(tmp_path, [document], "plant the document")
    if on_disk is None:
        document.unlink()
    else:
        document.write_bytes(on_disk)
    # The SHA-256 of `abc`.
    digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    record = replace(_BARE, step=step, digest=digest)
    assert document_fits(tmp_path, record) is (step in fitting)
