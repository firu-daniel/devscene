"""Reads whether git tracks a path, what a path holds at `HEAD`, and which paths differ from it.

The rule: each reader runs one fixed argument vector with no shell, `git -C <repo_root> …`, as
`records/worktree_status.py` → `modified_tracked_paths` does. `is_tracked` is true when
`git ls-files -- <rel>` prints any line, so a folder is tracked when any file under it is.
`committed_bytes` is `None` when `git ls-tree --name-only HEAD -- <rel>` prints nothing; otherwise
it is `git show HEAD:<rel>`'s stdout, unchanged. `committed_text` is `committed_bytes` decoded as
UTF-8, `None` where that is `None`. `committed_files` is the
repo-relative paths `git ls-tree -r -z --name-only <commit> -- <rel>` prints, in git's order: every
file `commit`, `HEAD` unless given, holds at or under `<rel>`, `()` when it holds none. No bash
reader takes a commit there. Both unreadable shapes are a `RecordError` with a one-line message
naming the cause: a non-zero git exit names the command and git's first stderr line; bytes
`committed_text` cannot decode read `<repo_root>/<rel>: not UTF-8 text`. An `OSError`
launching `git` propagates unchanged. It returns values and decides nothing with them.

`uncommitted_changes` maps each committable path that differs from `HEAD`, sorted, to what is on
disk: `<mode> <blob id>`, or `absent` for a path `HEAD` holds and the disk does not. Only a regular
file or a symbolic link is on disk, and, as git has it, never one reached through a symbolic link.
The blob id is computed here over the raw bytes or the link text, in the hash whose length `HEAD`'s
ids have. Submodules and untracked embedded repositories are left out.
`ignored_files` is every untracked file git ignores, each by its own path and never as a folder.
`uncommittable_paths` is what that mapping leaves out, sorted and spelled as git lists it: each
submodule of `HEAD` or the index, changed or not, unless a file or a link stands there now, and each
untracked embedded repository with its final `/`.
`committed_file` is one path's mode and raw bytes at `commit`, `HEAD` unless given, `None` when that
commit holds no file or symbolic link there. `head_commit` is the id of the commit `HEAD` names.
`commits_changing` is the ids of the commits of `HEAD`'s history that change a path, as `rev-list`
simplifies that history, every commit before its parents; it has no bash reader.
`holds_commit` is whether the repository holds a commit, `False` and no `RecordError` for an id it
does not hold. `same_content_outside` is whether that commit and `HEAD` hold the same paths, modes
and objects outside `folder`, `False` for a commit `holds_commit` does not find.
`filtered_paths` is those of the given paths whose `filter` attribute is neither
`unspecified` nor `unset`, the test by which `commit-on-branch.sh` refuses a path.
`stored_as_committed` is those of the given paths that are regular files whose mode, and whose
content in the form git stores after its built-in conversions, are what `HEAD` holds. It leaves out
every path of `filtered_paths`, and every path `hash-object --stdin-paths` cannot take as written.
`is_as_committed` is whether a path is not in `uncommitted_changes`, or `stored_as_committed` names
it. A path absent both on disk and in `HEAD` is.
`modified_tracked_files` is the tracked paths of `uncommitted_changes`, sorted, a new file that is
staged among them. It leaves out untracked files, the paths of `stored_as_committed`, and the paths
of `filtered_paths`, which cannot be judged without running a filter and which
`commit-on-branch.sh` refuses.
`unpushed_workflow_paths` is the distinct paths under the root's `WORKFLOWS_DIRECTORY` changed by
commits of the checked-out branch that the remote is not known to hold, in first-seen order. It
reads what `hr_send_surface_var` (`cli/templates/scripts/lib/harness-run-lib.sh`) reads for
`push-branch.sh`: the commits not in `refs/remotes/origin/<branch>`, or in no
`refs/remotes/origin/*` ref when that one is absent, a rename counted on both sides and a merge
against its first parent. It is `()` with no `origin` ref at all and on a detached `HEAD`. It
fetches nothing, so a commit pushed from elsewhere counts as unpushed until the ref is refreshed.
`has_unpushed_commits` is whether that same selection holds any commit, whatever the commit changes.

**`uncommitted_changes`, `ignored_files`, `uncommittable_paths`, `modified_tracked_files`,
`committed_file`, `head_commit`, `commits_changing`, `holds_commit`, `same_content_outside`,
`filtered_paths`, `stored_as_committed`, `is_as_committed`, `unpushed_workflow_paths` and
`has_unpushed_commits` run outside the sandbox over a working copy whose `.git/config` a session may
have edited, so they must run nothing that configuration names.**
They use only `ls-tree`,
`ls-files`, `cat-file blob`, `cat-file --batch-check`, `rev-parse`, `check-attr`, `hash-object`,
`for-each-ref`, `rev-list` and `log`,
never `git status` or `git diff`, which can run a filter driver, pass `-c core.fsmonitor=false`, and
set `GIT_NO_LAZY_FETCH=1`, so a missing object of a partial clone is a failure and not a fetch.
`hash-object` can run a filter driver too, so it is given no path with one, and the drivers named
`unspecified` and `unset`, which `check-attr` prints as it prints no driver, are emptied for it.
`log` can run an external diff, a text conversion and a signature check, so each is switched off.

Deliberately not covered:
- A path outside the repository.
- A `HEAD` that does not exist.
- The commits a shallow clone lacks: `commits_changing` ends at the clone's oldest commit, which
  counts as changing every path it holds.
- Content conversion: a file that a filter or line-ending setting stores in another form than the
  disk's is always in `uncommitted_changes`.
- A sparse checkout, whose left-out files are `absent`.
- A branch whose configured remote is not `origin`: `unpushed_workflow_paths` and
  `has_unpushed_commits` still read `origin`.
- `GIT_NO_LAZY_FETCH` on a git older than 2.45, which may ignore it.
"""

