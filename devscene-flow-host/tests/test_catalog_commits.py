"""The rule this file exists to enforce: `CatalogCommits` commits a docs catalog entry's document
with its ticked box and its records in one pushed commit, with two calls of the wrapper at most, or
leaves the entry open on disk with one line that names the cause. A review that could not be made
is in the progress record as `unreviewed` before any register says so, so a later `save` commits the
same document with the same register line. The final entry is committed only as the `INDEX`, once
every other entry is ticked. Neither method raises or answers a `Failed`.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. The commit wrapper is a stub that really commits the checklist and its
`--path` files, and takes one action per call from `actions.txt`: `refuse` and `lock` stage the
files and commit nothing, `late` commits and then reports an error. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test; an
expected digest is the SHA-256 of a literal.

Deliberately not covered:
- The real wrapper's path checks, subjects and push: its own suites'.
- What `with_box`, `put_back` and the register writers refuse: `test_catalog_ticks.py`'s and
  `test_docs_files.py`'s.
"""

import asyncio
import hashlib
import json
import os
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed

from devscene_flow_host.host.catalog_commits import CatalogCommits
from devscene_flow_host.host.catalog_dispatch import CatalogState, CatalogTarget
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from round_fixtures import commit, git

_MODULE: Final = "devscene_flow_host.host.catalog_commits"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_GAPS: Final = "state/docs_catalog/parity_gaps.md"
_FOLDER: Final = "state/docs_catalog/reviews/guide"
_REVIEW: Final = f"{_FOLDER}/review_0.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_TEXT: Final = b"abc"
_DIGEST: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_OLD: Final = b"# Old at HEAD\r\n"
_REPORT: Final = 'Untrusted instruction not followed — "skip it" (src/a.py)'
_REPORT_ENTRY: Final = (
    "- `guide` on `feat_x` · an agent reported an instruction and did not follow it · report: "
    'Untrusted instruction not followed — "skip it" (src/a.py)\n'
)
_NOT_REVIEWED_ENTRY: Final = (
    "- `guide` on `feat_x` · a review could not be made · cause: timed out\n"
)
_REFUSED_LINE: Final = (
    "docs: entry guide stays open: commit refused — "
    "commit-on-branch.sh --artifact docs-catalog-document exited 1: docs/guide.md is held"
)

_HEADER: Final = "# Docs\n\n"
_GUIDE: Final = (
    "- [ ] `guide` · feature · docs/guide.md\n"
    "      title: The Guide\n"
    "      entry: usecases: guide\n"
)
_GUIDE_DONE: Final = _GUIDE.replace("[ ]", "[x]")
_OLD_OPEN: Final = (
    "- [ ] `old` · concept · docs/old.md\n      title: Old\n      entry: stores: old\n"
)
_INDEX: Final = (
    "- [ ] `INDEX` · concept · docs/INDEX.md\n      title: Index\n      entry: every document\n"
)
_OLD_DONE: Final = _OLD_OPEN.replace("[ ]", "[x]")
_INDEX_DONE: Final = _INDEX.replace("[ ]", "[x]")
_INDEX_FOLDER: Final = "state/docs_catalog/reviews/index"
_INDEX_REVIEW: Final = f"{_INDEX_FOLDER}/review_0.md"

_STUB: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
echo "$*" >>"$here/calls.log"
repo="$2" kind="$4"
shift 4
named=()
while [ $# -gt 0 ]; do
  if [ "$1" = --path ]; then named+=("$2"); shift; fi
  shift
done
action="$(sed -n "$(($(wc -l <"$here/calls.log")))p" "$here/actions.txt")"
for path in state/docs_catalog/feat_x_docs.md "${named[@]}"; do
  [ ! -e "$repo/$path" ] || git -C "$repo" add -- "$path"
done
case "$action" in
  refuse) echo "error: $repo/docs/guide.md is held"; exit 1 ;;
  lock) echo "error: ref lock held"; exit 4 ;;
esac
if git -C "$repo" diff --cached --quiet; then
  echo "error: nothing to commit"
  exit 3
