"""The rewrite that takes this machine's paths out of a text about to be committed.

The rule:
- `machine_needles` admits the worktree, the main checkout and the home directory, each less one
  trailing `/`, and each one's resolved path when it differs, so `/var/…` is never rewritten inside
  `/private/var/…`. A path already admitted is not admitted twice, so a main checkout equal to the
  worktree is the worktree. A needle that is empty, `/`, one path segment or carries `'` is dropped
  with a log line. The longest needle goes first.
- `rewrite_machine_paths` is `PRL_REWRITE_AWK` (`cli/templates/scripts/lib/planning-record-lib.sh`,
  read in its history before the bash driver's retirement): it goes line by line, and a match counts
  only where the line ends or the needle is followed by `/` or a `_DELIMITERS` character. The
  worktree becomes its repo-relative remainder or `.`; the main checkout that remainder and
  `MAIN_CHECKOUT_SUFFIX`; the home directory `~`. Unlike it, a needle still present after that
  becomes `MACHINE_PATH_LABEL`, so none survives.
- `scrub_absolute_paths` takes out the absolute paths under no needle. A `/` at the start of a line
  or after a `_PATH_OPENERS` character, opening a path of two or more segments, becomes the path's
  last segment, a space and `MACHINE_PATH_LABEL`. One segment, such as `/devscene:branch-answer`,
  and a URL other than a `file://` one are left alone. A `file://` URL's path is scrubbed as any
  other, its scheme taken out with it. With `roots`, the caller's list of the names directly under
  `/`, only a path whose first segment is in it is scrubbed: quoted text must stay unchanged but for
  this machine's paths, and `/api/v1/users` in it is a route of the project. With `roots` a path is
  also found after an emphasis run that closes later on the line, a curly quote, a one-letter flag
  such as `-I`, and an `@` followed by one of `_ARGUMENT_FILE_ROOTS`; a glob and an import alias are
  left alone, and so are the files of `_DEVICE_FILES`, such as `/dev/null`. It is only for text the
  driver wrote itself or quotes into the digest, never text an earlier writer put in a file.
- `machine_path_cleaner` returns the function that applies `rewrite_machine_paths` and then
  `scrub_absolute_paths`, whose `roots` are the names directly under `/`, read once when the
  function is built. It logs no dropped needle.

Deliberately not covered:
- A project route whose first segment is also a directory of this machine, such as `/home/feed`: it
  is scrubbed.
- A `file://` URL that names a host, such as `file://localhost/…`, which is left alone.
- The part of an absolute path after a space: a space ends a path.
- With `roots`, a glob shaped exactly like emphasis, such as `"*/bin/cli*"`, or a glob ending a bold
  phrase, such as `**use **/bin/cli.js**`: it is scrubbed.
- With `roots`, `@` before any other directory of this machine, such as `@/opt/x/args`: it is left
  alone, because `@/lib/utils` has the same shape.
- With `roots`, a path after mixed emphasis (`**_/private/…_**`) or after any other character not
  named above, such as a dash (`—/private/…`): it is left alone.
"""

import os
import re
from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

MAIN_CHECKOUT_SUFFIX: Final = " (main checkout)"
HOME_REPLACEMENT: Final = "~"
MACHINE_PATH_LABEL: Final = "(machine path)"
# The same on every machine, so quoting one names no location on this one.
_DEVICE_FILES: Final = frozenset(
    {"/dev/null", "/dev/stdin", "/dev/stdout", "/dev/stderr", "/dev/tty"}
)
# What prose, emphasis or a shell operator can leave on the end of a matched device file.
_DEVICE_FILE_TRAILERS: Final = "*_.:?!&|”’"
_DELIMITERS: Final = "` \t'\"),;]>"
_PATH_OPENERS: Final = _DELIMITERS + "([{<=:|"
_PATH_CHARACTERS: Final = rf"[^\r\n{re.escape(_DELIMITERS)}]*"
_FILE_SCHEME: Final = "file://"
# A URL alternative consumes the whole URL, so a path in its query is left alone with it. A
# `file://` URL is matched first, because its path is this machine's.
_URL_OR_PATH: Final = re.compile(
    rf"(?<![A-Za-z]){_FILE_SCHEME}{_PATH_CHARACTERS}|://{_PATH_CHARACTERS}"
    rf"|(?<![^\r\n{re.escape(_PATH_OPENERS)}])/{_PATH_CHARACTERS}"
)
# Quoted Markdown also puts a path after emphasis, `@`, a curly quote or a flag such as `-I`.
# A `*` or `_` run is emphasis only where it starts a word and the same run ends a later one on
# the line; any other is a glob, and a `*` after `/` always is.
_EMPHASIS_END: Final = r"(?<![\s/*_])(?P=run)(?![*_])(?=[)\]}>\"'”’.,;:!?|—–]*(?:\s|$))"
# `@/lib/utils` is an import alias, so `@` opens a path only under a name no alias uses.
_ARGUMENT_FILE_ROOTS: Final = "private|tmp|var|Users"
_QUOTED_URL_OR_PATH: Final = re.compile(
    rf"{_URL_OR_PATH.pattern}"
    r"|(?<![^\s(\[{<>|\"'“‘])(?P<run>\*{1,3}|_{1,3})"
    rf"(?=/(?:(?!\s(?P=run)/)[^\r\n])*?{_EMPHASIS_END})"
    rf"/(?:(?!{_EMPHASIS_END})[^\r\n{re.escape(_DELIMITERS)}])*"
    rf"|(?<=[“‘])/[^\r\n”’{re.escape(_DELIMITERS)}]*"
    rf"|(?<=@)/(?=(?:{_ARGUMENT_FILE_ROOTS})/){_PATH_CHARACTERS}"
    rf"|(?<=-[A-Za-z])(?<![^\r\n{re.escape(_PATH_OPENERS)}]-[A-Za-z])/{_PATH_CHARACTERS}"
)