import hashlib
import os
import stat
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.records.errors import RecordError

REGULAR_MODE: Final = "100644"
EXECUTABLE_MODE: Final = "100755"
LINK_MODE: Final = "120000"
# The fingerprint of a path `HEAD` holds and the disk does not.
ABSENT: Final = "absent"
# The mirror of `cli/src/remote/githubActions.ts` → `WORKFLOWS_DIR`, which owns the name.
WORKFLOWS_DIRECTORY: Final = ".github/workflows"
_BRANCH_REFS: Final = "refs/heads/"
_ORIGIN_REFS: Final = "refs/remotes/origin/"
_SHA256_ID_LENGTH: Final = 64
_NO_HIDDEN_DRIVER: Final = tuple(
    argument
    for name in ("unspecified", "unset")
    for setting in ("clean=", "process=", "required=false")
    for argument in ("-c", f"filter.{name}.{setting}")
)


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


def committed_files(repo_root: Path, rel: str, *, commit: str = "HEAD") -> tuple[str, ...]:
    raw = _git(repo_root, "ls-tree", "-r", "-z", "--name-only", commit, "--", rel)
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


def commits_changing(repo_root: Path, rel: str) -> tuple[str, ...]:
    listed = _inert_git(repo_root, "rev-list", "--topo-order", "HEAD", "--", rel)
    return tuple(listed.decode("ascii").splitlines())


def holds_commit(repo_root: Path, commit: str) -> bool:
    answer = _inert_git(
        repo_root,
        "cat-file",
        "--batch-check=%(objecttype)",
        stdin=os.fsencode(commit) + b"\n",
    )
    return answer.strip() == b"commit"


def same_content_outside(repo_root: Path, commit: str, folder: str) -> bool:
    if not holds_commit(repo_root, commit):
        return False
    then, now = _entries(repo_root, commit), _head_entries(repo_root)
    return all(
        PurePosixPath(rel).is_relative_to(folder)
        for rel in then.keys() | now.keys()
        if then.get(rel) != now.get(rel)
    )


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


def stored_as_committed(repo_root: Path, rels: Sequence[str]) -> frozenset[str]:
    filtered = filtered_paths(repo_root, rels)
    # `--stdin-paths` reads one path per line, drops a final carriage return and unquotes a path
    # that starts with a quote.
    plain = [
        rel
        for rel in rels
        if rel not in filtered and "\n" not in rel and not rel.endswith("\r") and rel[:1] != '"'
    ]
    if not plain:
        return frozenset()
    entries = _head_entries(repo_root)
    linked: dict[str, bool] = {}
    committed: dict[str, str] = {}
    for rel in plain:
        mode, _, object_id = entries.get(rel, ("", "", ""))
        if mode not in (REGULAR_MODE, EXECUTABLE_MODE) or _behind_link(repo_root, rel, linked):
            continue
        if _disk_mode(repo_root / rel) == mode:
            committed[rel] = object_id
    if not committed:
        return frozenset()
    answer = _inert_git(
        repo_root,
        *_NO_HIDDEN_DRIVER,
        "hash-object",
        "--stdin-paths",
        stdin=b"".join(os.fsencode(rel) + b"\n" for rel in committed),
    )
    stored = answer.decode("ascii").splitlines()
    return frozenset(
        rel
        for (rel, object_id), found in zip(committed.items(), stored, strict=True)
        if found == object_id
    )


def uncommitted_changes(repo_root: Path) -> Mapping[str, str]:
    committed: dict[str, str] = {}
    submodules: set[str] = set()
    algorithm = "sha1"
    for rel, (mode, kind, object_id) in _head_entries(repo_root).items():
        if len(object_id) == _SHA256_ID_LENGTH:
            algorithm = "sha256"
        if kind == "commit":
            submodules.add(rel)
        else:
            committed[rel] = f"{mode} {object_id}"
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


