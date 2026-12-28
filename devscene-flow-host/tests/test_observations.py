"""The rule this file exists to enforce: the branch's observations file is created by
`Observations.start`, holds every entry as soon as `add`, `put`, `add_once` or `add_note` returns,
the last skipping only an entry equal in all four lines to one the file or the record holds, and is
committed by `commit` and `finish` as the `observations` artifact. It keeps what it held before the
drive, then one `# Run driver — <ts>` section once the drive has an entry, then the closing
`# Task run (Phase D)` label once, at the end, with every machine path rewritten; a target with an
empty closing label writes none and leaves one the file holds where it is. An entry not yet
committed is also in a record outside the run copy, so the next object bound to that record puts it
back exactly once whatever became of the file. A drive has one entry of refused calls and one of
reported stale documents, the second without what the file already held, and one table of its agent
sessions, each on disk as `running` until it ends; a session a killed drive left running is in the
next object's `interrupted()`. A drive that redoes work, after such a session or after a first
restore that changed something, has one entry that says so. A failed write and a refused commit are
one log line each and never an exception, and a refused commit leaves a tracked file at its
committed text. After a ref lock, which leaves the refused file staged, one more wrapper call with
no flip and no push stages the committed text, so the index matches `HEAD` for the file; any other
refusal, an untracked file and an object bound to nothing make no further call. An entry held
under a round label follows this drive's section, or ends that label's block where the earlier text
holds it, once per heading in that block; it is never in the record, `finish` commits the file
without it until `commit` has landed it, and `start` drops a round block `HEAD` does not hold.

With `users_checkout`, one drive is spread over several objects bound to one record: together they
give the text one headless drive gives, the file stays as it was until `release`, `commit` or
`finish`, sessions are numbered from 1 across the calls, either route takes over what the other
left with every entry once, and `users_edit` tells the user's change of the file from the run's, a
change `finish` leaves alone. An uncommitted round block is the run's only as the given label and
entries make it, or as this drive wrote it, and `finish` then drops it. `hand_over` writes the
entries into the file once, commits nothing and keeps an uncommitted round block; what it handed
over is dropped from the record by the next start or resume once `HEAD`'s ledger has `R5o` resolved,
and taken over with every entry once before that.

Every repository, wrapper, record, main checkout and home directory is planted under `tmp_path`,
with the machine's `git` configuration shut out; the wrapper logs its argument vector and commits
the file for real. Every expected value is a literal written from the task plan's contract, never
taken from the code under test.

Deliberately not covered:
- The rewrite's own rules: `tests/test_machine_paths.py`.
- Which driver events become observations, and finishing on every exit: the driver's suites.
- The real `commit-on-branch.sh`, `commit_artifact`'s exit mapping and the ref-lock retry:
  `tests/test_commit_points.py`.
"""

import asyncio
import json
import os
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from devscene_flow_host.host.commit_points import CommitPointError
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.run_control import BACKOFF_ENV
from round_fixtures import commit, git

