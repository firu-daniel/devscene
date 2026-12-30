"""The rule this file exists to enforce: `is_tracked` is true when `git ls-files -- <rel>` prints
any line, so a folder is tracked when any file under it is; `committed_text` is `None` for a path
`HEAD` does not hold, and otherwise the path's text at `HEAD`, never the working copy's;
`committed_bytes` is the same read with the bytes unchanged, UTF-8 or not;
`committed_file` is the path's mode and bytes at `HEAD` or the commit given, `None` for a folder;
`head_commit` is `HEAD`'s commit id; `holds_commit` is `False`, not an error, for an id the
repository does not hold; `same_content_outside` is whether a commit and `HEAD` hold the same files
outside a folder, `False` for a commit the repository does not hold;
`filtered_paths` is the paths a `filter` attribute is set on;
`stored_as_committed` is the regular files git would store as what `HEAD` holds, line endings
converted, and runs no filter program;
`is_as_committed` is whether one path is as `HEAD` has it, true when both lack it and when only its
line endings differ;
`committed_files` is every file `HEAD` holds at or under a path, `()` when it holds none. A non-zero
git exit raises `RecordError` reading `git <args> in <root> exited <n> (<git's first stderr line>)`,
and bytes `committed_text` cannot decode raise `RecordError` reading `<root>/<rel>: not UTF-8 text`.
`uncommitted_changes` maps each committable path that differs from `HEAD` to `<mode> <blob id>`, or
to `absent`, and runs no program the repository's own configuration names.
`ignored_files` is every untracked file git ignores by its own path, one in an ignored folder too.
`uncommittable_paths` is the submodules and the untracked embedded repositories, sorted.
`modified_tracked_files` is the tracked paths that differ from `HEAD`, sorted, a staged new file
among them, without untracked, ignored and filtered paths and files differing only by a line-ending
conversion, and runs no such program either.
`unpushed_workflow_paths` is the distinct root workflow files that commits `origin` is not known to
hold change, in first-seen order, both sides of a rename and a merge's change against its first
parent among them; `()` with no `origin` ref and on a detached `HEAD`; and runs no such program.
`has_unpushed_commits` is whether there is any such commit, whatever it changes, `False` in those
same two cases.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged: no portable way to remove `git` from a
  test's `PATH` while the fixtures still need it.
- The exit status and wording of git's own stderr line: they are git's, so only the message's
  prefix is asserted.
- A file name that is not UTF-8: macOS refuses to create one.
"""

import hashlib
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    CommittedFile,
    committed_bytes,
    committed_file,
    committed_files,
    committed_text,
    filtered_paths,
    has_unpushed_commits,
    head_commit,
    holds_commit,
    ignored_files,
    is_as_committed,
    is_tracked,
    modified_tracked_files,
    same_content_outside,
    stored_as_committed,
    uncommittable_paths,
    uncommitted_changes,
    unpushed_workflow_paths,
)
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "feat_x")
    (root / "docs").mkdir()
    (root / "docs/index.md").write_text("committed\n", encoding="utf-8")
    commit(root, [root / "docs/index.md"], "one")


_CI = ".github/workflows/ci.yml"


def _commit_file(root: Path, rel: str, text: str = "x\n") -> None:
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(text, encoding="utf-8")
    commit(root, [root / rel], rel)


def _origin_at_head(root: Path, branch: str = "feat_x") -> None:
    git(root, "update-ref", f"refs/remotes/origin/{branch}", "HEAD")