NeedleKind = Literal["worktree", "main", "home"]


@dataclass(frozen=True)
class Needle:
    path: str
    kind: NeedleKind


def _needle(source: str, path: str, log: Callable[[str], None]) -> str | None:
    path = path.removesuffix("/")
    if not path or "'" in path:
        log(f"observations: the {source} needle is empty or quoted; dropped")
        return None
    rest = path.removeprefix("/")
    if "/" not in rest:
        log(f"observations: the {source} needle '{path}' is one path segment; dropped")
        return None
    return path


def machine_needles(
    *, worktree: str, main_repo: str, home: str | None, log: Callable[[str], None]
) -> tuple[Needle, ...]:
    roots: tuple[tuple[str, str, NeedleKind], ...] = (
        ("worktree", worktree, "worktree"),
        ("main checkout", main_repo, "main"),
        ("home", home or "", "home"),
    )
    found: dict[str, Needle] = {}
    for source, root, kind in roots:
        path = _needle(source, root, log)
        if path is None:
            continue
        found.setdefault(path, Needle(path, kind))
        resolved = str(Path(path).resolve())
        if resolved != path:
            resolved_path = _needle(f"resolved {source}", resolved, log)
            if resolved_path is not None:
                found.setdefault(resolved_path, Needle(resolved_path, kind))
    return tuple(sorted(found.values(), key=lambda needle: -len(needle.path)))


def _is_delimiter(character: str) -> bool:
    return character == "" or character in _DELIMITERS


def _rewrite_line(line: str, needle: Needle) -> str:
    out: list[str] = []
    while (position := line.find(needle.path)) >= 0:
        out.append(line[:position])
        rest = line[position + len(needle.path) :]
        follower = rest[:1]
        if follower != "/" and not _is_delimiter(follower):
            out.append(needle.path)
            line = rest
            continue
        if needle.kind == "home":
            out.append(HOME_REPLACEMENT)
            line = rest
            continue
        if follower == "/":
            rest = rest[1:]
        end = next(
            (index for index, character in enumerate(rest) if _is_delimiter(character)),
            len(rest),
        )
        out.append(rest[:end] or ".")
        if needle.kind == "main":
            out.append(MAIN_CHECKOUT_SUFFIX)
        line = rest[end:]
    return "".join(out) + line


def rewrite_machine_paths(text: str, needles: Sequence[Needle]) -> str:
    lines = text.split("\n")
    for needle in needles:
        lines = [_rewrite_line(line, needle) for line in lines]
    rewritten = "\n".join(lines)
    for needle in needles:
        rewritten = rewritten.replace(needle.path, MACHINE_PATH_LABEL)
    return rewritten


def scrub_absolute_paths(text: str, *, roots: Collection[str] | None = None) -> str:
    def scrub(match: re.Match[str]) -> str:
        found = match.group()
        run = match.groupdict().get("run") or ""
        path = found.removeprefix(run).removeprefix(_FILE_SCHEME)
        segments = [segment for segment in path.split("/") if segment]
        if not path.startswith("/") or len(segments) < 2:
            return found
        if roots is not None and segments[0] not in roots:
            return found
        if roots is not None and path.rstrip(_DEVICE_FILE_TRAILERS) in _DEVICE_FILES:
            return found
        return f"{run}{segments[-1]} {MACHINE_PATH_LABEL}"

    pattern = _URL_OR_PATH if roots is None else _QUOTED_URL_OR_PATH
    return pattern.sub(scrub, text)


def machine_path_cleaner(
    *, worktree: str, main_repo: str, home: str | None
) -> Callable[[str], str]:
    needles = machine_needles(
        worktree=worktree, main_repo=main_repo, home=home, log=lambda _line: None
    )
    roots = frozenset(os.listdir("/"))
    return lambda text: scrub_absolute_paths(rewrite_machine_paths(text, needles), roots=roots)
