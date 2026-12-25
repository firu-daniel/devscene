"""The rule this file exists to enforce: each park of the end-of-run step names its check in the
title, carries what the owner needs to act on, says that any answer runs the checks again and that
the run finishes only when they pass, and ends with one `## Q1 — …` question. A substituted value is
never rescanned for a token, and the check's output is the last 60 lines in a fence longer than any
run of backticks in them.

Every expected value is a literal written from the rules.

Deliberately not covered:
- Writing the question file: `host/run_records.py` → `write_park`.
- Which park a run raises: `test_end_of_run_step.py`.
"""

import pytest

from devscene_flow_host.host.end_of_run_parks import (
    EndOfRunPark,
    not_committed_park,
    not_run_park,
    still_failing_park,
    unreadable_list_park,
    users_changes_park,
)
from devscene_flow_host.records.end_of_run_checks import EndOfRunCheck

_CHECK = EndOfRunCheck(name="paths", check="bin/check.sh", fix="bin/fix.sh")


def _still_failing(
    *,
    fix_exit: int | None = 0,
    undone: bool = False,
    output: str = "a.md: bad\n",
    put_back: tuple[str, ...] = (),
) -> EndOfRunPark:
    return still_failing_park(
        _CHECK, fix_exit=fix_exit, undone=undone, output=output, put_back=put_back
    )


def test_a_check_still_failing_gives_the_exit_the_output_and_where_to_commit() -> None:
    assert _still_failing(fix_exit=4) == EndOfRunPark(
        title="End-of-run check paths still fails",
        body=(
            "End-of-run check `paths` still fails, so the run cannot finish. The main checkout's "
            "`bin/check.sh` is the check and its `bin/fix.sh` is the fix.\n"
            "\n"
            "The fix exited 4.\n"
            "\n"
            "The check's output, at most its last 60 lines:\n"
            "\n"
            "```\n"
            "a.md: bad\n"
            "```\n"
            "\n"
            "Correct the files and commit them to the branch: in the run's working copy for a "
            "local run, or pushed to the branch for a GitHub job. Commit and push a file under "
            "`.github/workflows/` by hand in both cases: no unattended run may commit one.\n"
            "\n"
            "## Q1 — Are the files `paths` reports corrected?\n"
            "\n"
            "Any answer runs the checks again. The run finishes only when they pass."
        ),
    )


def test_fixes_that_undo_one_another_and_a_workflow_file_put_back_are_stated() -> None:
    body = _still_failing(
        fix_exit=None, undone=True, put_back=(".github/workflows/a.yml", ".github/workflows/b.yml")
    ).body
    assert (
        "The fix did not run: no further fix was allowed.\n"
        "\n"
        "The configured fixes undo one another: every allowed round of fixes ran, and a check "
        "that had passed failed again.\n"
        "\n"
        "The run put these workflow files back to what the branch holds, because no unattended "
        "run may commit one:\n"
        "\n"
        "- `.github/workflows/a.yml`\n"
        "- `.github/workflows/b.yml`\n"
        "\n"
        "The check's output,"
    ) in body


def test_only_the_last_60_lines_of_the_output_are_kept() -> None:
    body = _still_failing(output="".join(f"line {n}\n" for n in range(1, 62))).body
    assert "```\nline 2\n" in body
    assert "\nline 61\n```\n" in body
    assert "line 1\n" not in body


@pytest.mark.parametrize(
    ("output", "fenced"),
    [
        ("a ```` b\n", "`````\na ```` b\n`````"),
        ("a `b`\n", "```\na `b`\n```"),
        ("", "```\n(no output)\n```"),
    ],
)
def test_the_fence_is_longer_than_any_backticks_in_the_output(output: str, fenced: str) -> None:
    assert f"lines:\n\n{fenced}\n\nCorrect" in _still_failing(output=output).body


def test_a_token_in_the_output_is_not_replaced() -> None:
    assert "```\n<name> <fix>\n```" in _still_failing(output="<name> <fix>\n").body


