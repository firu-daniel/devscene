"""The rule this file exists to enforce: no root `machine_needles` admits survives
`rewrite_machine_paths` — the worktree, the main checkout and the home directory take their short
form where a delimiter follows them, and the label anywhere else — and `scrub_absolute_paths`
labels every other absolute path of two or more segments, leaving a single segment and any URL but
a `file://` one alone, and, given `roots`, a path whose first segment is not one of them. Given
`roots`, it also labels a path that follows Markdown emphasis, `@`, a curly quote or a one-letter
flag, and leaves a glob, an import alias and a standard device file alone. `machine_path_cleaner`
applies both, its `roots` the names directly under `/`.

Every expected value is a literal written from the task plan's contract, never taken from the code
under test.

Deliberately not covered:
- The observations file the rewrite is used on: `tests/test_observations.py`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.machine_paths import (
    Needle,
    machine_needles,
    machine_path_cleaner,
    rewrite_machine_paths,
    scrub_absolute_paths,
)

_NEEDLES = (
    Needle("/w/copies/wt", "worktree"),
    Needle("/w/main", "main"),
    Needle("/u/dan", "home"),
)


def test_every_kind_of_path_is_taken_out_of_one_text() -> None:
    text = (
        "see /w/copies/wt/src/a.py and /w/copies/wt here\n"
        "`/w/main/docs/x.md` and (/w/main)\n"
        "/u/dan/.config/y, /u/dan\n"
        "/w/copies/wtx\n"
        "log at /tmp/run-1/out.log; docs at https://example.com/a/b\n"
    )
    assert scrub_absolute_paths(rewrite_machine_paths(text, _NEEDLES)) == (
        "see src/a.py and . here\n"
        "`docs/x.md (main checkout)` and (. (main checkout))\n"
        "~/.config/y, ~\n"
        "(machine path)x\n"
        "log at out.log (machine path); docs at https://example.com/a/b\n"
    )


def test_a_needle_followed_by_a_non_delimiter_becomes_the_label() -> None:
    needles = (Needle("/a/home", "home"), Needle("/a/wt", "worktree"))
    assert rewrite_machine_paths("/a/wtx /a/homes\n/a/wt-1", needles) == (
        "(machine path)x (machine path)s\n(machine path)-1"
    )


def test_a_needle_the_rewrite_itself_joins_up_becomes_the_label() -> None:
    needles = (Needle("/long/needle", "home"), Needle("/a/wt", "worktree"))
    assert rewrite_machine_paths("/long/a/wt//needle", needles) == "(machine path)"


def test_an_unusable_needle_is_dropped_with_a_log_line() -> None:
    lines: list[str] = []
    assert machine_needles(worktree="/", main_repo="/solo", home="/x/it's", log=lines.append) == ()
    assert lines == [
        "observations: the worktree needle is empty or quoted; dropped",
        "observations: the main checkout needle '/solo' is one path segment; dropped",
        "observations: the home needle is empty or quoted; dropped",
    ]


def test_the_main_checkout_equal_to_the_worktree_is_dropped_and_longer_needles_go_first() -> None:
    lines: list[str] = []
    assert machine_needles(
        worktree="/a/b/", main_repo="/a/b", home="/a/b/c/d", log=lines.append
    ) == (Needle("/a/b/c/d", "home"), Needle("/a/b", "worktree"))
    assert lines == []


def test_a_root_reached_through_a_link_is_a_needle_in_both_forms(tmp_path: Path) -> None:
    base = tmp_path.resolve()
    (base / "real-directory" / "wt").mkdir(parents=True)
    (base / "link").symlink_to(base / "real-directory")
    lines: list[str] = []
    needles = machine_needles(
        worktree=f"{base}/link/wt", main_repo="/a/main", home="/a/home", log=lines.append
    )
    assert needles == (
        Needle(f"{base}/real-directory/wt", "worktree"),
        Needle(f"{base}/link/wt", "worktree"),
        Needle("/a/main", "main"),
        Needle("/a/home", "home"),
    )
    assert lines == []


def test_a_resolved_form_holding_the_other_form_is_rewritten_whole() -> None:
    needles = (Needle("/private/var/x/wt", "worktree"), Needle("/var/x/wt", "worktree"))
    assert rewrite_machine_paths("/private/var/x/wt/a.py /var/x/wt/b.py", needles) == "a.py b.py"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("/tmp/a/b.log", "b.log (machine path)"),
        ("first\n/tmp/a/b.log\nlast", "first\nb.log (machine path)\nlast"),
        ("`/tmp/a/b.log`", "`b.log (machine path)`"),
        ("(/tmp/a/b.log)", "(b.log (machine path))"),
        ("--out=/tmp/a/b.log", "--out=b.log (machine path)"),
        ("cause:/tmp/a/b.log", "cause:b.log (machine path)"),
        ("in /tmp/a/ now", "in a (machine path) now"),
        ("run /devscene:branch-answer", "run /devscene:branch-answer"),
        ("under /tmp/ and /", "under /tmp/ and /"),
        ("https://example.com/a/b?next=/c/d", "https://example.com/a/b?next=/c/d"),
        ("src/a/b.py and ~/x/y", "src/a/b.py and ~/x/y"),
        ("at file:///opt/x/cli.js:12:3", "at cli.js:12:3 (machine path)"),
        ("(file:///opt/x/cli.js)", "(cli.js (machine path))"),
        ("file://~/x/cli.js and file://src/a.py", "file://~/x/cli.js and file://src/a.py"),
        ("profile://x/y/z", "profile://x/y/z"),
    ],
)
def test_only_an_absolute_path_of_two_or_more_segments_is_scrubbed(
    text: str, expected: str
) -> None:
    assert scrub_absolute_paths(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("at /opt/x/cli.js now", "at cli.js (machine path) now"),
        ("at file:///opt/x/cli.js now", "at cli.js (machine path) now"),
        ("GET /api/v1/users", "GET /api/v1/users"),
        ("at file:///api/v1/users", "at file:///api/v1/users"),
        ("/optional/x/y", "/optional/x/y"),
    ],
)
def test_with_roots_only_a_path_under_one_of_them_is_scrubbed(text: str, expected: str) -> None:
    assert scrub_absolute_paths(text, roots={"opt", "private"}) == expected


def test_with_roots_a_path_already_shortened_stays() -> None:
    shortened = rewrite_machine_paths("/w/copies/wt/src/a.py /w/main/docs/x.md /u/dan/y", _NEEDLES)
    assert scrub_absolute_paths(shortened, roots={"opt", "private"}) == (
        "src/a.py docs/x.md (main checkout) ~/y"
    )


def test_without_roots_a_project_route_is_scrubbed() -> None:
    assert scrub_absolute_paths("GET /api/v1/users") == "GET users (machine path)"


def test_with_no_root_at_all_nothing_is_scrubbed() -> None:
    assert scrub_absolute_paths("/opt/x/cli.js", roots=()) == "/opt/x/cli.js"


_QUOTED_ROOTS = {"opt", "private", "bin", "etc", "tmp", "lib"}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("**/private/tmp/r/out.log**", "**out.log (machine path)**"),
        ("*/private/tmp/r/out.log*", "*out.log (machine path)*"),
        ("_/private/tmp/r/out.log_", "_out.log (machine path)_"),
        ("see **/private/tmp/r/a.md**, then", "see **a.md (machine path)**, then"),
        ("**/private/tmp/r/a.md is gone**", "**a.md (machine path) is gone**"),
        ("@/private/tmp/r/args", "@args (machine path)"),
        ("“/private/tmp/r/a.md”", "“a.md (machine path)”"),
        ("cc -I/opt/x/include", "cc -Iinclude (machine path)"),
        ("-I/opt/homebrew/include/x", "-Ix (machine path)"),
    ],
)
def test_with_roots_a_path_in_quoted_markdown_is_scrubbed(text: str, expected: str) -> None:
    assert scrub_absolute_paths(text, roots=_QUOTED_ROOTS) == expected


@pytest.mark.parametrize(
    "text",
    [
        "**/bin/cli.js",
        "packages/*/bin/cli.js",
        "src/**/etc/app.conf",
        "**/tmp/cache/*.json",
        "packages/*/lib/index.js",
        '"@/lib/utils"',
        "**/bin/cli.js and **/lib/index.js",
        "*/bin/cli-*.js",
        "**/bin/**",
        "#!/opt/x/env bash",
        "src/private/tmp/x ./private/tmp/x ~/private/tmp/x",
        "${X}/private/tmp/x",
        "https://example.com/a?p=/private/tmp/x",
    ],
)
def test_with_roots_a_glob_an_alias_and_a_relative_path_stay(text: str) -> None:
    assert scrub_absolute_paths(text, roots=_QUOTED_ROOTS) == text


@pytest.mark.parametrize(
    "text",
    [
        "run it with 2>/dev/null",
        "cmd > /dev/null 2>&1",
        "It goes to /dev/stderr.",
        "Should it go to /dev/null?",
        "sh: /dev/tty: Device not configured",
        "cmd >/dev/null&",
        "**/dev/null**",
    ],
)
def test_with_roots_a_standard_device_file_stays(text: str) -> None:
    assert scrub_absolute_paths(text, roots={"dev"}) == text


def test_with_roots_any_other_path_under_dev_is_scrubbed() -> None:
    assert scrub_absolute_paths("at /dev/shm/run/x", roots={"dev"}) == "at x (machine path)"


def test_without_roots_a_device_file_is_scrubbed() -> None:
    assert scrub_absolute_paths("2>/dev/null") == "2>null (machine path)"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("see /w/copies/wt/src/a.py", "see src/a.py"),
        ("see /w/main/docs/x.md", "see docs/x.md (main checkout)"),
        ("see /u/dan/.config/y", "see ~/.config/y"),
        ("see /etc/x/app.conf", "see app.conf (machine path)"),
        ("GET /no-such-root/v1/users", "GET /no-such-root/v1/users"),
    ],
)
def test_the_cleaner_rewrites_the_roots_and_scrubs_any_other_machine_path(
    text: str, expected: str
) -> None:
    clean = machine_path_cleaner(worktree="/w/copies/wt", main_repo="/w/main", home="/u/dan")
    assert clean(text) == expected
