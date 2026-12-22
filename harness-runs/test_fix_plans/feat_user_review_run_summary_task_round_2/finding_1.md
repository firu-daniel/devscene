### 1. Settle the missing `.commit` after a finished clean run

**Site:** `cli/test/run-test-suite.test.mjs` → `finishedCleanRun`, the assertion with message `'.commit does not name HEAD'`. The code it exercises is `cli/templates/scripts/run-test-suite.sh` → `clean_tree_commit_var`, and the worker's `if [ -n "$start_commit" ] && [ -n "$finish_commit" ]` block, which writes `.commit`.

**Failing test:** `cli/test/run-test-suite.test.mjs` — ``a finished `pass` run is reused by both forms after a commit that touches only the state directory``

**Class:** Wrong behaviour

**Failure:** If the `4 npm test` gate runs ``a finished `pass` run is reused by both forms after a commit that touches only the state directory``, then it fails with `ENOENT: no such file or directory, open '…/devscene/test_run_logs/feat-run-gates/task_round_1.commit'`.

**Quoted from the log** (the temporary directory shortened to `<tmp>`, checkout paths made repo-relative):

```
FAIL  4 npm test (exit 1, 3014 s)
not ok 2268 - a finished `pass` run is reused by both forms after a commit that touches only the state directory
  duration_ms: 7007.846125
  location: 'cli/test/run-test-suite.test.mjs:1258:3'
  failureType: 'testCodeFailure'
  error: "ENOENT: no such file or directory, open '<tmp>/harness-fixture-mKGc1A/devscene/test_run_logs/feat-run-gates/task_round_1.commit'"
  code: 'ENOENT'
  stack: |-
    readFileSync (node:fs:440:20)
    text (cli/test/run-test-suite.test.mjs:176:10)
    finishedCleanRun (cli/test/run-test-suite.test.mjs:421:16)
# tests 5186
# pass 5179
# fail 1
```

**Diagnosis** (new this round: gate 4 passed in round 1):

- **Not a regression from round 1's fix.** That fix, `42d69d50`, changed code only in `devscene-flow-host/tests/test_engine_run.py`. The branch changes neither this test file nor `run-test-suite.sh`. Its one edit to `cli/templates/scripts/lib/harness-run-lib.sh` adds `hr_round_summary_heading`, which this wrapper does not call.
- **Not the verdict race.** The worker renames `.commit` into place before `.verdict`, and `finishedRun` returns only after the verdict was read and `.running` is gone. A missing `.commit` therefore means the worker did not write it.
- **What can leave it unwritten.** `start_commit` or `finish_commit` was empty, the two commits did not compare equal, or the write itself failed. `clean_tree_commit_var` leaves its variable empty both for a dirty tree and for a `git rev-parse` or `git status` that exits non-zero, and it discards git's stderr.
- **The tree should have been clean.** `commitClean` asserts that just before the run, and every file the stub writes is in `STUB_OUTPUTS`, which it ignores. The other cases using `finishedCleanRun` passed in the same gate run.
- **Most likely cause, not proven:** a git call or the write failed once under full-suite load. The log cannot confirm it, because the wrapper keeps no trace of a failed git call.

**Fix:**

1. If the named case passes on the current tree, edit no code: the finding closes as already passing, and steps 2 and 3 do not apply.
2. If it fails, find which of the causes above left `.commit` unwritten, and fix that one:
   - **A git call in `clean_tree_commit_var` exits non-zero:** in `cli/templates/scripts/run-test-suite.sh`, retry that call once when it exits non-zero, and leave the variable empty if the retry fails too. Never retry or ignore a non-empty `status` answer: a dirty tree must still leave `.commit` unwritten. State the retry in the function's comment.
   - **`git status` lists a path:** if a stub or the teardown writes it, add it to `STUB_OUTPUTS`. If the wrapper writes it outside the state directory, fix the wrapper.
   - **The commit comparison or the `.commit.tmp` write fails:** fix it in the worker's block that writes `.commit`, keeping `.commit` written before `.verdict`.
3. Keep the `finishedCleanRun` assertion and the case as they are. Do not poll for `.commit`: it is written before the verdict or not at all, so waiting cannot help.

## Already passing

**Cause:** already passing after an earlier fix: the named test passed in a single-file run on the current tree; no commit is known to have fixed it, and the round-2 failure's cause stays unproven

- **(a)** Named test: ``a finished `pass` run is reused by both forms after a commit that touches only the state directory``. File run: `cli/test/run-test-suite.test.mjs`.
- **(b)** Command: `npm test --workspace cli -- test/run-test-suite.test.mjs`, run once, alone rather than under full-suite load. Result for the named test: `ok 51`.
- **(c)** No code file was edited.
