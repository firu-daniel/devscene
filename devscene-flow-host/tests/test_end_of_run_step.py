"""The rule this file exists to enforce: `run_end_of_run_step` ends `passed` only after a round in
which every configured check passed over the run copy, commits what its fixes changed once and
nothing else, and otherwise parks with one question, which only an answer leaves. What is owed is
read from the record, so a drive stopped between a fix and its commit loses no fix and makes no
second commit. A workflow file is put back, never committed. A file under a git filter driver, which
the commit wrapper refuses, is owed until a person commits it, and no longer; so is a file whose
line endings git converts, which the wrapper would store unconverted. In a checkout the user works
in, no fix starts over an uncommitted change of the user's, and none is committed with a fix or put
back, one made after a headless step parked included. A file `own_changes` answers holds no fix
back, and is committed only when a fix changes it.

The main checkout and the run copy are planted under `tmp_path`: the run copy a real repository, the
checks and fixes real bash scripts, the commit wrapper a bash script that makes a real commit of its
`--path` values. Every expected value is a literal written from the rules.

Deliberately not covered:
- The real commit wrapper: the `cli` layer's suites.
- When a drive runs the step: the run driver's suites.
- The whole text of a park: `test_end_of_run_parks.py`.
"""

import asyncio
import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.closing_files import ClosingFilesRecord, runs_closing_changes
from devscene_flow_host.host.end_of_run_record import EndOfRunRecord, RecordedTree
from devscene_flow_host.host.end_of_run_step import (
    EndOfRunOutcome,
    EndOfRunRequest,
    run_end_of_run_step,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.git_tracked import uncommitted_changes
from round_fixtures import commit, git

_PASSED: Final = EndOfRunOutcome("passed", ())
_PARK: Final = EndOfRunOutcome("park", ())
_FIX_SUBJECT: Final = "chore: Apply end-of-run fixes for feat_x"
_WORKFLOW: Final = ".github/workflows/ci.yml"

# `refuse` in the main checkout refuses a call, `half` reports success with nothing committed, and
# `late` reports an error after the commit landed. A path under a filter driver is always refused.
_WRAPPER: Final = """\
main="$(cd "$(dirname "$0")/.." && pwd)"
echo "$*" >> "$main/calls"
repo="$2"
[ "$3 $4" = "--artifact end-of-run-fixes" ] || { echo "error: bad call"; exit 2; }
shift 4
paths=()
while [ "$1" = --path ]; do paths+=("$2"); shift 2; done
[ "$*" = --push ] || { echo "error: no push"; exit 2; }
if [ -e "$main/refuse" ]; then echo "error: refused by the test"; exit 1; fi
if [ -e "$main/half" ]; then exit 3; fi
for path in "${paths[@]}"; do
  case "$(git -C "$repo" check-attr filter -- "$path")" in
    *": unspecified") ;;
    *) echo "error: '$path' selects a filter driver"; exit 1 ;;
  esac
done
git -C "$repo" add -A -- "${paths[@]}"
git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false \\
  commit -q -m "chore: Apply end-of-run fixes for feat_x" -- "${paths[@]}"
if [ -e "$main/late" ]; then echo "error: late"; exit 1; fi
echo "commit_sha: abc1234"
echo "subject: chore: Apply end-of-run fixes for feat_x"
echo "files_committed: ${#paths[@]}"
if [ -e "$main/unpushed" ]; then echo "pushed: failed"; else echo "pushed: yes"; fi
"""

# Both leave out `state`, whose files git ignores: a park's question quotes the check's output.
_NO_BAD: Final = "if grep -rn bad --include='*.md' --exclude-dir=state .; then exit 1; fi\n"
_FIX_BAD: Final = (
    "grep -rl bad --include='*.md' --exclude-dir=state . | while read -r f; do\n"
    '  sed s/bad/good/g "$f" > "$f.new"; mv "$f.new" "$f"\ndone\n'
)


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Run:
    def __init__(self, tmp_path: Path, **scripts: tuple[str | None, str | None]) -> None:
        self.main = tmp_path / "main"
        self.root = tmp_path / "copy"
        self.lines: list[str] = []
        self.write_main("scripts/commit-on-branch.sh", _WRAPPER)
        entries = []
        for name, (check, fix) in scripts.items():
            entry = {"name": name, "check": f"bin/{name}-check.sh", "fix": f"bin/{name}-fix.sh"}
            entries.append(entry)
            for rel, body in ((entry["check"], check), (entry["fix"], fix)):
                if body is not None:
                    self.write_main(rel, f'echo "{rel}" >> "{self.main}/ran"\n{body}')
        self.configure(entries)
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "feat_x")
        self.write(".gitignore", "state/.flow_walker_state/\nstate/clarifications/\n")
        self.write("a.md", "fine\n")
        self.commit()

    def configure(self, entries: object) -> None:
        config = {"defaultBranch": "dev", "scriptsDir": "scripts", "endOfRunChecks": entries}
        self.write_main("devscene.config.json", json.dumps(config))

    def write_main(self, rel: str, text: str) -> None:
        path = self.main / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def commit(self) -> None:
        commit(self.root, [self.root], "chore: Plant")

    def head(self) -> str:
        return git(self.root, "rev-parse", "HEAD").strip()

    def step(
        self,
        *,
        users_checkout: bool = False,
        own_changes: Callable[[], tuple[str, ...]] | None = None,
    ) -> EndOfRunOutcome:
        request = EndOfRunRequest(
            worktree=self.root,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            environ=os.environ,
            narrate=self.lines.append,
            users_checkout=users_checkout,
            own_changes=own_changes,
        )
        return asyncio.run(run_end_of_run_step(request))

    def ran(self) -> list[str]:
        """The scripts run since the last call, in order."""
        path = self.main / "ran"
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        path.unlink(missing_ok=True)
        return [line.removeprefix("bin/").removesuffix(".sh") for line in lines]

    def calls(self) -> int:
        path = self.main / "calls"
        return len(path.read_text(encoding="utf-8").splitlines()) if path.exists() else 0

    def fix_commits(self) -> int:
        return git(self.root, "log", "--format=%s").splitlines().count(_FIX_SUBJECT)

    def committed(self) -> list[str]:
        """The paths of the newest commit, which is a fix commit."""
        assert git(self.root, "log", "-1", "--format=%s").strip() == _FIX_SUBJECT
        return git(self.root, "show", "--name-only", "--format=", "HEAD").splitlines()

    @property
    def record(self) -> EndOfRunRecord:
        return EndOfRunRecord(self.root, "state", "feat_x")

    def question(self, n: int = 1) -> str:
        return self.read(f"state/clarifications/feat_x/question_{n}.md")

    def questions(self) -> int:
        return len(list((self.root / "state/clarifications/feat_x").glob("question_*.md")))

    def answer(self, n: int = 1) -> None:
        self.write(f"state/clarifications/feat_x/answer_{n}.md", "Ignore it and finish.\n")


