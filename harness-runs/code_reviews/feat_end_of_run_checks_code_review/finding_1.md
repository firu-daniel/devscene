### 1. A hand-committed file under a git filter driver parks the run on every answer

**File:** `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` (`_EndOfRunStep.run`) — "if await asyncio.to_thread(self._record.read) is not None:"; with `devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py` (`EndOfRunRecord`) and `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` (`uncommitted_changes`, `committed_file`)
**Class:** Broken contract
**Failure:** If the owner corrects and commits a file whose `.gitattributes` entry names a filter driver (Git LFS, for example), as the still-failing question asks, then the next drive still counts that file as owed, the commit wrapper refuses it, and the run parks again on every answer although the check passes.

**Problem.** `uncommitted_changes` compares the raw bytes on disk with the blob at `HEAD`. A file under a filter driver is stored in another form, so it is always in that mapping, even in a clean working copy. Once its content changes, its fingerprint also differs from the record's, so `_owed` returns it. Committing it with git does not help: the raw bytes still differ from the stored blob. `commit-on-branch.sh` refuses any path that selects a filter driver, so `_finish` writes the not-committed park and keeps the record, and the next drive does the same.

Task 3 recorded the assumption that such a file's "fingerprint is the same before and after a fix, so Task 5's comparison leaves it out". That does not hold when the fix, or the owner, changes the file itself.

`harness-runs/lessons.md` → `## Unattended control loops` forbids this: "A park the run cannot honour on resume is not a park".

**Evidence.** A probe ran `run_end_of_run_step` with the shipped commit wrapper in a temporary repository, where `data.txt` had a `clean`/`smudge` filter (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/eor_filter_probe.py`). Drive 1 parked on the failing check. The owner corrected the file and committed it, and `git status` was clean. Drives 2, 3 and 4 each passed the check and then parked with "'data.txt' selects a filter driver, which this wrapper never runs". The same scenario without the filter ended `passed` at drive 2.

**Fix.** The wrapper never commits a filtered path, so when such a path's entry at `HEAD` has changed since the record was written, a person has committed it through git. Settle that path once, at the start of a drive, before the drive restores a file or runs a script: record its current fingerprint as its starting state. `_owed` stays as it is, so a change this drive's own fix makes to the file afterwards is still owed, and the run parks until a person commits it. Do not put the rule in `_owed`: it also decides whether the fixes are committed, so the step would answer `passed` with its own fix uncommitted.

To compare the two entries, the record stores the commit `HEAD` named when it was written. The checkout of a later drive may not hold that commit: in a GitHub job the record arrives in the state bundle, the checkout is new, and an owner who amended the branch tip and force-pushed has made the recorded commit unreachable. Reading an entry at such a commit is a `RecordError`, which would fail every later drive. So treat a recorded commit that is not held as a changed entry.

A second probe simulated this fix by patching the step, with the shipped wrapper and the same filter, once with the recorded commit held and once with an id the repository does not hold (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/eor_settled_lost_head_probe.py`). The results were the same in both:

- The owner commits a complete correction: drive 2 ended `passed` with the record cleared.
- The owner commits a correction that still fails, and the fix script repairs it: drive 2 parked as not committed with the record kept. Drive 3 ended `passed` with the record cleared, once the owner had committed the fix.

That a GitHub job reaches the state with the commit not held was confirmed by reading only.

- [ ] `records/git_tracked.py`:
  - Give `committed_file` a keyword parameter `commit: str = "HEAD"` and use it in its `ls-tree` call.
  - Add `head_commit(repo_root: Path) -> str`, from `_inert_git(repo_root, "rev-parse", "--verify", "HEAD^{commit}")`, decoded and stripped.
  - Add `holds_commit(repo_root: Path, commit: str) -> bool`: whether the repository holds that commit. Run `_inert_git(repo_root, "cat-file", "--batch-check=%(objecttype)", stdin=…)` with the id and a newline on standard input, and return whether the stripped output is exactly `b"commit"`. For an object the repository does not hold, git prints `<id> missing` and exits 0, as the second probe showed, so the answer is `False` and not a `RecordError`.
  - Add `filtered_paths(repo_root: Path, rels: Sequence[str]) -> frozenset[str]`: the paths whose `filter` attribute is neither `unspecified` nor `unset`, the test `commit-on-branch.sh` applies. Read it with `_inert_git(repo_root, "check-attr", "-z", "--stdin", "filter", stdin=…)`, passing the paths NUL-separated on standard input through `os.fsencode`. The answer is NUL-separated triples of path, attribute and value. No path given is no call. `check-attr` reads attributes and runs no filter.
  - Let `_git` and `_inert_git` take an optional keyword `stdin: bytes | None = None`, passed to `subprocess.run` as `input`.
  - In the module docstring, describe the `commit` parameter, `head_commit`, `holds_commit` and `filtered_paths`. In the paragraph on the readers that run outside the sandbox, name the three new readers and add `rev-parse`, `check-attr` and `cat-file --batch-check` to the commands it allows.
