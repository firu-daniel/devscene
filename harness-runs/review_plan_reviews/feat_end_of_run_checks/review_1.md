# Review plan meta-review — iteration 1

## Must Fix
1. **Finding 1's `_owed` rule lets a run finish with its own fix uncommitted** — refers to review finding #1. File to change: `harness-runs/code_reviews/feat_end_of_run_checks_code_review/finding_1.md`.

   The finding has `_owed` drop a filtered path whenever the path's entry at `HEAD` differs from the one at the record's `head`, or that commit is not held. `_owed` is also what decides, after the fixes ran, whether a commit is still owed. `_record_once` keeps an existing record, so on a resumed drive the rule drops a file that this drive's own fix has just changed. The step then answers `passed` and clears the record, while the branch still holds the file the check fails on.

   The finding puts this under "Deliberately not covered", as an uncommitted edit that is not seen as owed. It cannot be left out: the story index says "A failure is fixed or the run parks; it is never only reported". Today's code parks in this case.

   **Evidence.** A probe simulated the rules by patching the shipped step, with the shipped commit wrapper and a `clean`/`smudge` filter on `data.txt` (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_filtered_fix_dropped_probe.py`). Drive 1 parked as still failing. The owner committed a correction that left a fault the fix script repairs, then answered. In drive 2 the check failed, the fix ran and the check passed:
   - Under the finding's rule, drive 2 ended `passed` with the record cleared. `HEAD` still held the bad content, and `git status` showed `data.txt` modified.
   - Under today's rule, drive 2 parked as not committed.
   - Under the rule asked for below, drive 2 parked as not committed, and drive 3 ended `passed` once the owner had committed the fix. With a complete correction from the owner, drive 2 ended `passed`.

   The probe did not cover a recorded commit that is not held. That the same drop happens there was confirmed by reading the finding's rule.

   **Class:** Wrong build
   **Failure:** If the implementer builds finding 1's `_owed` sub-step ("it drops each path of `filtered_paths(self._worktree, owed)` for which `committed_file(…, commit=head) != committed_file(…)`"), then a resumed drive whose fix changes a filtered file the owner has committed since the record ends `passed` with that fix uncommitted and the record cleared.
   **Fix:** In `finding_1.md`, apply the rule once, before the drive runs anything, and leave `_owed` as it is today. Keep the new readers, `RecordedTree` and the README sub-step.
   - In the **Fix.** text, say that a filtered path a person has committed since the record is settled at the start of a drive, so a change this drive's fix makes to it afterwards is still owed.
   - In the `host/end_of_run_step.py` sub-step, replace the `_owed` rule:
     - `_owed` builds its tuple from the record's `changes`, with no filter rule.
     - In `run`, when a record exists and its `head` is not `None`, and before `_put_workflows_back` and the first check, find the settled paths. They are the paths of `filtered_paths(self._worktree, owed)` whose `committed_file` at `head` differs from the one at `HEAD`, or all of them when `holds_commit(self._worktree, head)` is false.
     - When there is a settled path, write the record again under the store's lock: the old `changes` with each settled path set to its current `uncommitted_changes` fingerprint, every other entry unchanged, and `head` set to `head_commit(self._worktree)`.
   - In the module docstring sub-step, state this rule, and narrow the "Deliberately not covered" sentence to an uncommitted edit that was already in a settled file when the drive started.
   - In the tests sub-step, add a case to `tests/test_end_of_run_step.py`: the step parks, the owner commits a correction of the filtered file that still fails the check, and the next drive's fix makes the check pass. The step parks with the commit question and keeps the record. After the owner commits the fix and answers, it is `passed` with the record cleared. Add the same first half for a record whose `head` the repository does not hold.