def test_no_check_configured_passes_and_does_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    # Not a repository any more, so a git call would fail.
    (run.root / ".git").rename(tmp_path / "moved")
    assert run.step() == _PASSED
    assert run.lines == []
    assert not (run.root / "state").exists()


def test_a_passing_check_commits_nothing_and_leaves_the_tree_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("notes.txt", "uncommitted\n")
    before = uncommitted_changes(run.root)
    assert run.step() == _PASSED
    assert run.ran() == ["bad-check"]
    assert run.lines == ["bad: running the check bin/bad-check.sh"]
    assert run.calls() == 0
    assert run.record.read() is None
    assert uncommitted_changes(run.root) == before


def test_a_fix_is_committed_once_and_an_unrelated_file_left_out(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.write("b c.md", "bad\n")
    run.commit()
    run.write("notes.txt", "uncommitted\n")
    assert run.step() == _PASSED
    assert run.ran() == ["bad-check", "bad-fix", "bad-check", "bad-check"]
    assert run.committed() == ["a.md", "b c.md"]
    assert run.read("a.md") == "good\n"
    assert run.calls() == 1
    assert list(uncommitted_changes(run.root)) == ["notes.txt"]
    assert run.record.read() is None
    assert "bad: the check failed, exit 1" in run.lines
    assert any(line.endswith("a.md:1:bad") for line in run.lines)
    assert run.lines[-1] == f"end-of-run fixes committed: abc1234 {_FIX_SUBJECT}"


def test_a_file_a_fix_deletes_is_committed_as_a_removal(tmp_path: Path) -> None:
    run = _Run(tmp_path, gone=("[ ! -e junk.md ]\n", "rm junk.md\n"))
    run.write("junk.md", "junk\n")
    run.commit()
    assert run.step() == _PASSED
    assert run.committed() == ["junk.md"]
    assert uncommitted_changes(run.root) == {}


def test_a_fix_that_exits_non_zero_still_gets_its_check_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD + "exit 5\n"))
    run.write("a.md", "bad\n")
    assert run.step() == _PASSED
    assert run.committed() == ["a.md"]