_REL = "state/improvement_observations/feat_x.md"
_HEADING = "# Run driver — 2026-11-27T10:00:00Z\n\n"
_LATER_HEADING = "# Run driver — 2026-11-27T11:00:00Z\n\n"
_LABEL = "# Task run (Phase D)\n"
_CALL = "--artifact observations --push"
_REFUSED = (
    f"observations: the commit of '{_REL}' failed: "
    "commit-on-branch.sh --artifact observations exited 1: refused"
)
_LOCKED = (
    f"observations: the commit of '{_REL}' failed: "
    "commit-on-branch.sh --artifact observations exited 4: a ref lock is held"
)
_RESTAGE = "--artifact observations"
_WRAPPER = """#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
repo="$2"
shift 2
printf '%s\\n' "$*" >>"$here/calls.log"
if [ -e "$here/refuse" ]; then echo 'error: refused'; exit 1; fi
left="$(cat "$here/locks" 2>/dev/null || echo 0)"
if [ "$left" -gt 0 ]; then
  echo "$((left - 1))" >"$here/locks"
  git -C "$repo" add -- state/improvement_observations
  echo 'error: a ref lock is held'
  exit 4
fi
git -C "$repo" add -- state/improvement_observations
if git -C "$repo" diff --cached --quiet; then echo 'error: nothing to commit'; exit 3; fi
git -C "$repo" -c user.name=r -c user.email=r@r commit -q -m observations
echo "commit_sha: $(git -C "$repo" rev-parse HEAD)"
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _entry(problem: str, *, evidence: str = "e", category: str = "convention") -> str:
    return (
        f"## {problem}\n- **category:** {category}\n- **evidence:** {evidence}\n"
        "- **cost this run:** c\n\n"
    )


class _Branch:
    def __init__(self, tmp_path: Path) -> None:
        self.worktree = tmp_path / "wt"
        self.main = tmp_path / "main"
        self.home = tmp_path / "home"
        self.record = tmp_path / "logs" / "run" / "observations.json"
        self.wrapper = tmp_path / "bin" / "commit-on-branch.sh"
        self.file = self.worktree / _REL
        self.lines: list[str] = []
        self.closing_label = "# Task run (Phase D)"
        for directory in (self.worktree, self.main, self.home, self.wrapper.parent):
            directory.mkdir()
        self.wrapper.write_text(_WRAPPER, encoding="utf-8")
        git(self.worktree, "init", "-q", "-b", "feat_x")
        (self.worktree / "seed").write_text("seed\n", encoding="utf-8")
        commit(self.worktree, [self.worktree / "seed"], "seed")

    def track(self, text: str) -> None:
        self.file.parent.mkdir(parents=True)
        self.file.write_text(text, encoding="utf-8")
        commit(self.worktree, [self.file], "observations")

    def bound(self, hour: int = 10, *, typed: bool = False) -> Observations:
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.worktree,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=self.wrapper,
                record=self.record,
                home=str(self.home),
                now=datetime(2026, 11, 27, hour, 0, 0, tzinfo=UTC),
                log=self.lines.append,
                closing_label=self.closing_label,
                users_checkout=typed,
            )
        )
        return observations

    def typed_run(self, hour: int = 10) -> Observations:
        observations = self.bound(hour, typed=True)
        observations.start()
        return observations

    def returned(self, hour: int = 11) -> Observations:
        """The next call of the drive, a later process with a later time."""
        observations = self.bound(hour, typed=True)
        observations.resume()
        return observations

    def started(self, hour: int = 10) -> Observations:
        observations = self.bound(hour)
        observations.start()
        return observations

    def lock(self, times: int) -> None:
        (self.wrapper.parent / "locks").write_text(f"{times}\n", encoding="utf-8")

    @property
    def index_matches_head(self) -> bool:
        staged = subprocess.run(
            ["git", "-C", str(self.worktree), "diff", "--cached", "--quiet", "--", _REL],
            check=False,
        )
        return staged.returncode == 0

    def refuse(self, refused: bool) -> None:
        marker = self.wrapper.parent / "refuse"
        if refused:
            marker.touch()
        else:
            marker.unlink()

    @property
    def text(self) -> str:
        return self.file.read_text(encoding="utf-8")

    @property
    def committed(self) -> str:
        return git(self.worktree, "show", f"HEAD:{_REL}")

    @property
    def recorded(self) -> object:
        return json.loads(self.record.read_text(encoding="utf-8"))

    @property
    def calls(self) -> list[str]:
        log = self.wrapper.parent / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


# --- the entries --------------------------------------------------------------------------------


def test_an_unknown_category_is_refused() -> None:
    with pytest.raises(ValueError, match="^'idea' is not an observation category$"):
        Observations().add("idea", "p", "e", "c")


def test_an_empty_problem_is_refused() -> None:
    with pytest.raises(ValueError, match="^an observation needs a problem statement$"):
        Observations().add("convention", "", "e", "c")


def test_a_multi_line_text_is_flattened(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.started().add("tooling-gap", "first\nsecond\r\nthird", "ev\nidence", "one\rtwo")
    assert branch.text == (
        _HEADING + "## first second  third\n"
        "- **category:** tooling-gap\n"
        "- **evidence:** ev idence\n"
        "- **cost this run:** one two\n"
        "\n" + _LABEL
    )


def test_a_text_that_is_not_encodable_is_still_written(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.started().add("convention", "p", "a\ud800b", "c")
    assert branch.text == _HEADING + _entry("p", evidence="a?b") + _LABEL
    assert branch.lines == []


def test_put_replaces_the_entry_of_its_key_in_place(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.put("k", "convention", "counted", "1", "c")
    observations.add("convention", "other", "e", "c")
    observations.put("k", "convention", "counted", "2", "c")
    assert branch.text == _HEADING + _entry("counted", evidence="2") + _entry("other") + _LABEL


def test_add_once_skips_a_problem_the_file_already_has(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track(_HEADING + _entry("held") + _LABEL)
    observations = branch.started(11)
    assert observations.add_once("convention", "held", "other evidence", "c") is False
    assert branch.text == _HEADING + _entry("held") + _LABEL
    assert observations.add_once("convention", "new", "e", "c") is True
    assert observations.add_once("convention", "new", "e", "c") is False
    assert branch.text == _HEADING + _entry("held") + _LATER_HEADING + _entry("new") + _LABEL


def test_add_note_skips_only_an_entry_equal_in_all_four_lines(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    held = _HEADING + _entry("held")
    branch.track(held + _LABEL)
    observations = branch.started(11)
    assert observations.add_note("convention", "held", "e", "c") is False
    assert branch.text == held + _LABEL
    assert observations.add_note("convention", "held", "other", "c") is True
    assert observations.add_note("convention", "held", "other", "c") is False
    assert observations.add_note("tooling-gap", "held", "e", "c") is True
    own = _entry("held", evidence="other") + _entry("held", category="tooling-gap")
    assert branch.text == held + _LATER_HEADING + own + _LABEL
    assert branch.recorded == {"text": _LATER_HEADING + own}


@pytest.mark.parametrize("readable", [True, False])
def test_add_note_skips_an_entry_a_killed_drive_left(tmp_path: Path, readable: bool) -> None:
    branch = _Branch(tmp_path)
    evidence = f"{branch.worktree}/a.py"
    assert branch.started().add_note("convention", "p", evidence, "c") is True
    if not readable:
        branch.file.unlink()
        branch.file.mkdir()
    observations = branch.started(11)
    assert observations.add_note("convention", "p", evidence, "c") is False
    assert branch.recorded == {"text": _HEADING + _entry("p", evidence="a.py")}


def test_add_note_after_resume_skips_what_the_drive_holds(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.typed_run()
    assert first.add_note("convention", "landed", "e", "c") is True
    asyncio.run(first.commit())
    assert first.add_note("convention", "waiting", "e", "c") is True
    later = branch.returned()
    assert later.add_note("convention", "landed", "e", "c") is False
    assert later.add_note("convention", "waiting", "e", "c") is False
    assert later.add_note("convention", "waiting", "other", "c") is True
    later.release()
    own = _entry("landed") + _entry("waiting") + _entry("waiting", evidence="other")
    assert branch.text == _HEADING + own + _LABEL


# --- the drive's tallies ------------------------------------------------------------------------


def _stale(evidence: str, cost: str) -> str:
    return (
        "## The plan writer reported stale or missing conventions documents\n"
        "- **category:** tooling-gap\n"
        f"- **evidence:** {evidence}\n"
        f"- **cost this run:** {cost}\n\n"
    )


def test_refused_calls_are_one_entry_per_drive(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.count_refused("task-plan-writer", 1)
    observations.count_refused("layer-implementer", 1)
    observations.count_refused("layer-implementer", 2)
    assert branch.text == (
        _HEADING + "## Agent sessions had refused tool calls\n"
        "- **category:** tooling-gap\n"
        "- **evidence:** layer-implementer: 3 call(s) in 2 session(s); "
        "task-plan-writer: 1 call(s) in 1 session(s)\n"
        "- **cost this run:** 4 refused tool call(s)\n\n" + _LABEL
    )


def test_each_stale_item_is_reported_once(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.started()
    first.report_stale([])
    assert branch.text == _HEADING + _LABEL
    in_worktree = f"stale-rule: {branch.worktree}/docs/a.md\nis wrong"
    first.report_stale([in_worktree, "undescribed-layer: b", in_worktree])
    first.report_stale(["undescribed-layer: b"])
    held = _HEADING + _stale(
        "stale-rule: docs/a.md is wrong; undescribed-layer: b", "2 reported item(s)"
    )
    assert branch.text == held + _LABEL
    later = branch.started(11)
    later.report_stale([in_worktree])
    assert branch.text == held + _LABEL
    later.report_stale(["undescribed-layer: b", "stale-rule: c"])
    assert branch.text == (
        held + _LATER_HEADING + _stale("stale-rule: c", "1 reported item(s)") + _LABEL
    )


# --- the session table --------------------------------------------------------------------------


def _sessions(rows: str, count: int) -> str:
    return (
        "## Agent sessions of this drive\n"
        "- **category:** flow-efficiency\n"
        f"- **evidence:** seq node agent attempt result duration cost: {rows}\n"
        f"- **cost this run:** {count} agent session(s)\n\n"
    )


def test_a_session_is_in_the_file_while_it_runs_and_its_row_is_replaced_when_it_ends(
    tmp_path: Path,
) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.session_started(1, "write", "writer")
    observations.session_started(2, "review", "reviewer")
    table = _sessions("1 write writer running; 2 review reviewer running", 2)
    assert branch.text == _HEADING + table + _LABEL
    assert branch.recorded == {
        "text": _HEADING + table,
        "running": ["write (writer)", "review (reviewer)"],
    }
    observations.session_ended(1, "1 write writer 1/3 done 12s 0.5")
    table = _sessions("1 write writer 1/3 done 12s 0.5; 2 review reviewer running", 2)
    assert branch.text == _HEADING + table + _LABEL
    assert branch.recorded == {"text": _HEADING + table, "running": ["review (reviewer)"]}


def test_an_end_with_no_started_row_is_appended(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.session_ended(None, "- write writer 1/3 failed - -")
    observations.session_ended(None, "- write writer 2/3 failed - -")
    observations.session_ended(4, "4 write writer 3/3 done 1s -")
    rows = (
        "- write writer 1/3 failed - -; - write writer 2/3 failed - -; 4 write writer 3/3 done 1s -"
    )
    assert branch.text == _HEADING + _sessions(rows, 3) + _LABEL


def test_the_next_drive_names_the_sessions_a_killed_drive_left_running(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.started()
    first.session_started(1, "write", "writer")
    first.session_started(2, "review", "reviewer")
    first.session_ended(1, "1 write writer 1/3 done 12s 0.5")
    assert first.interrupted() == ()
    later = branch.started(11)
    assert later.interrupted() == ("review (reviewer)",)
    later.session_started(3, "fix", "fixer")
    assert later.interrupted() == ("review (reviewer)",)
    killed = _sessions("1 write writer 1/3 done 12s 0.5; 2 review reviewer running", 2)
    own = _redone(_KILLED) + _sessions("3 fix fixer running", 1)
    assert branch.text == _HEADING + killed + _LATER_HEADING + own + _LABEL
    assert branch.started(12).interrupted() == ("fix (fixer)",)


def test_a_drive_whose_sessions_all_ended_interrupts_nothing(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.started()
    first.session_started(1, "write", "writer")
    first.session_ended(1, "1 write writer 1/3 done 12s 0.5")
    assert branch.record.exists()
    assert branch.started(11).interrupted() == ()


def test_a_landed_commit_leaves_nothing_interrupted(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.started()
    first.session_started(1, "write", "writer")
    asyncio.run(first.finish())
    assert not branch.record.exists()
    assert branch.started(11).interrupted() == ()


# --- the work redone after a resume -------------------------------------------------------------


_KILLED = "still running when the last drive was killed: review (reviewer)"
_RESTORED = "restored: 2 tracked, 1 untracked"


def _redone(evidence: str) -> str:
    return (
        "## Work was redone after a resume\n"
        "- **category:** flow-efficiency\n"
        f"- **evidence:** {evidence}\n"
        "- **cost this run:** the uncommitted work is done again\n\n"
    )


def _resumed(tmp_path: Path, *sessions: str) -> tuple[_Branch, Observations]:
    branch = _Branch(tmp_path)
    branch.track(_HEADING + _entry("held") + _LABEL)
    branch.record.parent.mkdir(parents=True)
    branch.record.write_text(
        json.dumps({"text": _HEADING + _entry("held"), "running": sessions}), encoding="utf-8"
    )
    return branch, branch.started(11)


def _after_held(entries: str) -> str:
    return _HEADING + _entry("held") + _LATER_HEADING + entries + _LABEL


def test_a_kill_and_a_changed_restore_are_one_entry_with_both_facts(tmp_path: Path) -> None:
    branch, observations = _resumed(tmp_path, "review (reviewer)")
    observations.note_restore(_RESTORED)
    assert branch.text == _after_held(_redone(f"{_KILLED}; {_RESTORED}"))


def test_a_kill_alone_is_one_entry_naming_every_session(tmp_path: Path) -> None:
    branch, observations = _resumed(tmp_path, "review (reviewer)", "fix (fixer)")
    expected = _after_held(_redone(f"{_KILLED}, fix (fixer)"))
    assert branch.text == expected
    observations.note_restore(None)
    assert branch.text == expected


def test_a_changed_restore_alone_is_one_entry_holding_the_first_line(tmp_path: Path) -> None:
    branch, observations = _resumed(tmp_path)
    observations.note_restore(_RESTORED)
    observations.note_restore("restored: 5 tracked, 0 untracked")
    assert branch.text == _after_held(_redone(_RESTORED))


def test_a_clean_resume_adds_no_redone_entry(tmp_path: Path) -> None:
    branch, observations = _resumed(tmp_path)
    observations.note_restore(None)
    assert branch.text == _HEADING + _entry("held") + _LABEL


# --- the file -----------------------------------------------------------------------------------


def test_start_creates_the_file_before_any_entry(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.bound()
    assert not branch.file.exists()
    observations.start()
    assert branch.file.read_bytes() == (
        b"# Run driver \xe2\x80\x94 2026-11-27T10:00:00Z\n\n# Task run (Phase D)\n"
    )
    assert branch.file.stat().st_mode & 0o777 == 0o644
    assert not branch.record.exists()


def test_an_entry_is_on_disk_when_add_returns(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "one", "e", "c")
    assert branch.text == _HEADING + _entry("one") + _LABEL
    assert branch.recorded == {"text": _HEADING + _entry("one")}
    observations.add("convention", "two", "e", "c")
    assert branch.text == _HEADING + _entry("one") + _entry("two") + _LABEL


def test_entries_added_from_concurrent_tasks_are_all_present(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()

    async def reviewer(problem: str, mine: asyncio.Event, other: asyncio.Event) -> None:
        mine.set()
        await other.wait()
        observations.add("convention", problem, "e", "c")

    async def both() -> None:
        one, two = asyncio.Event(), asyncio.Event()
        await asyncio.gather(reviewer("one", one, two), reviewer("two", two, one))

    asyncio.run(both())
    assert branch.text.count(_entry("one")) == 1
    assert branch.text.count(_entry("two")) == 1


def test_a_drive_with_no_entry_adds_no_heading(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track(_HEADING + _entry("held") + _LABEL)
    asyncio.run(branch.started(11).finish())
    assert branch.text == _HEADING + _entry("held") + _LABEL
    assert branch.calls == [_CALL]
    assert branch.lines == []


def test_the_closing_label_moves_to_the_end(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track("# Improvement observations\n\nearlier\n\n# Task run (Phase D)\n\n\n")
    branch.started().add("convention", "p", "e", "c")
    assert branch.text == (
        "# Improvement observations\n\nearlier\n\n" + _HEADING + _entry("p") + _LABEL
    )


def test_an_empty_closing_label_writes_no_label(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    observations = branch.started()
    assert branch.text == _HEADING
    observations.add("convention", "p", "e", "c")
    assert branch.text == _HEADING + _entry("p")


def test_an_empty_closing_label_leaves_the_files_own_label_where_it_is(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    held = _HEADING + _entry("held") + _LABEL
    branch.track(held)
    observations = branch.started(11)
    assert branch.text == held
    observations.add("convention", "one", "e", "c")
    first = held + "\n" + _LATER_HEADING + _entry("one")
    assert branch.text == first
    branch.started(12).add("convention", "two", "e", "c")
    assert branch.text == first + "# Run driver — 2026-11-27T12:00:00Z\n\n" + _entry("two")


def test_each_needle_is_rewritten_and_any_other_path_scrubbed(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.started().add(
        "shared-state",
        f"see {branch.worktree}/src/a.py and {branch.worktree} here",
        f"`{branch.main}/docs/x.md` and ({branch.main}) and /elsewhere/deep/z.log",
        f"{branch.home}/.config/y, {branch.home}",
    )
    entry = (
        "## see src/a.py and . here\n"
        "- **category:** shared-state\n"
        "- **evidence:** `docs/x.md (main checkout)` and (. (main checkout)) and "
        "z.log (machine path)\n"
        "- **cost this run:** ~/.config/y, ~\n\n"
    )
    assert branch.text == _HEADING + entry + _LABEL
    assert branch.recorded == {"text": _HEADING + entry}


def test_a_path_the_file_held_is_rewritten_with_it_but_only_under_a_needle(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track(f"at {branch.worktree}x and /elsewhere/deep/z.log\n")
    branch.started().add("convention", "p", "e", "c")
    assert branch.text == (
        "at (machine path)x and /elsewhere/deep/z.log\n\n" + _HEADING + _entry("p") + _LABEL
    )


# --- an object bound to nothing -----------------------------------------------------------------


def test_an_unbound_object_keeps_its_entries_and_does_nothing() -> None:
    observations = Observations()
    observations.start()
    observations.add("convention", "p", "e", "c")
    assert observations.add_once("convention", "p", "e", "c") is False
    asyncio.run(observations.finish())
    with pytest.raises(CommitPointError, match="^the observations are bound to no branch$"):
        asyncio.run(observations.commit())


def test_finish_before_start_does_nothing_without_an_entry(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    asyncio.run(branch.bound().finish())
    assert not branch.file.exists()
    assert branch.calls == []


def test_finish_before_start_commits_a_held_entry(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.bound()
    observations.add("convention", "p", "e", "c")
    assert not branch.file.exists()
    asyncio.run(observations.finish())
    assert branch.committed == _HEADING + _entry("p") + _LABEL
    assert branch.calls == [_CALL]


# --- the record, after a killed drive -----------------------------------------------------------


@pytest.mark.parametrize("left", ["untouched", "reset", "removed"])
def test_an_entry_a_killed_drive_left_is_there_once(tmp_path: Path, left: str) -> None:
    branch = _Branch(tmp_path)
    committed = "# Improvement observations\n\n"
    branch.track(committed)
    branch.started().add("convention", "cut off", "e", "c")
    if left == "reset":
        branch.file.write_text(committed, encoding="utf-8")
    elif left == "removed":
        branch.file.unlink()
    observations = branch.started(11)
    before = "" if left == "removed" else committed
    assert branch.text == before + _HEADING + _entry("cut off") + _LABEL
    observations.add("convention", "next", "e", "c")
    asyncio.run(observations.finish())
    assert branch.committed == (
        before + _HEADING + _entry("cut off") + _LATER_HEADING + _entry("next") + _LABEL
    )
    assert not branch.record.exists()
    assert branch.lines == []


def test_an_entry_lost_after_a_commit_returns_under_its_own_heading(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "landed", "e", "c")
    asyncio.run(observations.commit())
    observations.add("convention", "cut off", "e", "c")
    assert branch.recorded == {"text": _HEADING + _entry("cut off")}
    branch.file.write_text(branch.committed, encoding="utf-8")
    branch.started(11)
    assert branch.text == _HEADING + _entry("landed") + _entry("cut off") + _LABEL


def test_the_same_entry_of_an_earlier_drive_does_not_hide_a_lost_one(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    committed = _HEADING + _entry("p") + _LABEL
    branch.track(committed)
    branch.started(11).add("convention", "p", "e", "c")
    branch.file.write_text(committed, encoding="utf-8")
    branch.started(12)
    assert branch.text == _HEADING + _entry("p") + _LATER_HEADING + _entry("p") + _LABEL


def test_a_lost_entry_goes_before_a_later_section(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track(_HEADING + _entry("held") + "# Task run (Phase D)\n\n" + _entry("engine"))
    branch.record.parent.mkdir(parents=True)
    branch.record.write_text(json.dumps({"text": _HEADING + _entry("lost")}), encoding="utf-8")
    branch.started(11)
    assert branch.text == (
        _HEADING
        + _entry("held")
        + _entry("lost")
        + "# Task run (Phase D)\n\n"
        + _entry("engine")
        + _LABEL
    )


@pytest.mark.parametrize("raw", [b"{", b"\xff", b"[]", b'{"text": 1}'])
def test_an_unreadable_record_is_logged_and_ignored(tmp_path: Path, raw: bytes) -> None:
    branch = _Branch(tmp_path)
    branch.record.parent.mkdir(parents=True)
    branch.record.write_bytes(raw)
    observations = branch.started()
    assert len(branch.lines) == 1
    assert branch.lines[0].startswith(f"observations: the record of '{_REL}' ")
    observations.add("convention", "p", "e", "c")
    assert branch.text == _HEADING + _entry("p") + _LABEL
    assert branch.recorded == {"text": _HEADING + _entry("p")}


# --- the failures -------------------------------------------------------------------------------


def test_a_failed_write_is_one_line_and_the_next_change_tries_again(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    shutil.rmtree(branch.file.parent)
    branch.file.parent.write_text("in the way\n", encoding="utf-8")
    observations.add("convention", "one", "e", "c")
    assert len(branch.lines) == 1
    assert branch.lines[0].startswith(f"observations: cannot write '{_REL}': ")
    assert branch.recorded == {"text": _HEADING + _entry("one")}
    branch.file.parent.unlink()
    observations.add("convention", "two", "e", "c")
    assert branch.text == _HEADING + _entry("one") + _entry("two") + _LABEL
    assert len(branch.lines) == 1


def test_a_commit_does_not_drop_an_entry_whose_write_failed(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "landed", "e", "c")
    asyncio.run(observations.commit())
    shutil.rmtree(branch.file.parent)
    branch.file.parent.write_text("in the way\n", encoding="utf-8")
    observations.add("convention", "held", "e", "c")
    asyncio.run(observations.finish())
    assert len(branch.lines) == 2
    assert branch.recorded == {"text": _HEADING + _entry("held")}
    branch.file.parent.unlink()
    asyncio.run(branch.started(11).finish())
    assert branch.committed == _HEADING + _entry("held") + _LABEL


def test_a_refused_commit_puts_a_tracked_file_back_and_the_next_drive_commits(
    tmp_path: Path,
) -> None:
    branch = _Branch(tmp_path)
    branch.track("# Improvement observations\n")
    branch.refuse(True)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    asyncio.run(observations.finish())
    assert branch.lines == [_REFUSED]
    assert branch.text == "# Improvement observations\n"
    assert branch.recorded == {"text": _HEADING + _entry("p")}
    branch.refuse(False)
    asyncio.run(branch.started(11).finish())
    assert branch.committed == "# Improvement observations\n\n" + _HEADING + _entry("p") + _LABEL
    assert branch.lines == [_REFUSED]
    assert not branch.record.exists()


def test_a_refused_commit_leaves_an_untracked_file(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.refuse(True)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    asyncio.run(observations.finish())
    assert branch.text == _HEADING + _entry("p") + _LABEL
    assert branch.lines == [_REFUSED]


def test_a_lasting_ref_lock_puts_a_tracked_file_back_and_stages_it_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    branch = _Branch(tmp_path)
    branch.track("# Improvement observations\n")
    branch.lock(3)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    asyncio.run(observations.finish())
    assert branch.text == "# Improvement observations\n"
    assert branch.index_matches_head
    assert branch.calls == [_CALL, _CALL, _CALL, _RESTAGE]
    assert branch.lines == [_LOCKED]
    assert branch.recorded == {"text": _HEADING + _entry("p")}


def test_a_refusal_puts_a_tracked_file_back_with_no_further_call(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track("# Improvement observations\n")
    branch.refuse(True)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    asyncio.run(observations.finish())
    assert branch.text == "# Improvement observations\n"
    assert branch.index_matches_head
    assert branch.calls == [_CALL]


def test_a_lasting_ref_lock_leaves_an_untracked_file_with_no_further_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    branch = _Branch(tmp_path)
    branch.lock(3)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    asyncio.run(observations.finish())
    assert branch.text == _HEADING + _entry("p") + _LABEL
    assert branch.calls == [_CALL, _CALL, _CALL]
    assert branch.lines == [_LOCKED]


def test_put_back_on_an_unbound_object_does_nothing(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = Observations()
    observations.add("convention", "p", "e", "c")
    asyncio.run(observations.put_back(left_staged=True))
    assert branch.calls == []


def test_commit_lets_the_refusal_out_and_keeps_the_record(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.refuse(True)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    with pytest.raises(CommitPointError, match="exited 1: refused$"):
        asyncio.run(observations.commit(flip="Do"))
    assert branch.recorded == {"text": _HEADING + _entry("p")}


# --- the commit ---------------------------------------------------------------------------------


def test_an_entry_added_after_a_commit_reaches_the_file_through_finish(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "first", "e", "c")
    result = asyncio.run(observations.commit(flip="Do"))
    assert result.committed is True
    assert branch.committed == _HEADING + _entry("first") + _LABEL
    assert not branch.record.exists()
    observations.add("convention", "second", "e", "c")
    asyncio.run(observations.finish())
    assert branch.committed == _HEADING + _entry("first") + _entry("second") + _LABEL
    assert branch.calls == ["--artifact observations --flip Do --push", _CALL]
    assert branch.lines == []


def test_nothing_to_commit_removes_the_record(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.track(_HEADING + _entry("p") + _LABEL)
    branch.record.parent.mkdir(parents=True)
    branch.record.write_text(json.dumps({"text": _HEADING + _entry("p")}), encoding="utf-8")
    result = asyncio.run(branch.started(11).commit())
    assert result.committed is False
    assert not branch.record.exists()


def test_an_entry_added_while_the_wrapper_runs_stays_in_the_record(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "before", "e", "c")

    async def commit_and_add() -> None:
        task = asyncio.create_task(observations.commit())
        await asyncio.sleep(0)
        observations.add("convention", "meanwhile", "e", "c")
        await task

    asyncio.run(commit_and_add())
    assert branch.recorded == {"text": _HEADING + _entry("meanwhile")}
    assert branch.text == _HEADING + _entry("before") + _entry("meanwhile") + _LABEL


# --- a round's closing block --------------------------------------------------------------------


_ROUND = "# User-review fix round 2 — fix the header"
_ROUND_BLOCK = _ROUND + "\n\n"
_EARLIER_ROUND = "# User-review fix round 1 — earlier\n\n"
_DROPPED = f"observations: '{_REL}': the uncommitted block '{_ROUND}' was dropped"


def test_a_label_not_opening_the_round_prefix_is_refused() -> None:
    with pytest.raises(ValueError, match="^'# Round 2' is not a round label$"):
        Observations().add_closing("# Round 2", "convention", "p", "e", "c")


def test_a_held_entry_follows_the_section_and_precedes_the_closing_label_once(
    tmp_path: Path,
) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    assert observations.add_closing(_ROUND, "convention", "closing", "e", "c") is True
    expected = _HEADING + _entry("p") + _ROUND_BLOCK + _entry("closing") + _LABEL
    assert branch.text == expected
    assert observations.add_closing(_ROUND, "convention", "closing", "other", "c") is False
    assert branch.text == expected


def test_the_same_heading_outside_the_labels_block_does_not_stop_a_held_entry(
    tmp_path: Path,
) -> None:
    branch = _Branch(tmp_path)
    held = (
        _HEADING
        + _entry("held")
        + _EARLIER_ROUND
        + _entry("closing")
        + "# Task run (Phase D)\n\n"
        + _entry("closing")
    )
    branch.track(held)
    observations = branch.started(11)
    observations.add("convention", "closing", "e", "c")
    assert observations.add_closing(_ROUND, "convention", "closing", "e", "c") is True
    assert branch.text == (
        held + _LATER_HEADING + _entry("closing") + _ROUND_BLOCK + _entry("closing") + _LABEL
    )
    assert branch.lines == []


def test_a_label_the_committed_text_holds_gains_the_entry_inside_its_block(
    tmp_path: Path,
) -> None:
    branch = _Branch(tmp_path)
    branch.track(_ROUND_BLOCK + _entry("first") + _HEADING + _entry("held") + _LABEL)
    observations = branch.started(11)
    assert observations.add_closing(_ROUND, "convention", "first", "e", "c") is False
    assert observations.add_closing(_ROUND, "convention", "second", "e", "c") is True
    assert branch.text == (
        _ROUND_BLOCK + _entry("first") + _entry("second") + _HEADING + _entry("held") + _LABEL
    )


def test_finish_commits_no_uncommitted_held_entry(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    observations.add_closing(_ROUND, "convention", "closing", "e", "c")
    asyncio.run(observations.finish())
    assert branch.committed == _HEADING + _entry("p") + _LABEL
    assert branch.text == _HEADING + _entry("p") + _LABEL
    assert branch.calls == [_CALL]


def test_finish_keeps_a_held_entry_the_steps_commit_landed(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add_closing(_ROUND, "convention", "closing", "e", "c")
    asyncio.run(observations.commit(flip="R5o"))
    asyncio.run(observations.finish())
    assert branch.committed == _HEADING + _ROUND_BLOCK + _entry("closing") + _LABEL
    assert branch.calls == ["--artifact observations --flip R5o --push", _CALL]


def test_the_record_never_holds_a_held_entry(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add_closing(_ROUND, "convention", "closing", "e", "c")
    assert not branch.record.exists()
    observations.add("convention", "p", "e", "c")
    assert branch.recorded == {"text": _HEADING + _entry("p")}
    branch.started(11)
    assert branch.text == _HEADING + _entry("p") + _LABEL
    assert branch.lines == [_DROPPED]


def test_start_drops_a_round_block_head_does_not_hold(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    committed = _HEADING + _entry("held") + _LABEL
    branch.track(committed)
    branch.file.write_text(
        _HEADING + _entry("held") + _ROUND_BLOCK + _entry("closing") + _LABEL, encoding="utf-8"
    )
    branch.started(11)
    assert branch.text == committed
    assert branch.lines == [_DROPPED]


def test_start_keeps_a_round_block_head_holds_byte_for_byte(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    committed = _HEADING + _entry("held") + _ROUND_BLOCK + _entry("closing") + _LABEL
    branch.track(committed)
    branch.started(11)
    assert branch.file.read_bytes() == committed.encode("utf-8")
    assert branch.lines == []


# --- a drive typed in a terminal ----------------------------------------------------------------


_EDITED = (
    f"observations: '{_REL}' has a change this run did not make; its observations are not committed"
)
_DONE_ROW = "1 write writer 1/3 done - -"


def _drive_of_three_calls(branch: _Branch) -> Observations:
    """The third call's object, with nothing released."""
    first = branch.typed_run()
    first.add("convention", "one", "e", "c")
    first.put("k", "convention", "counted", "1", "c")
    first.suspend()
    second = branch.returned()
    second.add("convention", "one", "e", "c")
    second.put("k", "convention", "counted", "2", "c")
    second.report_stale(["stale-rule: a"])
    second.suspend()
    third = branch.returned(12)
    third.report_stale(["stale-rule: a", "stale-rule: b"])
    third.note_restore(_RESTORED)
    third.suspend()
    return third


