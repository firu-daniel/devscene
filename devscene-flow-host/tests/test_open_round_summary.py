"""The rule this file exists to enforce: `host/open_round_summary.py` → `unfinished_summary_paths`
names branch `feat_x`'s run summary only while the ledger `HEAD` holds has `R5c` resolved, done or
skipped, and `R5` open. With `R5c` open, with `R5` resolved, and with no ledger at `HEAD` it names
nothing, and a mark on disk decides nothing.

Every repository is planted under `tmp_path`; every expected value is a literal written from the
rules.

Deliberately not covered:
- The launch that leaves the path out: `tests/test_user_review_digest_interruptions.py`.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.open_round_summary import unfinished_summary_paths
from round_fixtures import commit, init_repo

_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_SUMMARY: Final = "state/run_summaries/feat_x.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _ledger(digest: str, complete: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"
        f"- [{digest}] R5c. Clarification digest resolved\n- [{complete}] R5. Round complete\n"
    )


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _repo(tmp_path: Path, rel: str, text: str) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    commit(root, [_write(root, rel, text)], "one")
    return root


@pytest.mark.parametrize(
    ("digest", "complete", "expected"),
    [
        ("x", " ", (_SUMMARY,)),
        ("-", " ", (_SUMMARY,)),
        (" ", " ", ()),
        ("x", "x", ()),
        ("x", "-", ()),
    ],
    ids=["r5c-done", "r5c-skipped", "r5c-open", "r5-done", "r5-skipped"],
)
def test_the_summary_is_unfinished_only_between_the_digest_and_the_round_complete_entry(
    tmp_path: Path, digest: str, complete: str, expected: tuple[str, ...]
) -> None:
    root = _repo(tmp_path, _LEDGER, _ledger(digest, complete))
    assert unfinished_summary_paths(root, "state", "feat_x") == expected


def test_a_round_complete_tick_on_disk_alone_leaves_the_summary_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path, _LEDGER, _ledger("x", " "))
    _write(root, _LEDGER, _ledger("x", "x"))
    assert unfinished_summary_paths(root, "state", "feat_x") == (_SUMMARY,)


def test_nothing_is_unfinished_when_head_holds_no_ledger(tmp_path: Path) -> None:
    root = _repo(tmp_path, "src/app.py", "a = 1\n")
    _write(root, _LEDGER, _ledger("x", " "))
    assert unfinished_summary_paths(root, "state", "feat_x") == ()
