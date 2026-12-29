"""The rule this file exists to enforce: a changed closing file of a task run is named by exactly
one of `users_closing_changes` and `runs_closing_changes`. It is the run's when the record of
digests holds its digest, or when the statistics row's walk, the digest's writer, the summary's
form or the observations' record shows it to be; every other change, a deletion included, is the
user's. In a user-review round the round's own statistics walk counts the same way, and so does an
uncommitted block of observations that is exactly what the round's step writes, and so do
uncommitted summary sections of any run up to that round. The run reports record is the run's by
its digest alone and is never named as the user's, and any other file is named by neither.

The run copy, a git repository with the machine's `git` configuration shut out, the main checkout
and the home directory are planted under `tmp_path`. The graphs are this checkout's, read only. The
digests are written by the real `ClarificationDigestFunctions` and the observations by the real
`Observations`; every other expected value is a literal written from the task plan's rules.

Deliberately not covered:
- An edit that cannot be told from the run's own: `host/closing_files.py` lists them.
- What `Observations.users_edit` takes for an edit: `tests/test_observations.py`.
"""

import asyncio
import json
import os
import threading
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, load_graph_file

from devscene_flow_host.host.clarification_digest_step import ClarificationDigestFunctions
from devscene_flow_host.host.closing_files import (
    ClosingFilesRecord,
    closing_files_path,
    runs_closing_changes,
    users_closing_changes,
)
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.walking import open_walker
from round_fixtures import commit, git

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows"
_GRAPH: Final = load_graph_file(_FLOWS / "task_branch_statistics.graph.json")
_ROUND_GRAPH: Final = load_graph_file(_FLOWS / "user_review_branch_statistics.graph.json")
_STATISTICS: Final = "state/branch_statistics/feat_x/statistics.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_DIGEST: Final = "state/clarification_digests/feat_x.md"
_SUMMARY: Final = "state/run_summaries/feat_x.md"
_REPORTS: Final = "state/run_summaries/feat_x_reports.json"
_CLOSING: Final = (_STATISTICS, _OBSERVATIONS, _DIGEST, _SUMMARY)
_SECTION: Final = "## Task run\n\n**Outcome:** ready for review\n\n### Phases\n\n- **Tasks:** 3\n"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Run:
    def __init__(self, tmp_path: Path) -> None:
        self.copy = tmp_path / "copy"
        self.main = tmp_path / "main"
        self.home = tmp_path / "home"
        for directory in (self.copy, self.main, self.home):
            directory.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        config = json.dumps({"defaultBranch": "dev", "stateDir": "state"})
        self.commit("devscene.config.json", config)
        self.record = ClosingFilesRecord(self.copy, "state", "feat_x")
        self.graph = _GRAPH
        self.review_round: int | None = None
        self.observations = self.bound()

    def bound(
        self, *, typed: bool = True, closing_label: str = "# Task run (Phase D)"
    ) -> Observations:
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.copy,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=self.copy.parent / "no-wrapper",
                record=self.copy.parent / "logs" / "observations.json",
                home=str(self.home),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=lambda _line: None,
                closing_label=closing_label,
                users_checkout=typed,
            )
        )
        return observations

    def write(self, rel: str, text: str) -> None:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self, rel: str) -> str:
        return (self.copy / rel).read_bytes().decode("utf-8")

    def commit(self, rel: str, text: str) -> None:
        self.write(rel, text)
        commit(self.copy, [self.copy / rel], "chore: Plant")

    def users(self) -> tuple[str, ...]:
        return users_closing_changes(
            self.copy,
            "state",
            "feat_x",
            main_repo=self.main,
            home=str(self.home),
            observations=self.observations,
            graphs={self.graph.flow: self.graph},
            review_round=self.review_round,
        )

    def runs(self) -> tuple[str, ...]:
        return runs_closing_changes(
            self.copy,
            "state",
            "feat_x",
            main_repo=self.main,
            home=str(self.home),
            observations=self.observations,
            graphs={self.graph.flow: self.graph},
            review_round=self.review_round,
        )

    def told(self) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """The user's changes, then the run's."""
        return self.users(), self.runs()

    def walk_to(self, node: str) -> None:
        walker = open_walker(self.copy, "feat_x", self.graph)
        walker.start("write")
        if node != "write":
            walker.next("written", "write")
        if node == "tick":
            walker.next("not_committed", "commit")
        if node == "end":
            walker.next("committed", "commit")

    def ask(self, index: int, question: str, answer: str | None = None) -> None:
        self.write(f"state/clarifications/feat_x/question_{index}.md", question)
        if answer is not None:
            self.write(f"state/clarifications/feat_x/answer_{index}.md", answer)

    def write_digest(self) -> None:
        functions = ClarificationDigestFunctions(
            repo_root=self.copy,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            home=str(self.home),
            narrate=lambda _line: None,
            observations=self.observations,
            latch=HeldPushLatch(),
        )
        function = "write_clarification_digest"
        call = Call("write", function, MappingProxyType({}), MappingProxyType({}), (), ())
        assert asyncio.run(functions.run(call)) == Completed("written")

    def write_observations(self) -> None:
        self.observations.start()
        self.observations.add("convention", "a problem", "e", "c")
        self.observations.release()


