### 2. Case (k): bwrap-vector mismatch on the passwd-home credential masks

**Site:** `cli/test/launch-sandboxed-gates.test.mjs`, in `test('(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one'` (around line 782; the line number is only a navigation hint), at `const expected = await expectedVector(f, clone, profileFile);` and `assert.deepEqual(argv, expected);`. Shared helper: `async function expectedVector(`.

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs`: `(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`

**Class:** Wrong behaviour

**Failure:** If the running program runs case `(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one` on a macOS host, then its strict deep-equal on the registered clone's vector (`launchClone`) fails with "Expected values to be strictly deep-equal:", because the actual vector carries `'--tmpfs', '<home>/.ssh'` and the other passwd-home masks and the expected vector lacks them.

**Failure as logged** (`not ok 727`, `location: 'cli/test/launch-sandboxed-gates.test.mjs:782:1'`):

```
Expected values to be strictly deep-equal:
+ actual - expected
...
    '/private/var/folders/5t/ht_j4jgs5h51bf16nmfz885m0000gn/T/launch-gates-cZqzkk/home/.ssh',
+   '--tmpfs',
+   '<home>/.ssh',
+   '--tmpfs',
+   '<home>/.config/gh',
    '--ro-bind',
    '/dev/null',
    '/private/var/folders/5t/ht_j4jgs5h51bf16nmfz885m0000gn/T/launch-gates-cZqzkk/home/.netrc',
+   '--ro-bind',
+   '/dev/null',
+   '<home>/.docker/config.json',
+   '--ro-bind',
+   '/dev/null',
+   '<home>/.bash_profile',
+   '--ro-bind',
+   '/dev/null',
+   '<home>/.zshrc',
+   '--ro-bind',
+   '/dev/null',
+   '<home>/.zprofile',
    '--unsetenv',
    'GH_TOKEN',
```

**Diagnosis:** This failure is *new this round*, because there are no earlier logs. The diff is the same one Finding 1 shows: the launcher's `lsg_credential_paths_var` (in `cli/templates/scripts/launch-sandboxed-gates.sh`) also masks each `~/` credential path under the passwd home, which it reads with `getent` and, on macOS, with `dscl`. This case's expectation comes from `expectedVector`, which calls `passwdHome(f)` without `{ dscl: true }`. On macOS that call returns `''`, so the expected vector carries the fixture-home masks only. Nothing in this case's own body is wrong, and this branch does not touch the file. There is no sandbox-refusal signature in the log.

**Suspected shared cause:** likely the same cause as Finding 1. This case builds its expectation with the same `expectedVector` helper that Finding 1 corrects.

**Fix:**

- [ ] Make no edit to this case's own body. Its expectation becomes correct once `expectedVector` reads the passwd home with `passwdHome(f, { dscl: true })`, which is Finding 1's change. If Finding 1 has not landed when this unit runs, make that same single change to `expectedVector`, and its doc-comment update, as Finding 1 specifies.
- [ ] Do not loosen `assert.deepEqual(argv, expected);`, and do not filter the passwd-home entries out of `argv`. The launcher's contract is to mask them.

## Already passing

**Cause:** already passing after an earlier fix: Finding 1's `passwdHome(f, { dscl: true })` change to `expectedVector` (commit 9fab3b00) landed, and the single-file run passes case (k)

- (a) Named test `(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`; file run `cli/test/launch-sandboxed-gates.test.mjs`. `expectedVector` already reads `const other = (await passwdHome(f, { dscl: true })).replace(/\/$/, '');`.
- (b) `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` from the repository root on macOS: `ok 12 - (k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`; file totals `# tests 30`, `# pass 30`, `# fail 0`.
- (c) No code file was edited; this record is the only write.