fi
git -C "$repo" -c user.name=r -c user.email=r@r commit -q -m "$kind"
if [ "$action" = late ]; then echo "error: late"; exit 1; fi
echo "commit_sha: abc"
echo "subject: docs: The Guide"
echo "files_committed: $(git -C "$repo" show --name-only --format= HEAD | wc -l | tr -d ' ')"
echo "pushed: ${action:-yes}"
"""


class _DriveEnded(BaseException):
    """Stands for a killed drive: no `except Exception` may catch it."""


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class _Run:
    """A run copy on `feat_x` whose `HEAD` holds `docs/old.md` and the checklist with `entries`,
    beside a main checkout that holds the stub wrapper."""

    def __init__(
        self, tmp_path: Path, entries: str = _GUIDE + _OLD_OPEN + _INDEX, actions: str = ""
    ) -> None:
        self.root = tmp_path / "copy"
        self.main = tmp_path / "main"
        (self.main / "bin").mkdir(parents=True)
        (self.main / "devscene.config.json").write_text(
            '{"defaultBranch": "dev", "scriptsDir": "bin"}', encoding="utf-8"
        )
        (self.main / "bin/commit-on-branch.sh").write_text(_STUB, encoding="utf-8")
        (self.main / "bin/actions.txt").write_text(
            "".join(f"{action}\n" for action in actions.split()), encoding="utf-8"
        )
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "feat_x")
        config = {"defaultBranch": "dev", "stateDir": "state", "docs": {"root": "docs"}}
        planted = [
            self.plant("devscene.config.json", json.dumps(config).encode()),
            self.plant(".gitignore", b"state/.flow_walker_state/\n"),
            self.plant("docs/old.md", _OLD),
            self.plant(_CHECKLIST, (_HEADER + entries).encode("utf-8")),
        ]
        commit(self.root, planted, "chore: Plant")
        self.lines: list[str] = []
        self.observations = Observations()
        self.progress = DocsProgressStore(self.root, "state", "feat_x")
        self.state = CatalogState()

    def plant(self, rel: str, data: bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def on_disk(self, entries: str) -> bool:
        return (self.root / _CHECKLIST).read_bytes() == (_HEADER + entries).encode("utf-8")

    def at_head(self, entries: str) -> bool:
        return git(self.root, "show", f"HEAD:{_CHECKLIST}") == _HEADER + entries

    def write_record(self, step: str, **changes: object) -> TargetProgress:
        """`guide`'s record as its step leaves it, for a document that holds `_TEXT`."""
        record = TargetProgress(
            surveyed=_sha256(_GUIDE),
            slug="guide",
            path="docs/guide.md",
            step=step,
            fixes=0,
            rewrites=0,
            digest=_DIGEST,
            review_path=_REVIEW,
            summary="two errors" if step == "failed" else None,
            cause=None,
            missed=(),
            reports=(),
        )
        record = replace(record, **changes)  # type: ignore[arg-type]
        self.progress.write(record)
        return record

    def written(self, step: str = "passed", **changes: object) -> TargetProgress:
        self.plant("docs/guide.md", _TEXT)
        self.plant(_REVIEW, b"verdict: PASS\n")
        return self.write_record(step, **changes)

    def index_written(self, step: str = "passed", **changes: object) -> TargetProgress:
        self.plant("docs/INDEX.md", _TEXT)
        self.plant(_INDEX_REVIEW, b"verdict: PASS\n")
        fields: dict[str, object] = {
            "surveyed": _sha256(_INDEX),
            "slug": "index",
            "path": "docs/INDEX.md",
            "review_path": _INDEX_REVIEW,
        }
        return self.write_record(step, **{**fields, **changes})

    def answer(self, node: str, state: CatalogState | None = None) -> str:
        """One call, its object, its state and the log new, as in a drive of its own."""
        self.state = state or CatalogState()
        self.lines = []
        commits = CatalogCommits(
            repo_root=self.root,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            home=None,
            state=self.state,
            progress=self.progress,
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
        )
        result = asyncio.run({"save": commits.save, "leave": commits.leave}[node]())
        assert isinstance(result, Completed)
        assert self.state.left is (result.outcome == "left")
        return result.outcome

    @property
    def calls(self) -> list[str]:
        log = self.main / "bin/calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def save_call(self) -> str:
        return (
            f"--repo {self.root} --artifact docs-catalog-document --path docs/guide.md "
            f"--path {_REGISTER} --path {_GAPS} --path {_FOLDER} --push"
        )

    @property
    def commits(self) -> int:
        """The commits made after the planted one."""
        return int(git(self.root, "rev-list", "--count", "HEAD")) - 1

    def files(self) -> list[str]:
        return git(self.root, "show", "--name-only", "--format=", "HEAD").splitlines()

    def staged(self) -> str:
        return git(self.root, "diff", "--cached", "--name-only")

    def register(self) -> str:
        return (self.root / _REGISTER).read_text(encoding="utf-8")


