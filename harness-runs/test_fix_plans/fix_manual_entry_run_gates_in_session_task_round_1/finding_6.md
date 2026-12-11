### 6. Case (n): bwrap-vector mismatch on the passwd-home credential masks

**Site:** `cli/test/launch-sandboxed-gates.test.mjs`, in `test('(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile'` (around line 933; the line number is only a navigation hint), at `const expected = await expectedVector(f, clone, profileFile, { home: leg.home, label });` and `assert.deepEqual(argv, expected, leg.name);`. Shared helper: `async function expectedVector(`.

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs`: `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`

**Class:** Wrong behaviour

**Failure:** If the running program runs case `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` on a macOS host, then its strict deep-equal on the `XDG_STATE_HOME` leg's vector (the log's error opens with the message `XDG_STATE_HOME`, the leg name) fails with "XDG_STATE_HOME", because the actual vector carries `'--tmpfs', '<home>/.ssh'` and the other passwd-home masks and the expected vector lacks them.

**Failure as logged** (`not ok 733`, `location: 'cli/test/launch-sandboxed-gates.test.mjs:933:1'`):

```
XDG_STATE_HOME
+ actual - expected
...
    '/private/var/folders/5t/ht_j4jgs5h51bf16nmfz885m0000gn/T/launch-gates-lJEST9/home/.ssh',
+   '--tmpfs',
+   '<home>/.ssh',
+   '--tmpfs',
+   '<home>/.config/gh',
    '--ro-bind',
    '/dev/null',
    '/private/var/folders/5t/ht_j4jgs5h51bf16nmfz885m0000gn/T/launch-gates-lJEST9/home/.netrc',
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

**Diagnosis:** This failure is *new this round*, because there are no earlier logs. The diff is the same one Finding 1 shows: the launcher's `lsg_credential_paths_var` (in `cli/templates/scripts/launch-sandboxed-gates.sh`) also masks each `~/` credential path under the passwd home, which it reads with `getent` and, on macOS, with `dscl`. This case's expectation comes from `expectedVector`, which calls `passwdHome(f)` without `{ dscl: true }`. On macOS that call returns `''`, so the expected vector carries the fixture-home masks only. In this case's `HOME` leg the launch is given `HOME` set to an alternative home (`altHome`). The passwd home (`<home>` here) still differs from it, so the launcher masks credential paths under both homes, and after Finding 1's change `expectedVector` adds the passwd home too. That is exactly what this case asserts: redirecting `HOME` unmasks nothing. Nothing in this case's own body is wrong, and this branch does not touch the file. There is no sandbox-refusal signature in the log.

**Suspected shared cause:** likely the same cause as Finding 1. This case builds its expectation with the same `expectedVector` helper that Finding 1 corrects.

**Fix:**

- [ ] Make no edit to this case's own body. Its expectation becomes correct once `expectedVector` reads the passwd home with `passwdHome(f, { dscl: true })`, which is Finding 1's change. If Finding 1 has not landed when this unit runs, make that same single change to `expectedVector`, and its doc-comment update, as Finding 1 specifies.
- [ ] Do not loosen `assert.deepEqual(argv, expected, leg.name);`, and do not filter the passwd-home entries out of `argv`. The launcher's contract is to mask them.

## Already passing

**Cause:** already passing after an earlier fix — Finding 1's `expectedVector` change (`passwdHome(f, { dscl: true })`) landed; established by the single-file run

- (a) Named test `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`, file run `cli/test/launch-sandboxed-gates.test.mjs`; `expectedVector` already reads `passwdHome(f, { dscl: true })` at `HEAD`.
- (b) `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs`: `ok 18 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`; `# tests 30`, `# pass 30`, `# fail 0`.
- (c) No code file was edited; this record is the only write.