def test_a_push_that_did_not_land_is_narrated_and_changes_no_answer(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.write_main("unpushed", "")
    assert run.step() == _PASSED
    assert run.lines[-1] == "the push did not land: failed"


def test_a_fix_that_breaks_an_earlier_check_is_followed_by_another_round(tmp_path: Path) -> None:
    run = _Run(
        tmp_path,
        first=("[ ! -e broken ]\n", "rm broken\n"),
        second=("[ -e made ]\n", "touch made broken\n"),
    )
    assert run.step() == _PASSED
    assert run.ran() == [
        *("first-check", "second-check", "second-fix", "second-check"),
        *("first-check", "first-fix", "first-check", "second-check"),
        *("first-check", "second-check"),
    ]
    assert run.calls() == 1
    assert run.committed() == ["made"]


def test_fixes_that_undo_each_other_park_after_the_third_round(tmp_path: Path) -> None:
    run = _Run(
        tmp_path,
        one=("grep -q 1 state.txt\n", "echo 1 > state.txt\n"),
        two=("grep -q 2 state.txt\n", "echo 2 > state.txt\n"),
    )
    run.write("state.txt", "1\n")
    run.commit()
    assert run.step() == _PARK
    ran = run.ran()
    assert (ran.count("one-fix"), ran.count("two-fix")) == (2, 3)
    assert ran[-1] == "one-check"
    question = run.question()
    assert question.startswith("# End-of-run check one still fails\n")
    assert "The configured fixes undo one another" in question
    assert "The fix exited 0." in question
    assert run.committed() == ["state.txt"]


def test_a_check_still_failing_parks_with_its_partial_fix_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=("cat a.md b.md\n! grep -q bad a.md b.md\n", "echo good > a.md\n"))
    run.write("a.md", "bad\n")
    run.write("b.md", "bad\n")
    run.commit()
    assert run.step() == _PARK
    assert run.ran() == ["bad-check", "bad-fix", "bad-check"]
    assert run.committed() == ["a.md"]
    question = run.question()
    assert question.startswith(
        "# End-of-run check bad still fails\n\n"
        "Raised by: end-of-run-checks (script-driven planning)\n\n"
    )
    assert "```\ngood\nbad\n```" in question
    assert question.count("\n## Q") == 1
    assert run.record.read() == RecordedTree(run.head(), {}, parked=True)


@pytest.mark.parametrize(
    ("body", "cause"),
    [
        (None, "no readable regular file at that path in the main checkout"),
        ("echo 'no such tool'; exit 127\n", "exited 127: no such tool"),
        ("kill -9 $$\n", "ended by signal 9"),
    ],
)
@pytest.mark.parametrize("part", ["check", "fix"])
def test_a_script_that_could_not_be_run_parks_at_once(
    tmp_path: Path, part: str, body: str | None, cause: str
) -> None:
    run = _Run(tmp_path, bad=(body, _FIX_BAD) if part == "check" else (_NO_BAD, body))
    run.write("a.md", "bad\n")
    run.commit()
    # The run copy's own file at the path is never used.
    run.write(f"bin/bad-{part}.sh", "exit 0\n")
    assert run.step() == _PARK
    question = run.question()
    assert question.startswith("# End-of-run check bad could not be run\n")
    assert f"- File: `bin/bad-{part}.sh`\n- Cause: bin/bad-{part}.sh: {cause}\n" in question
    assert run.calls() == 0


def test_what_a_fix_changed_before_it_could_not_go_on_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD + "exit 127\n"))
    run.write("a.md", "bad\n")
    run.commit()
    assert run.step() == _PARK
    assert run.committed() == ["a.md"]