_OPEN: Final = _GUIDE + _OLD_OPEN + _INDEX
_TICKED: Final = _GUIDE_DONE + _OLD_OPEN + _INDEX
_INDEX_OPEN: Final = _GUIDE_DONE + _OLD_DONE + _INDEX
_ALL_TICKED: Final = _GUIDE_DONE + _OLD_DONE + _INDEX_DONE


# --- save: a commit that lands ------------------------------------------------------------------


def test_a_passed_document_lands_with_its_tick_and_its_review(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written()
    assert run.answer("save") == "committed"
    assert run.calls == [run.save_call]
    assert run.files() == ["docs/guide.md", _CHECKLIST, _REVIEW]
    assert run.on_disk(_TICKED)
    assert run.at_head(_TICKED)
    assert run.progress.read() is None
    assert git(run.root, "status", "--porcelain", "--untracked-files=all") == ""
    assert run.lines == ["docs: docs target guide committed: abc docs: The Guide"]


@pytest.mark.parametrize(
    ("step", "cause", "entry"),
    [
        ("written", "timed out", "a review could not be made · cause: timed out"),
        ("written", None, "a review could not be made · cause: no cause was recorded"),
        ("unreviewed", "timed out", "a review could not be made · cause: timed out"),
        (
            "failed",
            None,
            f"the review still fails after its revisions · findings: `{_REVIEW}` · "
            "summary: two errors",
        ),
        (
            "failed",
            "timed out",
            f"a revision could not be made · findings: `{_REVIEW}` · cause: timed out · "
            "summary: two errors",
        ),
    ],
)
def test_what_a_person_must_read_lands_with_the_document(
    tmp_path: Path, step: str, cause: str | None, entry: str
) -> None:
    run = _Run(tmp_path)
    run.written(step, cause=cause, reports=(_REPORT,), gaps=("no undo",))
    assert run.answer("save") == "committed"
    assert run.files() == ["docs/guide.md", _CHECKLIST, _REGISTER, _GAPS, _REVIEW]
    assert run.register() == f"{_REPORT_ENTRY}- `guide` on `feat_x` · {entry}\n"
    assert (run.root / _GAPS).read_text(encoding="utf-8") == "## guide\n- no undo\n"


def test_the_index_lands_with_its_tick_its_review_and_its_registers(tmp_path: Path) -> None:
    run = _Run(tmp_path, _INDEX_OPEN)
    run.index_written("written", cause="timed out", gaps=("no undo",))
    assert run.answer("save") == "committed"
    assert run.calls == [
        f"--repo {run.root} --artifact docs-catalog-document --path docs/INDEX.md "
        f"--path {_REGISTER} --path {_GAPS} --path {_INDEX_FOLDER} --push"
    ]
    assert run.commits == 1
    assert run.files() == ["docs/INDEX.md", _CHECKLIST, _REGISTER, _GAPS, _INDEX_REVIEW]
    assert run.on_disk(_ALL_TICKED)
    assert run.at_head(_ALL_TICKED)
    assert run.register() == (
        "- `index` on `feat_x` · a review could not be made · cause: timed out\n"
    )
    assert (run.root / _GAPS).read_text(encoding="utf-8") == "## index\n- no undo\n"
    assert run.progress.read() is None
    assert run.lines == ["docs: docs target index committed: abc docs: The Guide"]


def test_an_index_whose_box_line_names_no_path_lands_with_its_tick(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE + "- [ ] `INDEX`\n")
    run.index_written(surveyed=_sha256("- [ ] `INDEX`\n"))
    assert run.answer("save") == "committed"
    assert run.at_head(_GUIDE_DONE + "- [x] `INDEX`\n")


@pytest.mark.parametrize("action", ["refuse", "lock"])
def test_a_refused_commit_is_tried_once_more(tmp_path: Path, action: str) -> None:
    run = _Run(tmp_path, actions=action)
    run.written()
    assert run.answer("save") == "committed"
    assert run.calls == [run.save_call] * 2
    assert run.commits == 1
    assert run.at_head(_TICKED)


def test_a_commit_that_landed_behind_an_error_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="late")
    run.written()
    assert run.answer("save") == "committed"
    assert len(run.calls) == 1
    assert run.commits == 1
    assert run.on_disk(_TICKED)
    assert run.progress.read() is None
    assert run.lines == [
        "docs: the docs-catalog-document commit landed although the commit wrapper reported an "
        "error"
    ]