_THREE_CALLS = (
    _HEADING
    + _entry("one")
    + _entry("counted", evidence="2")
    + _entry("one")
    + _stale("stale-rule: a; stale-rule: b", "2 reported item(s)")
    + _redone(_RESTORED)
)


@pytest.mark.parametrize("tracked", [True, False])
def test_calls_of_one_drive_give_the_text_of_one_headless_drive(
    tmp_path: Path, tracked: bool
) -> None:
    texts: list[str] = []
    for name in ("typed", "headless"):
        (tmp_path / name).mkdir()
        branch = _Branch(tmp_path / name)
        if tracked:
            branch.track("# Improvement observations\n\nearlier\n\n" + _LABEL)
        if name == "typed":
            _drive_of_three_calls(branch).release()
        else:
            drive = branch.started()
            drive.add("convention", "one", "e", "c")
            drive.put("k", "convention", "counted", "1", "c")
            drive.add("convention", "one", "e", "c")
            drive.put("k", "convention", "counted", "2", "c")
            drive.report_stale(["stale-rule: a"])
            drive.report_stale(["stale-rule: a", "stale-rule: b"])
            drive.note_restore(_RESTORED)
        texts.append(branch.text)
        assert branch.lines == []
    before = "# Improvement observations\n\nearlier\n\n" if tracked else ""
    assert texts == [before + _THREE_CALLS + _LABEL] * 2