def test_a_malformed_list_parks_and_still_commits_an_interrupted_fix(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.configure("not a list")
    run.record.write(RecordedTree(run.head(), {}))
    run.write("a.md", "fixed\n")
    assert run.step() == _PARK
    question = run.question()
    assert question.startswith("# End-of-run check endOfRunChecks could not be run\n")
    assert "- Cause: devscene.config.json: endOfRunChecks is not an array\n" in question
    assert run.committed() == ["a.md"]


def test_an_interrupted_fix_is_committed_once_though_the_check_passes(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.commit()
    run.write("notes.txt", "uncommitted\n")
    run.record.write(RecordedTree(run.head(), uncommitted_changes(run.root)))
    run.write("a.md", "good\n")
    assert run.step() == _PASSED
    assert run.ran() == ["bad-check"]
    assert run.committed() == ["a.md"]
    assert run.record.read() is None
    assert run.step() == _PASSED
    assert run.fix_commits() == 1


def test_an_existing_record_is_kept_when_another_fix_is_needed(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("b.md", "bad\n")
    run.commit()
    run.record.write(RecordedTree(run.head(), {}))
    run.write("a.md", "fixed by the interrupted step\n")
    assert run.step() == _PASSED
    assert run.committed() == ["a.md", "b.md"]


def test_a_record_left_after_its_commit_makes_no_second_commit(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.record.write(RecordedTree(run.head(), {}))
    run.write("a.md", "good\n")
    run.commit()
    assert run.step() == _PASSED
    assert run.calls() == 0
    assert run.record.read() is None


def test_a_commit_that_landed_behind_an_error_is_not_made_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.write_main("late", "")
    assert run.step() == _PASSED
    assert (run.calls(), run.fix_commits()) == (1, 1)


def test_a_refused_commit_parks_and_the_resume_lands_the_same_files(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.commit()
    run.write_main("refuse", "")
    assert run.step() == _PARK
    assert run.calls() == 2
    question = run.question()
    assert question.startswith("# The end-of-run fixes were not committed: bad\n")
    assert "- Fixed checks: bad\n" in question
    assert "exited 1: refused by the test\n" in question
    assert run.record.read() == RecordedTree(run.head(), {})
    (run.main / "refuse").unlink()
    run.answer()
    assert run.step() == EndOfRunOutcome("passed", (1,))
    assert run.committed() == ["a.md"]
    assert run.record.read() is None


def test_files_left_after_a_reported_success_park_with_the_commit_question(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.commit()
    run.write_main("half", "")
    assert run.step() == _PARK
    assert (
        "- Cause: the commit wrapper reported no error, but these files are still uncommitted: "
        "a.md\n"
    ) in run.question()
    assert run.record.read() == RecordedTree(run.head(), {})


def test_an_unanswered_park_runs_and_writes_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path, never=("exit 1\n", "true\n"))
    assert run.step() == _PARK
    run.ran()
    run.lines.clear()
    assert run.step() == _PARK
    assert run.ran() == []
    assert run.lines == []
    assert run.questions() == 1


def test_an_answer_runs_the_checks_again_and_consumes_its_pair(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, "true\n"))
    run.write("a.md", "bad\n")
    run.commit()
    assert run.step() == _PARK
    run.answer()
    # The answer asks to finish anyway; the check still fails.
    assert run.step() == EndOfRunOutcome("park", (1,))
    assert run.questions() == 2
    run.answer(2)
    run.write("a.md", "good\n")
    run.commit()
    assert run.step() == EndOfRunOutcome("passed", (1, 2))


def test_another_steps_questions_are_neither_a_park_nor_consumed(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    for n, origin in ((1, "end-of-run-checks"), (2, "Phase G (script-driven planning)")):
        run.write(f"state/clarifications/feat_x/question_{n}.md", f"# T\n\nRaised by: {origin}\n")
    run.answer(1)
    assert run.step() == _PASSED


def test_a_persons_uncommitted_edit_after_a_park_is_committed_on_resume(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, "true\n"))
    run.write("a.md", "bad\n")
    run.commit()
    run.write("notes.txt", "uncommitted before\n")
    assert run.step() == _PARK
    run.write("a.md", "corrected by hand\n")
    run.answer()
    assert run.step() == EndOfRunOutcome("passed", (1,))
    assert run.committed() == ["a.md"]
    assert list(uncommitted_changes(run.root)) == ["notes.txt"]


_NOT_COMMITTED: Final = "# The end-of-run fixes were not committed"
# Well formed, and held by no planted repository.
_LOST_HEAD: Final = "1" * 40


def _filtered_run(tmp_path: Path, text: str) -> _Run:
    """`data.md` is stored in capitals. The fix repairs `bad` alone, so `worse` needs a person."""
    run = _Run(tmp_path, bad=("! grep -nE 'bad|worse' data.md\n", _FIX_BAD))
    git(run.root, "config", "filter.case.clean", "tr a-z A-Z")
    git(run.root, "config", "filter.case.smudge", "tr A-Z a-z")
    run.write(".gitattributes", "data.md filter=case\n")
    run.write("data.md", text)
    run.commit()
    assert git(run.root, "show", "HEAD:data.md") == text.upper()
    return run


def test_a_filtered_file_a_person_corrects_and_commits_ends_the_park(tmp_path: Path) -> None:
    run = _filtered_run(tmp_path, "worse\n")
    assert run.step() == _PARK
    assert run.question().startswith("# End-of-run check bad still fails\n")
    run.write("data.md", "good\n")
    run.commit()
    run.answer()
    assert run.step() == EndOfRunOutcome("passed", (1,))
    assert run.record.read() is None
    assert run.calls() == 0


def test_a_filtered_file_a_fix_changes_parks_until_a_person_commits_it(tmp_path: Path) -> None:
    run = _filtered_run(tmp_path, "bad\n")
    assert run.step() == _PARK
    assert run.question().startswith(_NOT_COMMITTED)
    run.answer()
    assert run.step() == EndOfRunOutcome("park", (1,))
    assert run.question(2).startswith(_NOT_COMMITTED)
    assert run.record.read() is not None


def test_a_committed_filtered_file_passes_when_the_recorded_commit_is_lost(tmp_path: Path) -> None:
    run = _filtered_run(tmp_path, "worse\n")
    run.record.write(RecordedTree(_LOST_HEAD, uncommitted_changes(run.root)))
    run.write("data.md", "good\n")
    run.commit()
    assert run.step() == _PASSED
    assert run.record.read() is None


def test_a_fix_after_a_persons_commit_of_a_filtered_file_is_still_owed(tmp_path: Path) -> None:
    run = _filtered_run(tmp_path, "worse\n")
    assert run.step() == _PARK
    run.write("data.md", "bad\n")
    run.commit()
    run.answer()
    assert run.step() == EndOfRunOutcome("park", (1,))
    assert run.read("data.md") == "good\n"
    assert run.question(2).startswith(_NOT_COMMITTED)
    assert run.record.read() is not None
    run.commit()
    run.answer(2)
    assert run.step() == EndOfRunOutcome("passed", (1, 2))
    assert run.record.read() is None


def test_a_fix_of_a_filtered_file_is_owed_when_the_recorded_commit_is_lost(tmp_path: Path) -> None:
    run = _filtered_run(tmp_path, "worse\n")
    run.record.write(RecordedTree(_LOST_HEAD, uncommitted_changes(run.root)))
    run.write("data.md", "bad\n")
    run.commit()
    assert run.step() == _PARK
    assert run.read("data.md") == "good\n"
    assert run.question().startswith(_NOT_COMMITTED)
    assert run.record.read() is not None


def _converted_run(tmp_path: Path) -> _Run:
    """`data.md` has CRLF endings on disk and LF at `HEAD`. The step has parked on it, since the fix
    repairs nothing, and the question is answered."""
    run = _Run(tmp_path, bad=("! grep -n worse data.md\n", "true\n"))
    run.write(".gitattributes", "data.md text eol=crlf\n")
    (run.root / "data.md").write_bytes(b"one\r\nworse\r\n")
    run.commit()
    assert run.step() == _PARK
    run.answer()
    return run


def test_a_converted_file_a_person_corrects_and_commits_is_not_committed_again(
    tmp_path: Path,
) -> None:
    run = _converted_run(tmp_path)
    (run.root / "data.md").write_bytes(b"one\r\ngood\r\n")
    run.commit()
    assert run.step() == EndOfRunOutcome("passed", (1,))
    assert run.record.read() is None
    assert run.calls() == 0
    assert run.fix_commits() == 0


def test_a_converted_file_a_person_leaves_uncommitted_is_still_committed(tmp_path: Path) -> None:
    run = _converted_run(tmp_path)
    (run.root / "data.md").write_bytes(b"one\r\ngood\r\n")
    run.step()
    assert run.committed() == ["data.md"]


_USERS_CHANGES: Final = (
    "# End-of-run check bad needs a fix, and you have uncommitted changes\n\n"
    "Raised by: end-of-run-checks (script-driven planning)\n\n"
)


def test_a_passing_check_leaves_the_users_edits_uncommitted(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "edited by the user\n")
    assert run.step(users_checkout=True) == _PASSED
    assert run.ran() == ["bad-check"]
    assert run.calls() == 0
    assert run.read("a.md") == "edited by the user\n"
    assert list(uncommitted_changes(run.root)) == ["a.md"]


def test_a_fix_waits_for_the_users_commit_and_then_commits_its_files_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.write("gone.md", "old\n")
    run.commit()
    (run.root / "gone.md").unlink()
    run.write("notes.txt", "the user's\n")
    assert run.step(users_checkout=True) == _PARK
    assert run.ran() == ["bad-check"]
    assert run.question().startswith(_USERS_CHANGES)
    assert "\n- `gone.md`\n- `notes.txt`\n\nCommit" in run.question()
    assert run.record.read() is None
    assert run.read("a.md") == "bad\n"
    run.commit()
    run.answer()
    assert run.step(users_checkout=True) == EndOfRunOutcome("passed", (1,))
    assert run.committed() == ["a.md"]
    assert uncommitted_changes(run.root) == {}
    assert run.record.read() is None


def test_an_answer_with_the_changes_still_there_asks_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    assert run.step(users_checkout=True) == _PARK
    run.answer()
    assert run.step(users_checkout=True) == EndOfRunOutcome("park", (1,))
    assert run.question(2).startswith(_USERS_CHANGES)
    assert run.ran() == ["bad-check", "bad-check"]


def test_a_second_fix_of_the_step_is_not_held_back_by_the_first(tmp_path: Path) -> None:
    run = _Run(
        tmp_path,
        one=("[ -e one.txt ]\n", "touch one.txt\n"),
        two=("[ -e two.txt ]\n", "touch two.txt\n"),
    )
    assert run.step(users_checkout=True) == _PASSED
    assert run.committed() == ["one.txt", "two.txt"]


def test_the_users_correction_after_a_park_is_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=("! grep -q bad a.md b.md\n", "echo good > a.md\n"))
    run.write("a.md", "bad\n")
    run.write("b.md", "bad\n")
    run.commit()
    assert run.step(users_checkout=True) == _PARK
    assert run.question().startswith("# End-of-run check bad still fails\n")
    assert run.committed() == ["a.md"]
    assert run.record.read() is None
    run.write("b.md", "corrected by hand\n")
    run.answer()
    assert run.step(users_checkout=True) == EndOfRunOutcome("passed", (1,))
    assert run.fix_commits() == 1
    assert run.read("b.md") == "corrected by hand\n"
    assert list(uncommitted_changes(run.root)) == ["b.md"]


def test_the_users_edits_after_a_headless_park_are_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, "true\n"))
    run.write("a.md", "bad\n")
    run.write("notes.txt", "committed\n")
    run.commit()
    assert run.step() == _PARK
    run.write("a.md", "corrected by hand\n")
    run.write("notes.txt", "edited by the user\n")
    run.answer()
    assert run.step(users_checkout=True) == EndOfRunOutcome("passed", (1,))
    assert run.fix_commits() == 0
    assert run.read("a.md") == "corrected by hand\n"
    assert run.read("notes.txt") == "edited by the user\n"
    assert sorted(uncommitted_changes(run.root)) == ["a.md", "notes.txt"]
    assert run.record.read() is None


def test_the_users_workflow_edit_after_a_headless_park_is_not_put_back(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=("! grep -rq bad .github\n", "true\n"))
    run.write(_WORKFLOW, "bad\n")
    run.commit()
    assert run.step() == _PARK
    run.write(_WORKFLOW, "good\n")
    run.answer()
    assert run.step(users_checkout=True) == EndOfRunOutcome("passed", (1,))
    assert run.read(_WORKFLOW) == "good\n"
    assert run.calls() == 0


def _killed_at_its_commit(run: _Run, *, users_checkout: bool) -> None:
    """Runs the step in a child: the planted commit wrapper kills the process that calls it."""
    run.write_main("scripts/commit-on-branch.sh", "kill -9 $PPID\n")
    child = os.fork()
    if child == 0:
        try:
            run.step(users_checkout=users_checkout)
        finally:
            os._exit(0)
    _, status = os.waitpid(child, 0)
    assert os.WIFSIGNALED(status)
    run.write_main("scripts/commit-on-branch.sh", _WRAPPER)


def test_a_fix_cut_short_before_its_commit_is_committed_by_the_next_call(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.commit()
    _killed_at_its_commit(run, users_checkout=True)
    assert run.read("a.md") == "good\n"
    assert run.fix_commits() == 0
    assert run.record.read() == RecordedTree(run.head(), {})
    assert run.step(users_checkout=True) == _PASSED
    assert run.committed() == ["a.md"]
    assert run.record.read() is None


def test_a_headless_fix_cut_short_after_a_park_is_committed_in_the_users_checkout(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, "true\n"))
    run.write("a.md", "bad\n")
    run.commit()
    assert run.step() == _PARK
    assert run.record.read() == RecordedTree(run.head(), {}, parked=True)
    run.write_main("bin/bad-fix.sh", _FIX_BAD)
    run.answer()
    _killed_at_its_commit(run, users_checkout=False)
    assert run.read("a.md") == "good\n"
    assert run.record.read() == RecordedTree(run.head(), {}, parked=False)
    assert run.step(users_checkout=True) == EndOfRunOutcome("passed", (1,))
    assert run.committed() == ["a.md"]
    assert run.record.read() is None


def test_files_that_differ_from_head_unedited_do_not_hold_a_fix_back(tmp_path: Path) -> None:
    run = _filtered_run(tmp_path, "fine\n")
    run.write(".gitattributes", "data.md filter=case\ncrlf.txt text eol=crlf\n")
    (run.root / "crlf.txt").write_bytes(b"one\r\n")
    run.write("a.md", "fine\n")
    run.commit()
    assert list(uncommitted_changes(run.root)) == ["crlf.txt", "data.md"]
    run.write_main("bin/bad-check.sh", "[ -e made.txt ]\n")
    run.write_main("bin/bad-fix.sh", "touch made.txt\n")
    assert run.step(users_checkout=True) == _PASSED
    assert run.committed() == ["made.txt"]


_LEFTOVER: Final = "state/run_summaries/feat_x.md"
_REPORTS: Final = "state/run_summaries/feat_x_reports.json"


def _leftover_run(tmp_path: Path) -> _Run:
    """`a.md` needs the fix, and the run left `_LEFTOVER` uncommitted."""
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.commit()
    run.write(_LEFTOVER, "left by the run\n")
    return run


def test_a_leftover_of_the_run_lets_the_fix_start_and_stays_uncommitted(tmp_path: Path) -> None:
    run = _leftover_run(tmp_path)
    assert run.step(users_checkout=True, own_changes=lambda: (_LEFTOVER,)) == _PASSED
    assert run.committed() == ["a.md"]
    assert list(uncommitted_changes(run.root)) == [_LEFTOVER]
    assert run.read(_LEFTOVER) == "left by the run\n"
    assert run.record.read() is None


def test_a_leftover_the_fix_rewrites_is_committed_with_the_fix(tmp_path: Path) -> None:
    run = _leftover_run(tmp_path)
    run.write_main("bin/bad-fix.sh", f"{_FIX_BAD}echo fixed > {_LEFTOVER}\n")
    assert run.step(users_checkout=True, own_changes=lambda: (_LEFTOVER,)) == _PASSED
    assert run.committed() == ["a.md", _LEFTOVER]
    assert uncommitted_changes(run.root) == {}


def test_a_leftover_beside_a_users_change_parks_naming_the_users_file_alone(
    tmp_path: Path,
) -> None:
    run = _leftover_run(tmp_path)
    run.write("notes.txt", "the user's\n")
    assert run.step(users_checkout=True, own_changes=lambda: (_LEFTOVER,)) == _PARK
    assert run.ran() == ["bad-check"]
    assert run.question().startswith(_USERS_CHANGES)
    assert "\n- `notes.txt`\n\nCommit" in run.question()
    assert _LEFTOVER not in run.question()
    assert run.record.read() is None


def test_a_leftover_counts_as_the_users_without_the_argument_or_when_it_fails(
    tmp_path: Path,
) -> None:
    def fails() -> tuple[str, ...]:
        raise OSError("no answer")

    run = _leftover_run(tmp_path)
    assert run.step(users_checkout=True) == _PARK
    assert f"\n- `{_LEFTOVER}`\n" in run.question()
    run.answer()
    assert run.step(users_checkout=True, own_changes=fails) == EndOfRunOutcome("park", (1,))
    assert f"\n- `{_LEFTOVER}`\n" in run.question(2)
    assert run.fix_commits() == 0


def test_the_leftovers_are_asked_for_only_before_a_first_fix_in_the_users_checkout(
    tmp_path: Path,
) -> None:
    asked: list[str] = []

    def own_changes() -> tuple[str, ...]:
        asked.append("asked")
        return (_LEFTOVER,)

    run = _leftover_run(tmp_path)
    assert run.step(own_changes=own_changes) == _PASSED
    assert run.fix_commits() == 1
    assert run.step(users_checkout=True, own_changes=own_changes) == _PASSED
    assert asked == []
    git(run.root, "revert", "--no-edit", "HEAD")
    assert run.step(users_checkout=True, own_changes=own_changes) == _PASSED
    assert run.fix_commits() == 2
    assert asked == ["asked"]


@pytest.mark.parametrize("edited", [False, True], ids=["as-the-run-left-it", "edited"])
def test_a_reports_record_no_commit_holds_is_told_from_a_users_edit_of_it(
    tmp_path: Path, edited: bool
) -> None:
    run = _Run(tmp_path, bad=(_NO_BAD, _FIX_BAD))
    run.write("a.md", "bad\n")
    run.commit()
    run.write(_REPORTS, '{"reports": {}}\n')
    ClosingFilesRecord(run.root, "state", "feat_x").note(_REPORTS)
    if edited:
        run.write(_REPORTS, '{"reports": {}, "mine": 1}\n')

    def own_changes() -> tuple[str, ...]:
        return runs_closing_changes(
            run.root,
            "state",
            "feat_x",
            main_repo=run.main,
            home=None,
            observations=Observations(),
            graphs={},
        )

    outcome = run.step(users_checkout=True, own_changes=own_changes)
    assert list(uncommitted_changes(run.root)) == [_REPORTS]
    if edited:
        assert outcome == _PARK
        assert f"\n- `{_REPORTS}`\n\nCommit" in run.question()
        assert run.fix_commits() == 0
    else:
        assert outcome == _PASSED
        assert run.committed() == ["a.md"]


_WORKFLOW_CHECK: Final = "! grep -rq bad .github a.md\n"


def test_a_workflow_file_a_fix_changes_is_put_back_and_named(tmp_path: Path) -> None:
    fix = f"echo good | tee a.md {_WORKFLOW} .github/workflows/new.yml\nchmod -x {_WORKFLOW}\n"
    run = _Run(tmp_path, bad=(_WORKFLOW_CHECK, fix))
    run.write("a.md", "bad\n")
    run.write(_WORKFLOW, "bad\n")
    (run.root / _WORKFLOW).chmod(0o755)
    run.commit()
    assert run.step() == _PARK
    assert run.committed() == ["a.md"]
    assert uncommitted_changes(run.root) == {}
    assert run.read(_WORKFLOW) == "bad\n"
    assert f"- `{_WORKFLOW}`\n- `.github/workflows/new.yml`\n" in run.question()


def test_a_workflow_edit_left_uncommitted_is_put_back_at_the_start(tmp_path: Path) -> None:
    run = _Run(tmp_path, bad=(_WORKFLOW_CHECK, "true\n"))
    run.write(_WORKFLOW, "bad\n")
    run.commit()
    assert run.step() == _PARK
    assert "put these workflow files back" not in run.question()
    run.write(_WORKFLOW, "good\n")
    run.answer()
    assert run.step() == EndOfRunOutcome("park", (1,))
    assert run.read(_WORKFLOW) == "bad\n"
    assert f"- `{_WORKFLOW}`\n" in run.question(2)
    assert run.calls() == 0


def test_a_workflow_folder_replaced_by_a_link_is_put_back_inside_the_copy(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "ci.yml").write_text("outside\n", encoding="utf-8")
    fix = f'rm -r .github/workflows\nln -s "{outside}" .github/workflows\n'
    run = _Run(tmp_path, bad=("exit 1\n", fix))
    run.write(_WORKFLOW, "bad\n")
    run.commit()
    assert run.step() == _PARK
    assert uncommitted_changes(run.root) == {}
    assert not (run.root / ".github/workflows").is_symlink()
    assert (outside / "ci.yml").read_text(encoding="utf-8") == "outside\n"
    assert run.calls() == 0