def test_a_script_not_run_names_the_script_the_cause_and_the_main_checkout() -> None:
    assert not_run_park(
        name="paths", script="bin/fix.sh", cause="bin/fix.sh: exited 127: no\nsuch tool"
    ) == EndOfRunPark(
        title="End-of-run check paths could not be run",
        body=(
            "`paths` could not be run, so the run cannot finish.\n"
            "\n"
            "- File: `bin/fix.sh`\n"
            "- Cause: bin/fix.sh: exited 127: no such tool\n"
            "\n"
            "- For a local run, repair the main checkout's copy of `bin/fix.sh`. The copy in the "
            "run's working copy is never used.\n"
            "- For a GitHub job, land the repair on the default branch, then merge the default "
            "branch into this one and push it. A job refuses a branch whose own commits changed "
            "this file.\n"
            "\n"
            "## Q1 — Is `bin/fix.sh` repaired?\n"
            "\n"
            "Any answer runs the checks again. The run finishes only when they pass."
        ),
    )


def test_an_unreadable_list_is_named_by_its_key() -> None:
    park = unreadable_list_park("not an array")
    assert park.title == "End-of-run check endOfRunChecks could not be run"
    assert "- File: `devscene.config.json`\n- Cause: not an array\n" in park.body


def test_a_refused_commit_names_the_fixed_checks_and_the_cause() -> None:
    assert not_committed_park(
        fixed=["paths", "spelling"], configured=["paths", "spelling", "links"], cause="refused"
    ) == EndOfRunPark(
        title="The end-of-run fixes were not committed: paths, spelling",
        body=(
            "The end-of-run fixes could not be committed, so the run cannot finish.\n"
            "\n"
            "- Fixed checks: paths, spelling\n"
            "- Cause: refused\n"
            "\n"
            "For a local run, the fixed files are left uncommitted in the run's working copy, and "
            "the resumed run commits them. A GitHub job starts from a new checkout, so its resumed "
            "run applies the fixes again.\n"
            "\n"
            "Clear the cause first. If the cause is that a file selects a filter driver, no run "
            "can commit that file: correct it and commit it to the branch by hand, in the run's "
            "working copy for a local run, or pushed to the branch for a GitHub job.\n"
            "\n"
            "## Q1 — Is the cause of the refused commit cleared?\n"
            "\n"
            "Any answer runs the checks again. The run finishes only when they pass."
        ),
    )


@pytest.mark.parametrize(
    ("configured", "names"), [(["paths", "links"], "paths, links"), ([], "endOfRunChecks")]
)
def test_a_refused_commit_of_an_earlier_drives_fixes_says_so(
    configured: list[str], names: str
) -> None:
    park = not_committed_park(fixed=[], configured=configured, cause="refused")
    assert park.title == f"The end-of-run fixes were not committed: {names}"
    assert f"- An earlier drive made the fixes. Configured checks: {names}\n" in park.body


def test_a_fix_held_back_by_the_users_changes_names_the_check_and_the_paths() -> None:
    assert users_changes_park(name="paths", paths=["a.md", "b c.md"]) == EndOfRunPark(
        title="End-of-run check paths needs a fix, and you have uncommitted changes",
        body=(
            "End-of-run check `paths` failed and its fix is due, but this checkout has "
            "uncommitted changes. The fix could mix with them, so it was not started.\n"
            "\n"
            "The changed files:\n"
            "\n"
            "- `a.md`\n"
            "- `b c.md`\n"
            "\n"
            "Commit these changes, or move them out of this checkout.\n"
            "\n"
            "## Q1 — Are the uncommitted changes committed or moved away?\n"
            "\n"
            "Any answer runs the checks again. The run finishes only when they pass."
        ),
    )


@pytest.mark.parametrize(
    ("count", "ending"),
    [
        (20, "- `20.md`\n\nCommit these changes"),
        (22, "- `20.md`\n\nand 2 more.\n\nCommit these changes"),
    ],
)
def test_at_most_20_changed_paths_are_listed(count: int, ending: str) -> None:
    body = users_changes_park(name="paths", paths=[f"{n}.md" for n in range(1, count + 1)]).body
    assert ending in body
    assert "- `21.md`" not in body


def test_a_value_utf_8_cannot_encode_is_replaced() -> None:
    park = not_run_park(name="a\ud800", script="b\ud800.sh", cause="c\ud800")
    assert park.title == "End-of-run check a? could not be run"
    assert "- File: `b?.sh`\n- Cause: c?\n" in park.body