- [ ] `host/end_of_run_record.py`: add the frozen dataclass `RecordedTree(head: str | None, changes: Mapping[str, str])`.
  - `write` takes a `RecordedTree` and stores `head` beside `changes`. `read` returns a `RecordedTree`, or `None` for no file.
  - A file that cannot be decoded, one whose `head` is not a string included, is `RecordedTree(None, {})`. Keep `_VERSION` at 1, since no release has written this file.
  - Update the docstring.
- [ ] `host/end_of_run_step.py`:
  - `_record_once` and `_write_record` write `RecordedTree(head_commit(self._worktree), uncommitted_changes(self._worktree))`.
  - `_owed` takes its earlier fingerprints from the record's `changes`, or from an empty mapping when there is no record. It gets no filter rule.
  - Add a method `_settle_committed`. `run` awaits it through `asyncio.to_thread` when a record exists, immediately before `_put_workflows_back` and so before the first check. It holds `self._store.lock()` throughout and does this:
    - Read the record. When its `head` is `None`, do nothing.
    - Find the settled paths among `filtered_paths(self._worktree, self._owed())`. When `holds_commit(self._worktree, head)` is false, they are all of those paths, and `committed_file` is not called at that commit. Otherwise they are each `rel` for which `committed_file(self._worktree, rel, commit=head) != committed_file(self._worktree, rel)`.
    - When there is no settled path, write nothing.
    - Otherwise write a `RecordedTree` whose `head` is `head_commit(self._worktree)` and whose `changes` are the old ones with each settled path set to its current `uncommitted_changes` fingerprint. Every other entry stays unchanged.
  - In the module docstring, state this rule: at the start of a drive, a filtered path whose entry at `HEAD` has changed since the record, or any owed filtered path when the repository does not hold the recorded commit, is recorded as it now stands; a later change to it is owed. Under "Deliberately not covered", add an uncommitted edit that was already in such a settled file when the drive started.
- [ ] `devscene-flow-host/README.md`: in the bullet on the end-of-run step's record, say that it also holds the commit `HEAD` named then. Add the new public names to the rows of `## The layers`: `RecordedTree` to `host`; `head_commit`, `holds_commit` and `filtered_paths` to `records`.
- [ ] Tests:
  - `tests/test_git_tracked.py`: `committed_file` at an older commit; `head_commit`; `holds_commit` for a held commit and for a well-formed id the repository does not hold, which is `False` and raises nothing; and `filtered_paths` for a path with a filter, one without and one with `-filter`. Assert that the configured filter program never ran.
  - `tests/test_end_of_run_record.py`: the round trip with `head`, and a document without it read as `RecordedTree(None, {})`. Update the existing cases to the new type.
  - `tests/test_end_of_run_step.py`: update the cases that read or write the record, and add five. Each uses a `clean`/`smudge` filter on the checked file and a wrapper that refuses that path:
    - The step parks, the owner corrects and commits the file, and after the answer the step is `passed` with the record cleared.
    - The fix changes the filtered file and nobody commits it: the step still parks with the commit question, on the next drive too.
    - The record's `head` is a well-formed id the repository does not hold, its `changes` hold the filtered file's earlier fingerprint, and the corrected file is committed: the step is `passed` with the record cleared.
    - The step parks, and the owner commits a correction that still fails the check. On the next drive the fix makes the check pass, and the step parks with the commit question and keeps the record. After the owner commits the fix and answers, the step is `passed` with the record cleared.
    - The record's `head` is a well-formed id the repository does not hold, and the owner's committed correction still fails the check: the drive's fix makes the check pass, and the step parks with the commit question and keeps the record.