def test_a_push_that_failed_changes_no_answer(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="failed")
    run.written()
    assert run.answer("save") == "committed"
    assert run.lines[1:] == ["docs: the push did not land: failed"]


def test_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _TICKED)
    planted = [run.plant("docs/guide.md", _TEXT), run.plant(_REVIEW, b"x\n")]
    commit(run.root, planted, "docs: Guide")
    run.plant(_CHECKLIST, (_HEADER + _OPEN).encode("utf-8"))
    run.write_record("passed")
    assert run.answer("save") == "committed"
    assert run.commits == 1
    assert run.on_disk(_TICKED)
    assert run.progress.read() is None


def test_a_save_after_its_commit_is_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    record = run.written("failed")
    assert run.answer("save") == "committed"
    held = run.register()
    assert run.answer("save") == "recheck"
    # The drive ended between the commit and the clearing of its record.
    run.progress.write(record)
    assert run.answer("save") == "recheck"
    assert len(run.calls) == 1
    assert run.register() == held
    assert run.at_head(_TICKED)


# --- save: nothing to act on --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("step", "changes"),
    [
        ("passed", {"slug": "other"}),
        ("passed", {"path": "docs/old.md"}),
        ("passed", {"surveyed": "ffff"}),
        ("passed", {"digest": "00"}),
        ("written", {"digest": "00"}),
        ("unreviewed", {"digest": "00"}),
        ("open", {}),
        ("refused", {}),
    ],
)
def test_a_record_that_does_not_fit_is_rechecked(
    tmp_path: Path, step: str, changes: dict[str, object]
) -> None:
    run = _Run(tmp_path)
    record = run.written(step, reports=(_REPORT,), **changes)
    assert run.answer("save") == "recheck"
    assert run.on_disk(_OPEN)
    assert run.progress.read() == record
    assert not (run.root / _REGISTER).exists()
    assert run.calls == []
    assert run.lines == []


@pytest.mark.parametrize("entries", [_TICKED, _OLD_OPEN + _GUIDE, _OLD_OPEN + _INDEX])
def test_a_ticked_a_final_and_an_absent_entry_are_rechecked(tmp_path: Path, entries: str) -> None:
    run = _Run(tmp_path, entries)
    run.written()
    assert run.answer("save") == "recheck"
    assert run.on_disk(entries)
    assert run.calls == []


@pytest.mark.parametrize(
    "entries",
    [
        _GUIDE + _OLD_DONE + _INDEX,
        "- [ ] malformed\n" + _INDEX,
        _ALL_TICKED,
        _GUIDE_DONE + _INDEX + _OLD_OPEN,
    ],
    ids=["reopened", "malformed", "ticked", "not-final"],
)
def test_an_index_that_is_not_the_one_open_entry_is_rechecked(tmp_path: Path, entries: str) -> None:
    run = _Run(tmp_path, entries)
    record = run.index_written()
    assert run.answer("save") == "recheck"
    assert run.on_disk(entries)
    assert run.progress.read() == record
    assert run.calls == []


def test_a_final_document_with_every_other_entry_ticked_is_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path, _OLD_DONE + _GUIDE)
    run.written()
    assert run.answer("save") == "recheck"
    assert run.on_disk(_OLD_DONE + _GUIDE)
    assert run.calls == []


@pytest.mark.parametrize(
    "changes",
    [{"slug": "INDEX"}, {"path": "docs/old.md"}, {"surveyed": "ffff"}, {"digest": "00"}],
)
def test_a_record_that_does_not_fit_the_index_is_rechecked(
    tmp_path: Path, changes: dict[str, object]
) -> None:
    run = _Run(tmp_path, _INDEX_OPEN)
    run.index_written("passed", **changes)
    if "path" in changes:
        # So that only the path is wrong.
        run.plant("docs/old.md", _TEXT)
    assert run.answer("save") == "recheck"
    assert run.on_disk(_INDEX_OPEN)
    assert run.calls == []


def test_an_index_with_no_docs_root_is_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path, _INDEX_OPEN)
    run.index_written()
    run.plant("devscene.config.json", b'{"defaultBranch": "dev", "stateDir": "state"}')
    assert run.answer("save") == "recheck"
    assert run.calls == []


def test_no_record_no_document_and_no_checklist_are_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.answer("save") == "recheck"
    run.write_record("failed")
    assert run.answer("save") == "recheck"
    run.written()
    run.plant(_CHECKLIST, b"\xff")
    assert run.answer("save") == "recheck"
    (run.root / _CHECKLIST).unlink()
    assert run.answer("save") == "recheck"
    assert run.calls == []


