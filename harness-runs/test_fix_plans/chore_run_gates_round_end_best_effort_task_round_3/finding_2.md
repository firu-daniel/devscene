### 2. Case (k) fails on the same refused stat in `expectedVector`

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `async function expectedVector(f, target, profile, …)`, its inner `const mask = (p) => {` closure calling `statSync(p, { throwIfNoEntry: false })`. Reached from the test titled `(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`, near line 795 (navigation hint only).

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs` — `(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`

**Class:** Wrong behaviour

**Failure:** If gate 4 runs `test/launch-sandboxed-gates.test.mjs` inside the macOS Run gates round's Seatbelt sandbox, then case `(k)` fails with `EPERM: operation not permitted, stat '<home>/.ssh'`, thrown from the test's own `expectedVector` → `mask`.

**Failure as logged** (machine paths rewritten):

```
not ok 12 - (k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one
  location: 'cli/test/launch-sandboxed-gates.test.mjs:795:1'
  failureType: 'testCodeFailure'
  error: "EPERM: operation not permitted, stat '<home>/.ssh'"
  code: 'EPERM'
  stack: |-
    statSync (node:fs:1746:25)
    mask (file://cli/test/launch-sandboxed-gates.test.mjs:548:15)
    expectedVector (file://cli/test/launch-sandboxed-gates.test.mjs:555:7)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:798:20)
```

**Diagnosis:** This failure is new this round: the case passed in task round 2's focused run of the same file. The dev merge `b64fec87` changed `expectedVector` to call `passwdHome(f, { dscl: true })`. On macOS that adds the real account home to the credential homes. `mask`'s `statSync(p, { throwIfNoEntry: false })` swallows only `ENOENT`, so it throws on the `EPERM` that the round's Seatbelt profile gives for `<home>/.ssh`. The launcher's bubblewrap arm (`lsg_mask_one`: `[ -d ]` / `[ -f ]`) reads that same refusal as "absent" and adds nothing. The test's oracle, not the launcher, is what is wrong.

**Suspected shared cause:** likely the same cause as Finding 1 — the same stack (`mask` ← `expectedVector`), the same refused path, and no other assertion reached.

**Fix:**

- [ ] Make sure Finding 1's change to `expectedVector` is in the tree: `mask` reads any stat error as "neither directory nor file", and the canonical step uses `canonicalAnyway(q)` with a `null` check in place of `present(q) && realpathSync(q)`. If it is missing, make that change as Finding 1 describes. This case needs no edit of its own: its body calls `expectedVector` and compares the result, and that comparison is unchanged.

## Already passing

**Cause:** already passing after an earlier fix — Finding 1's `expectedVector` change (commit `22b886d5`) is in the tree, and a single-file run of `cli/test/launch-sandboxed-gates.test.mjs` passes case (k)

- (a) Named test: `(k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`. File run: `cli/test/launch-sandboxed-gates.test.mjs`. Before running it, I confirmed Finding 1's change is at `HEAD`. `expectedVector` → `mask` now calls `isDir(p)` / `isFile(p)`, which both return `false` on any stat error. The canonical step uses `const c = canonicalAnyway(q); if (c !== null && c !== q) mask(c);`.
- (b) Command: `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs`, run from the repository root inside this session's Seatbelt sandbox, which denies reads of `<home>/.ssh`. Result: `ok 12 - (k) a registered clone takes its protected paths from the recorded per-run profile, and refuses without one`, and the file reported `# tests 31`, `# pass 31`, `# fail 0`.
- (c) No code file was edited. This record is the only write.
