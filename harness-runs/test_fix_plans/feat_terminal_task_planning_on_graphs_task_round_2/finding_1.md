### 1. Add the missing placeholder-sweep wait to `launchClone`

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `async function launchClone(f, clone, label, extra = {})`

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs` — `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile`

**Class:** Wrong behaviour

**Failure:** If the test gate runs case `(n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile` in the full suite, then its `HOME` leg can fail with `ERR_ASSERTION`, the recorded vector holding `+   '/dev/null',` where the expected one holds the clone's own `.zshrc` path.

**Quoted from the log** (`<clone>` stands for the fixture clone's temporary directory):

```
not ok 854 - (n) a redirected XDG_STATE_HOME or HOME does not choose the clone's profile
  duration_ms: 12807.025333
  location: 'cli/test/launch-sandboxed-gates.test.mjs:961:1'
  failureType: 'testCodeFailure'
  error: |-
    HOME
    + actual - expected
        '--ro-bind',
    +   '/dev/null',
        '<clone>/.zshrc',
    -   '<clone>/.zshrc',
  code: 'ERR_ASSERTION'
```

**A passing single-file run does not clear this finding.** The failure is a race that depends on load:

- Round 1 planned this same fix. Its unit ran the file once, saw case (n) pass, and closed as already passing with no code edited.
- Round 2's gate then ran the file alone and it passed (`ok    4 npm test, focused on 1 file(s) (94 s)`). The full suite straight after failed on the same case.
- The finding is cleared only when `launchClone` contains the wait below. At the time of writing it does not: the function goes from the `` `${label}.running` `` wait straight to `return lines(f.record);`.

**Diagnosis** (persisting from round 1): a race in the test helper, not a launcher defect.

- Case (n) launches the same clone twice, once per leg. Before each launch, `expectedVector` predicts each protected path from the disk: `--ro-bind <p> <p>` when it is present, `--ro-bind /dev/null <p>` when it is absent.
- The `bwrap` stub leaves a 0-byte file at every path it mounted as absent, then writes its exit marker. Only after that does the launcher's supervisor remove those files, one by one in vector order (`cli/templates/scripts/launch-sandboxed-gates.sh` → `hr_placeholder_sweep_paths_var ${placeholders[@]+"${placeholders[@]}"}`).
- `launchClone` waits for the exit marker and for `<label>.running` to go, but not for that sweep. The `HOME` leg's prediction can therefore run mid-sweep, see a leftover and predict it as present. The leftover is gone when the second launch builds its vector, which correctly binds `/dev/null`.
- The two rounds agree with this. Round 1 mispredicted `.vscode`, `.zprofile` and `.zshrc`, the last three dotfiles in vector order; round 2 mispredicted only `.zshrc`, the very last.

**Fix:** in `launchClone`, after the existing `f.until` that waits for `` `${label}.running` `` to go and before `return lines(f.record);`, add:

```js
  const placeholders = f.placeholders();
  await f.until(() => placeholders.every((p) => !present(p)), `the sweep of ${placeholders.join(', ')}`);
```

- [ ] Keep the read of `f.placeholders()` after the exit-marker wait, so the stub has recorded every path.
- [ ] Add no arm condition and no non-empty assertion: case (sb5) calls `launchClone` on the Seatbelt arm, which mounts no placeholder, and the empty list passes at once.
- [ ] Extend the helper's doc comment to say it also waits for the placeholders to be swept.
- [ ] Change neither the launcher nor case (n)'s assertions.

**Deviations from plan:**

- The named case passed in a single-file run before any edit. The unit was implemented rather than closed as already passing, because this finding states that such a pass does not clear it and `launchClone` lacked the wait.
- Evidence downgrade: the claim that the wait removes the race was not executed. The failure did not reproduce in the single-file run, so the claim rests on reading `launchClone`, `expectedVector` and the diagnosis above; the after-run shows only that the file still passes. The Run gates phase's full suite exercises it under load.