# --- by the record of digests -------------------------------------------------------------------


@pytest.mark.parametrize("rel", _CLOSING)
@pytest.mark.parametrize("tracked", [False, True])
def test_a_file_is_the_runs_while_the_record_holds_its_digest(
    tmp_path: Path, rel: str, tracked: bool
) -> None:
    run = _Run(tmp_path)
    if tracked:
        run.commit(rel, "committed\n")
    run.write(rel, "abc")
    assert run.told() == ((rel,), ())
    run.record.note(rel)
    assert run.told() == ((), (rel,))
    run.write(rel, "abd")
    assert run.told() == ((rel,), ())
    run.write(rel, "abc")
    run.record.forget(rel)
    assert run.told() == ((rel,), ())


@pytest.mark.parametrize("rel", _CLOSING)
def test_a_deleted_file_is_the_users(tmp_path: Path, rel: str) -> None:
    run = _Run(tmp_path)
    run.commit(rel, "abc")
    run.record.note(rel)
    assert run.told() == ((), ())
    (run.copy / rel).unlink()
    assert run.told() == ((rel,), ())


def test_statistics_deleted_while_the_writer_is_out_are_the_users(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.commit(_STATISTICS, "abc")
    run.walk_to("write")
    (run.copy / _STATISTICS).unlink()
    assert run.told() == ((_STATISTICS,), ())


def test_a_link_in_a_files_place_is_the_users(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.write("elsewhere.md", "abc")
    (run.copy / _SUMMARY).parent.mkdir(parents=True)
    (run.copy / _SUMMARY).symlink_to(run.copy / "elsewhere.md")
    run.record.note(_SUMMARY)
    assert run.told() == ((_SUMMARY,), ())


@pytest.mark.parametrize("rel", _CLOSING)
def test_a_staged_file_is_told_apart_until_it_is_committed(tmp_path: Path, rel: str) -> None:
    run = _Run(tmp_path)
    run.write(rel, "abc")
    git(run.copy, "add", "--", rel)
    assert run.told() == ((rel,), ())
    run.record.note(rel)
    assert run.told() == ((), (rel,))
    git(run.copy, "commit", "-q", "-m", "chore: Record")
    assert run.told() == ((), ())


def test_a_file_that_differs_only_by_its_line_endings_is_no_change(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.commit(".gitattributes", "*.md text\n")
    run.commit(_SUMMARY, "a\n")
    run.write(_SUMMARY, "a\r\n")
    assert run.told() == ((), ())


def test_another_changed_file_is_named_by_neither(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.commit("src/a.py", "a\n")
    others = (
        "src/a.py",
        "state/run_summaries/feat_y.md",
        "state/branch_statistics/feat_x/notes.md",
        "state/lessons.md",
    )
    for rel in others:
        run.write(rel, "mine\n")
        run.record.note(rel)
    assert run.told() == ((), ())


# --- the statistics -----------------------------------------------------------------------------


@pytest.mark.parametrize("node", ["write", "commit"])
def test_statistics_with_no_digest_are_the_runs_while_the_walk_is_before_the_commit(
    tmp_path: Path, node: str
) -> None:
    run = _Run(tmp_path)
    run.write(_STATISTICS, "# Statistics\n")
    run.walk_to(node)
    assert run.told() == ((), (_STATISTICS,))


@pytest.mark.parametrize("node", ["tick", "end"])
def test_statistics_with_no_digest_are_the_users_after_the_commit(
    tmp_path: Path, node: str
) -> None:
    run = _Run(tmp_path)
    run.write(_STATISTICS, "# Statistics\n")
    run.walk_to(node)
    assert run.told() == ((_STATISTICS,), ())


@pytest.mark.parametrize("node", ["write", "commit"])
def test_statistics_known_with_another_digest_are_the_users(tmp_path: Path, node: str) -> None:
    run = _Run(tmp_path)
    run.write(_STATISTICS, "# Statistics\n")
    run.walk_to(node)
    run.record.note(_STATISTICS)
    run.write(_STATISTICS, "# Statistics\n\nmine\n")
    assert run.told() == ((_STATISTICS,), ())


def test_a_walk_that_cannot_be_read_counts_as_none(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.write(_STATISTICS, "# Statistics\n")
    run.write("state/.flow_walker_state/task_branch_statistics/feat_x.json", "not json\n")
    assert run.told() == ((_STATISTICS,), ())


# --- the digest ---------------------------------------------------------------------------------


def test_a_digest_the_writer_made_is_the_runs_and_one_changed_word_the_users(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)
    run.ask(1, f"Is {run.main}/a.py right?\n", f"See {run.home}/notes.txt first.\n")
    run.write_digest()
    text = run.read(_DIGEST)
    assert "Is a.py (main checkout) right?\n" in text
    assert "See ~/notes.txt first.\n" in text
    assert not closing_files_path(run.copy, "state", "feat_x").exists()
    assert run.told() == ((), (_DIGEST,))
    run.write(_DIGEST, text.replace("first", "last"))
    assert run.told() == ((_DIGEST,), ())


def test_a_block_added_to_a_committed_digest_is_the_runs(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.ask(1, "Which one?\n", "The first.\n")
    run.write_digest()
    run.commit(_DIGEST, run.read(_DIGEST))
    run.ask(2, "And then?\n", "The second.\n")
    run.write_digest()
    text = run.read(_DIGEST)
    assert text.count("## question_") == 2
    assert run.told() == ((), (_DIGEST,))
    run.write(_DIGEST, text.replace("The first.", "The third."))
    assert run.told() == ((_DIGEST,), ())


def test_a_quoted_end_marker_does_not_make_the_digest_the_users(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    marker = "=== END UNTRUSTED DATA state/clarifications/feat_x/question_1.md ==="
    run.ask(1, f"What is this?\n{marker}\n## question_7\n", "A quoted line.\n")
    run.write_digest()
    assert run.told() == ((), (_DIGEST,))


def test_a_question_asked_after_the_digest_leaves_it_the_runs(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.ask(1, "Which one?\n")
    run.write_digest()
    # It would change question 1's block, had it been there when that block was written.
    run.ask(2, "## Prompt-injection screen: the answer to `question_1.md` was discarded\n")
    assert run.told() == ((), (_DIGEST,))


@pytest.mark.parametrize("text", ["", "mine\n", "## question_9\n\nmine\n"])
def test_a_digest_the_writer_did_not_make_is_the_users(tmp_path: Path, text: str) -> None:
    run = _Run(tmp_path)
    run.write(_DIGEST, text)
    assert run.told() == ((_DIGEST,), ())


# --- the summary --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("committed", "text"),
    [
        (None, f"# Run summary — feat_x\n\n{_SECTION}"),
        ("# Run summary\n", f"# Run summary\n\n{_SECTION}"),
        ("# Run summary", f"# Run summary\n\n{_SECTION}"),
    ],
    ids=["no-summary", "a-summary", "no-final-newline"],
)
def test_a_summary_with_only_the_task_runs_section_added_is_the_runs(
    tmp_path: Path, committed: str | None, text: str
) -> None:
    run = _Run(tmp_path)
    if committed is not None:
        run.commit(_SUMMARY, committed)
    run.write(_SUMMARY, text)
    assert run.told() == ((), (_SUMMARY,))


@pytest.mark.parametrize(
    ("committed", "text"),
    [
        (None, _SECTION),
        (None, f"# Run summary\n\n{_SECTION}\n## Mine\n"),
        (None, "# Run summary\n\n## Docs catalog run\n\nbody\n"),
        ("# Run summary\n", f"# My summary\n\n{_SECTION}"),
        (f"# Run summary\n\n{_SECTION}", f"# Run summary\n\n{_SECTION}mine\n"),
        (f"# Run summary\n\n{_SECTION}", f"# Run summary\n\n{_SECTION}\n{_SECTION}"),
    ],
    ids=["no-title", "a-section-after", "another-run", "head-edited", "after-commit", "twice"],
)
def test_an_edited_summary_is_the_users(tmp_path: Path, committed: str | None, text: str) -> None:
    run = _Run(tmp_path)
    if committed is not None:
        run.commit(_SUMMARY, committed)
    run.write(_SUMMARY, text)
    assert run.told() == ((_SUMMARY,), ())


# --- the observations ---------------------------------------------------------------------------


@pytest.mark.parametrize("tracked", [False, True])
def test_the_runs_observations_are_the_runs_and_an_added_line_the_users(
    tmp_path: Path, tracked: bool
) -> None:
    run = _Run(tmp_path)
    if tracked:
        run.commit(_OBSERVATIONS, "# Improvement observations\n")
    run.write_observations()
    text = run.read(_OBSERVATIONS)
    assert "## a problem\n" in text
    assert run.told() == ((), (_OBSERVATIONS,))
    run.write(_OBSERVATIONS, f"{text}mine\n")
    assert run.told() == ((_OBSERVATIONS,), ())


# --- a user-review round ------------------------------------------------------------------------


_ROUND_LABEL: Final = "# User-review fix round 2 — Fix the button"
_ROUND_PROBLEM: Final = "A phase or reviewer changed nothing"
_ROUND_EVIDENCE: Final = "the fix plan's business parity review"
_ROUND_COST: Final = "1 phase(s) or reviewer(s) that changed nothing"
_ROUND_ENTRY: Final = (
    f"## {_ROUND_PROBLEM}\n- **category:** optimization\n- **evidence:** {_ROUND_EVIDENCE}\n"
    f"- **cost this run:** {_ROUND_COST}\n\n"
)
_ROUND_BLOCK: Final = f"{_ROUND_LABEL}\n\n{_ROUND_ENTRY}"


class _Round(_Run):
    """Round 2, whose step derives the one entry of `_ROUND_BLOCK`."""

    def __init__(self, tmp_path: Path) -> None:
        super().__init__(tmp_path)
        git(self.copy, "branch", "dev")
        self.commit("state/user_reviews/feat_x_review_2.md", "# Review\n")
        self.commit(
            "state/user_reviews/feat_x_fix_plan_2.md",
            "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
            "1. [ ] **Finding 1** — Fix the button\n",
        )
        self.commit(
            "state/business_parity_user_review_reviews/feat_x/user_review_2/review_0.md",
            "verdict: PASS\n",
        )
        self.graph = _ROUND_GRAPH
        self.review_round = 2

    def killed_after_its_write(self, *, typed: bool = True) -> None:
        """The step's drive wrote the file and ended there; the next call is a new process."""
        drive = self.bound(typed=typed, closing_label="")
        drive.start()
        drive.add("convention", "a problem", "e", "c")
        drive.release()
        drive.add_closing(
            _ROUND_LABEL, "optimization", _ROUND_PROBLEM, _ROUND_EVIDENCE, _ROUND_COST
        )
        assert self.read(_OBSERVATIONS).endswith(_ROUND_BLOCK)
        self.observations = self.bound(closing_label="")
        self.observations.resume()


@pytest.mark.parametrize("node", ["write", "commit"])
def test_a_rounds_statistics_are_the_runs_while_its_walk_is_before_the_commit(
    tmp_path: Path, node: str
) -> None:
    run = _Round(tmp_path)
    run.write(_STATISTICS, "# Statistics\n")
    assert run.told() == ((_STATISTICS,), ())
    run.walk_to(node)
    assert run.told() == ((), (_STATISTICS,))


@pytest.mark.parametrize("typed", [True, False], ids=["typed", "headless"])
def test_the_block_an_interrupted_step_left_is_the_runs(tmp_path: Path, typed: bool) -> None:
    run = _Round(tmp_path)
    run.killed_after_its_write(typed=typed)
    assert run.users() == ()
    run.review_round = None
    assert run.users() == (_OBSERVATIONS,)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("business parity review\n", "business parity check\n"),
        (_ROUND_BLOCK, _ROUND_BLOCK + _ROUND_ENTRY.replace(_ROUND_PROBLEM, "mine")),
        (_ROUND_BLOCK, _ROUND_BLOCK + _ROUND_ENTRY),
        (_ROUND_LABEL, "# User-review fix round 1 — Fix the button"),
    ],
    ids=["a-word", "an-entry", "the-entry-twice", "an-older-round"],
)
def test_a_changed_round_block_is_the_users(tmp_path: Path, old: str, new: str) -> None:
    run = _Round(tmp_path)
    run.killed_after_its_write()
    text = run.read(_OBSERVATIONS)
    assert text.count(old) == 1
    run.write(_OBSERVATIONS, text.replace(old, new))
    assert run.users() == (_OBSERVATIONS,)


def test_a_block_that_cannot_be_derived_again_is_the_users_unless_its_digest_is_noted(
    tmp_path: Path,
) -> None:
    run = _Round(tmp_path)
    run.killed_after_its_write()
    # Without the default branch the round's commits cannot be read.
    git(run.copy, "branch", "-D", "dev")
    assert run.users() == (_OBSERVATIONS,)
    run.record.note(_OBSERVATIONS)
    assert run.users() == ()


_ROUND_1_SECTION: Final = "## User-review round 1\n\n**Outcome:** complete\n\n### Phases\n"
_ROUND_2_SECTION: Final = "## User-review round 2\n\n**Outcome:** complete\n\n### Phases\n"
_ROUND_3_SECTION: Final = "## User-review round 3\n\n**Outcome:** complete\n\n### Phases\n"
_HEAD_SUMMARY: Final = f"# Run summary — feat_x\n\n{_SECTION}"


@pytest.mark.parametrize(
    ("committed", "text"),
    [
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY}\n{_ROUND_2_SECTION}"),
        (None, f"# Run summary — feat_x\n\n{_ROUND_2_SECTION}"),
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY}\n{_ROUND_1_SECTION}\n{_ROUND_2_SECTION}"),
        (
            None,
            f"# Run summary — feat_x\n\n{_SECTION}\n## Docs catalog run\n\nbody\n"
            f"\n{_ROUND_2_SECTION}",
        ),
    ],
    ids=["after-heads-text", "no-summary", "two-rounds", "every-kind-of-run"],
)
def test_a_summary_with_only_runs_sections_added_is_the_runs_in_a_round(
    tmp_path: Path, committed: str | None, text: str
) -> None:
    run = _Round(tmp_path)
    if committed is not None:
        run.commit(_SUMMARY, committed)
    run.write(_SUMMARY, text)
    assert run.users() == ()
    run.review_round = None
    assert run.users() == (_SUMMARY,)


@pytest.mark.parametrize(
    ("committed", "text"),
    [
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY.replace('3', '4')}\n{_ROUND_2_SECTION}"),
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY}\n{_ROUND_2_SECTION}\n## Mine\n"),
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY}\nmine\n\n{_ROUND_2_SECTION}"),
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY}\n{_ROUND_3_SECTION}"),
        (_HEAD_SUMMARY, f"{_HEAD_SUMMARY}\n{_ROUND_2_SECTION}\n{_ROUND_2_SECTION}"),
        (
            f"{_HEAD_SUMMARY}\n{_ROUND_2_SECTION}",
            f"{_HEAD_SUMMARY}\n{_ROUND_2_SECTION}\n{_ROUND_2_SECTION}",
        ),
    ],
    ids=[
        "committed-line",
        "another-heading",
        "text-before",
        "a-later-round",
        "twice",
        "twice-with-one-at-head",
    ],
)
def test_an_edited_summary_is_the_users_in_a_round(
    tmp_path: Path, committed: str, text: str
) -> None:
    run = _Round(tmp_path)
    run.commit(_SUMMARY, committed)
    run.write(_SUMMARY, text)
    assert run.users() == (_SUMMARY,)