@pytest.mark.parametrize("tracked", [True, False])
def test_the_file_is_untouched_until_release(tmp_path: Path, tracked: bool) -> None:
    branch = _Branch(tmp_path)
    held = "# Improvement observations\n\n\n\n" + _LABEL + "\n\n"
    if tracked:
        branch.track(held)
    observations = _drive_of_three_calls(branch)
    observations.hand_out("write", "writer")
    branch.returned(13).abandon_sessions()
    branch.typed_run(14).suspend()
    assert (branch.text if branch.file.exists() else None) == (held if tracked else None)
    assert branch.calls == []
    branch.returned(15).release()
    assert branch.text.startswith("# Improvement observations\n\n" if tracked else _HEADING)
    assert branch.calls == []


def test_release_does_nothing_in_a_headless_drive(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.started()
    observations.add("convention", "p", "e", "c")
    branch.file.write_text("other\n", encoding="utf-8")
    observations.release()
    assert branch.text == "other\n"


def test_two_typed_drives_are_two_sections(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.typed_run().add("convention", "one", "e", "c")
    later = branch.typed_run(11)
    later.add("convention", "two", "e", "c")
    asyncio.run(later.commit())
    assert branch.committed == _HEADING + _entry("one") + _LATER_HEADING + _entry("two") + _LABEL


def test_a_first_call_with_no_entry_still_gives_the_drive_its_heading(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.typed_run().suspend()
    later = branch.returned()
    later.add("convention", "p", "e", "c")
    later.release()
    assert branch.text == _HEADING + _entry("p") + _LABEL
    assert branch.lines == []


def test_a_drive_goes_on_after_its_commit(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.typed_run()
    first.hand_out("write", "writer")
    first.add("convention", "one", "e", "c")
    asyncio.run(first.commit(flip="Do"))
    second = branch.returned()
    assert second.users_edit() is False
    second.session_ended(1, _DONE_ROW)
    second.add("convention", "one", "e", "c")
    assert branch.text == branch.committed
    asyncio.run(second.finish())
    assert branch.committed == (
        _HEADING + _sessions(_DONE_ROW, 1) + _entry("one") + _entry("one") + _LABEL
    )
    assert branch.calls == ["--artifact observations --flip Do --push", _CALL]
    assert branch.lines == []


def test_an_entry_the_user_took_out_and_committed_stays_out(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.typed_run()
    first.add("convention", "one", "e", "c")
    first.add("convention", "two", "e", "c")
    asyncio.run(first.commit())
    after = "# The user's own section\n\nwords\n\n"
    branch.file.write_text(_HEADING + _entry("two") + after + _LABEL, encoding="utf-8")
    commit(branch.worktree, [branch.file], "edited")
    second = branch.returned()
    second.add("convention", "three", "e", "c")
    asyncio.run(second.finish())
    assert branch.committed == _HEADING + _entry("two") + _entry("three") + after + _LABEL
    assert branch.lines == []


def test_a_landed_commit_the_record_missed_doubles_nothing(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.typed_run()
    observations.add("convention", "p", "e", "c")
    before = branch.record.read_bytes()
    asyncio.run(observations.commit())
    branch.record.write_bytes(before)
    asyncio.run(branch.returned().finish())
    assert branch.committed == _HEADING + _entry("p") + _LABEL
    branch.record.write_bytes(before)
    asyncio.run(branch.typed_run(12).finish())
    assert branch.committed == _HEADING + _entry("p") + _LABEL


def test_a_suspended_object_that_never_started_keeps_its_entries(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.bound(typed=True).suspend()
    assert not branch.record.exists()
    observations = branch.bound(typed=True)
    observations.add("convention", "p", "e", "c")
    observations.suspend()
    assert not branch.file.exists()
    branch.returned().release()
    assert branch.text == _HEADING + _entry("p") + _LABEL


def test_an_entry_held_before_resume_joins_the_drive(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.typed_run().add("convention", "one", "e", "c")
    observations = branch.bound(11, typed=True)
    observations.add("convention", "two", "e", "c")
    observations.resume()
    branch.returned(12).release()
    assert branch.text == _HEADING + _entry("one") + _entry("two") + _LABEL


@pytest.mark.parametrize("drive", [None, 1, {"heading": "x"}])
def test_a_drive_that_cannot_be_read_is_one_line_and_a_new_drive(
    tmp_path: Path, drive: object
) -> None:
    branch = _Branch(tmp_path)
    branch.record.parent.mkdir(parents=True)
    document: dict[str, object] = {
        "text": _HEADING + _entry("held"),
        "running": ["review (reviewer)"],
    }
    if drive is not None:
        document["drive"] = drive
    branch.record.write_text(json.dumps(document), encoding="utf-8")
    observations = branch.returned()
    assert len(branch.lines) == 1
    observations.release()
    assert branch.text == _after_held(_redone(_KILLED))


@pytest.mark.parametrize("raw", [None, b"{"])
def test_a_missing_or_broken_record_is_one_line(tmp_path: Path, raw: bytes | None) -> None:
    branch = _Branch(tmp_path)
    if raw is not None:
        branch.record.parent.mkdir(parents=True)
        branch.record.write_bytes(raw)
    observations = branch.returned()
    assert len(branch.lines) == 1
    observations.add("convention", "p", "e", "c")
    observations.release()
    assert branch.text == _LATER_HEADING + _entry("p") + _LABEL


# --- a typed drive's sessions -------------------------------------------------------------------


def test_sessions_are_numbered_across_calls_with_one_row_each(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    first = branch.typed_run()
    assert first.hand_out("write", "writer") == 1
    assert first.hand_out("write", "writer") == 1
    second = branch.returned()
    assert second.running_session("write") == 1
    assert second.running_session("review") is None
    second.session_ended(1, _DONE_ROW)
    assert second.running_session("write") is None
    assert second.hand_out("review", "reviewer") == 2
    third = branch.returned(12)
    third.session_ended(2, "2 review reviewer 1/3 PASS - -")
    assert third.hand_out("write", "writer") == 3
    third.release()
    rows = f"{_DONE_ROW}; 2 review reviewer 1/3 PASS - -; 3 write writer running"
    assert branch.text == _HEADING + _sessions(rows, 3) + _LABEL


def test_an_abandoned_session_ends_and_its_node_gets_a_new_number(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.typed_run().hand_out("write", "writer")
    second = branch.returned()
    second.abandon_sessions()
    assert second.running_session("write") is None
    assert second.hand_out("write", "writer") == 2
    second.abandon_sessions()
    assert branch.typed_run(12).interrupted() == ()
    asyncio.run(branch.returned(13).finish())
    rows = "1 write writer abandoned; 2 write writer abandoned"
    assert branch.committed == _HEADING + _sessions(rows, 2) + _LABEL


# --- one route taking over from the other -------------------------------------------------------


_KILLED_WRITER = "still running when the last drive was killed: write (writer)"


def test_a_headless_drive_takes_over_a_typed_record(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    typed = branch.typed_run()
    typed.add("convention", "p", "e", "c")
    typed.hand_out("write", "writer")
    typed.suspend()
    headless = branch.started(11)
    assert headless.interrupted() == ("write (writer)",)
    asyncio.run(headless.finish())
    assert branch.committed == (
        _HEADING
        + _entry("p")
        + _sessions("1 write writer running", 1)
        + _LATER_HEADING
        + _redone(_KILLED_WRITER)
        + _LABEL
    )
    assert branch.lines == []


@pytest.mark.parametrize("file_is_behind", [False, True])
def test_a_typed_drive_takes_over_what_a_killed_headless_one_left(
    tmp_path: Path, file_is_behind: bool
) -> None:
    branch = _Branch(tmp_path)
    headless = branch.started()
    headless.add("convention", "p", "e", "c")
    headless.session_started(4, "review", "reviewer")
    headless.session_ended(4, "4 review reviewer 1/3 PASS 1s -")
    left = branch.file.read_bytes()
    headless.session_started(5, "write", "writer")
    if file_is_behind:
        branch.file.write_bytes(left)
    else:
        left = branch.file.read_bytes()
    typed = branch.typed_run(11)
    assert typed.interrupted() == ("write (writer)",)
    assert typed.users_edit() is False
    typed.suspend()
    assert branch.file.read_bytes() == left
    asyncio.run(branch.returned(12).finish())
    rows = "4 review reviewer 1/3 PASS 1s -; 5 write writer running"
    assert branch.committed == (
        _HEADING
        + _entry("p")
        + _sessions(rows, 2)
        + _LATER_HEADING
        + _redone(_KILLED_WRITER)
        + _LABEL
    )
    assert branch.lines == []


# --- the user's change of the file --------------------------------------------------------------


_HELD = "# Improvement observations\n\n" + _HEADING + _entry("held") + _entry("other") + _LABEL


@pytest.mark.parametrize("tracked", [True, False])
@pytest.mark.parametrize("typed", [True, False])
def test_the_runs_own_file_is_no_edit_before_and_after_a_refused_commit(
    tmp_path: Path, tracked: bool, typed: bool
) -> None:
    branch = _Branch(tmp_path)
    if tracked:
        branch.track(f"at {branch.worktree}/a.py\n\n" + _HELD)
    branch.refuse(True)
    observations = branch.typed_run(11) if typed else branch.started(11)
    assert branch.typed_run(12).users_edit() is False
    observations.add("convention", "p", f"{branch.home}/x", "c")
    observations.hand_out("write", "writer")
    observations.release()
    reader = branch.returned if typed else branch.typed_run
    assert reader(12).users_edit() is False
    asyncio.run(observations.finish())
    assert branch.lines == [_REFUSED]
    assert observations.users_edit() is False
    branch.refuse(False)
    last = branch.returned(13)
    assert last.users_edit() is False
    asyncio.run(last.finish())
    assert branch.committed.count("## p\n") == 1
    assert branch.committed.count("## Agent sessions of this drive\n") == 1
    assert branch.lines == [_REFUSED]


_OWN = _LATER_HEADING + _entry("p")


@pytest.mark.parametrize(
    "text",
    [
        _HELD.replace("**evidence:** e", "**evidence:** changed", 1),
        _HELD.replace(_entry("other"), ""),
        _HELD.replace(_entry("held") + _entry("other"), _entry("other") + _entry("held")),
        _HELD.replace(_LABEL, _entry("the user's") + _LABEL),
        _HELD.replace(_LABEL, _OWN.replace("## p\n", "## q\n") + _LABEL),
        _HELD.replace(_LABEL, _OWN + _entry("p") + _LABEL),
        _HELD.replace(_LABEL, _entry("p") + _LABEL),
        _HELD + "\na note\n",
        "words\n" + _HELD,
        None,
    ],
)
def test_the_users_change_is_an_edit_and_finish_leaves_it(tmp_path: Path, text: str | None) -> None:
    branch = _Branch(tmp_path)
    branch.track(_HELD)
    branch.typed_run(11).add("convention", "p", "e", "c")
    if text is None:
        branch.file.unlink()
    else:
        branch.file.write_text(text, encoding="utf-8")
    observations = branch.returned(12)
    record = branch.recorded
    assert observations.users_edit() is True
    asyncio.run(observations.finish())
    assert (branch.text if branch.file.exists() else None) == text
    assert branch.calls == []
    assert branch.lines == [_EDITED]
    assert branch.recorded == record
    branch.file.write_text(_HELD, encoding="utf-8")
    asyncio.run(branch.returned(13).finish())
    assert branch.committed == _HELD.replace(_LABEL, _OWN + _LABEL)


def test_words_under_the_runs_last_entry_are_an_edit(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    observations = branch.typed_run()
    observations.hand_out("write", "writer")
    observations.release()
    assert observations.users_edit() is False
    branch.file.write_text(branch.text.replace(_LABEL, "a note\n\n" + _LABEL), encoding="utf-8")
    assert observations.users_edit() is True


def test_an_unbound_object_reads_no_edit() -> None:
    observations = Observations()
    observations.resume()
    observations.suspend()
    observations.release()
    assert observations.users_edit() is False


# --- the round's uncommitted block and the user's change ----------------------------------------


_CLOSING_ENTRY = ("convention", "closing", "e", "c")


@pytest.mark.parametrize(
    ("block", "edit"),
    [
        (_ROUND_BLOCK + _entry("closing"), False),
        (_ROUND_BLOCK + _entry("closing", evidence="other"), True),
        (_ROUND_BLOCK + _entry("closing") + _entry("closing"), True),
        (_ROUND_BLOCK + _entry("closing") + "a note\n\n", True),
        (_ROUND_BLOCK + _entry("p"), True),
        (_ROUND_BLOCK + _ROUND_BLOCK + _entry("closing"), True),
        (_EARLIER_ROUND + _entry("closing"), True),
        (_entry("closing"), True),
    ],
    ids=[
        "as-given",
        "changed",
        "twice",
        "a-note",
        "a-recorded-entry",
        "label-twice",
        "another-round",
        "no-label",
    ],
)
@pytest.mark.parametrize("tracked", [True, False])
def test_a_rounds_block_beside_recorded_entries_is_no_edit_only_as_given(
    tmp_path: Path, tracked: bool, block: str, edit: bool
) -> None:
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    if tracked:
        branch.track("# Improvement observations\n")
    observations = branch.typed_run()
    observations.add("convention", "p", "e", "c")
    observations.release()
    assert observations.users_edit(_ROUND, [_CLOSING_ENTRY]) is False
    branch.file.write_text(branch.text + block, encoding="utf-8")
    assert observations.users_edit(_ROUND, [_CLOSING_ENTRY]) is edit
    assert observations.users_edit() is True


def test_a_given_label_and_entry_are_compared_as_the_file_holds_them(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    observations = branch.typed_run()
    written = "# User-review fix round 2 — fix a.py\n\n" + _entry("closing", evidence="~/x")
    branch.file.parent.mkdir(parents=True)
    branch.file.write_text(written, encoding="utf-8")
    label = f"# User-review fix round 2 — fix {branch.worktree}/a.py"
    entry = ("convention", "closing", f"{branch.home}/x", "c")
    assert observations.users_edit(label, [entry]) is False


def test_an_entry_whose_heading_the_committed_block_holds_is_an_edit(tmp_path: Path) -> None:
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    branch.track(_ROUND_BLOCK + _entry("closing"))
    observations = branch.typed_run()
    entries = [_CLOSING_ENTRY, ("convention", "second", "e", "c")]
    branch.file.write_text(_ROUND_BLOCK + _entry("closing") + _entry("second"), encoding="utf-8")
    assert observations.users_edit(_ROUND, entries) is False
    branch.file.write_text(_ROUND_BLOCK + _entry("closing") + _entry("closing"), encoding="utf-8")
    assert observations.users_edit(_ROUND, entries) is True


def _refused_with_a_round_block(tmp_path: Path) -> tuple[_Branch, Observations]:
    """A typed round's step whose commit was refused, with no file at `HEAD` to go back to."""
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    observations = branch.typed_run()
    observations.add("convention", "p", "e", "c")
    observations.release()
    observations.add_closing(_ROUND, *_CLOSING_ENTRY)
    branch.refuse(True)
    with pytest.raises(CommitPointError, match="exited 1: refused$"):
        asyncio.run(observations.commit(flip="R5o"))
    asyncio.run(observations.put_back(left_staged=False))
    branch.refuse(False)
    assert branch.text == _HEADING + _entry("p") + _ROUND_BLOCK + _entry("closing")
    return branch, observations


def test_finish_drops_the_round_block_a_refused_commit_left_and_commits_the_rest(
    tmp_path: Path,
) -> None:
    branch, observations = _refused_with_a_round_block(tmp_path)
    asyncio.run(observations.finish())
    assert branch.committed == _HEADING + _entry("p")
    assert branch.text == _HEADING + _entry("p")
    assert _EDITED not in branch.lines
    later = branch.typed_run(11)
    later.release()
    assert branch.text == _HEADING + _entry("p")
    assert _recorded(branch, "text") == ""


def test_finish_leaves_a_refused_round_block_the_user_added_a_line_to(tmp_path: Path) -> None:
    branch, observations = _refused_with_a_round_block(tmp_path)
    text = branch.text + "mine\n"
    branch.file.write_text(text, encoding="utf-8")
    calls = branch.calls
    asyncio.run(observations.finish())
    assert branch.text == text
    assert branch.calls == calls
    assert _EDITED in branch.lines


# --- the hand-over at the session's own step ----------------------------------------------------


_OPEN_STEP = "# Flow progress — feat_x   (engine: user_review, round 1)\n\n- [ ] R5o. Step\n"
_TICKED_STEP = _OPEN_STEP.replace("- [ ] R5o.", "- [x] R5o.")
_SKIPPED_STEP = _OPEN_STEP.replace("- [ ] R5o.", "- [-] R5o.")
_USERS = "# Improvement observations\n\nwords\n\n# The user's own\n\n## note\n\nmore\n\n"
_TWO = _HEADING + _entry("one") + _entry("two")


def _planned(tmp_path: Path) -> _Branch:
    """A round's branch whose planning noticed one thing in each of two calls."""
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    first = branch.typed_run()
    first.add("convention", "one", "e", "c")
    first.suspend()
    second = branch.returned()
    second.add("convention", "two", "e", "c")
    second.suspend()
    return branch


def _ledger(branch: _Branch, text: str) -> None:
    path = branch.worktree / "state/flow_progress/feat_x_progress.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    commit(branch.worktree, [path], "ledger")


def _recorded(branch: _Branch, key: str) -> object:
    recorded = branch.recorded
    assert isinstance(recorded, dict)
    return recorded.get(key)


def test_the_entries_of_two_calls_are_handed_over_once_in_order(tmp_path: Path) -> None:
    branch = _planned(tmp_path)
    assert _recorded(branch, "handed_over") is None
    assert branch.bound(12, typed=True).hand_over() == 2
    assert branch.text == _TWO
    assert _recorded(branch, "handed_over") is True
    assert branch.bound(13, typed=True).hand_over() == 0
    assert branch.text == _TWO
    assert branch.calls == []
    assert branch.lines == []


def test_a_hand_over_keeps_what_the_file_holds_and_an_uncommitted_round_block(
    tmp_path: Path,
) -> None:
    branch = _planned(tmp_path)
    branch.track(_USERS)
    written = _USERS + _ROUND_BLOCK + _entry("closing")
    branch.file.write_text(written, encoding="utf-8")
    assert branch.bound(12, typed=True).hand_over() == 2
    assert branch.text == written + _TWO
    assert branch.committed == _USERS
    assert branch.lines == []


def test_a_second_hand_over_leaves_what_the_session_wrote_byte_for_byte(tmp_path: Path) -> None:
    branch = _planned(tmp_path)
    branch.bound(12, typed=True).hand_over()
    written = _TWO + _ROUND_BLOCK + _entry("closing").rstrip("\n")
    branch.file.write_text(written, encoding="utf-8")
    assert branch.bound(13, typed=True).hand_over() == 0
    assert branch.text == written


def test_the_sections_of_two_typed_starts_are_handed_over_together(tmp_path: Path) -> None:
    branch = _planned(tmp_path)
    branch.typed_run(11).add("convention", "three", "e", "c")
    assert branch.bound(12, typed=True).hand_over() == 3
    assert branch.text == _TWO + _LATER_HEADING + _entry("three")


@pytest.mark.parametrize("ran", [False, True], ids=["no-record", "no-entry"])
@pytest.mark.parametrize("tracked", [False, True])
def test_with_nothing_to_hand_over_nothing_is_written(
    tmp_path: Path, tracked: bool, ran: bool
) -> None:
    branch = _Branch(tmp_path)
    branch.closing_label = ""
    if tracked:
        branch.track(_USERS)
    if ran:
        branch.typed_run().suspend()
    assert branch.bound(11, typed=True).hand_over() == 0
    assert (branch.text if branch.file.exists() else None) == (_USERS if tracked else None)
    assert branch.record.exists() is ran
    assert branch.lines == []


def test_a_hand_over_that_cannot_write_raises_and_leaves_the_record_unmarked(
    tmp_path: Path,
) -> None:
    branch = _planned(tmp_path)
    blocked = branch.file.parent
    blocked.parent.mkdir()
    # Through a dangling link the file reads as absent, so it is the write that fails.
    blocked.symlink_to(tmp_path / "nowhere")
    with pytest.raises(OSError):
        branch.bound(12, typed=True).hand_over()
    assert _recorded(branch, "handed_over") is None
    assert branch.lines == []
    blocked.unlink()
    assert branch.bound(13, typed=True).hand_over() == 2
    assert branch.text == _TWO


@pytest.mark.parametrize("bound", [False, True])
def test_only_a_typed_runs_observations_are_handed_over(tmp_path: Path, bound: bool) -> None:
    observations = _Branch(tmp_path).bound() if bound else Observations()
    with pytest.raises(
        ValueError, match="^only the observations of a run typed in a terminal are handed over$"
    ):
        observations.hand_over()


@pytest.mark.parametrize("typed", [False, True], ids=["headless", "typed"])
@pytest.mark.parametrize("taken_out", [False, True], ids=["kept", "taken-out"])
@pytest.mark.parametrize("ledger", [_TICKED_STEP, _SKIPPED_STEP], ids=["ticked", "skipped"])
def test_once_the_step_landed_no_later_drive_writes_the_entries_again(
    tmp_path: Path, ledger: str, taken_out: bool, typed: bool
) -> None:
    branch = _planned(tmp_path)
    branch.bound(12, typed=True).hand_over()
    commit(branch.worktree, [branch.file], "observations")
    _ledger(branch, ledger)
    held = _TWO
    if taken_out:
        held = _HEADING + _entry("two")
        branch.file.write_text(held, encoding="utf-8")
        commit(branch.worktree, [branch.file], "edited")
    if typed:
        branch.typed_run(11)
    else:
        branch.started(11)
    # That drive was killed once the next round's ledger was at HEAD.
    _ledger(branch, _OPEN_STEP.replace("round 1", "round 2"))
    branch.started(11).add("convention", "next", "e", "c")
    assert branch.text == held + _LATER_HEADING + _entry("next")
    assert branch.lines == []


def test_a_hand_over_after_the_step_landed_adds_nothing(tmp_path: Path) -> None:
    branch = _planned(tmp_path)
    branch.bound(12, typed=True).hand_over()
    _ledger(branch, _TICKED_STEP)
    branch.file.unlink()
    assert branch.bound(13, typed=True).hand_over() == 0
    assert not branch.file.exists()
    assert _recorded(branch, "text") == ""


@pytest.mark.parametrize("lost", [False, True], ids=["in-the-file", "file-lost"])
def test_before_the_step_landed_a_headless_start_has_each_entry_once(
    tmp_path: Path, lost: bool
) -> None:
    branch = _planned(tmp_path)
    _ledger(branch, _OPEN_STEP)
    branch.bound(12, typed=True).hand_over()
    if lost:
        branch.file.unlink()
    branch.started(11).add("convention", "three", "e", "c")
    assert branch.text == _TWO + _LATER_HEADING + _entry("three")
    assert branch.lines == []


@pytest.mark.parametrize(("lost", "added"), [(False, 1), (True, 3)], ids=["in-the-file", "lost"])
def test_before_the_step_landed_a_typed_start_hands_over_each_entry_once(
    tmp_path: Path, lost: bool, added: int
) -> None:
    branch = _planned(tmp_path)
    _ledger(branch, _OPEN_STEP)
    branch.bound(12, typed=True).hand_over()
    if lost:
        branch.file.unlink()
    later = branch.typed_run(11)
    assert _recorded(branch, "handed_over") is True
    later.add("convention", "three", "e", "c")
    assert _recorded(branch, "handed_over") is None
    assert branch.bound(13, typed=True).hand_over() == added
    assert branch.text == _TWO + _LATER_HEADING + _entry("three")
    assert branch.lines == []


def test_a_record_with_no_mark_is_recovered_whatever_the_ledger_says(tmp_path: Path) -> None:
    branch = _planned(tmp_path)
    _ledger(branch, _TICKED_STEP)
    branch.started(11)
    assert branch.text == _TWO


def test_a_ledger_that_cannot_be_read_is_one_line_and_the_entries_are_recovered(
    tmp_path: Path,
) -> None:
    branch = _planned(tmp_path)
    branch.bound(12, typed=True).hand_over()
    path = branch.worktree / "state/flow_progress/feat_x_progress.md"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"- [x] R5o. \xff\n")
    commit(branch.worktree, [path], "ledger")
    branch.file.unlink()
    branch.started(11)
    assert branch.text == _TWO
    assert branch.lines == [
        f"observations: cannot read the ledger of 'feat_x' at HEAD: {path}: not UTF-8 text"
    ]


def test_a_headless_start_with_no_hand_over_recovers_the_entries(tmp_path: Path) -> None:
    branch = _planned(tmp_path)
    _ledger(branch, _OPEN_STEP)
    headless = branch.started(11)
    assert branch.text == _TWO
    asyncio.run(headless.finish())
    assert branch.committed == _TWO
    assert not branch.record.exists()
    assert branch.lines == []


def test_a_headless_start_after_a_hand_over_still_drops_an_uncommitted_round_block(
    tmp_path: Path,
) -> None:
    branch = _planned(tmp_path)
    _ledger(branch, _OPEN_STEP)
    branch.bound(12, typed=True).hand_over()
    branch.file.write_text(_TWO + _ROUND_BLOCK + _entry("closing"), encoding="utf-8")
    branch.started(11)
    assert branch.text == _TWO
    assert branch.lines == [_DROPPED]
