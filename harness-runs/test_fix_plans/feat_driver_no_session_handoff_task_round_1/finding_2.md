### 2. Wait for the placeholder sweep in the launcher suite's `launchClone`

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `launchClone`, after "'the clone run to end');" (line 806 as a hint).

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs` — `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`

**Class:** Wrong behaviour

**Failure:** If the test runner runs case (n) while the first launch's supervisor is still sweeping, then the `HOME` leg fails with "not ok 834 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile".

**From the log** (`<clone>` stands for the fixture clone's temporary directory):

```
not ok 834 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile
  location: 'cli/test/launch-sandboxed-gates.test.mjs:961:1'
  failureType: 'testCodeFailure'
  error: |-
    HOME
    + actual - expected
        '--ro-bind',
    +   '/dev/null',
        '<clone>/.zprofile',
    -   '<clone>/.zprofile',
        '--ro-bind',
    +   '/dev/null',
        '<clone>/.zshrc',
    -   '<clone>/.zshrc',
  code: 'ERR_ASSERTION'
```

**Diagnosis:** This is a race in the test, not a fault in the launcher.

- Case (n) launches the same clone twice. Before each launch it calls `expectedVector`, which reads the clone's files: a present root dotfile is expected as `--ro-bind <p> <p>`, an absent one as `--ro-bind /dev/null <p>`.
- The `bwrap` stub leaves a file at each absent protected path, then writes `bwrap-exited`. Only after the stub returns does the supervisor remove those files, through `hr_placeholder_sweep_paths_var` (`cli/templates/scripts/launch-sandboxed-gates.sh`).
- `launchClone` waits for the exit marker and for `.running` to go, but not for that sweep. The second leg's `expectedVector` can therefore run mid-sweep.
- The mismatch fits this. The sweep follows vector order, and `.zprofile` and `.zshrc` are the last two root dotfiles in it. Both were still present when the expectation was built and gone when the launcher built its real vector, which correctly pinned them with `/dev/null`.
- The file's header already says a case that launches again first waits "on the `bwrap` arm for the sweep", and cases (g)(h) and (t) do so.

**Fix:**

- [ ] In `launchClone`, after the wait for `.running` to go and before `return lines(f.record);`, add the wait the other cases use:

  ```js
  const placeholders = f.placeholders();
  await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
  ```

  On the Seatbelt arm the list is empty, so the wait returns at once.
- [ ] Extend `launchClone`'s doc comment to say it also waits for the supervisor's sweep of the stub's placeholders.
- [ ] Leave `expectedVector`, case (n)'s assertions and `cli/templates/scripts/launch-sandboxed-gates.sh` unchanged.

## Already passing

**Cause:** already passing in one single-file run with no fix applied; the launchClone sweep race is still in the test file

- **(a)** Named test `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`; file run: `cli/test/launch-sandboxed-gates.test.mjs`.
- **(b)** Command: `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs`. Result: `ok 18 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` (file: 33 pass, 0 fail). The failure this finding describes depends on timing, so one pass run alone does not show it is gone: `launchClone` still returns after the wait for `.running` with no wait for the placeholder sweep, and no earlier unit changed it. The three `**Fix:**` steps above are not applied.
- **(c)** No code file was edited.
