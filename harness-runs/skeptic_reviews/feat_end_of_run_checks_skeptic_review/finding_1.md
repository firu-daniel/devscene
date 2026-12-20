### 1. A hand-committed file with converted line endings is committed again with the wrong line endings

**File:** `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` (`_EndOfRunStep._settle_committed`) — "settled = filtered_paths(self._worktree, self._owed())"; with `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` (`uncommitted_changes`)
**Class:** Wrong behaviour
**Failure:** If the owner corrects and commits a file whose `.gitattributes` entry is `text eol=crlf`, as the still-failing question asks, then the next drive's check passes, yet the step adds a `chore: Apply end-of-run fixes for <branch>` commit that stores the file with CRLF line endings and leaves `git status` showing it as modified.

**Problem.** `uncommitted_changes` compares the raw bytes on disk with the blob at `HEAD`. For an `eol=crlf` file the disk holds CRLF and the blob holds LF, so the file is always in that mapping, even in a clean working copy. After the owner's correction its fingerprint also differs from the record's, so `_owed` returns it although it is committed.

`_settle_committed` handles this state only for paths `filtered_paths` returns, which are those with a `filter` attribute. A line-ending conversion is not one. `_finish` therefore calls the commit wrapper, which hashes with no conversion (`cli/templates/scripts/commit-on-branch.sh` → `NO FILTER DRIVER RUNS`: "neither a clean filter nor an eol (`text` / `eol`) conversion is applied"). It commits the CRLF bytes over the owner's correct LF blob and pushes them.

This breaks the task prompt's "A check that passes changes no file and adds no commit". Task 3's recorded assumption, that such a file's "fingerprint is the same before and after a fix, so Task 5's comparison leaves it out", does not hold once the owner changes the file. Code review finding 1 corrected that assumption for filter drivers only.

It is reachable in any repository that configures a check and has an `eol=crlf` entry, which is common for `*.bat` and `*.ps1`. This repository has only `eol=lf` entries, so its own runs do not show it.

**Evidence.** A probe ran `run_end_of_run_step` with the shipped `commit-on-branch.sh` in a temporary repository where `*.bat` is `text eol=crlf` (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/eor_eol_settle_probe.py`):

| Moment | `git status` | Blob at `HEAD` | Commits |
|---|---|---|---|
| Drive 1 parks on the failing check | clean | `one\necho worse\n` | seed |
| The owner commits the correction | clean | `one\necho good\n` | seed, by hand |
| Drive 2 answers `passed` | ` M run.bat` | `one\r\necho good\r\n` | seed, by hand, `chore: Apply end-of-run fixes for feat_x` |

The same probe patched the step with the rule below, placed in front of the shipped `_settle_committed`:

- Corrected and committed by hand: drive 2 ended `passed` with no extra commit, a clean status and the LF blob kept.
- Corrected and left uncommitted: the correction was still committed.
- A hand commit that still fails the check, which the fix script then repairs: the fix was still committed.

In the last two cases the wrapper stored CRLF. That is its existing rule for every commit it makes, and this finding does not change it.

**Fix.** At the start of a drive with a record, also settle an owed path that has no filter driver when git itself would store its current content as exactly what `HEAD` holds. Such a path has nothing left to commit. Leave `_owed` and `uncommitted_changes` as they are, so an uncommitted correction, an interrupted fix and a fix made later in the drive are all still committed.

- [ ] `records/git_tracked.py`: add `stored_as_committed(repo_root: Path, rels: Sequence[str]) -> frozenset[str]`, the given paths whose content, in the form git stores, is already what `HEAD` holds.
  - First leave out every path in `filtered_paths(repo_root, rels)`, because `hash-object` would run its filter driver. Leave out a path that holds a newline or starts with `"`, which `--stdin-paths` cannot take as written; it stays owed, as today.
  - Keep only a path that is a regular file on disk, not a symbolic link and not behind one (`_behind_link`), and whose mode on disk equals its mode in `HEAD`'s `ls-tree` entry.
  - Hash the remaining paths with one `_inert_git(repo_root, "hash-object", "--stdin-paths", stdin=…)` call, one path per line through `os.fsencode`. It prints one id per line in the same order, applies git's built-in conversions and, without `-w`, writes no object. Return the paths whose id equals the blob id of their `ls-tree` entry.
  - No path left is no `hash-object` call.
  - In the module docstring, describe the function, add it to the readers that run outside the sandbox, and add `hash-object` to the commands they use, stating that it is given no path with a filter driver.
- [ ] `host/end_of_run_step.py` → `_settle_committed`: keep the early return for a missing record or a `head` of `None`. Compute `owed = self._owed()` once. Keep the existing filtered-path rule over `filtered_paths(self._worktree, owed)`, then add `stored_as_committed(self._worktree, owed)` to the settled paths before the "if not settled" test. The write after it stays as it is.
  - Update the method's docstring. In the module docstring, add the rule: at the start of a drive with a record, an owed path with no filter driver whose content git would store as what `HEAD` holds is recorded as it now stands.
- [ ] `devscene-flow-host/README.md`: add `stored_as_committed` to the `records` row of `## The layers`, beside `filtered_paths`.
- [ ] Tests:
  - `tests/test_git_tracked.py`: with `*.bat text eol=crlf`, a committed CRLF file is in `uncommitted_changes` and in `stored_as_committed`. The same file with an uncommitted edit, one with a changed executable bit, an untracked file and a path with a filter driver are not in `stored_as_committed`. Assert that the configured filter program never ran.
  - `tests/test_end_of_run_step.py`: with `data.md text eol=crlf`, the step parks on a check its fix cannot repair, the owner corrects and commits the file, and the answered step is `passed` with the record cleared, `run.calls()` equal to `0` and `run.fix_commits()` equal to `0`. Write the file with `write_bytes`, so its CRLF endings are explicit.

**Deviations from plan:**

- `stored_as_committed` also leaves out a path that ends with a carriage return: `--stdin-paths` drops that character, so git would hash another path.
- `check-attr` prints a driver named `unspecified` or `unset` exactly as it prints no driver, so `filtered_paths` does not return its paths and `hash-object` would run its program outside the sandbox. The `hash-object` call therefore empties both drivers with `-c filter.<name>.clean=`, `process=` and `required=false`. `test_a_driver_named_as_check_attr_prints_no_driver_never_runs` holds this.
- `uncommitted_changes` now reads `HEAD` through `_head_entries`, and `_on_disk` reads the mode through `_disk_mode`, both shared with `stored_as_committed`. Their behaviour is unchanged.
- One test beyond the list: a converted file the owner leaves uncommitted is still committed.
