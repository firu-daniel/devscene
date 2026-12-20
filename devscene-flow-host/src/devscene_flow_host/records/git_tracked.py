"""Reads whether git tracks a path, what a path holds at `HEAD`, and which paths differ from it.

The rule: each reader runs one fixed argument vector with no shell, `git -C <repo_root> …`, as
`records/worktree_status.py` → `modified_tracked_paths` does. `is_tracked` is true when
`git ls-files -- <rel>` prints any line, so a folder is tracked when any file under it is.
`committed_bytes` is `None` when `git ls-tree --name-only HEAD -- <rel>` prints nothing; otherwise
it is `git show HEAD:<rel>`'s stdout, unchanged. `committed_text` is `committed_bytes` decoded as
UTF-8, `None` where that is `None`. `committed_files` is the
repo-relative paths `git ls-tree -r -z --name-only HEAD -- <rel>` prints, in git's order: every file
`HEAD` holds at or under `<rel>`, `()` when it holds none. Both unreadable shapes
are a `RecordError` with a one-line message naming the cause: a non-zero git exit names the command
and git's first stderr line; bytes `committed_text` cannot decode read `<repo_root>/<rel>: not UTF-8
text`. An `OSError` launching `git` propagates unchanged. It returns values and decides nothing
with them.

`uncommitted_changes` maps each committable path that differs from `HEAD`, sorted, to what is on
disk: `<mode> <blob id>`, or `absent` for a path `HEAD` holds and the disk does not. Only a regular
file or a symbolic link is on disk, and, as git has it, never one reached through a symbolic link.
The blob id is computed here over the raw bytes or the link text, in the hash whose length `HEAD`'s
ids have. Submodules and untracked embedded repositories are left out.
`committed_file` is one path's mode and raw bytes at `commit`, `HEAD` unless given, `None` when that
commit holds no file or symbolic link there. `head_commit` is the id of the commit `HEAD` names.
`holds_commit` is whether the repository holds a commit, `False` and no `RecordError` for an id it
does not hold. `filtered_paths` is those of the given paths whose `filter` attribute is neither
`unspecified` nor `unset`, the test by which `commit-on-branch.sh` refuses a path.

**`uncommitted_changes`, `committed_file`, `head_commit`, `holds_commit` and `filtered_paths` run
outside the sandbox over a working copy whose `.git/config` a session may have edited, so they must
run nothing that configuration names.** They use only `ls-tree`, `ls-files`, `cat-file blob`,
`cat-file --batch-check`, `rev-parse` and `check-attr`, never a command that can run a filter driver
(`git status` and `git diff` can), pass `-c core.fsmonitor=false`, and set `GIT_NO_LAZY_FETCH=1`, so
a missing object of a partial clone is a failure and not a fetch.

Deliberately not covered:
- A path outside the repository.
- A `HEAD` that does not exist.
- Content conversion: a file that a filter or line-ending setting stores in another form than the
  disk's is always in `uncommitted_changes`.
- A sparse checkout, whose left-out files are `absent`.
- `GIT_NO_LAZY_FETCH` on a git older than 2.45, which may ignore it.
"""

import hashlib
import os
import stat
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

REGULAR_MODE: Final = "100644"
EXECUTABLE_MODE: Final = "100755"
LINK_MODE: Final = "120000"
# The fingerprint of a path `HEAD` holds and the disk does not.
ABSENT: Final = "absent"
_SHA256_ID_LENGTH: Final = 64


def is_tracked(repo_root: Path, rel: str) -> bool:
    return bool(_git(repo_root, "ls-files", "--", rel).strip())


def committed_bytes(repo_root: Path, rel: str) -> bytes | None:
    if not _git(repo_root, "ls-tree", "--name-only", "HEAD", "--", rel).strip():
        return None
    return _git(repo_root, "show", f"HEAD:{rel}")


def committed_text(repo_root: Path, rel: str) -> str | None:
    raw = committed_bytes(repo_root, rel)
    if raw is None:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{repo_root / rel}: not UTF-8 text") from None