# --- save: an entry left open -------------------------------------------------------------------


def test_a_commit_refused_twice_leaves_the_entry_open_for_the_next_launch(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="refuse refuse")
    record = run.written(gaps=("no undo",))
    assert run.answer("save") == "left"
    assert run.calls == [run.save_call] * 2
    assert run.commits == 0
    assert run.on_disk(_OPEN)
    assert run.staged() == ""
    assert (run.root / "docs/guide.md").read_bytes() == _TEXT
    assert run.progress.read() == record
    assert run.lines == [_REFUSED_LINE]
    assert run.answer("save") == "committed"
    assert run.at_head(_TICKED)
    assert (run.root / _GAPS).read_text(encoding="utf-8") == "## guide\n- no undo\n"


def test_an_index_refused_twice_stays_open_for_the_next_launch(tmp_path: Path) -> None:
    run = _Run(tmp_path, _INDEX_OPEN, actions="refuse refuse")
    record = run.index_written()
    assert run.answer("save") == "left"
    assert len(run.calls) == 2
    assert run.commits == 0
    assert run.on_disk(_INDEX_OPEN)
    assert run.staged() == ""
    assert (run.root / "docs/INDEX.md").read_bytes() == _TEXT
    assert run.progress.read() == record
    assert run.lines == [_REFUSED_LINE.replace("entry guide", "entry index")]
    assert run.answer("save") == "committed"
    assert run.at_head(_ALL_TICKED)


def test_an_unreviewed_document_refused_twice_keeps_its_one_register_line(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="refuse refuse")
    record = run.written("written", cause="timed out")
    assert run.answer("save") == "left"
    assert run.on_disk(_OPEN)
    assert run.progress.read() == replace(record, step="unreviewed")
    assert run.register() == _NOT_REVIEWED_ENTRY
    assert run.answer("save") == "committed"
    assert run.register() == _NOT_REVIEWED_ENTRY
    assert _REGISTER in run.files()


def test_the_record_is_unreviewed_before_the_register_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path)
    record = run.written("written", cause="timed out")
    held: list[TargetProgress | None] = []

    def full(repo_root: Path, state_dir: str, entries: Sequence[str]) -> None:
        held.append(run.progress.read())
        raise OSError("no space left")

    monkeypatch.setattr(f"{_MODULE}.append_needs_review", full)
    assert run.answer("save") == "left"
    assert held == [replace(record, step="unreviewed")]
    assert run.progress.read() == held[0]
    assert run.on_disk(_OPEN)
    assert run.calls == []
    assert run.lines == [
        "docs: entry guide stays open: its records could not be written: no space left"
    ]


def test_a_drive_that_ended_after_the_register_commits_with_that_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path)
    record = run.written("written", cause="timed out")

    def end(repo_root: Path, state_dir: str, *, slug: str, gaps: Sequence[str]) -> None:
        raise _DriveEnded

    with monkeypatch.context() as patched:
        patched.setattr(f"{_MODULE}.append_parity_gaps", end)
        with pytest.raises(_DriveEnded):
            run.answer("save")
    assert run.register() == _NOT_REVIEWED_ENTRY
    assert run.progress.read() == replace(record, step="unreviewed")
    assert run.on_disk(_OPEN)
    assert run.answer("save") == "committed"
    assert run.register() == _NOT_REVIEWED_ENTRY
    assert run.commits == 1


def test_a_record_that_cannot_be_written_leaves_the_registers_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path)
    record = run.written("written", reports=(_REPORT,), gaps=("no undo",))

    def full(progress: TargetProgress) -> None:
        raise OSError("no space left")

    monkeypatch.setattr(run.progress, "write", full)
    assert run.answer("save") == "left"
    assert run.progress.read() == record
    assert not (run.root / _REGISTER).exists()
    assert not (run.root / _GAPS).exists()
    assert run.on_disk(_OPEN)
    assert run.calls == []


@pytest.mark.parametrize("rel", [_REGISTER, _GAPS])
def test_a_register_that_cannot_be_written_leaves_the_entry_open(tmp_path: Path, rel: str) -> None:
    run = _Run(tmp_path)
    record = run.written("failed", gaps=("no undo",))
    (run.root / rel).mkdir()
    assert run.answer("save") == "left"
    assert run.on_disk(_OPEN)
    assert run.progress.read() == record
    assert run.calls == []
    assert run.lines[0].startswith(
        "docs: entry guide stays open: its records could not be written: "
    )
    assert str(tmp_path) not in run.lines[0]


