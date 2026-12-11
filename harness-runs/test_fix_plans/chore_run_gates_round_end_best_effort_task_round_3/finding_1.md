### 1. Make `expectedVector`'s `mask` read a refused stat as absent, as the launcher does (case (g)(h))

**Site:** `cli/test/launch-sandboxed-gates.test.mjs` → `async function expectedVector(f, target, profile, …)`, its inner `const mask = (p) => {` closure, which calls `statSync(p, { throwIfNoEntry: false })`. The credential loop below it calls `mask(q);` and then `if (present(q) && realpathSync(q) !== q) mask(realpathSync(q));`. Near line 547 (navigation hint only).

**Failing test:** `cli/test/launch-sandboxed-gates.test.mjs` — `(g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept`

**Class:** Wrong behaviour

**Failure:** If gate 4 runs `test/launch-sandboxed-gates.test.mjs` inside the macOS Run gates round's Seatbelt sandbox, then case `(g)(h)` fails with `EPERM: operation not permitted, stat '<home>/.ssh'`, thrown from the test's own `expectedVector` → `mask`.

**Failure as logged** (machine paths rewritten):

```
not ok 9 - (g)(h) a started run is pending, collected by --wait, under the expected vector, and its placeholders swept
  location: 'cli/test/launch-sandboxed-gates.test.mjs:682:1'
  failureType: 'testCodeFailure'
  error: "EPERM: operation not permitted, stat '<home>/.ssh'"
  code: 'EPERM'
  stack: |-
    statSync (node:fs:1746:25)
    mask (file://cli/test/launch-sandboxed-gates.test.mjs:548:15)
    expectedVector (file://cli/test/launch-sandboxed-gates.test.mjs:555:7)
    async TestContext.<anonymous> (file://cli/test/launch-sandboxed-gates.test.mjs:684:20)
```

**Diagnosis:**

- **This failure is new this round.** The same file ran in full in task round 2's focused run and this case passed there. Five other bubblewrap-arm cases fail the same way (Findings 2–6). Round 2's two failures, `(sb1)` and `(sb5)`, passed in this round's run.
- **What changed since round 2.** The dev merge `b64fec87` (it brought in #586) changed one line in `expectedVector`: `passwdHome(f)` became `passwdHome(f, { dscl: true })`.
  - On macOS `getent` gives no answer, so before the merge `homes` held only the fixture home.
  - Now `dscl` returns the account's real home, and `homes` gains it.
  - So the credential loop now calls `mask('<home>/.ssh')` and the other real-home credential paths.
- **Why the stat throws.** The Run gates round runs the suite under a Seatbelt profile that denies `file-read*` on the real home's credential paths. `statSync(p, { throwIfNoEntry: false })` swallows only `ENOENT`, so the `EPERM` refusal is thrown out of the oracle.
- **What the launcher does instead.** The launcher's bubblewrap arm (`cli/templates/scripts/launch-sandboxed-gates.sh` → `lsg_mask_one`) tests the path with `[ -d "$1" ]` and then `[ -f "$1" ]`. Both are false on a refused stat, so a refused path adds nothing to the vector. The test oracle is out of step with the contract it predicts.
- **The precedent.** #586 fixed the same defect for the Seatbelt oracle (`expectedSeatbeltProfile`): it introduced `statable`, `resolvedDir` and the `null`-returning `canonicalAnyway`. It did not carry the fix over to `expectedVector`'s `mask`, which uses the same credential homes.
- **Why this is not a sandbox-refusal finding.** The launcher hits this refusal the same way and handles it. The fix still makes the stat; it predicts the refused answer the way the launcher reads it. No test is skipped, deleted or weakened, and no credential path is dropped from the list.

**Fix:**

- [ ] In `expectedVector`'s `mask`, answer "directory" and "regular file" the way bash's `[ -d ]` / `[ -f ]` do: any stat error, a refusal included, means neither. Either:
  - use the file's existing `isDir(p)` helper plus a sibling `isFile(p)` written in the same shape (`try { return statSync(p).isFile(); } catch { return false; }`), or
  - wrap the existing `statSync` call in `try`/`catch` and treat any thrown error as "absent".
- [ ] In the credential loop, replace `if (present(q) && realpathSync(q) !== q) mask(realpathSync(q));` with the launcher's `lsg_mask_credential` shape, as `expectedSeatbeltProfile` already has it: `const c = canonicalAnyway(q); if (c !== null && c !== q) mask(c);`. This means a refused or unresolvable canonical form cannot throw from `realpathSync` either.
- [ ] Update `expectedVector`'s doc comment, and the sentence in the file header that says how credential paths are predicted, to say that a path a sandbox around this suite refuses is treated as absent on the bubblewrap arm too. This keeps the header true to the code (`.claude/context/cli.md` → `## What "done" means here`, last bullet).