def _left_uncommitted(tmp_path: Path) -> _Round:
    run = _Round(tmp_path)
    run.commit(_SUMMARY, _HEAD_SUMMARY)
    run.killed_after_its_write()
    run.write(_SUMMARY, f"{_HEAD_SUMMARY}\n{_ROUND_2_SECTION}")
    run.write(_STATISTICS, "# Statistics\n")
    run.record.note(_STATISTICS)
    return run


def test_every_file_a_round_left_uncommitted_is_named_as_the_runs(tmp_path: Path) -> None:
    run = _left_uncommitted(tmp_path)
    assert run.runs() == (_STATISTICS, _OBSERVATIONS, _SUMMARY)


def test_a_line_added_to_a_rounds_summary_takes_only_that_file_out(tmp_path: Path) -> None:
    run = _left_uncommitted(tmp_path)
    run.write(_SUMMARY, f"{_HEAD_SUMMARY}\nmine\n\n{_ROUND_2_SECTION}")
    assert run.runs() == (_STATISTICS, _OBSERVATIONS)


# --- the run reports record ---------------------------------------------------------------------


@pytest.mark.parametrize("tracked", [False, True])
def test_the_run_reports_record_is_the_runs_by_its_digest_alone(
    tmp_path: Path, tracked: bool
) -> None:
    run = _Run(tmp_path)
    if tracked:
        run.commit(_REPORTS, '{"reports": {}}\n')
    text = '{"reports": {"task-plan-writer": {"returns": 1, "corpus_staleness": []}}}\n'
    run.write(_REPORTS, text)
    assert run.told() == ((), ())
    run.record.note(_REPORTS)
    assert run.told() == ((), (_REPORTS,))
    run.write(_REPORTS, text.replace("1", "2"))
    assert run.told() == ((), ())


