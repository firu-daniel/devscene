### 1. `expectedVector` omits the passwd-home credential masks on macOS — case (g)(h)

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `async function expectedVector(`, at the line `const other = (await passwdHome(f)).replace(/\/$/, '');` (around line 532; the line number is only a navigation hint).

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs`: `(g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept`

**Class:** Wrong behaviour

**Failure:** If the running program runs case `(g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept` on a macOS host, then its `assert.deepStrictEqual` fails with "Expected values to be strictly deep-equal". The actual vector carries `'--tmpfs', '<home>/.ssh'` and the other passwd-home masks, and the expected vector lacks them.

**Failure as logged** (`not ok 724`, `location: 'cli/test/launch-sandboxed-gates.test.mjs:669:1'`):

```
Expected values to be strictly deep-equal:
+ actual - expected
...
    '/private/var/folders/5t/ht_j4jgs5h51bf16nmfz885m0000gn/T/launch-gates-z69o77/home/.ssh',
+   '--tmpfs',
+   '<home>/.ssh',
+   '--tmpfs',
+   '<home>/.config/gh',
    '--ro-bind',
    '/dev/null',
    '/private/var/folders/5t/ht_j4jgs5h51bf16nmfz885m0000gn/T/launch-gates-z69o77/home/.netrc',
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

**Diagnosis:** This failure is *new this round*, because there are no earlier logs. The vector is right and the test's expectation is out of date.

- **What the launcher does.** In `cli/templates/scripts/launch-sandboxed-gates.sh` (and its rendered copy `scripts/launch-sandboxed-gates.sh`), `lsg_credential_paths_var` lists every `~/` credential path twice: once under `HOME` and once under the account's passwd home. It reads the passwd home from `getent passwd "$(id -u)"` and falls back to `dscl . -read "/Users/$user" NFSHomeDirectory` when `getent` gives no answer. The script's header states the same contract: "`getent` where it answers, else from `dscl`, since macOS has no `getent`".
- **Why the actual vector looks like it does.** The case's `HOME` is the fixture's `…/launch-gates-*/home`, so the launcher masks credential paths under both that fixture home and `<home>`. The fixture home holds only `.ssh` and `.netrc`. Every path under `<home>` that exists is masked, which gives the `+` lines above.
- **Why the expected vector is short.** The test's `expectedVector` builds its `homes` list from `passwdHome(f)`, called without `{ dscl: true }`. That helper runs only the `getent` probe unless `dscl` is set. macOS has no `getent`, so it returns `''`, `other.startsWith('/')` is false, and the passwd home never joins `homes`.
- **Where the gap came from.** The sibling `expectedSeatbeltProfile` already calls `passwdHome(f, { dscl: true })`. Base commit `59ad4d12` (#576) gave the launcher and the Seatbelt expectation the `dscl` fallback but missed the bwrap expectation. Every case that compares against `expectedVector` therefore fails on macOS and passes on Linux.
- **What this branch changed.** Nothing in this area: its diff touches `cli/test/gate-launcher-entry-points.test.mjs`, two plugin instruction files and `docs/cli.md`.
- **Why this is not a sandbox refusal.** The log carries no `Operation not permitted`, `Read-only file system`, proxy `403` or `Could not resolve host`.

**Fix:**

- [ ] In `expectedVector`, change `const other = (await passwdHome(f)).replace(/\/$/, '');` to `const other = (await passwdHome(f, { dscl: true })).replace(/\/$/, '');`. This matches `expectedSeatbeltProfile` and the launcher's `getent`-else-`dscl` lookup. Keep the existing guard `other.startsWith('/') && other.length > 1 && other !== home`, which mirrors the launcher's `/?*` case and its dedupe against `HOME`.
- [ ] Update `expectedVector`'s doc comment, which now says only "a credential path's `~/` is read under `home`, the `HOME` the launch is given". It should also state that the path is read again under the passwd home ({@link passwdHome} with `dscl`) where that home is absolute, is not `/`, and differs from `home`, as `expectedSeatbeltProfile`'s comment already states. The `cli` conventions ask that a module's header and doc comments stay true to the code beneath them.
- [ ] Leave every assertion, its strictness and every other case in the file as they are. The fix makes the expectation match the launcher's documented contract on macOS. It removes no masked path from the comparison.
