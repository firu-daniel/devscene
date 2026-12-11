### 3. Case (r) fails on the same refused stat in `expectedVector`

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `async function expectedVector(f, target, profile, …)`, its inner `const mask = (p) => {` closure calling `statSync(p, { throwIfNoEntry: false })`. Reached from the test titled `(r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it`, near line 814 (navigation hint only).

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs` — `(r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it`

**Class:** Wrong behaviour

**Failure:** If gate 4 runs `test/launch-sandboxed-gates.test.mjs` inside the macOS Run gates round's Seatbelt sandbox, then case `(r)` fails with `EPERM: operation not permitted, stat '<home>/.ssh'`, thrown from the test's own `expectedVector` → `mask`.

**Failure as logged** (machine paths rewritten):

```
not ok 13 - (r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it
  location: 'cli/test/launch-sandboxed-gates.test.mjs:814:1'
  failureType: 'testCodeFailure'
  error: "EPERM: operation not permitted, stat '<home>/.ssh'"
  code: 'EPERM'
  stack: |-
    statSync (node:fs:1746:25)
    mask (file://cli/test/launch-sandboxed-gates.test.mjs:548:15)
    expectedVector (file://cli/test/launch-sandboxed-gates.test.mjs:555:7)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:845:20)
```

**Diagnosis:** This failure is new this round: the case passed in task round 2's focused run of the same file. The dev merge `b64fec87` changed `expectedVector` to call `passwdHome(f, { dscl: true })`. On macOS that adds the real account home to the credential homes. `mask`'s `statSync(p, { throwIfNoEntry: false })` swallows only `ENOENT`, so it throws on the `EPERM` that the round's Seatbelt profile gives for `<home>/.ssh`. The launcher's bubblewrap arm (`lsg_mask_one`: `[ -d ]` / `[ -f ]`) reads that same refusal as "absent". The test's oracle, not the launcher, is what is wrong.

**Suspected shared cause:** likely the same cause as Finding 1 — the same stack (`mask` ← `expectedVector`) and the same refused path.

**Fix:**

- [ ] Make sure Finding 1's change to `expectedVector` is in the tree: `mask` reads any stat error as "neither directory nor file", and the canonical step uses `canonicalAnyway(q)` with a `null` check in place of `present(q) && realpathSync(q)`. If it is missing, make that change as Finding 1 describes. This case needs no edit of its own.

## Already passing

**Cause:** already passing after an earlier fix — Finding 1's expectedVector change is in the tree, and the single-file run passes case (r)

- **(a)** Named test: `(r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it`; file run: `cli/test/launch-sandboxed-gates.test.mjs`. Fix site read: `expectedVector` → `const mask = (p) => {` now calls `isDir(p)` / `isFile(p)`, each of which catches any `statSync` error and returns `false`; the canonical step is `const c = canonicalAnyway(q); if (c !== null && c !== q) mask(c);`.
- **(b)** `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` from the repository root: `ok 13 - (r) a clone whose record only the sandbox probe's sp__render wrote is launched, and refused before it`; file totals `# tests 31`, `# pass 31`, `# fail 0`. This run was not inside the Run gates round's Seatbelt profile, so it did not reproduce the `EPERM` path. Reading the fix site above is what covers that path.
- **(c)** No code file was edited.