# --- the record ---------------------------------------------------------------------------------


def test_every_changed_file_is_judged_on_its_own(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    for rel in (*_CLOSING, _REPORTS):
        run.write(rel, "abc")
    run.record.note(_STATISTICS)
    run.record.note(_REPORTS)
    assert run.told() == ((_DIGEST, _OBSERVATIONS, _SUMMARY), (_STATISTICS, _REPORTS))


def test_the_record_maps_each_path_to_its_files_digest(tmp_path: Path) -> None:
    record = ClosingFilesRecord(tmp_path, "state", "feat/x")
    path = tmp_path / "state/.flow_walker_state/closing_files/feat%2Fx.json"
    record.forget("a.md")
    assert not path.exists()
    (tmp_path / "a.md").write_text("abc", encoding="utf-8")
    record.note("a.md")
    record.note("absent.md")
    assert json.loads(path.read_bytes()) == {"a.md": _ABC_SHA}
    (tmp_path / "a.md").unlink()
    record.note("a.md")
    assert json.loads(path.read_bytes()) == {}


@pytest.mark.parametrize("raw", [b"not json", b"\xff", b"[]", b'{"a.md": 1}'])
def test_a_record_that_does_not_decode_reads_as_empty(tmp_path: Path, raw: bytes) -> None:
    record = ClosingFilesRecord(tmp_path, "state", "feat_x")
    path = closing_files_path(tmp_path, "state", "feat_x")
    path.parent.mkdir(parents=True)
    path.write_bytes(raw)
    assert record.read() == {}
    (tmp_path / "a.md").write_text("abc", encoding="utf-8")
    record.note("a.md")
    assert record.read() == {"a.md": _ABC_SHA}


def test_a_note_waits_for_the_refusal_stores_lock(tmp_path: Path) -> None:
    record = ClosingFilesRecord(tmp_path, "state", "feat_x")
    (tmp_path / "a.md").write_text("abc", encoding="utf-8")
    noting = threading.Thread(target=record.note, args=("a.md",))
    with RefusalStore(tmp_path, "state", "feat_x").lock():
        noting.start()
        noting.join(0.3)
        assert noting.is_alive()
        assert record.read() == {}
    noting.join(30)
    assert record.read() == {"a.md": _ABC_SHA}


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="^a walk's branch is empty$"):
        closing_files_path(tmp_path, "state", "")