def test_the_unpushed_workflow_paths_are_distinct_and_newest_commit_first(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    assert unpushed_workflow_paths(root) == ()
    _commit_file(root, _CI)
    _commit_file(root, "src/app.py")
    _commit_file(root, ".github/workflows/é one.yml")
    _commit_file(root, _CI, "again\n")
    assert unpushed_workflow_paths(root) == (_CI, ".github/workflows/é one.yml")


def test_a_workflow_commit_origin_holds_is_not_unpushed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _commit_file(root, _CI)
    _origin_at_head(root)
    _commit_file(root, "src/app.py")
    assert unpushed_workflow_paths(root) == ()


def test_a_workflow_file_renamed_out_of_the_directory_is_unpushed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _commit_file(root, _CI)
    _origin_at_head(root)
    git(root, "mv", _CI, "ci.yml")
    git(root, "commit", "-q", "-m", "moved")
    assert unpushed_workflow_paths(root) == (_CI,)


def test_a_nested_workflows_directory_is_not_counted(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    _commit_file(root, "docs/.github/workflows/ci.yml")
    assert unpushed_workflow_paths(root) == ()


def test_a_merge_counts_what_it_changes_against_its_first_parent(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    git(root, "checkout", "-q", "-b", "side")
    _commit_file(root, _CI)
    git(root, "checkout", "-q", "feat_x")
    _commit_file(root, "src/app.py")
    git(root, "merge", "-q", "--no-ff", "-m", "merge", "side")
    # With `side`'s own commit excluded, only the merge can name the file.
    git(root, "update-ref", "-d", "refs/remotes/origin/feat_x")
    git(root, "update-ref", "refs/remotes/origin/side", "side")
    assert unpushed_workflow_paths(root) == (_CI,)


def test_a_branch_origin_lacks_is_compared_with_every_other_origin_ref(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _commit_file(root, _CI)
    _origin_at_head(root, "main")
    assert unpushed_workflow_paths(root) == ()
    _commit_file(root, ".github/workflows/release.yml")
    assert unpushed_workflow_paths(root) == (".github/workflows/release.yml",)


def test_with_no_origin_ref_nothing_is_unpushed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _commit_file(root, _CI)
    git(root, "update-ref", "refs/remotes/upstream/feat_x", "HEAD~1")
    assert unpushed_workflow_paths(root) == ()


def test_a_detached_head_has_no_unpushed_workflow_paths(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    _commit_file(root, _CI)
    git(root, "checkout", "-q", "--detach")
    assert unpushed_workflow_paths(root) == ()


def test_a_commit_the_branchs_origin_ref_lacks_is_unpushed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    assert has_unpushed_commits(root) is False
    _commit_file(root, "src/app.py")
    # Another ref that holds the commit does not count while the branch has its own.
    _origin_at_head(root, "main")
    assert has_unpushed_commits(root) is True


def test_a_branch_origin_lacks_has_unpushed_commits_only_past_the_other_origin_refs(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root, "main")
    assert has_unpushed_commits(root) is False
    _commit_file(root, "src/app.py")
    assert has_unpushed_commits(root) is True


def test_with_no_origin_ref_there_are_no_unpushed_commits(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _commit_file(root, "src/app.py")
    git(root, "update-ref", "refs/remotes/upstream/feat_x", "HEAD~1")
    assert has_unpushed_commits(root) is False


def test_a_detached_head_has_no_unpushed_commits(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    _commit_file(root, "src/app.py")
    git(root, "checkout", "-q", "--detach")
    assert has_unpushed_commits(root) is False


def test_a_configured_signature_program_never_runs_for_the_unpushed_paths(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _origin_at_head(root)
    _commit_file(root, _CI)
    raw = git(root, "cat-file", "commit", "HEAD")
    headers, _, message = raw.partition("\n\n")
    signature = "gpgsig -----BEGIN PGP SIGNATURE-----\n \n x\n -----END PGP SIGNATURE-----"
    signed = tmp_path / "signed"
    signed.write_text(f"{headers}\n{signature}\n\n{message}", encoding="utf-8")
    signed_id = git(root, "hash-object", "-t", "commit", "-w", str(signed)).strip()
    git(root, "update-ref", "refs/heads/feat_x", signed_id)
    program, ran = _marker_script(tmp_path, "gpg")
    git(root, "config", "log.showSignature", "true")
    git(root, "config", "gpg.program", str(program))
    assert unpushed_workflow_paths(root) == (_CI,)
    assert not ran.exists()
    # The plant is live: a plain `git log` runs the program.
    git(root, "log", "-1")
    assert ran.exists()


def test_a_committed_file_is_tracked_and_its_committed_text_returned(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert is_tracked(root, "docs/index.md") is True
    assert committed_text(root, "docs/index.md") == "committed\n"


def test_an_untracked_file_is_not_tracked_and_has_no_committed_text(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert is_tracked(root, "docs/new.md") is False
    assert committed_text(root, "docs/new.md") is None


def test_a_folder_holding_one_tracked_file_is_tracked(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert is_tracked(root, "docs") is True


def test_a_modified_tracked_file_returns_the_committed_text(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").write_text("working copy\n", encoding="utf-8")
    assert committed_text(root, "docs/index.md") == "committed\n"


def test_the_committed_files_of_a_folder_leave_out_an_untracked_one(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/sub").mkdir()
    (root / "docs/sub/é one.md").write_text("two\n", encoding="utf-8")
    commit(root, [root / "docs/sub/é one.md"], "two")
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert committed_files(root, "docs/") == ("docs/index.md", "docs/sub/é one.md")
    assert committed_files(root, "docs/index.md") == ("docs/index.md",)


def test_a_path_head_does_not_hold_has_no_committed_files(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert committed_files(root, "absent/") == ()


def test_a_directory_outside_any_repository_is_a_record_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "not_a_repo"
    root.mkdir()
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    with pytest.raises(RecordError) as raised:
        is_tracked(root, "a.md")
    assert str(raised.value).startswith(f"git ls-files -- a.md in {root} exited ")
    with pytest.raises(RecordError) as raised:
        committed_text(root, "a.md")
    assert str(raised.value).startswith(f"git ls-tree --name-only HEAD -- a.md in {root} exited ")


def test_the_committed_bytes_of_a_tracked_file_are_what_head_holds(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").write_text("working copy\n", encoding="utf-8")
    assert committed_bytes(root, "docs/index.md") == b"committed\n"


def test_committed_bytes_returns_bytes_that_are_not_utf8_unchanged(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/binary.md").write_bytes(b"\xff\xfe\n")
    commit(root, [root / "docs/binary.md"], "two")
    assert committed_bytes(root, "docs/binary.md") == b"\xff\xfe\n"


def test_an_untracked_file_has_no_committed_bytes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert committed_bytes(root, "docs/new.md") is None


def test_a_committed_file_has_heads_mode_and_bytes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "run.sh").write_bytes(b"\xffrun\n")
    (root / "run.sh").chmod(0o755)
    (root / "link").symlink_to("docs/index.md")
    commit(root, [root / "run.sh", root / "link"], "two")
    (root / "run.sh").write_bytes(b"working copy\n")
    assert committed_file(root, "run.sh") == CommittedFile("100755", b"\xffrun\n")
    assert committed_file(root, "link") == CommittedFile("120000", b"docs/index.md")
    assert committed_file(root, "docs/index.md") == CommittedFile("100644", b"committed\n")


def test_a_folder_and_an_untracked_file_have_no_committed_file(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_text("new\n", encoding="utf-8")
    assert committed_file(root, "docs") is None
    assert committed_file(root, "docs/new.md") is None


def test_a_committed_file_is_read_at_an_older_commit(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    older = git(root, "rev-parse", "HEAD").strip()
    (root / "docs/index.md").write_bytes(b"second\n")
    (root / "new.md").write_bytes(b"new\n")
    commit(root, [root / "docs/index.md", root / "new.md"], "two")
    assert committed_file(root, "docs/index.md", commit=older) == CommittedFile(
        "100644", b"committed\n"
    )
    assert committed_file(root, "docs/index.md") == CommittedFile("100644", b"second\n")
    assert committed_file(root, "new.md", commit=older) is None


def test_the_head_commit_is_the_id_of_the_newest_commit(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert head_commit(root) == git(root, "log", "-1", "--format=%H").strip()


def test_only_a_commit_the_repository_holds_is_held(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert holds_commit(root, git(root, "rev-parse", "HEAD").strip()) is True
    assert holds_commit(root, "1" * 40) is False
    assert holds_commit(root, git(root, "rev-parse", "HEAD^{tree}").strip()) is False


def test_a_commit_that_touches_only_the_folder_has_the_same_content_outside_it(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    before = head_commit(root)
    assert same_content_outside(root, before, "state") is True
    _commit_file(root, "state/é/plan.md")
    assert same_content_outside(root, before, "state") is True
    # The working copy is not compared.
    (root / "docs/index.md").write_text("working copy\n", encoding="utf-8")
    assert same_content_outside(root, before, "state") is True


@pytest.mark.parametrize("change", ["edited", "added", "deleted", "mode", "sibling"])
def test_a_commit_that_changes_a_file_outside_the_folder_is_not_the_same(
    tmp_path: Path, change: str
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    before = head_commit(root)
    index = root / "docs/index.md"
    if change == "edited":
        _commit_file(root, "docs/index.md", "changed\n")
    elif change == "added":
        _commit_file(root, "docs/new.md")
    elif change == "deleted":
        index.unlink()
        commit(root, [index], "deleted")
    elif change == "mode":
        index.chmod(0o755)
        commit(root, [index], "mode")
    else:
        _commit_file(root, "state_two/x.md")
    assert same_content_outside(root, before, "state") is False


def test_a_change_committed_and_taken_back_is_the_same_content(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    before = head_commit(root)
    _commit_file(root, "docs/index.md", "changed\n")
    _commit_file(root, "docs/index.md", "committed\n")
    assert same_content_outside(root, before, "state") is True


def test_a_commit_the_repository_lacks_is_not_the_same_content(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert same_content_outside(root, "1" * 40, "state") is False


def test_committed_bytes_that_are_not_utf8_are_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    (tmp_path / "docs/binary.md").write_bytes(b"\xff\xfe")
    commit(tmp_path, [tmp_path / "docs/binary.md"], "two")
    with pytest.raises(RecordError) as raised:
        committed_text(tmp_path, "docs/binary.md")
    assert str(raised.value) == f"{tmp_path / 'docs/binary.md'}: not UTF-8 text"


def _blob(data: bytes, algorithm: str = "sha1") -> str:
    """Git's documented blob id: the hash of `blob <size>`, a NUL and the content."""
    return hashlib.new(algorithm, b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def test_a_clean_tree_has_no_uncommitted_changes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert uncommitted_changes(root) == {}


def test_a_modified_file_is_fingerprinted_staged_or_not(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").write_bytes(b"changed")
    expected = {"docs/index.md": f"100644 {_blob(b'changed')}"}
    assert uncommitted_changes(root) == expected
    git(root, "add", "docs/index.md")
    assert uncommitted_changes(root) == expected


def test_a_deleted_file_is_absent_staged_or_not(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").unlink()
    assert uncommitted_changes(root) == {"docs/index.md": "absent"}
    git(root, "add", "docs/index.md")
    assert uncommitted_changes(root) == {"docs/index.md": "absent"}


def test_an_untracked_and_a_new_staged_file_are_fingerprinted(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "untracked.md").write_bytes(b"u")
    (root / "staged.md").write_bytes(b"s")
    git(root, "add", "staged.md")
    assert uncommitted_changes(root) == {
        "staged.md": f"100644 {_blob(b's')}",
        "untracked.md": f"100644 {_blob(b'u')}",
    }


def test_a_new_staged_file_deleted_from_disk_is_left_out(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "staged.md").write_bytes(b"s")
    git(root, "add", "staged.md")
    (root / "staged.md").unlink()
    assert uncommitted_changes(root) == {}


def test_an_ignored_file_is_left_out(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitignore").write_text("*.log\n", encoding="utf-8")
    commit(root, [root / ".gitignore"], "two")
    (root / "run.log").write_text("log\n", encoding="utf-8")
    assert uncommitted_changes(root) == {}


def test_the_ignored_files_are_each_named_by_their_own_path(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitignore").write_text("*.log\nout/\n", encoding="utf-8")
    commit(root, [root / ".gitignore"], "two")
    (root / "out").mkdir()
    for name in ("a.log", "out/x", "b.txt"):
        (root / name).write_text("x\n", encoding="utf-8")
    assert ignored_files(root) == ("a.log", "out/x")


def test_a_changed_executable_bit_is_a_change(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").chmod(0o755)
    assert uncommitted_changes(root) == {"docs/index.md": "100755 " + _blob(b"committed\n")}


def test_a_symbolic_link_is_fingerprinted_by_its_text(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "link").symlink_to("docs/index.md")
    assert uncommitted_changes(root) == {"link": f"120000 {_blob(b'docs/index.md')}"}
    commit(root, [root / "link"], "two")
    assert uncommitted_changes(root) == {}


def test_a_file_behind_a_folder_replaced_by_a_link_is_absent(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs").rename(tmp_path / "moved")
    (root / "docs").symlink_to("../moved")
    assert uncommitted_changes(root) == {
        "docs": f"120000 {_blob(b'../moved')}",
        "docs/index.md": "absent",
    }


def test_a_file_and_a_folder_that_replace_each_other_are_changes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "a").write_bytes(b"a")
    commit(root, [root / "a"], "two")
    (root / "a").unlink()
    (root / "a").mkdir()
    (root / "a/b").write_bytes(b"b")
    shutil.rmtree(root / "docs")
    (root / "docs").write_bytes(b"d")
    assert uncommitted_changes(root) == {
        "a": "absent",
        "a/b": f"100644 {_blob(b'b')}",
        "docs": f"100644 {_blob(b'd')}",
        "docs/index.md": "absent",
    }


def test_a_name_with_a_space_and_a_non_ascii_character_is_kept(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/é one.md").write_bytes(b"e")
    assert uncommitted_changes(root) == {"docs/é one.md": f"100644 {_blob(b'e')}"}


def test_a_submodule_and_an_embedded_repository_are_left_out(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    _repo(root / "module")
    git(root, "add", "module")
    assert uncommitted_changes(root) == {}
    git(root, "commit", "-q", "-m", "two")
    (root / "module/docs/index.md").write_text("changed\n", encoding="utf-8")
    _repo(root / "embedded")
    assert uncommitted_changes(root) == {}
    assert uncommittable_paths(root) == ("embedded/", "module")


def test_a_sha256_repository_is_fingerprinted_in_sha256(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "--object-format=sha256")
    (root / "a").write_bytes(b"a")
    commit(root, [root / "a"], "one")
    assert uncommitted_changes(root) == {}
    (root / "a").write_bytes(b"b")
    assert uncommitted_changes(root) == {"a": f"100644 {_blob(b'b', 'sha256')}"}


def _marker_script(folder: Path, name: str) -> tuple[Path, Path]:
    """A program that writes its marker when it runs, and the marker. It reads no input: a
    planted `uploadpack` that did would wait for git while git waits for it."""
    script, marker = folder / f"{name}.sh", folder / f"{name}.ran"
    script.write_text(f"#!/bin/sh\n: > '{marker}'\n", encoding="utf-8")
    script.chmod(0o755)
    return script, marker


def test_a_configured_filter_and_fsmonitor_never_run(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text("*.md filter=planted\n", encoding="utf-8")
    commit(root, [root / ".gitattributes"], "two")
    clean, clean_ran = _marker_script(tmp_path, "clean")
    monitor, monitor_ran = _marker_script(tmp_path, "monitor")
    git(root, "config", "filter.planted.clean", f"'{clean}'")
    git(root, "config", "core.fsmonitor", str(monitor))
    # The committed length, so that only the content tells the two apart.
    (root / "docs/index.md").write_bytes(b"COMMITTED\n")
    assert list(uncommitted_changes(root)) == ["docs/index.md"]
    assert not clean_ran.exists()
    assert not monitor_ran.exists()
    # The plant is live: `git status` runs both programs.
    git(root, "status", "--porcelain")
    assert clean_ran.exists()
    assert monitor_ran.exists()


def test_the_filtered_paths_are_those_that_select_a_filter_which_never_runs(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text(
        "*.md filter=planted\nunset.md -filter\n", encoding="utf-8"
    )
    for name in ("é one.md", "unset.md", "plain.txt"):
        (root / name).write_text("text\n", encoding="utf-8")
    clean, clean_ran = _marker_script(tmp_path, "clean")
    git(root, "config", "filter.planted.clean", f"'{clean}'")
    rels = ("docs/index.md", "é one.md", "unset.md", "plain.txt")
    assert filtered_paths(root, rels) == {"docs/index.md", "é one.md"}
    assert filtered_paths(root, ()) == frozenset()
    assert not clean_ran.exists()
    # The plant is live: `git add` runs the program.
    git(root, "add", "é one.md")
    assert clean_ran.exists()


def test_a_committed_file_with_converted_line_endings_is_stored_as_committed(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text(
        "*.bat text eol=crlf\n*.md filter=planted\n", encoding="utf-8"
    )
    names = ("é one.bat", "edited.bat", "mode.bat", "linked.bat", "sub/behind.bat")
    (root / "sub").mkdir()
    for name in names:
        (root / name).write_bytes(b"one\r\ntwo\r\n")
    commit(root, [root / ".gitattributes", *(root / name for name in names)], "two")
    assert committed_bytes(root, "é one.bat") == b"one\ntwo\n"
    clean, clean_ran = _marker_script(tmp_path, "clean")
    git(root, "config", "filter.planted.clean", f"'{clean}'")
    (root / "edited.bat").write_bytes(b"one\r\nchanged\r\n")
    (root / "mode.bat").chmod(0o755)
    (root / "linked.bat").rename(tmp_path / "target.bat")
    (root / "linked.bat").symlink_to(tmp_path / "target.bat")
    (root / "sub").rename(tmp_path / "moved")
    (root / "sub").symlink_to(tmp_path / "moved")
    (root / "untracked.bat").write_bytes(b"one\r\ntwo\r\n")
    assert "é one.bat" in uncommitted_changes(root)
    rels = ("absent.bat", "docs/index.md", "untracked.bat", *names)
    assert stored_as_committed(root, rels) == {"é one.bat"}
    assert stored_as_committed(root, ("untracked.bat",)) == frozenset()
    assert stored_as_committed(root, ()) == frozenset()
    assert not clean_ran.exists()


def test_the_modified_tracked_files_are_the_changed_deleted_and_staged_new_ones(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (root / "deleted.md").write_bytes(b"d\n")
    (root / "same.md").write_bytes(b"same\n")
    commit(root, [root / name for name in (".gitignore", "deleted.md", "same.md")], "two")
    assert modified_tracked_files(root) == ()
    (root / "docs/index.md").write_bytes(b"changed\n")
    (root / "deleted.md").unlink()
    (root / "a staged é.md").write_bytes(b"s\n")
    git(root, "add", "a staged é.md")
    (root / "untracked.md").write_bytes(b"u\n")
    (root / "run.log").write_bytes(b"log\n")
    assert modified_tracked_files(root) == ("a staged é.md", "deleted.md", "docs/index.md")


def test_a_line_ending_only_difference_is_not_a_modified_tracked_file(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text("*.bat text eol=crlf\n", encoding="utf-8")
    for name in ("same.bat", "edited.bat"):
        (root / name).write_bytes(b"one\r\ntwo\r\n")
    names = (".gitattributes", "same.bat", "edited.bat")
    commit(root, [root / name for name in names], "two")
    (root / "edited.bat").write_bytes(b"one\r\nchanged\r\n")
    assert list(uncommitted_changes(root)) == ["edited.bat", "same.bat"]
    assert modified_tracked_files(root) == ("edited.bat",)


def test_an_unchanged_file_is_as_committed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert is_as_committed(root, "docs/index.md") is True


def test_a_changed_file_is_not_as_committed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/index.md").write_bytes(b"changed\n")
    assert is_as_committed(root, "docs/index.md") is False


def test_a_path_neither_the_disk_nor_head_holds_is_as_committed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    assert is_as_committed(root, "docs/absent.md") is True


def test_a_new_untracked_file_is_not_as_committed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / "docs/new.md").write_bytes(b"new\n")
    assert is_as_committed(root, "docs/new.md") is False


def test_a_file_differing_only_by_a_line_ending_conversion_is_as_committed(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text("*.bat text eol=crlf\n", encoding="utf-8")
    (root / "same.bat").write_bytes(b"one\r\ntwo\r\n")
    commit(root, [root / ".gitattributes", root / "same.bat"], "two")
    assert list(uncommitted_changes(root)) == ["same.bat"]
    assert is_as_committed(root, "same.bat") is True


def test_a_filtered_path_is_left_out_of_the_modified_tracked_files_and_nothing_runs(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text("*.md filter=planted\n", encoding="utf-8")
    (root / "plain.txt").write_bytes(b"one\n")
    commit(root, [root / ".gitattributes", root / "plain.txt"], "two")
    clean, clean_ran = _marker_script(tmp_path, "clean")
    monitor, monitor_ran = _marker_script(tmp_path, "monitor")
    git(root, "config", "filter.planted.clean", f"'{clean}'")
    git(root, "config", "core.fsmonitor", str(monitor))
    # The committed length, so that only the content tells the two apart.
    (root / "docs/index.md").write_bytes(b"COMMITTED\n")
    (root / "plain.txt").write_bytes(b"two\n")
    assert modified_tracked_files(root) == ("plain.txt",)
    assert not clean_ran.exists()
    assert not monitor_ran.exists()
    # The plant is live: `git status` runs both programs.
    git(root, "status", "--porcelain")
    assert clean_ran.exists()
    assert monitor_ran.exists()


@pytest.mark.parametrize("name", ['"quoted".bat', "new\nline.bat", "return.bat\r"])
def test_a_name_hash_object_cannot_take_is_not_stored_as_committed(
    tmp_path: Path, name: str
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / name).write_bytes(b"one\n")
    commit(root, [root / name], "two")
    assert stored_as_committed(root, (name, "docs/index.md")) == {"docs/index.md"}


@pytest.mark.parametrize("driver", ["unspecified", "unset"])
@pytest.mark.parametrize("setting", ["clean", "process"])
def test_a_driver_named_as_check_attr_prints_no_driver_never_runs(
    tmp_path: Path, driver: str, setting: str
) -> None:
    root = tmp_path / "repo"
    _repo(root)
    (root / ".gitattributes").write_text(f"*.md filter={driver}\n", encoding="utf-8")
    program, ran = _marker_script(tmp_path, "driver")
    git(root, "config", f"filter.{driver}.{setting}", f"'{program}'")
    git(root, "config", f"filter.{driver}.required", "true")
    assert stored_as_committed(root, ("docs/index.md",)) == {"docs/index.md"}
    assert not ran.exists()
    # The plant is live: the same command without the emptied driver runs the program.
    subprocess.run(
        ["git", "-C", str(root), "hash-object", "docs/index.md"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=60,
    )
    assert ran.exists()


def test_a_missing_object_of_a_partial_clone_is_never_fetched(tmp_path: Path) -> None:
    version = subprocess.run(["git", "version"], capture_output=True, text=True, check=True)
    if tuple(int(part) for part in version.stdout.split()[2].split(".")[:2]) < (2, 45):
        pytest.skip("GIT_NO_LAZY_FETCH needs git 2.45")
    root = tmp_path / "repo"
    _repo(root)
    tree = git(root, "rev-parse", "HEAD:docs").strip()
    upload, upload_ran = _marker_script(tmp_path, "upload")
    git(root, "config", "core.repositoryFormatVersion", "1")
    git(root, "config", "extensions.partialClone", "origin")
    git(root, "config", "remote.origin.url", str(tmp_path))
    git(root, "config", "remote.origin.promisor", "true")
    git(root, "config", "remote.origin.uploadpack", f"'{upload}'")
    (root / ".git/objects" / tree[:2] / tree[2:]).unlink()
    with pytest.raises(RecordError):
        uncommitted_changes(root)
    assert not upload_ran.exists()
    # The plant is live: the same read without the variable runs the configured program.
    subprocess.run(
        ["git", "-C", str(root), "ls-tree", "-r", "HEAD"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=False,
        timeout=60,
    )
    assert upload_ran.exists()