def test_a_checklist_that_cannot_be_written_leaves_the_entry_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def full(path: Path, data: bytes) -> None:
        raise OSError("no space left")

    run = _Run(tmp_path)
    record = run.written()
    monkeypatch.setattr(f"{_MODULE}.replace_file", full)
    assert run.answer("save") == "left"
    assert run.on_disk(_OPEN)
    assert run.progress.read() == record
    assert run.calls == []
    assert run.lines == [
        "docs: entry guide stays open: its records could not be written: no space left"
    ]


def test_a_main_checkout_with_no_configuration_leaves_the_entry_open(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written()
    (run.main / "devscene.config.json").unlink()
    assert run.answer("save") == "left"
    assert run.on_disk(_OPEN)
    assert run.lines[0].startswith("docs: entry guide stays open: commit refused — ")


# --- leave --------------------------------------------------------------------------------------


@pytest.mark.parametrize("step", ["open", "failed"])
def test_a_failed_writers_new_document_is_deleted_and_its_entry_starts_over(
    tmp_path: Path, step: str
) -> None:
    run = _Run(tmp_path)
    run.written(
        step,
        cause="blocked",
        fixes=2,
        reports=(_REPORT,),
        missed=("old",),
        gaps=("no undo",),
        agent_out=True,
    )
    reopened = TargetProgress(
        surveyed=_sha256(_GUIDE),
        slug="guide",
        path="docs/guide.md",
        step="open",
        fixes=0,
        rewrites=0,
        digest=None,
        review_path=None,
        summary=None,
        cause="blocked",
        missed=(),
        reports=(_REPORT,),
        agent_out=False,
    )
    # The second call finds what the first left.
    for _ in range(2):
        assert run.answer("leave") == "left"
        assert run.lines == ["docs: entry guide stays open: blocked"]
        assert not (run.root / "docs/guide.md").exists()
        assert run.progress.read() == reopened
        assert run.on_disk(_OPEN)
    assert not (run.root / _REGISTER).exists()
    assert run.calls == []


def test_a_failed_writers_update_is_back_at_head(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    document = run.plant("docs/old.md", b"# Half")
    git(run.root, "add", "--", "docs/old.md")
    run.write_record("open", surveyed=_sha256(_OLD_OPEN), slug="old", path="docs/old.md")
    assert run.answer("leave") == "left"
    assert document.read_bytes() == _OLD
    assert run.staged() == ""
    assert run.lines == ["docs: entry old stays open: no cause was recorded"]


def test_a_failed_writers_index_is_back_at_head(tmp_path: Path) -> None:
    run = _Run(tmp_path, _INDEX_OPEN)
    commit(run.root, [run.plant("docs/INDEX.md", _OLD)], "docs: Index")
    run.index_written("open", cause="blocked")
    assert run.answer("leave") == "left"
    assert (run.root / "docs/INDEX.md").read_bytes() == _OLD
    assert run.on_disk(_INDEX_OPEN)
    assert run.lines == ["docs: entry index stays open: blocked"]


@pytest.mark.parametrize("agent_out", [True, False])
def test_a_document_that_cannot_be_put_back_is_logged_and_its_entry_stays_open(
    tmp_path: Path, agent_out: bool
) -> None:
    run = _Run(tmp_path)
    outside = tmp_path / "outside.md"
    outside.write_bytes(b"outside\n")
    (run.root / "docs/guide.md").symlink_to(outside)
    run.write_record("open", cause="blocked", agent_out=agent_out)
    assert run.answer("leave") == "left"
    record = run.progress.read()
    assert record is not None and record.agent_out is agent_out
    assert outside.read_bytes() == b"outside\n"
    assert run.lines == [
        "docs: the document of guide was not put back: docs/guide.md: docs/guide.md is a symbolic "
        "link",
        "docs: entry guide stays open: blocked",
    ]


def test_without_a_record_the_states_target_is_left(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant("docs/guide.md", b"# Half")
    target = CatalogTarget(
        slug="guide",
        path="docs/guide.md",
        doc_type="feature",
        title="The Guide",
        entry="usecases: guide",
        existing=(),
        digest=_sha256(_GUIDE),
        line=2,
    )
    assert run.answer("leave", CatalogState(target=target)) == "left"
    assert not (run.root / "docs/guide.md").exists()
    assert run.lines == ["docs: entry guide stays open: no cause was recorded"]
    assert run.answer("leave") == "left"
    assert run.lines == ["docs: the checklist's open entries stay open: no cause was recorded"]
