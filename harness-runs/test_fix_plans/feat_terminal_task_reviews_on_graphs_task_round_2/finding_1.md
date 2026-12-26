### 1. Retry a failed git call before leaving `.commit` unwritten

**Site:** `cli/templates/scripts/run-test-suite.sh` → `clean_tree_commit_var`, and its byte-identical copy `scripts/run-test-suite.sh`; `cli/test/run-test-suite.test.mjs` → `finishedCleanRun` and the failing case

**Failing test:** `cli/test/run-test-suite.test.mjs` — ``not reused after HEAD moved: the run form starts a fresh run, whose `.commit` names the new HEAD``

**Class:** Wrong behaviour

**Failure:** If the `4 npm test` gate runs ``not reused after HEAD moved: the run form starts a fresh run, whose `.commit` names the new HEAD``, then it can fail with `ENOENT: no such file or directory, open '…/devscene/test_run_logs/feat-run-gates/task_round_1.commit'`.

**Quoted from the log** (the temporary directory shortened to `<tmp>`, checkout paths made repo-relative):

```
FAIL  4 npm test (exit 1, 1517 s)
not ok 2345 - not reused after HEAD moved: the run form starts a fresh run, whose `.commit` names the new HEAD
  duration_ms: 6562.281875
  location: 'cli/test/run-test-suite.test.mjs:1167:1'
  failureType: 'testCodeFailure'
  error: "ENOENT: no such file or directory, open '<tmp>/harness-fixture-dx1zYs/devscene/test_run_logs/feat-run-gates/task_round_1.commit'"
  code: 'ENOENT'
  stack: |-
    readFileSync (node:fs:440:20)
    text (cli/test/run-test-suite.test.mjs:176:10)
    TestContext.<anonymous> (cli/test/run-test-suite.test.mjs:1178:16)
# pass 5407
# fail 1
```

**Diagnosis** (new this round: leg 4 passed in round 1):

- **Not a regression from round 1's fix.** That fix changed the `devscene-flow-host` test support only. The branch's commits do not touch this suite, `run-test-suite.sh` or `harness-run-lib.sh`.
- **The second run finished.** The case had already asserted its `pass` verdict and two gate runs. The worker renames `.commit` into place before `.verdict`, so the worker did not write `.commit` at all; the test did not read too early.
- **The commits did not differ.** HEAD does not move during the run, so `same_outside_state_dir` answers true for two filled values. Either `start_commit` or `finish_commit` was therefore empty, or the write of `.commit` failed.
- **`clean_tree_commit_var` leaves its variable empty for two different reasons:** a dirty tree, or a `git rev-parse` or `git status` that exits non-zero. It discards git's error. `moveHead` commits its only change, and `commitClean` ignores every file the stubs write, so the tree should be clean.
- **Most likely cause, not proven:** one git call failed under full-suite load. The log cannot confirm it.
- **It has happened before.** Another case of this suite failed with the same error in `harness-runs/test_run_logs/feat_user_review_run_summary/task_round_2.log`. That finding was closed because the test passed when run alone, and no code changed.

**Fix:** retry a failed git call once, and make the test report the tree's state if `.commit` is missing again.

- [ ] In `clean_tree_commit_var`, replace the two git lines with:

  ```bash
  head="$(git rev-parse --verify -q HEAD 2>/dev/null)" \
    || head="$(git rev-parse --verify -q HEAD 2>/dev/null)" || return 0
  rest="$(git --no-optional-locks status --porcelain --untracked-files=all -- . ":(exclude)$state_pathspec" 2>/dev/null)" \
    || rest="$(git --no-optional-locks status --porcelain --untracked-files=all -- . ":(exclude)$state_pathspec" 2>/dev/null)" \
    || return 0
  ```

- [ ] Add to the function's comment that a git call that exits non-zero is retried once, and that a `status` that lists a path is an answer and is never retried.
- [ ] Make the same edits in `scripts/run-test-suite.sh`, so the two files stay byte-identical.
- [ ] In `cli/test/run-test-suite.test.mjs`, add this helper after `cleanOutsideStateDir`. Use `await assertCommitNamesHead(dir, …)` in place of the `text(dir, COMMIT)` assertion in `finishedCleanRun` and in the failing case, passing each one's current message:

  ```js
  /** Asserts `.commit` names HEAD; a missing one is reported with what `git status` lists now. */
  async function assertCommitNamesHead(dir, message) {
    if (!existsSync(join(dir, COMMIT))) {
      const { stdout } = await runGit(dir, ['status', '--porcelain', '--untracked-files=all']);
      assert.fail(`the worker wrote no .commit; git status now lists: ${JSON.stringify(stdout)}`);
    }
    assert.equal(text(dir, COMMIT), `${await headOf(dir)}\n`, message);
  }
  ```

- [ ] Add two cases to the same file that put a fake `git` first on `PATH`:
  - Resolve the real git once, the way `REAL_BASH` resolves bash.
  - Write the fake into a directory of the fixture before `commitClean`, so it is committed and the tree stays clean.
  - The fake appends a line to a file under `STATE_DIR` on each call whose arguments include `status`. It exits 128 while that file has at most N lines, and otherwise runs the real git.
  - Pass the fake's `PATH` in the `env` argument of `finishedRun`. The fixture's first run form makes no `status` call of its own, so the worker makes the first one.
  - With N = 1, the verdict is `pass` and `.commit` names HEAD.
  - With N = 99, the verdict is `pass` and `.commit` does not exist.
- [ ] Add the retry to the rule in the test file's header comment.
- [ ] Do not poll for `.commit` in the test: it is written before the verdict or not at all. Keep the failing case's other assertions as they are.
- [ ] Apply the fix even if the named test passes before it: the failure is intermittent, so one pass does not disprove it.

**Deviations from plan:**

- The named test has no before-result. The working tree already held this fix, uncommitted, in `cli/templates/scripts/run-test-suite.sh` and `cli/test/run-test-suite.test.mjs` when the unit started, so the only run is the one after the fix. That the test failed before rests on the gate log quoted above.