def is_as_committed(repo_root: Path, rel: str) -> bool:
    return rel not in uncommitted_changes(repo_root) or bool(stored_as_committed(repo_root, [rel]))


def ignored_files(repo_root: Path) -> tuple[str, ...]:
    listed = _inert_git(
        repo_root, "ls-files", "-z", "--others", "--ignored", "--exclude-standard"
    ).split(b"\0")
    return tuple(os.fsdecode(name) for name in listed if name and not name.endswith(b"/"))


def uncommittable_paths(repo_root: Path) -> tuple[str, ...]:
    staged = _inert_git(repo_root, "ls-files", "-z", "--stage").split(b"\0")
    links = {
        os.fsdecode(entry.partition(b"\t")[2]) for entry in staged if entry.startswith(b"160000 ")
    }
    links |= {rel for rel, (_, kind, _) in _head_entries(repo_root).items() if kind == "commit"}
    others = _inert_git(repo_root, "ls-files", "-z", "--others", "--exclude-standard").split(b"\0")
    embedded = {os.fsdecode(name) for name in others if name.endswith(b"/")}
    return tuple(sorted({rel for rel in links if _disk_mode(repo_root / rel) is None} | embedded))


def modified_tracked_files(repo_root: Path) -> tuple[str, ...]:
    changes = uncommitted_changes(repo_root)
    listed = _inert_git(repo_root, "ls-files", "-z", "--others", "--exclude-standard")
    untracked = {os.fsdecode(name) for name in listed.split(b"\0") if name}
    tracked = [rel for rel in changes if rel not in untracked]
    left_out = filtered_paths(repo_root, tracked) | stored_as_committed(repo_root, tracked)
    return tuple(sorted(rel for rel in tracked if rel not in left_out))


def has_unpushed_commits(repo_root: Path) -> bool:
    return bool(_unpushed_commits(repo_root))


def unpushed_workflow_paths(repo_root: Path) -> tuple[str, ...]:
    commits = _unpushed_commits(repo_root)
    # `log --stdin` with no revision would log `HEAD`.
    if not commits:
        return ()
    changed = _inert_git(
        repo_root,
        "log",
        "--format=",
        "--name-only",
        "--no-renames",
        "--no-ext-diff",
        "--no-textconv",
        "--no-show-signature",
        "-m",
        "--first-parent",
        "--no-walk=unsorted",
        "-z",
        "--stdin",
        stdin=commits,
    )
    names = (os.fsdecode(name) for name in changed.split(b"\0"))
    return tuple(
        dict.fromkeys(name for name in names if name.startswith(f"{WORKFLOWS_DIRECTORY}/"))
    )


def _unpushed_commits(repo_root: Path) -> bytes:
    """`rev-list`'s lines for the checked-out branch's commits `origin` is not known to hold."""
    head = os.fsdecode(_inert_git(repo_root, "rev-parse", "--symbolic-full-name", "HEAD")).strip()
    if not head.startswith(_BRANCH_REFS):
        return b""
    listed = _inert_git(repo_root, "for-each-ref", "--format=%(refname)", _ORIGIN_REFS)
    known = os.fsdecode(listed).splitlines()
    if not known:
        return b""
    tracking = _ORIGIN_REFS + head.removeprefix(_BRANCH_REFS)
    exclusion = tracking if tracking in known else "--remotes=origin"
    return _inert_git(repo_root, "rev-list", head, "--not", exclusion, "--")


def _head_entries(repo_root: Path) -> dict[str, tuple[str, str, str]]:
    return _entries(repo_root, "HEAD")


def _entries(repo_root: Path, commit: str) -> dict[str, tuple[str, str, str]]:
    """The mode, kind and object id of each path `commit` holds."""
    entries: dict[str, tuple[str, str, str]] = {}
    for entry in _inert_git(repo_root, "ls-tree", "-r", "-z", commit).split(b"\0"):
        if entry:
            meta, _, name = entry.partition(b"\t")
            mode, kind, object_id = meta.decode("ascii").split(" ")
            entries[os.fsdecode(name)] = (mode, kind, object_id)
    return entries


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


def _disk_mode(path: Path) -> str | None:
    """Git's mode of a regular file or a symbolic link, `None` for anything else."""
    try:
        status = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    if stat.S_ISLNK(status.st_mode):
        return LINK_MODE
    if stat.S_ISREG(status.st_mode):
        return EXECUTABLE_MODE if status.st_mode & stat.S_IXUSR else REGULAR_MODE
    return None


def _on_disk(path: Path, algorithm: str) -> str | None:
    mode = _disk_mode(path)
    if mode is None:
        return None
    data = os.fsencode(os.readlink(path)) if mode == LINK_MODE else path.read_bytes()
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