def committed_files(repo_root: Path, rel: str) -> tuple[str, ...]:
    raw = _git(repo_root, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", rel)
    return tuple(os.fsdecode(name) for name in raw.split(b"\0") if name)


@dataclass(frozen=True)
class CommittedFile:
    """`mode` is git's, such as `100644`; `data` is the raw bytes, or a symbolic link's text."""

    mode: str
    data: bytes


def committed_file(repo_root: Path, rel: str, *, commit: str = "HEAD") -> CommittedFile | None:
    entry = _inert_git(repo_root, "ls-tree", "-z", commit, "--", rel)
    if not entry:
        return None
    mode, kind, object_id = entry.partition(b"\t")[0].decode("ascii").split(" ")
    if kind != "blob":
        return None
    return CommittedFile(mode, _inert_git(repo_root, "cat-file", "blob", object_id))


def head_commit(repo_root: Path) -> str:
    return _inert_git(repo_root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()


def holds_commit(repo_root: Path, commit: str) -> bool:
    answer = _inert_git(
        repo_root,
        "cat-file",
        "--batch-check=%(objecttype)",
        stdin=os.fsencode(commit) + b"\n",
    )
    return answer.strip() == b"commit"


def filtered_paths(repo_root: Path, rels: Sequence[str]) -> frozenset[str]:
    if not rels:
        return frozenset()
    answer = _inert_git(
        repo_root,
        "check-attr",
        "-z",
        "--stdin",
        "filter",
        stdin=b"".join(os.fsencode(rel) + b"\0" for rel in rels),
    )
    fields = answer.split(b"\0")
    return frozenset(
        os.fsdecode(path)
        for path, value in zip(fields[0::3], fields[2::3], strict=False)
        if value not in (b"unspecified", b"unset")
    )


def uncommitted_changes(repo_root: Path) -> Mapping[str, str]:
    committed: dict[str, str] = {}
    submodules: set[str] = set()
    algorithm = "sha1"
    for entry in _inert_git(repo_root, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
        if not entry:
            continue
        meta, _, name = entry.partition(b"\t")
        mode, kind, object_id = meta.decode("ascii").split(" ")
        if len(object_id) == _SHA256_ID_LENGTH:
            algorithm = "sha256"
        if kind == "commit":
            submodules.add(os.fsdecode(name))
        else:
            committed[os.fsdecode(name)] = f"{mode} {object_id}"
    listed = _inert_git(
        repo_root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"
    ).split(b"\0")
    # `ls-files` ends an untracked embedded repository's path in `/`.
    candidates = {os.fsdecode(name) for name in listed if name and not name.endswith(b"/")}
    linked: dict[str, bool] = {}
    changes: dict[str, str] = {}
    for rel in sorted((candidates | committed.keys()) - submodules):
        behind_link = _behind_link(repo_root, rel, linked)
        found = None if behind_link else _on_disk(repo_root / rel, algorithm)
        if found != committed.get(rel):
            changes[rel] = ABSENT if found is None else found
    return changes


def _behind_link(repo_root: Path, rel: str, linked: dict[str, bool]) -> bool:
    """Whether a folder above `rel` is a symbolic link; `linked` keeps each folder's answer."""
    parent = rel.rpartition("/")[0]
    if not parent:
        return False
    if parent not in linked:
        linked[parent] = (
            _behind_link(repo_root, parent, linked) or (repo_root / parent).is_symlink()
        )
    return linked[parent]


def _on_disk(path: Path, algorithm: str) -> str | None:
    try:
        status = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    if stat.S_ISLNK(status.st_mode):
        mode, data = LINK_MODE, os.fsencode(os.readlink(path))
    elif stat.S_ISREG(status.st_mode):
        mode = EXECUTABLE_MODE if status.st_mode & stat.S_IXUSR else REGULAR_MODE
        data = path.read_bytes()
    else:
        return None
    digest = hashlib.new(algorithm, b"blob %d\0" % len(data), usedforsecurity=False)
    digest.update(data)
    return f"{mode} {digest.hexdigest()}"


def _inert_git(repo_root: Path, *args: str, stdin: bytes | None = None) -> bytes:
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1"}
    return _git(repo_root, "-c", "core.fsmonitor=false", *args, env=env, stdin=stdin)


def _git(
    repo_root: Path,
    *args: str,
    env: Mapping[str, str] | None = None,
    stdin: bytes | None = None,
) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        env=env,
        input=stdin,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        first = lines[0] if lines else "no message"
        raise RecordError(
            f"git {' '.join(args)} in {repo_root} exited {result.returncode} ({first})"
        )
    return result.stdout
