"""The rule this file exists to enforce: `DocsDocumentCommits` commits a document with its tick and
its records, closes a target that cannot be written or committed so that nothing of it lands later,
and commits what the list still holds at the end, with two calls of the wrapper at most for each
commit, the same answer when run again, never a `Failed`, and no raise. A landed commit whose push
was held sets the row's `HeldPushLatch` and changes no answer. Told a user-review round, it changes
that round's section alone; told an entry, it reports a failed push under it.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. The commit wrapper is a stub that really commits the list and its `--path`
files, and takes one action per call from `actions.txt`: `refuse` and `lock` stage the files and
commit nothing, `late` commits and then reports an error. Every expected value is a literal written
from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The real wrapper's path checks, subjects and push: its own suites'.
- The list's edits and `put_back`'s refusals: `test_docs_target_edits.py`'s and
  `test_docs_files.py`'s.
"""

import asyncio
import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed

from devscene_flow_host.host.docs_document_commits import DocsDocumentCommits
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.records.ledger import REVIEW_STATISTICS_ENTRY
from round_fixtures import commit, git

_LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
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
_REFUSED_CAUSE: Final = (
    "commit refused — commit-on-branch.sh --artifact docs-document exited 1: docs/guide.md is held"
)

_STUB: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
repo="$2" kind="$4"
shift 4
named=()
while [ $# -gt 0 ]; do
  if [ "$1" = --path ]; then named+=("$2"); shift; fi
  shift
done
echo "$kind ${named[*]}" >>"$here/calls.log"
action="$(sed -n "$(($(wc -l <"$here/calls.log")))p" "$here/actions.txt")"
for path in state/docs_catalog/feat_x_doc_targets.md "${named[@]}"; do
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
echo "subject: $kind"
echo "files_committed: $(git -C "$repo" show --name-only --format= HEAD | wc -l | tr -d ' ')"
echo "pushed: ${action:-yes}"
"""


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


def _entry(mark: str, slug: str, path: str, cause: str = "") -> str:
    last = f"  - cause: {cause}\n" if cause else ""
    return f"- [{mark}] `{slug}` · update · {path}\n  - reason: a new flag\n  - hints:\n{last}"


def _missed(mark: str, slug: str, path: str, cause: str = "") -> str:
    last = f"  - cause: {cause}\n" if cause else ""
    return (
        f"- [{mark}] `{slug}` · update · {path}\n"
        f"  - reason: reported as missed by the review of guide\n  - hints:\n{last}"
    )


_GUIDE: Final = _entry(" ", "guide", "docs/guide.md")
_GUIDE_DONE: Final = _entry("x", "guide", "docs/guide.md")
_OLD_OPEN: Final = _entry(" ", "old", "docs/old.md")


class _Run:
    """A run copy on `feat_x` whose `HEAD` holds `docs/old.md` and the list with `entries`, beside a
    main checkout that holds the stub wrapper. `entries` are the task section's; with `task`, those
    are, and `entries` are the section's of the first user-review round, after it."""

    def __init__(
        self, tmp_path: Path, entries: str = _GUIDE, actions: str = "", *, task: str | None = None
    ) -> None:
        self.task = task
        # Empty, the commits are told no run and no entry, and take their defaults.
        self.told: dict[str, str] = {} if task is None else {"run": "user_review round 1"}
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
            self.plant(_LIST, self.list_text(entries).encode()),
        ]
        commit(self.root, planted, "chore: Plant")
        self.lines: list[str] = []
        self.observations = _Observations()
        self.progress = DocsProgressStore(self.root, "state", "feat_x")

    def plant(self, rel: str, data: bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def list_text(self, entries: str) -> str:
        if self.task is not None:
            return (
                "# Documentation targets — feat_x\n\n## Survey — task\n"
                f"- surveyed: 4567def\n- result: targets\n{self.task}\n"
                "## Survey — user_review round 1\n"
                f"- surveyed: 0123abc\n- result: targets\n{entries}"
            )
        return (
            "# Documentation targets — feat_x\n\n## Survey — task\n"
            f"- surveyed: 0123abc\n- result: targets\n{entries}"
        )

    def holds(self, entries: str) -> bool:
        """Whether the list holds `entries`, on disk and at `HEAD` alike."""
        expected = self.list_text(entries)
        return self.on_disk(entries) and git(self.root, "show", f"HEAD:{_LIST}") == expected

    def on_disk(self, entries: str) -> bool:
        return (self.root / _LIST).read_text(encoding="utf-8") == self.list_text(entries)

    def write_record(self, step: str, **changes: object) -> TargetProgress:
        """`guide`'s record as its step leaves it, for a document that holds `_TEXT`."""
        record = TargetProgress(
            surveyed="0123abc",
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

    def answer(self, node: str) -> str:
        """One call, its object and its latch new, as in a drive of its own."""
        self.latch = HeldPushLatch()
        commits = DocsDocumentCommits(
            repo_root=self.root,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            home=None,
            progress=self.progress,
            narrate=self.lines.append,
            observations=self.observations,
            latch=self.latch,
            **self.told,
        )
        step = {"save": commits.save, "close": commits.close, "finish": commits.finish}[node]
        result = asyncio.run(step())
        assert isinstance(result, Completed)
        return result.outcome

    @property
    def calls(self) -> list[str]:
        log = self.main / "bin/calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def commits(self) -> int:
        """The commits made after the planted one."""
        return int(git(self.root, "rev-list", "--count", "HEAD")) - 1

    def files(self) -> list[str]:
        return git(self.root, "show", "--name-only", "--format=", "HEAD").splitlines()

    def status(self) -> str:
        return git(self.root, "status", "--porcelain", "--untracked-files=all")

    def register(self) -> str:
        return (self.root / _REGISTER).read_text(encoding="utf-8")


_SAVE_CALL: Final = f"docs-document docs/guide.md {_REGISTER} {_FOLDER}"
_CLOSE_CALL: Final = f"docs-targets {_REGISTER} {_FOLDER}"


# --- save ---------------------------------------------------------------------------------------


def test_a_passed_document_lands_with_its_tick_and_its_review(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE + _OLD_OPEN)
    run.written()
    assert run.answer("save") == "committed"
    assert run.files() == ["docs/guide.md", _LIST, _REVIEW]
    assert run.holds(_GUIDE_DONE + _OLD_OPEN)
    assert run.calls == [_SAVE_CALL]
    assert run.progress.read() is None
    assert run.status() == ""
    assert run.lines == ["D: docs target guide committed: abc docs-document"]
    assert run.observations.added == []


@pytest.mark.parametrize(
    ("step", "cause", "entry"),
    [
        ("written", "timed out", "a review could not be made · cause: timed out"),
        ("written", None, "a review could not be made · cause: no cause was recorded"),
        (
            "failed",
            "timed out",
            f"a revision could not be made · findings: `{_REVIEW}` · cause: timed out · "
            "summary: two errors",
        ),
        (
            "failed",
            None,
            f"the review still fails after its revisions · findings: `{_REVIEW}` · "
            "summary: two errors",
        ),
    ],
)
def test_what_a_person_must_read_lands_with_the_document(
    tmp_path: Path, step: str, cause: str | None, entry: str
) -> None:
    run = _Run(tmp_path)
    run.written(step, cause=cause, reports=(_REPORT,))
    assert run.answer("save") == "committed"
    assert run.files() == ["docs/guide.md", _LIST, _REGISTER, _REVIEW]
    assert run.register() == f"{_REPORT_ENTRY}- `guide` on `feat_x` · {entry}\n"


def test_missed_documents_are_listed_with_the_one_file_of_their_name(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    for rel in ("docs/a/one.md", "docs/a/two.md", "docs/b/two.md", "docs/b/ticked.md"):
        commit(run.root, [run.plant(rel, b"x\n")], "docs: Plant")
    run.written(missed=("one", "none", "two", "`ticked`", "a`b", "o*"))
    assert run.answer("save") == "committed"
    assert run.holds(
        _GUIDE_DONE
        + _missed(" ", "one", "docs/a/one.md")
        + _missed("-", "none", "none", "no single document named none")
        + _missed("-", "two", "none", "no single document named two")
        + _missed(" ", "ticked", "docs/b/ticked.md")
        + _missed("-", "o*", "none", "no single document named o*")
    )


@pytest.mark.parametrize("action", ["refuse", "lock"])
def test_a_refused_document_is_tried_once_more(tmp_path: Path, action: str) -> None:
    run = _Run(tmp_path, actions=action)
    run.written()
    assert run.answer("save") == "committed"
    assert run.calls == [_SAVE_CALL] * 2
    assert run.commits == 1
    assert run.holds(_GUIDE_DONE)


def test_a_document_refused_twice_is_never_tried_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="refuse refuse")
    record = run.written()
    assert run.answer("save") == "refused"
    assert run.calls == [_SAVE_CALL] * 2
    assert run.commits == 0
    assert run.progress.read() == replace(record, step="refused", cause=_REFUSED_CAUSE)
    assert git(run.root, "diff", "--cached", "--name-only") == ""


def test_a_commit_that_landed_behind_an_error_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="late")
    run.written()
    assert run.answer("save") == "committed"
    assert run.calls == [_SAVE_CALL]
    assert run.commits == 1
    assert run.progress.read() is None
    assert run.lines == [
        "D: the docs-document commit landed although the commit wrapper reported an error"
    ]


def test_a_save_repeated_after_its_commit_makes_no_other(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written("failed", reports=(_REPORT,), missed=("gone",))
    record = run.progress.read()
    assert record is not None
    assert run.answer("save") == "committed"
    held = run.register()
    # The drive ended between the commit and the clearing of its record.
    run.progress.write(record)
    assert run.answer("save") == "committed"
    assert run.answer("save") == "recheck"
    assert run.commits == 1
    assert run.register() == held
    assert run.progress.read() is None


@pytest.mark.parametrize(
    ("step", "changes"),
    [
        ("passed", {"slug": "other"}),
        ("passed", {"surveyed": "ffff"}),
        ("passed", {"digest": "00"}),
        ("written", {"digest": "00"}),
        ("open", {}),
        ("refused", {}),
    ],
)
def test_a_record_that_does_not_fit_is_rechecked(
    tmp_path: Path, step: str, changes: dict[str, object]
) -> None:
    run = _Run(tmp_path)
    run.written(step, **changes)
    assert run.answer("save") == "recheck"
    assert run.on_disk(_GUIDE)
    assert run.calls == []


def test_no_record_no_document_and_no_list_are_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.answer("save") == "recheck"
    run.write_record("failed")
    assert run.answer("save") == "recheck"
    run.written()
    (run.root / _LIST).unlink()
    assert run.answer("save") == "recheck"
    assert run.calls == []


def test_a_revised_document_is_saved_whatever_its_digest(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written("failed", digest="00", cause="timed out")
    assert run.answer("save") == "committed"


@pytest.mark.parametrize("fixes", [0, 3])
def test_a_failed_update_a_reset_took_back_is_rechecked(tmp_path: Path, fixes: int) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    record = run.write_record("failed", slug="old", path="docs/old.md", fixes=fixes)
    assert run.answer("save") == "recheck"
    assert run.calls == []
    assert run.holds(_OLD_OPEN)
    assert run.progress.read() == record


def test_a_failed_document_git_cannot_compare_is_rechecked(tmp_path: Path) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    run.write_record("failed", slug="old", path="docs/old.md")
    (run.root / ".git/HEAD").unlink()
    assert run.answer("save") == "recheck"
    assert run.calls == []


def test_a_push_that_failed_changes_no_answer(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="failed")
    run.written()
    assert run.answer("save") == "committed"
    assert run.latch.held is False
    assert run.lines[1:] == ["D: the push did not land: failed"]
    assert [added[0] for added in run.observations.added] == ["silent-failure"]


def test_a_save_whose_push_is_held_is_committed_and_sets_the_latch(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="held")
    run.written()
    assert run.answer("save") == "committed"
    assert run.latch.held is True
    assert run.holds(_GUIDE_DONE)
    assert run.commits == 1
    assert run.progress.read() is None


def test_a_register_that_cannot_be_written_refuses_the_document(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written("failed")
    (run.root / _REGISTER).mkdir()
    assert run.answer("save") == "refused"
    assert run.calls == []
    record = run.progress.read()
    assert record is not None
    assert record.step == "refused"
    assert record.cause is not None
    assert record.cause.startswith("its records could not be written: ")
    assert str(tmp_path) not in record.cause


def test_a_main_checkout_with_no_configuration_refuses_the_document(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.written()
    (run.main / "devscene.config.json").unlink()
    assert run.answer("save") == "refused"


# --- close --------------------------------------------------------------------------------------


def test_a_skipped_new_document_lands_in_no_commit(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE + _OLD_OPEN, actions="refuse refuse")
    run.written(reports=(_REPORT,), missed=("`gone`", "a`b"))
    assert run.answer("save") == "refused"
    assert run.answer("close") == "closed"
    assert run.calls[2:] == [_CLOSE_CALL]
    assert run.files() == [_LIST, _REGISTER, _REVIEW]
    assert run.holds(
        _entry("-", "guide", "docs/guide.md", _REFUSED_CAUSE)
        + _OLD_OPEN
        + _missed("-", "gone", "none", "no single document named gone")
    )
    assert run.register() == _REPORT_ENTRY
    assert run.progress.read() is None
    assert run.lines == [
        "D: docs target list committed: abc docs-targets",
        f"D: docs target guide skipped: {_REFUSED_CAUSE}",
    ]
    assert run.observations.added == [
        (
            "silent-failure",
            "The docs target guide was skipped",
            _REFUSED_CAUSE,
            "the branch's changes are not documented in docs/guide.md",
        )
    ]
    assert run.status() == ""
    run.plant("later.txt", b"x\n")
    git(run.root, "add", "-A")
    git(run.root, "commit", "-q", "-m", "fix: Later")
    assert run.files() == ["later.txt"]
    assert "docs/guide.md" not in git(run.root, "log", "--name-only", "--format=").splitlines()


def test_a_skipped_update_is_back_at_head(tmp_path: Path) -> None:
    run = _Run(tmp_path, _OLD_OPEN, actions="refuse refuse")
    document = run.plant("docs/old.md", _TEXT)
    run.write_record("passed", slug="old", path="docs/old.md")
    assert run.answer("save") == "refused"
    assert run.answer("close") == "closed"
    assert document.read_bytes() == _OLD
    assert run.files() == [_LIST]
    assert run.status() == ""


def test_a_skipped_update_that_cannot_be_unstaged_is_back_at_head(tmp_path: Path) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    document = run.plant("docs/old.md", b"# Half")
    run.write_record("open", slug="old", path="docs/old.md", cause="blocked")
    (run.root / ".git/index.lock").touch()
    assert run.answer("close") == "closed"
    assert document.read_bytes() == _OLD
    assert run.on_disk(_entry("-", "old", "docs/old.md", "blocked"))
    assert run.lines[0].startswith(
        "D: docs phase: the document of old was not put back: "
        "git -c core.hooksPath=/dev/null reset --quiet -- docs/old.md in "
    )
    assert "exited 128" in run.lines[0]


@pytest.mark.parametrize("tracked", [False, True])
def test_a_file_outside_the_docs_root_is_left_alone(tmp_path: Path, tracked: bool) -> None:
    run = _Run(tmp_path, _entry(" ", "a", "src/a.py"))
    if tracked:
        commit(run.root, [run.plant("src/a.py", b"committed\n")], "feat: Plant")
    path = run.plant("src/a.py", b"mine\n")
    cause = "its path is not under 'docs'"
    run.write_record("refused", slug="a", path="src/a.py", cause=cause)
    assert run.answer("close") == "closed"
    assert path.read_bytes() == b"mine\n"
    assert run.holds(_entry("-", "a", "src/a.py", cause))
    assert run.files() == [_LIST]


@pytest.mark.parametrize(
    ("cause", "written"),
    [
        (None, "no cause was recorded"),
        (" ", "the recorded cause is empty"),
        ("blocked", "blocked"),
    ],
)
def test_the_records_cause_closes_the_entry(
    tmp_path: Path, cause: str | None, written: str
) -> None:
    run = _Run(tmp_path)
    run.write_record("open", cause=cause)
    assert run.answer("close") == "closed"
    assert run.holds(_entry("-", "guide", "docs/guide.md", written))


def test_a_close_repeated_after_it_finished_takes_no_other_target(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE + _OLD_OPEN)
    run.write_record("open", cause="blocked")
    assert run.answer("close") == "closed"
    lines = list(run.lines)
    assert run.answer("close") == "closed"
    assert run.commits == 1
    assert run.calls == [_CLOSE_CALL]
    assert run.holds(_entry("-", "guide", "docs/guide.md", "blocked") + _OLD_OPEN)
    assert run.lines == lines


def test_a_record_of_no_listed_target_closes_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    record = run.write_record("open", cause="blocked")
    assert run.answer("close") == "closed"
    assert run.holds(_OLD_OPEN)
    assert run.progress.read() == record
    assert run.calls == []
    assert run.lines == []
    assert run.observations.added == []


def test_a_close_refused_twice_waits_for_the_next_commit(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="refuse refuse")
    run.write_record("open", cause="blocked")
    assert run.answer("close") == "closed"
    closed = _entry("-", "guide", "docs/guide.md", "blocked")
    assert run.calls == [_CLOSE_CALL] * 2
    assert run.commits == 0
    assert run.on_disk(closed)
    assert git(run.root, "diff", "--cached", "--name-only") == ""
    assert run.lines[0] == (
        "D: the docs-targets commit was refused twice: "
        "commit-on-branch.sh --artifact docs-targets exited 1: docs/guide.md is held"
    )
    assert run.answer("finish") == "finished"
    assert run.holds(closed)


def test_a_close_that_landed_behind_an_error_is_not_tried_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="late")
    run.plant(_REVIEW, b"verdict: FAIL\n")
    run.write_record("open", cause="blocked", reports=(_REPORT,))
    assert run.answer("close") == "closed"
    assert run.calls == [_CLOSE_CALL]
    assert run.commits == 1


def test_a_close_whose_push_is_held_is_closed_and_sets_the_latch(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="held")
    run.write_record("open", cause="blocked")
    assert run.answer("close") == "closed"
    assert run.latch.held is True
    lines = [
        "D: docs target list committed: abc docs-targets",
        "D: the push did not land: held",
        "D: docs target guide skipped: blocked",
    ]
    assert run.progress.read() is None
    assert run.holds(_entry("-", "guide", "docs/guide.md", "blocked"))
    assert run.lines == lines
    assert [added[1] for added in run.observations.added] == ["The docs target guide was skipped"]
    assert run.answer("close") == "closed"
    assert run.calls == [_CLOSE_CALL]
    assert run.lines == lines


def test_a_list_that_cannot_be_written_stops_the_phase(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def full(path: Path, data: bytes) -> None:
        raise OSError("no space left")

    run = _Run(tmp_path)
    run.written()
    monkeypatch.setattr("devscene_flow_host.host.docs_document_commits.replace_file", full)
    assert run.answer("save") == "refused"
    assert run.answer("close") == "stopped"
    assert run.calls == []
    assert run.holds(_GUIDE)
    assert not (run.root / "docs/guide.md").exists()
    assert run.lines == [
        "D: the docs phase stopped: the target list was not written: no space left"
    ]
    assert [added[0] for added in run.observations.added] == ["silent-failure"]


# --- finish -------------------------------------------------------------------------------------


_MIXED: Final = _GUIDE_DONE + _entry("-", "gone", "docs/gone.md", "blocked") + _OLD_OPEN
_TOTALS: Final = "D: docs phase: 1 written, 1 skipped, 1 open"


def test_a_list_at_head_is_only_counted(tmp_path: Path) -> None:
    run = _Run(tmp_path, _MIXED)
    assert run.answer("finish") == "finished"
    assert run.calls == []
    assert run.lines == [_TOTALS]


@pytest.mark.parametrize("rel", [_REGISTER, _REVIEW])
def test_a_record_left_over_is_committed(tmp_path: Path, rel: str) -> None:
    run = _Run(tmp_path, _MIXED)
    run.plant(rel, b"left\n")
    assert run.answer("finish") == "finished"
    assert run.files() == [rel]
    assert run.lines[-1] == _TOTALS


def test_a_finish_refused_twice_is_finished(tmp_path: Path) -> None:
    run = _Run(tmp_path, _MIXED, actions="lock lock")
    run.plant(_REGISTER, b"left\n")
    assert run.answer("finish") == "finished"
    assert len(run.calls) == 2
    assert run.commits == 0
    assert git(run.root, "diff", "--cached", "--name-only") == ""
    assert run.lines == [
        "D: the docs-targets commit was refused twice: "
        "commit-on-branch.sh --artifact docs-targets exited 4: ref lock held",
        _TOTALS,
    ]


def test_a_finish_whose_push_is_held_is_finished_and_its_repeat_only_counts(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, _MIXED, actions="held")
    run.plant(_REGISTER, b"left\n")
    assert run.answer("finish") == "finished"
    assert run.latch.held is True
    assert run.files() == [_REGISTER]
    lines = [
        "D: docs target list committed: abc docs-targets",
        "D: the push did not land: held",
        _TOTALS,
    ]
    assert run.lines == lines
    assert run.answer("finish") == "finished"
    assert len(run.calls) == 1
    assert run.lines == [*lines, _TOTALS]


def test_a_list_that_is_gone_is_finished(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    (run.root / _LIST).unlink()
    assert run.answer("finish") == "finished"
    assert run.calls == []
    assert len(run.lines) == 1
    assert run.lines[0].startswith("D: docs phase: the target list was not finished: ")


# --- a user-review round's section, after the task's --------------------------------------------


@pytest.mark.parametrize("actions", ["", "late"])
def test_a_rounds_tick_and_missed_documents_land_in_its_section(
    tmp_path: Path, actions: str
) -> None:
    run = _Run(tmp_path, actions=actions, task=_GUIDE + _OLD_OPEN)
    run.written(missed=("old", "gone"))
    assert run.answer("save") == "committed"
    assert run.commits == 1
    assert run.holds(
        _GUIDE_DONE
        + _missed(" ", "old", "docs/old.md")
        + _missed("-", "gone", "none", "no single document named gone")
    )


def test_a_rounds_skip_lands_in_its_section_with_its_cause(tmp_path: Path) -> None:
    run = _Run(tmp_path, task=_GUIDE)
    run.write_record("open", cause="blocked")
    assert run.answer("close") == "closed"
    assert run.holds(_entry("-", "guide", "docs/guide.md", "blocked"))


def test_a_rounds_totals_count_its_section_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE, task=_MIXED)
    assert run.answer("finish") == "finished"
    assert run.lines == ["D: docs phase: 1 written, 0 skipped, 0 open"]


@pytest.mark.parametrize("node", ["save", "close"])
def test_a_failed_push_is_reported_under_the_entry_told(tmp_path: Path, node: str) -> None:
    run = _Run(tmp_path, actions="failed")
    run.told = {"entry": REVIEW_STATISTICS_ENTRY}
    run.written()
    run.answer(node)
    assert run.lines[1] == "D: the push did not land: failed"
    assert run.observations.added[0] == (
        "silent-failure",
        "A branch-statistics commit could not be pushed",
        "pushed: failed",
        "the landed commit stays unpushed until the next push",
    )
