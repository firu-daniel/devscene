### 1. Make `launchClone` wait for the placeholder sweep

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `async function launchClone(f, clone, label, extra = {})`

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs` — `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`

**Class:** Wrong behaviour

**Failure:** If the test gate runs case `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`, then its `HOME` leg can fail with `ERR_ASSERTION`, the recorded vector holding `+   '/dev/null',` where the expected one holds the clone's own `.vscode` path.

**Quoted from the log** (`<clone>` stands for the fixture clone's temporary directory):

```
not ok 854 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile
  location: 'cli/test/launch-sandboxed-gates.test.mjs:961:1'
  failureType: 'testCodeFailure'
  error: |-
    HOME
    + actual - expected
        '--ro-bind',
    +   '/dev/null',
        '<clone>/.vscode',
    -   '<clone>/.vscode',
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

**Diagnosis** (new this round; first round, no earlier log): a race in the test helper, not a launcher defect.

- Case (n) launches the same clone twice, once per leg. Before each launch, `expectedVector` predicts each protected path from the disk: `--ro-bind <p> <p>` when it is present, `--ro-bind /dev/null <p>` when it is absent.
- The `bwrap` stub leaves a 0-byte file at every absent protected path when it exits. The launcher's supervisor removes them afterwards, one by one in vector order (`cli/templates/scripts/launch-sandboxed-gates.sh` → `hr_placeholder_sweep_paths_var ${placeholders[@]+"${placeholders[@]}"}`).
- `launchClone` waits for the stub's exit marker and for `<label>.running` to go, but not for that sweep. On a loaded machine the `HOME` leg's prediction ran mid-sweep: `.vscode`, `.zprofile` and `.zshrc`, the last three dotfiles in vector order, were still on disk and were predicted as present. They were gone when the second launch built its vector, so it correctly bound `/dev/null`.
- The suite's module header already states the intended rule: a case that launches again waits "on the `bwrap` arm for the sweep" (`(case (x), `launchClone`)`). Case (x)'s `round` helper does so; `launchClone` does not.

**Fix:** in `launchClone`, after the existing `f.until` that waits for `` `${label}.running` `` to go and before `return lines(f.record);`, add the wait case (x) uses:

```js
  const placeholders = f.placeholders();
  await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
```

- [ ] Read `f.placeholders()` after the exit marker exists, so the stub has recorded every path.
- [ ] Add no arm condition and no non-empty assertion: case (sb5) calls `launchClone` on the Seatbelt arm, which mounts no placeholder, and the empty list passes at once.
- [ ] Extend the helper's doc comment to say it also waits for the placeholders to be swept.
- [ ] Change neither the launcher nor case (n)'s assertions.

## Already passing

**Cause:** already passing in one single-file run, with no fix applied: `launchClone` still does not wait for the placeholder sweep, so the diagnosed race can recur under load

- **(a)** Named test `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`; file run: `cli/test/launch-sandboxed-gates.test.mjs`, once.
- **(b)** `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` → `ok 18 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`. The fix site was also read: `launchClone` goes from the `` `${label}.running` `` wait straight to `return lines(f.record);`. One pass does not disprove a load-dependent race; the **Fix** above remains unapplied and applicable.
- **(c)** No code file was edited.
